#!/usr/bin/env python3
"""Gera ementa/index.html do Finch.stat a partir de ferramentas/conteudo.py.
(O endereço raiz /finch-stat/ abre o jogo; a ementa mora em /finch-stat/ementa/.)

Uso:
  python3 ferramentas/gerar_pagina.py             # regrava ementa/index.html
  python3 ferramentas/gerar_pagina.py --conferir  # falha se ementa/index.html estiver desatualizado (CI)
"""
import html, json, math, os, random, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from conteudo import ATOS, CICLO, MISSOES, PERSONAGENS, RUBRICA, FRONTEIRAS, REFERENCIAS  # noqa: E402

RAIZ = os.path.dirname(AQUI)
URL = "https://yucavalcante.com/finch-stat/ementa/"
JOGO = "https://yucavalcante.com/finch-stat/"
TITULO = "Curso de estatística grátis, do zero · Finch.stat"
DESC = ("Aprenda estatística do zero, de graça e jogando: amostragem, gráficos, probabilidade, "
        "intervalos de confiança, testes e regressão. 16 mundos, sem programar.")
OG_ALT = "Tentilhão desenhado como prancha de caderno naturalista sobre um ramo de aveleira, com o nome Finch.stat."


def e(s):
    return html.escape(s, quote=True)


def T(pt, en, tag="span", cls="", attrs=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c}{attrs} data-pt="{e(pt)}" data-en="{e(en)}">{e(pt)}</{tag}>'


def P(par, tag="span", cls="", attrs=""):
    return T(par[0], par[1], tag, cls, attrs)


# ---------- curvas de nível do fundo (topografia da reserva) ----------
def topografia():
    rnd = random.Random(11)
    caminhos = []
    for cx, cy, n, r0 in ((1040, 120, 7, 34), (180, 520, 6, 40), (760, 640, 5, 30)):
        fase = [rnd.uniform(0, 6.28) for _ in range(3)]
        for k in range(n):
            r = r0 + k * 34
            pts = []
            for i in range(73):
                a = i / 72 * 2 * math.pi
                d = r * (1 + 0.13 * math.sin(3 * a + fase[0]) + 0.07 * math.sin(5 * a + fase[1] + k * .3) + 0.04 * math.sin(2 * a + fase[2]))
                pts.append(f"{cx + d * math.cos(a) * 1.35:.1f} {cy + d * math.sin(a):.1f}")
            caminhos.append("M" + " L".join(pts) + "Z")
    return "".join(f'<path d="{c}"/>' for c in caminhos)


# ---------- ilustração do herói: prancha do Finch ----------
FOLHA = '<path d="M0 0C14-20 46-28 76-8C62 14 26 22 0 0Z"/><path class="nerv" d="M2 0L74-8M22-4l10-9M38-6l11-9M52-7l9-7M22-4l9 7M38-6l9 8M52-7l8 6"/>'


