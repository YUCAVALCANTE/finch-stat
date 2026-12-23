"""Pinta o mapa da Reserva Avelã (img/mapa-*.webp), os 16 lugares (img/lugares/) e o relevo das lições.

Uso: python3 ferramentas/mapa/gerar_mapa.py   (precisa de numpy, Pillow e do Playwright para Node)
As posições dos lugares ficam em conteudo/mapa.json (o jogo lê o mesmo arquivo): mudou lá, rode de novo.
"""
import base64
import io
import json
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from lugares import C, FILTROS, TINTA, Folha, f, lugar, mesa  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
LAYOUT = json.loads((RAIZ / 'conteudo/mapa.json').read_text())
PAPEL = np.array([249, 244, 228.])


def ruido(h, w, passo, rng):
    a = Image.fromarray(rng.random((h // passo + 3, w // passo + 3)).astype('float32'))
    return np.asarray(a.resize((w, h), Image.BICUBIC))


def fbm(h, w, passo, rng, n=4):
    s, k, t = 0, 1., 0
    for _ in range(n):
        s, t, k, passo = s + k * ruido(h, w, max(2, passo), rng), t + k, k * .5, passo // 2
    return s / t


def cor(c):
    return np.array([int(C.get(c, c)[i:i + 2], 16) for i in (1, 3, 5)], float)


def fundo(L, W, H, rng):
    """Papel, lavagens de cada região, riacho e curvas de nível."""
    y, x = np.mgrid[0:H, 0:W].astype('float32')
    img = np.ones((H, W, 3)) * PAPEL + (ruido(H, W, 2, rng)[..., None] - .5) * 9
    onda = (fbm(H, W, 180, rng) - .5) * L['pitch'] * .5
    grao = .82 + .36 * ruido(H, W, 3, rng) * fbm(H, W, 90, rng)
    tons = ['#DCE5B8', '#CFE3D6', '#B7D0B4', '#EBD5AE']
    for k, c in enumerate(tons):
        a, b = L['faixas'][k], L['faixas'][k + 1]
        d = np.minimum(y - a - onda, b - y + onda)
        lateral = np.minimum(x, W - x) - 26 - onda * .25
        d = np.minimum(d, np.minimum(lateral, np.minimum(y, H - y) - 26 - onda * .2))
        op = np.clip(d / 8, 0, 1) * grao * (.74 + .3 * np.exp(-np.clip(d, 0, None) / 9))  # pigmento junta na beira
        img = img * (1 - op[..., None] * .8) + cor(c) * op[..., None] * .8
    # altitude: serra na última região, colinas suaves no resto
    alt = fbm(H, W, 260, rng, 3) * 1.5
    for px, py, r, h in L['picos']:
        alt += h * np.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * r * r))
    serra = np.clip((alt - 1.5) / 1.4, 0, 1)[..., None]
    img = img * (1 - serra * .34) + cor('#B98A5C') * serra * .34
    # riacho
    dist = np.full((H, W), 1e9, 'float32')
    pts = curva(L['riacho'], 26)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        vx, vy = bx - ax, by - ay
        t = np.clip(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy + 1e-6), 0, 1)
        dist = np.minimum(dist, np.hypot(x - ax - t * vx, y - ay - t * vy))
    larg = L['largura_riacho'] * (.75 + .5 * fbm(H, W, 120, rng))
    d = larg - dist
    op = (np.clip(d / 2.5, 0, 1) * (.72 + .28 * np.exp(-np.clip(d, 0, None) / 4)) * grao)[..., None]
    img = img * (1 - op) + cor('#A6CBE0') * op
    # curvas de nível
    q = alt / .115
    gy, gx = np.gradient(q)
    dd = np.abs(q - np.round(q)) / (np.hypot(gx, gy) + 1e-5)
    mestra = (np.round(q) % 5 == 0)
    linha = np.clip(1.25 - dd / np.where(mestra, 1.25, .75), 0, 1) * np.where(mestra, .42, .24) * (d < 0)
    img = img * (1 - linha[..., None]) + cor('#8A5A34') * linha[..., None]
    # dobras do papel
    for px in L['dobras_x']:
        img *= (1 - .10 * np.exp(-((x - px) / 5) ** 2) + .05 * np.exp(-((x - px - 7) / 6) ** 2))[..., None]
    for py in L['dobras_y']:
        img *= (1 - .10 * np.exp(-((y - py) / 5) ** 2) + .05 * np.exp(-((y - py - 7) / 6) ** 2))[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype('uint8'))