def prancha():
    pontos = [(18, 70), (30, 62), (40, 58), (48, 50), (58, 46), (66, 40), (76, 36), (86, 28), (96, 26)]
    dots = "".join(f'<circle class="pt" cx="{x}" cy="{y}" r="3.2"/>' for x, y in pontos)
    return f'''<svg class="prancha" viewBox="0 0 520 440" role="img" aria-labelledby="prancha-tit">
          <title id="prancha-tit" data-pt="Prancha de campo: o tentilhão Finch pousado num ramo de aveleira, com anotações e um pequeno gráfico de dispersão" data-en="Field plate: Finch the finch perched on a hazel branch, with notes and a small scatter plot">Prancha de campo: o tentilhão Finch pousado num ramo de aveleira, com anotações e um pequeno gráfico de dispersão</title>
          <g class="mini" transform="translate(362 34)">
            <rect x="-10" y="-14" width="134" height="112" rx="4" class="mini-papel"/>
            <path class="eixo" d="M8 4v80h106"/>
            <path class="tend" d="M14 72L104 24"/>
            {dots}
            <text x="61" y="100" text-anchor="middle" class="rot" data-pt="asa (mm)" data-en="wing (mm)">asa (mm)</text>
            <text x="-2" y="44" text-anchor="middle" class="rot" transform="rotate(-90 -2 44)" data-pt="bico (mm)" data-en="beak (mm)">bico (mm)</text>
          </g>
          <g class="ramo">
            <path class="galho" d="M24 334C150 314 300 320 504 300"/>
            <path class="galho fino" d="M372 314C402 284 436 270 474 262"/>
            <g class="folha f1" transform="translate(92 326) rotate(-168)">{FOLHA}</g>
            <g class="folha f2" transform="translate(436 272) rotate(-26)">{FOLHA}</g>
            <g class="folha f3" transform="translate(470 302) rotate(18)">{FOLHA}</g>
            <g class="avela"><path d="M408 304c-10 2-16 12-12 22 4 9 16 10 22 3 6-8 2-22-10-25z"/><path class="casca" d="M398 306c4-8 16-10 22-4-4 6-14 9-22 4z"/></g>
          </g>
          <g class="ave">
            <path class="cauda" d="M296 256L394 318L388 332L374 328L382 342L366 341L288 284Z"/>
            <path class="pernas" d="M214 286l-7 30M238 290l-2 28M199 318c3-3 8-3 12 0M228 320c3-3 8-3 12 0"/>
            <path class="corpo" d="M128 150C126 116 150 92 184 90C214 88 236 104 250 124C276 156 300 196 314 238C320 258 318 276 300 286C276 300 236 300 204 288C166 274 140 246 132 210C129 192 128 170 128 150Z"/>
            <path class="peito" d="M131 166C134 214 158 258 206 284C238 296 266 296 286 288C252 270 222 236 204 196C190 166 168 150 131 152Z"/>
            <path class="hachura" d="M150 196q8 6 16 6M160 218q9 7 19 8M176 240q10 7 21 8M196 260q10 5 22 6M150 176q6 4 12 4M214 276q9 4 18 4"/>
            <path class="asa" d="M194 168C232 154 278 176 302 214C320 244 324 270 314 286C286 272 252 248 228 224C210 206 196 188 194 168Z"/>
            <path class="barra" d="M212 186C240 182 268 198 284 222"/>
            <path class="barra fina" d="M236 216C256 222 274 238 292 258"/>
            <path class="penas" d="M262 236l40 36M250 246l46 34M276 226l32 32"/>
            <g class="cabeca">
              <path class="bone" d="M134 134C138 104 162 89 188 89C214 89 236 104 249 125C226 120 200 124 178 132C160 139 146 141 134 134Z"/>
              <ellipse class="face" cx="160" cy="152" rx="24" ry="16"/>
              <path class="bico" d="M133 133L95 146L133 159Z"/>
              <path class="bico-l" d="M132 146H100"/>
              <g class="olho"><circle cx="151" cy="132" r="7.5"/><circle class="brilho" cx="153.6" cy="129.4" r="2.2"/></g>
            </g>
          </g>
          <g class="notas">
            <path class="guia" d="M95 146L58 104H22"/>
            <text x="22" y="96" class="rot" data-pt="bico cônico" data-en="conical beak">bico cônico</text>
            <path class="guia" d="M196 90L176 40H150"/>
            <text x="150" y="32" class="rot" data-pt="barrete cinza-azulado" data-en="blue-grey cap">barrete cinza-azulado</text>
            <path class="cota" d="M95 376H394M95 368v16M394 368v16"/>
            <text x="244" y="398" text-anchor="middle" class="rot" data-pt="comprimento ≈ 14,5 cm" data-en="length ≈ 14.5 cm">comprimento ≈ 14,5 cm</text>
            <text x="24" y="430" class="legenda" data-pt="Fig. 1 · Finch, pesquisador da Reserva Avelã" data-en="Fig. 1 · Finch, researcher at Avelã Reserve">Fig. 1 · Finch, pesquisador da Reserva Avelã</text>
          </g>
        </svg>'''


def json_ld():
    secoes = []
    for ato in ATOS:
        for no, nome, cont, _m in ato["mundos"]:
            secoes.append({"@type": "Syllabus", "name": f"Mundo {no}: {nome}", "description": cont[0]})
    dado = {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": "Curso de estatística grátis · Finch.stat",
        "description": "Aprenda estatística do zero jogando: 16 mundos, da amostragem e dos gráficos à probabilidade, intervalos de confiança, testes, regressão e Bayes, sem precisar programar.",
        "url": URL,
        "inLanguage": ["pt-BR", "en"],
        "isAccessibleForFree": True,
        "educationalLevel": "Iniciante",
        "teaches": ["Estatística descritiva", "Amostragem", "Probabilidade", "Intervalos de confiança",
                    "Testes de hipóteses", "Regressão linear", "Desenho de experimentos", "Estatística bayesiana"],
        "image": JOGO + "img/og.png",
        "provider": {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"},
        "author": {"@type": "Person", "name": "Yury Cavalcante", "url": "https://yucavalcante.com/"},
        "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL", "category": "Free"},
        "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online", "courseWorkload": "PT40H"},
        "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "syllabusSections": secoes,
    }
    return json.dumps(dado, ensure_ascii=False, indent=1)


def _mundos_jogaveis():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return [m["numero"] for m in json.load(open(os.path.join(raiz, "conteudo", "mundos.json"), encoding="utf-8"))["mundos"]]


JOGAVEIS = _mundos_jogaveis()
ULT = JOGAVEIS[-1]


def aulas_html():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    mundos = json.load(open(os.path.join(raiz, "conteudo", "mundos.json"), encoding="utf-8"))["mundos"]
    itens = []
    for m in mundos:
        for mid in m["missoes"]:
            seo = json.load(open(os.path.join(raiz, "conteudo", "missoes", mid + ".json"), encoding="utf-8"))["seo"]
            pt = seo["titulo"]["pt"].split(":")[0]
            en = seo["titulo"]["en"].split(":")[0]
            itens.append(f'          <li><span class="aula-no">{m["numero"]}</span> <a href="aulas/{seo["slug"]}/">{T(pt, en)}</a></li>')
    return ('      <div class="aulas-abertas">\n'
            f'        <h3>{T(f"Aulas abertas dos mundos 01 a {ULT}", f"Open lessons from worlds 01 to {ULT}")}</h3>\n'
            f'        <p>{T("Cada aula explica a ideia com exemplos e leva direto para a missão jogável.", "Each lesson explains the idea with examples and takes you straight to the playable mission.")}</p>\n'
            '        <ul>\n' + "\n".join(itens) + '\n        </ul>\n      </div>')


def mundo_html(no, nome, cont, missao, mvp):
    selo = T("Jogável", "Playable", "span", "mvp") if mvp else ""
    return f'''          <li class="mundo revela"{' data-mvp' if mvp else ''}>
            <div class="mundo-topo"><svg class="glifo" aria-hidden="true"><use href="img/glifos.svg#g{no}"/></svg><span class="mundo-no">{no}</span>{selo}</div>
            <h4 lang="en">{e(nome)}</h4>
            {P(cont, "p", "comp")}
            <p class="dominio">{T("Missão de domínio", "Mastery mission", "span", "dom-rot")}{P(missao, "span", "dom-txt")}</p>
          </li>'''


def ato_html(k, ato):
    mundos = "\n".join(mundo_html(no, nome, cont, m, no in JOGAVEIS) for no, nome, cont, m in ato["mundos"])
    mitos = ""
    if ato.get("mitos"):
        itens = "".join(f"<li>{P(m)}</li>" for m in ato["mitos"])
        mitos = f'''<div class="mitos">{T("Equívocos que o ato desmonta", "Misconceptions this act takes apart", "p", "mini-tit")}<ul>{itens}</ul></div>'''
    else:
        mitos = f'''<div class="mitos">{T("Extensões opcionais", "Optional extensions", "p", "mini-tit")}{P(ato["extensoes"], "p")}</div>'''
    return f'''      <article class="ato" id="ato-{k + 1}" aria-labelledby="ato-{k + 1}-tit">
        <header class="ato-cab revela">
          {P(ato["no"], "span", "ato-no")}
          <h3 id="ato-{k + 1}-tit" lang="en">{ato["nome"]}</h3>
          {P(ato["sub"], "p", "ato-sub")}
          {P(ato["meta"], "p", "ato-meta")}
        </header>
        <ol class="mundos">
{mundos}
        </ol>
        <div class="ato-pe revela">
          <div class="checkpoint">{T("Checkpoint do ato", "Act checkpoint", "p", "mini-tit")}{P(ato["checkpoint"], "p")}</div>
          {mitos}
        </div>
      </article>'''


def pagina():
    atos = "\n".join(ato_html(k, a) for k, a in enumerate(ATOS))
    aulas = aulas_html()
    ciclo = "\n".join(f'''        <li class="etapa revela"><span class="etapa-no">{k + 1}</span>{P(n, "h3")}{P(a, "p", "acao")}<p class="retorno">{T("Retorno", "Feedback", "span", "ret-rot")}{P(r, "span", "ret-txt")}</p></li>'''
                      for k, (n, a, r) in enumerate(CICLO))
    missoes = "\n".join(f'''        <article class="missao revela">
          <p class="missao-topo"><span class="missao-letra">{l}</span>{T(f"Mundo {m}", f"World {m}", "span", "missao-mundo")}</p>
          {P(t, "h3")}
          {P(d, "p")}
          <p class="criterio">{T("Critério", "Criterion", "span", "crit-rot")}{P(c, "span", "crit-txt")}</p>
        </article>''' for l, m, t, d, c in MISSOES)
    pers = "\n".join(f'''        <li class="pers revela pers-{s}">
          <svg class="emblema" aria-hidden="true"><use href="img/glifos.svg#e-{s}"/></svg>
          <h3>{n}</h3>
          {P(papel, "p", "papel")}
          {P(d, "p")}
        </li>''' for s, n, papel, d in PERSONAGENS)
    rub = "\n".join(f'''            <li><div class="rub-cab">{P(n, "span", "rub-nome")}<span class="rub-peso">{w}%</span></div><div class="rub-barra" aria-hidden="true"><span class="w{w}"></span></div>{P(d, "p", "rub-desc")}</li>'''
                    for w, n, d in RUBRICA)
    front = "\n".join(f'''          <li><a href="/{s}/">{n}</a>{P(d, "span")}</li>''' for s, n, d in FRONTEIRAS)
    refs = "\n".join(f'          <li><a href="{u}" rel="noopener">{e(n)}</a></li>' for u, n in REFERENCIAS)

    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; connect-src 'self' https://*.goatcounter.com; manifest-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{TITULO}</title>