def curva(p, n):
    p = [tuple(a) for a in p]
    o = []
    for i in range(len(p) - 1):
        a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(n):
            t = k / n
            o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in (0, 1)))
    return o + [p[-1]]


def nanquim(L, W, H, rnd):
    """Árvores soltas, trilha, moldura com graduação e rosa dos ventos."""
    p = Folha(5)
    lw, lh, tx = L['desenho'][0], L['desenho'][1], L['texto']
    livres = []
    tom = [('salvia', .8), ('salvia', .45), ('escuro', 0), ('pinho', .1)]
    riacho = curva(L['riacho'], 10)
    trilha = [curva(t, 14) for t in trechos(L)]
    for _ in range(9000):
        x, y = rnd.uniform(46, W - 46), rnd.uniform(70, H - 44)
        k = sum(y > a for a in L['faixas'][1:4])
        h = rnd.uniform(*((22, 34) if k != 2 else (30, 48))) * L['escala_mata']
        if any(abs(x - a) < lw / 2 + 12 and b - lh / 2 - 6 < y - h * .3 < b + lh / 2 + tx + h for a, b in L['lugares']):
            continue
        if any(a < x + 16 and x - 16 < a + w and b < y + 6 and y - h < b + hh for a, b, w, hh in L['titulos']):
            continue
        if any(math.hypot(x - a, y - b) < L['largura_riacho'] + 12 for a, b in riacho) or any(math.hypot(x - a, y - 8 - b) < 24 for t in trilha for a, b in t):
            continue
        if any(math.hypot(x - a, (y - b) * 1.3) < q * .62 for a, b, q in livres):
            continue
        livres.append((x, y, h))
        if len(livres) > L['mata']:
            break
    for x, y, h in sorted(livres, key=lambda a: a[1]):
        k = sum(y > a for a in L['faixas'][1:4])
        c, folhosa = tom[k]
        (p.arvore if rnd.random() < folhosa else p.pinheiro)(round(x, 1), round(y, 1), h, c)
    for t in trilha:
        d = 'M' + 'L'.join(f'{f(a)} {f(b)}' for a, b in t)
        p.t.append(f'<path d="{d}" stroke="#FBF6E6" stroke-width="7" stroke-opacity=".75"/><path d="{d}" stroke="#A4512F" stroke-width="3" stroke-dasharray="9 8"/>')
    # peixinhos de correnteza no riacho
    for i in range(4, len(riacho) - 4, 9):
        x, y = riacho[i]
        p.risco(f'M{f(x - 6)} {f(y)}q5-3 11 0', 1.1, '#4F7F9E')
    m = f'<g fill="none" stroke="{TINTA}"><rect x="14" y="14" width="{W - 28}" height="{H - 28}" stroke-width="2.200"/><rect x="24" y="24" width="{W - 48}" height="{H - 48}" stroke-width="1"/></g>'
    for i, a in enumerate(range(24, W - 24, 60)):
        if i % 2:
            m += f'<path d="M{a} 14h{min(60, W - 24 - a)}v10h-{min(60, W - 24 - a)}ZM{a} {H - 24}h{min(60, W - 24 - a)}v10h-{min(60, W - 24 - a)}Z" fill="{TINTA}"/>'
    for i, a in enumerate(range(24, H - 24, 60)):
        if i % 2:
            m += f'<path d="M14 {a}h10v{min(60, H - 24 - a)}h-10ZM{W - 24} {a}h10v{min(60, H - 24 - a)}h-10Z" fill="{TINTA}"/>'
    x, y, k = L['rosa']
    m += (f'<g transform="translate({x} {y}) scale({k})" stroke="{TINTA}" stroke-width="1.300" stroke-linejoin="round"><circle r="30" fill="none" stroke-width="1"/><circle r="26" fill="none" stroke-dasharray="1.500 4"/>'
          + ''.join(f'<g transform="rotate({a})"><path d="M0-{q}L5-7L0 0Z" fill="{TINTA}"/><path d="M0-{q}L-5-7L0 0Z" fill="#FBF6E6"/></g>' for a, q in ((45, 21), (135, 21), (225, 21), (315, 21), (0, 40), (90, 34), (180, 34), (270, 34)))
          + f'<text y="-45" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="17" fill="{TINTA}" stroke="none">N</text></g>')
    return p.svg() + m


def trechos(L):
    """A trilha sai de um lugar e chega no outro pela base do desenho; entre regiões ela faz a volta pela margem."""
    P, lw, lh = L['lugares'], L['desenho'][0], L['desenho'][1]
    o = []
    for i, ((x, y), (u, v)) in enumerate(zip(P, P[1:])):
        base, base2 = y + lh * .28, v + lh * .28
        if abs(u - x) > lw * .6:
            s = 1 if u > x else -1
            a, b = (x + s * lw * .4, base), (u - s * lw * .4, base2)
            o.append([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + (10 if i % 2 else -10)), b])
        else:
            s = 1 if x > L['W'] / 2 else -1
            m = x + s * (lw * .5 + L['volta'])
            o.append([(x + s * lw * .4, base), (m, base + 40), (m + s * 2, (base + base2) / 2), (m, base2 - 46), (u + s * lw * .4, base2)])
    return o


def fotografar(corpo, larg, alt, zoom, transparente=False):
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'm.html').write_text(corpo)
        js = (f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch(),p=await b.newPage({{viewport:{{width:{larg},height:{alt}}},deviceScaleFactor:{zoom}}});"
              f"await p.goto('file://{tmp}/m.html');await p.screenshot({{path:'{tmp}/m.png',omitBackground:{str(transparente).lower()}}});await b.close()}})()")
        subprocess.run(['node', '-e', js], check=True)
        return Image.open(f'{tmp}/m.png').copy()


def lugares():
    pasta = RAIZ / 'img/lugares'
    pasta.mkdir(exist_ok=True)
    quadros = ''.join(f'<svg xmlns="http://www.w3.org/2000/svg" width="220" height="165" viewBox="-10 -6 220 165" style="position:absolute;overflow:hidden;left:{(n - 1) % 4 * 220}px;top:{(n - 1) // 4 * 165}px">{lugar(n)}</svg>' for n in range(1, 17))
    folha = fotografar(f'<body style="margin:0;background:transparent"><svg width="0" height="0" style="position:absolute"><defs>{FILTROS}</defs></svg>{quadros}', 880, 660, 2, True)
    for n in range(1, 17):
        x, y = (n - 1) % 4 * 440, (n - 1) // 4 * 330
        folha.crop((x, y, x + 440, y + 330)).save(pasta / f'{n:02d}.webp', quality=62, alpha_quality=60, method=6)
    fotografar(f'<body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="300" height="230" viewBox="0 0 300 230"><defs>{FILTROS}</defs>{mesa()}</svg>', 300, 230, 2, True).save(RAIZ / 'img/mesa.webp', quality=66, alpha_quality=70, method=6)
    print('lugares', sum(a.stat().st_size for a in pasta.glob('*.webp')) // 1024, 'KB')


def relevo():
    """Curvas de nível claras que repetem sem emenda: a mesa por baixo do caderno."""
    n = 1100
    y, x = np.mgrid[0:n, 0:n] * (math.tau / n)
    r = random.Random(8)
    alt = sum(np.sin(a * x + b * y + r.uniform(0, 6.28)) / (1 + math.hypot(a, b)) for a in range(-3, 4) for b in range(0, 4) if (a, b) != (0, 0))
    q = alt / .2
    gx, gy = np.roll(q, -1, 1) - q, np.roll(q, -1, 0) - q
    linha = np.clip(1.2 - np.abs(q - np.round(q)) / (np.hypot(gx, gy) + 1e-5), 0, 1) * np.where(np.round(q) % 5 == 0, .3, .16)
    img = cor('#F3EDDA') * (1 - linha[..., None]) + cor('#A87B4E') * linha[..., None]
    Image.fromarray(img.astype('uint8')).save(RAIZ / 'img/relevo.webp', quality=70, method=6)
    print('relevo', (RAIZ / 'img/relevo.webp').stat().st_size // 1024, 'KB')


def main():
    lugares()
    relevo()
    for nome, L in LAYOUT.items():
        W, H, z = L['W'], L['H'], L['zoom']
        rng = np.random.default_rng(12)
        base = fundo(L, W, H, rng).resize((round(W * z), round(H * z)), Image.LANCZOS)
        b = io.BytesIO()
        base.save(b, 'PNG')
        corpo = (f'<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="display:block"><defs>{FILTROS}</defs>'
                 f'<image href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}" width="{W}" height="{H}"/>{nanquim(L, W, H, random.Random(3))}</svg>')
        fotografar(corpo, W, H, z).convert('RGB').save(RAIZ / f'img/mapa-{nome}.webp', quality=76, method=6)
        print(nome, (RAIZ / f'img/mapa-{nome}.webp').stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