<meta name="description" content="{e(DESC)}">
<meta name="theme-color" content="#386C59">
<meta name="color-scheme" content="light">
<link rel="canonical" href="{URL}">
<link rel="alternate" hreflang="pt-BR" href="{URL}">
<link rel="icon" href="img/icone.svg" type="image/svg+xml">
<link rel="icon" href="img/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="Finch.stat · Observe. Question. Infer.">
<meta property="og:description" content="Curso de estatística grátis, do zero e jogando: 16 mundos, da amostragem à inferência. Open source e bilíngue.">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{JOGO}img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(OG_ALT)}">
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fontes/newsreader-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fontes/atkinson-hyperlegible-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/finch.css?v=3">
<script type="application/ld+json">
{json_ld()}
</script>
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
<body>
<a class="pular" href="#principal" data-pt="Pular para o conteúdo" data-en="Skip to content">Pular para o conteúdo</a>

<header class="topo" id="topo">
  <div class="topo-in">
    <a class="voltar-cf" href="/code-fauna/"><span aria-hidden="true">&lt;</span> Code Fauna<span class="so-leitor" data-pt=" (voltar ao ecossistema)" data-en=" (back to the ecosystem)"> (voltar ao ecossistema)</span></a>
    <a class="marca-topo" href="#inicio" aria-label="Finch.stat"><img src="img/icone.svg" alt="" width="34" height="34"><span>Finch<em>.stat</em></span></a>
    <nav class="menu" aria-label="Seções" data-pt-aria-label="Seções" data-en-aria-label="Sections">
      <a href="jogar/" data-pt="Jogar" data-en="Play">Jogar</a>
      <a href="#bancada" data-pt="Bancada" data-en="Lab bench">Bancada</a>
      <a href="#ementa" data-pt="Ementa" data-en="Syllabus">Ementa</a>
      <a href="#ciclo" data-pt="Como funciona" data-en="How it works">Como funciona</a>
      <a href="#personagens" data-pt="Personagens" data-en="Characters">Personagens</a>
      <a href="#projeto" data-pt="Projeto final" data-en="Final project">Projeto final</a>
    </nav>
    <div class="acoes-topo">
      <button type="button" class="b-topo" id="b-movimento" aria-pressed="false"><span class="ico-mov" aria-hidden="true"></span><span class="so-leitor" id="movimento-rotulo">Pausar animações</span></button>
      <button type="button" class="b-topo b-idioma" id="b-idioma" lang="en" aria-label="EN: Switch to English">EN</button>
    </div>
  </div>
</header>

<main id="principal">
  <section class="heroi" id="inicio" aria-labelledby="titulo">
    <svg class="topografia" viewBox="0 0 1400 760" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{topografia()}</svg>
    <div class="heroi-in">
      <div class="heroi-texto">
        <p class="sobretitulo"><span>Code Fauna</span><span>Nº 11</span><span data-pt="Estatística" data-en="Statistics">Estatística</span></p>
        <h1 id="titulo"><span class="marca">Finch<em>.stat</em></span> <span class="h1-busca" data-pt="Curso de estatística grátis, do zero" data-en="A free statistics course, from zero">Curso de estatística grátis, do zero</span></h1>
        <p class="lema" lang="en">Observe. Question. Infer.</p>
        <p class="lead" data-pt="Na Reserva Avelã, cada investigação começa com uma pergunta e termina numa conclusão que você precisa justificar. Ao lado do tentilhão Finch, você aprende estatística do zero: enxergar a variação, simular o acaso, medir a incerteza e decidir com evidência. Sem programar e sem decorar fórmulas soltas." data-en="At Avelã Reserve, every investigation starts with a question and ends with a conclusion you have to justify. Alongside Finch the finch, you learn statistics from zero: see variation, simulate chance, measure uncertainty and decide with evidence. No coding, no memorizing loose formulas.">Na Reserva Avelã, cada investigação começa com uma pergunta e termina numa conclusão que você precisa justificar. Ao lado do tentilhão Finch, você aprende estatística do zero: enxergar a variação, simular o acaso, medir a incerteza e decidir com evidência. Sem programar e sem decorar fórmulas soltas.</p>
        <div class="heroi-acoes">
          <a class="cta" href="jogar/"><span data-pt="Jogar os mundos 01 a {ULT}" data-en="Play worlds 01 to {ULT}">Jogar os mundos 01 a {ULT}</span> <span aria-hidden="true">→</span></a>
          <a class="cta fantasma" href="#ementa"><span data-pt="Ver a ementa" data-en="See the syllabus">Ver a ementa</span> <span aria-hidden="true">↓</span></a>
        </div>
        <p class="selo"><span class="ponto" aria-hidden="true"></span><span data-pt="Mundos 01 a {ULT} jogáveis · gratuito, open source, em português e inglês" data-en="Worlds 01 to {ULT} playable · free, open source, in Portuguese and English">Mundos 01 a {ULT} jogáveis · gratuito, open source, em português e inglês</span></p>
      </div>
      <figure class="heroi-arte">
        {prancha()}
      </figure>
    </div>
  </section>

  <section class="faixa-numeros" aria-label="O jogo em números" data-pt-aria-label="O jogo em números" data-en-aria-label="The game in numbers">
    <ul>
      <li class="revela"><strong>16</strong><span data-pt="mundos" data-en="worlds">mundos</span></li>
      <li class="revela"><strong>4</strong><span data-pt="atos" data-en="acts">atos</span></li>
      <li class="revela"><strong>6</strong><span data-pt="etapas por investigação" data-en="steps per investigation">etapas por investigação</span></li>
      <li class="revela"><strong>0</strong><span data-pt="linhas de código exigidas" data-en="lines of code required">linhas de código exigidas</span></li>
      <li class="revela"><strong>R$ 0</strong><span data-pt="para sempre" data-en="forever">para sempre</span></li>
    </ul>
  </section>

  <section class="bancada" id="bancada" aria-labelledby="bancada-tit">
    <div class="wrap">
      <div class="bancada-cab">
        <p class="rotulo" data-pt="Bancada de amostragem · Mundo 09" data-en="Sampling bench · World 09">Bancada de amostragem · Mundo 09</p>
        <h2 id="bancada-tit" data-pt="O intervalo que se move" data-en="The moving interval">O intervalo que se move</h2>
        <p data-pt="A média verdadeira da população é 50. A cada amostra, calculamos um intervalo de confiança de 95%. Alguns acertam o 50, outros não. O que fica perto de 95% não é a chance de um intervalo específico acertar: é a proporção de acertos quando a coleta se repete muitas vezes." data-en="The true population mean is 50. For each sample, we compute a 95% confidence interval. Some contain 50, some do not. What stays close to 95% is not the chance that one specific interval is right: it is the share of hits when the sampling is repeated many times.">A média verdadeira da população é 50. A cada amostra, calculamos um intervalo de confiança de 95%. Alguns acertam o 50, outros não. O que fica perto de 95% não é a chance de um intervalo específico acertar: é a proporção de acertos quando a coleta se repete muitas vezes.</p>
      </div>
      <div class="bancada-corpo">
        <div class="painel">
          <div class="grafico-cab">
            <p class="grafico-tit" id="grafico-tit" data-pt="Últimos 20 intervalos de 95% para a média (unidades)" data-en="Last 20 95% intervals for the mean (units)">Últimos 20 intervalos de 95% para a média (unidades)</p>
            <ul class="legenda-graf">
              <li><span class="chave acerta" aria-hidden="true"></span><span data-pt="contém 50 (traço contínuo, ✓)" data-en="contains 50 (solid line, ✓)">contém 50 (traço contínuo, ✓)</span></li>
              <li><span class="chave erra" aria-hidden="true"></span><span data-pt="não contém 50 (tracejado, ✕)" data-en="misses 50 (dashed, ✕)">não contém 50 (tracejado, ✕)</span></li>
            </ul>
          </div>
          <svg id="grafico" class="grafico" viewBox="0 0 720 420" role="img" aria-labelledby="grafico-tit" aria-describedby="placar"></svg>
        </div>
        <div class="controles">
          <fieldset class="tamanho">
            <legend data-pt="Tamanho de cada amostra (n)" data-en="Size of each sample (n)">Tamanho de cada amostra (n)</legend>
            <label><input type="radio" name="n" value="10"> <span>10</span></label>
            <label><input type="radio" name="n" value="25" checked> <span>25</span></label>
            <label><input type="radio" name="n" value="100"> <span>100</span></label>
          </fieldset>
          <p class="formula"><span data-pt="erro padrão = 10 ÷ √n =" data-en="standard error = 10 ÷ √n =">erro padrão = 10 ÷ √n =</span> <output id="ep">2</output></p>
          <div class="botoes">
            <button type="button" class="b" id="b-uma" data-pt="Coletar uma amostra" data-en="Draw one sample">Coletar uma amostra</button>
            <button type="button" class="b" id="b-vinte" data-pt="Coletar 20" data-en="Draw 20">Coletar 20</button>
            <button type="button" class="b fantasma" id="b-zerar" data-pt="Recomeçar" data-en="Start over">Recomeçar</button>
          </div>
          <div class="placar" id="placar" aria-live="polite">
            <p><strong id="p-total">0</strong> <span data-pt="intervalos" data-en="intervals">intervalos</span></p>
            <p><strong id="p-acertos">0</strong> <span data-pt="contêm o 50" data-en="contain 50">contêm o 50</span></p>
            <p><strong id="p-taxa">—</strong> <span data-pt="de cobertura" data-en="coverage">de cobertura</span></p>
          </div>
          <p class="ultima" id="ultima" aria-live="polite"></p>
          <p class="nota-sim" data-pt="Cenário didático simulado (população normal, média 50, desvio padrão 10), não um resultado científico real." data-en="A simulated teaching scenario (normal population, mean 50, standard deviation 10), not a real scientific result.">Cenário didático simulado (população normal, média 50, desvio padrão 10), não um resultado científico real.</p>
        </div>
      </div>
      <details class="tabela-alt">
        <summary data-pt="Ver os intervalos em tabela" data-en="See the intervals as a table">Ver os intervalos em tabela</summary>
        <table>
          <caption data-pt="Últimas amostras, da mais recente para a mais antiga" data-en="Latest samples, newest first">Últimas amostras, da mais recente para a mais antiga</caption>
          <thead><tr><th scope="col" data-pt="Amostra" data-en="Sample">Amostra</th><th scope="col">n</th><th scope="col" data-pt="Média" data-en="Mean">Média</th><th scope="col" data-pt="Intervalo de 95%" data-en="95% interval">Intervalo de 95%</th><th scope="col" data-pt="Contém 50?" data-en="Contains 50?">Contém 50?</th></tr></thead>
          <tbody id="tabela-corpo"></tbody>
        </table>
      </details>
    </div>
  </section>

  <section class="ementa" id="ementa" aria-labelledby="ementa-tit">
    <div class="wrap">
      <div class="secao-cab">
        <p class="rotulo" data-pt="Ementa" data-en="Syllabus">Ementa</p>
        <h2 id="ementa-tit" data-pt="Dezesseis mundos em quatro atos" data-en="Sixteen worlds in four acts">Dezesseis mundos em quatro atos</h2>
        <p data-pt="Do caderno de campo ao relatório final. Cada mundo termina com um desafio de transferência num contexto novo, e a revisão espaçada traz os conceitos de volta sem punir ausências. Os mundos 01 a {ULT} já estão jogáveis." data-en="From field notebook to final report. Each world ends with a transfer challenge in a new context, and spaced review brings concepts back without punishing absences. Worlds 01 to {ULT} are already playable.">Do caderno de campo ao relatório final. Cada mundo termina com um desafio de transferência num contexto novo, e a revisão espaçada traz os conceitos de volta sem punir ausências. Os mundos 01 a {ULT} já estão jogáveis.</p>
      </div>
{atos}
{aulas}
    </div>
  </section>

  <section class="ciclo" id="ciclo" aria-labelledby="ciclo-tit">
    <div class="wrap">
      <div class="secao-cab">
        <p class="rotulo" data-pt="Como funciona" data-en="How it works">Como funciona</p>
        <h2 id="ciclo-tit" data-pt="Uma investigação em seis etapas" data-en="An investigation in six steps">Uma investigação em seis etapas</h2>
        <p data-pt="Antes de receber uma técnica, você entende a pergunta e decide de que evidência precisa. XP registra prática, mas não substitui domínio, e dá para repetir qualquer missão sem perder progresso." data-en="Before you get a technique, you understand the question and decide what evidence you need. XP records practice but does not replace mastery, and you can repeat any mission without losing progress.">Antes de receber uma técnica, você entende a pergunta e decide de que evidência precisa. XP registra prática, mas não substitui domínio, e dá para repetir qualquer missão sem perder progresso.</p>
      </div>
      <ol class="etapas">
{ciclo}
      </ol>
      <div class="secao-cab sub">
        <h2 class="h2-menor" data-pt="Missões de exemplo" data-en="Sample missions">Missões de exemplo</h2>
        <p class="nota-sim" data-pt="Todos os números destas missões são cenários didáticos simulados, não resultados científicos reais." data-en="All numbers in these missions are simulated teaching scenarios, not real scientific results.">Todos os números destas missões são cenários didáticos simulados, não resultados científicos reais.</p>
      </div>
      <div class="missoes">
{missoes}
      </div>
    </div>
  </section>

  <section class="personagens" id="personagens" aria-labelledby="pers-tit">
    <div class="wrap">
      <div class="secao-cab">
        <p class="rotulo" data-pt="Personagens" data-en="Characters">Personagens</p>
        <h2 id="pers-tit" data-pt="Sem vilão. Só ruído, viés e pressa." data-en="No villain. Just noise, bias and haste.">Sem vilão. Só ruído, viés e pressa.</h2>
        <p data-pt="Os obstáculos da reserva são ruído, vieses, recursos limitados e conclusões precipitadas. Errar é chance de revisar, e uma conclusão inconclusiva bem fundamentada é uma vitória legítima." data-en="The reserve's obstacles are noise, biases, limited resources and hasty conclusions. A mistake is a chance to revise, and a well-founded inconclusive result is a legitimate win.">Os obstáculos da reserva são ruído, vieses, recursos limitados e conclusões precipitadas. Errar é chance de revisar, e uma conclusão inconclusiva bem fundamentada é uma vitória legítima.</p>
      </div>
      <ul class="lista-pers">
{pers}
      </ul>
    </div>
  </section>

  <section class="projeto" id="projeto" aria-labelledby="projeto-tit">
    <div class="wrap projeto-in">
      <div>
        <p class="rotulo" data-pt="Projeto final" data-en="Final project">Projeto final</p>
        <h2 id="projeto-tit" data-pt="O estado da Reserva Avelã" data-en="The state of Avelã Reserve">O estado da Reserva Avelã</h2>
        <p data-pt="O conselho pergunta se um novo manejo está associado à melhora de um indicador ecológico e se há evidência suficiente para ampliar a intervenção. Você recebe registros, metadados, limitações de coleta e orçamento para uma investigação complementar, e recomenda ação ou nova coleta. O relatório precisa separar associação de efeito causal." data-en="The council asks whether a new management practice is associated with an improvement in an ecological indicator, and whether there is enough evidence to expand it. You receive records, metadata, collection limitations and a budget for a follow-up study, and you recommend action or more data collection. The report must separate association from causal effect.">O conselho pergunta se um novo manejo está associado à melhora de um indicador ecológico e se há evidência suficiente para ampliar a intervenção. Você recebe registros, metadados, limitações de coleta e orçamento para uma investigação complementar, e recomenda ação ou nova coleta. O relatório precisa separar associação de efeito causal.</p>
        <p class="conclusao" data-pt="Para concluir: pelo menos 80 de 100 na rubrica e nenhum erro crítico, como afirmar causalidade sem um desenho que a sustente ou ler o p-valor como a probabilidade de H0. Dá para revisar e reenviar. O certificado registra a conclusão do jogo, não uma acreditação profissional." data-en="To finish: at least 80 out of 100 on the rubric and no critical errors, such as claiming causation without a design that supports it or reading the p-value as the probability of H0. You can revise and resubmit. The certificate records completion of the game, not a professional accreditation.">Para concluir: pelo menos 80 de 100 na rubrica e nenhum erro crítico, como afirmar causalidade sem um desenho que a sustente ou ler o p-valor como a probabilidade de H0. Dá para revisar e reenviar. O certificado registra a conclusão do jogo, não uma acreditação profissional.</p>
      </div>
      <figure class="rubrica">
        <figcaption data-pt="Rubrica proposta (peso de cada dimensão, total 100%)" data-en="Proposed rubric (weight of each dimension, 100% total)">Rubrica proposta (peso de cada dimensão, total 100%)</figcaption>
        <ul>
{rub}
        </ul>
      </figure>
    </div>
  </section>

  <section class="publico" aria-labelledby="publico-tit">
    <div class="wrap publico-in">
      <div>
        <p class="rotulo" data-pt="Para quem é" data-en="Who it is for">Para quem é</p>
        <h2 id="publico-tit" data-pt="Só precisa da aritmética da escola" data-en="All you need is school arithmetic">Só precisa da aritmética da escola</h2>
        <p data-pt="Para iniciantes, estudantes de dados, pesquisadores e profissionais de tecnologia. O jogo revisa frações, porcentagem e leitura de gráficos quando precisa. Não exige programação." data-en="For beginners, data students, researchers and tech professionals. The game reviews fractions, percentages and reading charts when needed. No coding required.">Para iniciantes, estudantes de dados, pesquisadores e profissionais de tecnologia. O jogo revisa frações, porcentagem e leitura de gráficos quando precisa. Não exige programação.</p>
        <p data-pt="Acessível por princípio: navegação por teclado, alternativas em texto ou tabela para todo gráfico, cor nunca como único sinal, animações que podem ser pausadas e nenhum cronômetro obrigatório." data-en="Accessible by principle: keyboard navigation, text or table alternatives for every chart, color never the only signal, animations that can be paused and no mandatory timers.">Acessível por princípio: navegação por teclado, alternativas em texto ou tabela para todo gráfico, cor nunca como único sinal, animações que podem ser pausadas e nenhum cronômetro obrigatório.</p>
      </div>
      <div>
        <h3 data-pt="Como ele conversa com os outros jogos" data-en="How it fits with the other games">Como ele conversa com os outros jogos</h3>
        <ul class="fronteiras">
{front}
        </ul>
        <p class="nota" data-pt="Recomendado como aprofundamento da trilha de dados e IA da Code Fauna, sem ser pré-requisito de nenhum outro jogo." data-en="Recommended as a deeper dive in the Code Fauna data and AI track, without being a prerequisite for any other game.">Recomendado como aprofundamento da trilha de dados e IA da Code Fauna, sem ser pré-requisito de nenhum outro jogo.</p>
      </div>
    </div>
  </section>
</main>

<footer class="rodape">
  <div class="wrap rodape-in">
    <div>
      <p class="marca-rodape"><img src="img/icone.svg" alt="" width="40" height="40"><span>Finch<em>.stat</em></span></p>
      <p data-pt="Um jogo da Code Fauna, coleção gratuita e open source de jogos para aprender tecnologia. Projeto de Yury Cavalcante." data-en="A Code Fauna game, a free and open source collection of games to learn tech. A project by Yury Cavalcante.">Um jogo da Code Fauna, coleção gratuita e open source de jogos para aprender tecnologia. Projeto de Yury Cavalcante.</p>
      <p class="links-rodape"><a href="/code-fauna/" data-pt="Todos os jogos" data-en="All games">Todos os jogos</a> <a href="https://github.com/YUCAVALCANTE/finch-stat">GitHub</a> <a href="/code-fauna/privacidade/" data-pt="Privacidade" data-en="Privacy">Privacidade</a> <a href="/code-fauna/termos/" data-pt="Termos de uso" data-en="Terms of use">Termos de uso</a></p>
    </div>
    <div>
      <p class="mini-tit" data-pt="Referências do currículo" data-en="Curriculum references">Referências do currículo</p>
      <ul class="refs">
{refs}
      </ul>
    </div>
    <div>
      <p class="mini-tit" data-pt="Licenças" data-en="Licenses">Licenças</p>
      <p data-pt="Código sob AGPL-3.0. Textos e arte sob CC BY-NC-SA 4.0: use em aulas e projetos sem fins lucrativos, citando a fonte, mas não venda. Fontes sob SIL OFL." data-en="Code under AGPL-3.0. Text and art under CC BY-NC-SA 4.0: use it in classes and non-profit projects with credit, but do not sell it. Fonts under SIL OFL.">Código sob AGPL-3.0. Textos e arte sob CC BY-NC-SA 4.0: use em aulas e projetos sem fins lucrativos, citando a fonte, mas não venda. Fontes sob SIL OFL.</p>
      <p class="lema-rodape" lang="en">Different worlds. Different languages. One journey.</p>
    </div>
  </div>
</footer>

<script src="js/finch.js"></script>
<script src="js/bancada.js"></script>
</body>
</html>
'''


def na_pasta_ementa(html_):
    """A página fica em ementa/: caminhos relativos sobem um nível; "jogar/" vira a raiz (o jogo)."""
    html_ = re.sub(r'(href|src)="(img/|js/|css/|fontes/|aulas/|manifest\.webmanifest)', r'\1="../\2', html_)
    return html_.replace('href="jogar/"', 'href="../"')


def main():
    saida = na_pasta_ementa(pagina())
    alvo = os.path.join(RAIZ, "ementa", "index.html")
    os.makedirs(os.path.dirname(alvo), exist_ok=True)
    if "--conferir" in sys.argv:
        atual = open(alvo, encoding="utf-8").read() if os.path.exists(alvo) else ""
        if atual != saida:
            print("ementa/index.html está desatualizado: rode python3 ferramentas/gerar_pagina.py")
            sys.exit(1)
        print("ementa/index.html em dia")
        return
    with open(alvo, "w", encoding="utf-8") as f:
        f.write(saida)
    print("ementa/index.html gerado")


if __name__ == "__main__":
    main()
