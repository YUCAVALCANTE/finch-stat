"""Os 16 lugares da Reserva Avelã, um por mundo, em nanquim e aquarela.

Cada lugar conta o assunto do mundo (a rede entre duas estacas é um intervalo, as três lagoas são a comparação).
Desenho em 200 x 150, com o chão perto de y=124. `lugar(n)` devolve só o miolo do SVG; os filtros ficam em FILTROS.
"""
import math
import random

TINTA = '#263B38'
C = dict(salvia='#A9C4A4', pinho='#5F8C76', escuro='#3F6B58', musgo='#C4D6B4', agua='#A9C8DC', funda='#6E9BBB', sol='#F0CE8A',
         terra='#C9A27A', tronco='#8A6A4A', ocre='#C58A45', creme='#F7ECD2', pedra='#C4C2B4', coral='#D9785A', vinho='#9C4A42', ceu='#D9E5EA')

FILTROS = ('<filter id="ti" color-interpolation-filters="sRGB" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="2" seed="4" result="r"/>'
           '<feDisplacementMap in="SourceGraphic" in2="r" scale="2.6" xChannelSelector="R" yChannelSelector="G"/></filter>'
           # aquarela: borda irregular, pigmento acumulado na beira e granulação do papel
           '<filter id="aq" color-interpolation-filters="sRGB" x="-15%" y="-15%" width="130%" height="130%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="3" seed="9" result="r"/>'
           '<feDisplacementMap in="SourceGraphic" in2="r" scale="9" xChannelSelector="R" yChannelSelector="G" result="d"/>'
           '<feGaussianBlur in="d" stdDeviation="2.6" result="b"/><feComposite in="d" in2="b" operator="arithmetic" k1="-.55" k2="1.2" k3="0" k4="0" result="beira"/>'
           '<feTurbulence type="fractalNoise" baseFrequency=".5" numOctaves="2" seed="3" result="g"/>'
           '<feColorMatrix in="g" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 -.9 0 0 1.3" result="gr"/><feComposite in="beira" in2="gr" operator="in"/></filter>')


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


class Folha:
    def __init__(self, semente=1):
        self.m, self.t, self.r = [], [], random.Random(semente)

    def cor(self, d, c, op=.85):
        self.m.append(f'<path d="{d}" fill="{C.get(c, c)}" fill-opacity="{op}"/>')

    def risco(self, d, w=1.5, cor=TINTA, op=1, extra=''):
        self.t.append(f'<path d="{d}" stroke="{C.get(cor, cor)}" stroke-width="{w}" stroke-opacity="{op}" {extra}/>')

    def os_dois(self, d, c, op=.85, w=1.5):
        self.cor(d, c, op)
        self.risco(d, w)

    def svg(self):
        return (f'<g filter="url(#aq)">{"".join(self.m)}</g>'
                f'<g filter="url(#ti)" fill="none" stroke-linecap="round" stroke-linejoin="round">{"".join(self.t)}</g>')

    # peças repetidas
    def chao(self, y=124, c='musgo', x0=14, x1=186):
        self.cor(f'M{x0} {y}C{x0 + 30} {y - 9} {x0 + 70} {y - 6} {(x0 + x1) / 2} {y - 7}S{x1 - 20} {y - 9} {x1} {y - 1}C{x1 - 20} {y + 14} {x0 + 50} {y + 17} {x0} {y}Z', c, .8)
        self.risco(f'M{x0 + 8} {y + 2}q14-5 30-4M{x1 - 60} {y + 5}q20-6 46-5', 1, op=.6)

    def tufo(self, x, y, k=1):
        self.risco(f'M{x} {y}l{-4 * k} {-9 * k}M{x} {y}v{-12 * k}M{x} {y}l{5 * k} {-9 * k}', 1, 'escuro')

    def pinheiro(self, x, y, h, c='pinho'):
        w, n = h * .3, 4
        d, e = [], []
        for i in range(1, n + 1):
            yy, ww = y - h + h * .9 * i / n, w * i / n * self.r.uniform(.88, 1.1)
            d += [(x + ww, yy)] + ([(x + ww * .45, yy - h * .03)] if i < n else [])
            e += [(x - ww, yy)] + ([(x - ww * .45, yy - h * .03)] if i < n else [])
        p = 'M' + 'L'.join(f'{f(a)} {f(b)}' for a, b in [(x, y - h)] + d + e[::-1]) + 'Z'
        self.cor(p, c, .8)
        self.risco(p + f'M{x} {f(y - h * .1)}V{y + 2}', 1.2)
        self.risco(''.join(f'M{f(x + w * k * .3)} {f(y - h * (1 - k) + h * .02)}l{f(w * .3)} {f(h * .08)}' for k in (.4, .6, .8)), .9, op=.6)

    def arvore(self, x, y, h, c='salvia'):
        cy, R = y - h * .64, h * .36
        pts = [(x + math.cos(a) * R * self.r.uniform(.9, 1.1), cy + math.sin(a) * R * .9 * self.r.uniform(.9, 1.1)) for a in [k * math.tau / 9 for k in range(9)]]
        d = f'M{f(pts[0][0])} {f(pts[0][1])}'
        for k in range(9):
            (ax, ay), (bx, by) = pts[k], pts[(k + 1) % 9]
            mx, my = (ax + bx) / 2, (ay + by) / 2
            d += f'Q{f(mx + (mx - x) * .32)} {f(my + (my - cy) * .32)} {f(bx)} {f(by)}'
        self.cor(d + 'Z', c, .9)
        self.cor(f'M{f(x)} {f(cy + R * .9)}q{f(R * .9)} {f(-R * .1)} {f(R * .95)} {f(-R)}q{f(-R * .3)} {f(R * .6)} {f(-R * .95)} {f(R)}Z', 'pinho', .6)
        self.cor(f'M{f(x - h * .04)} {y}L{f(x - h * .025)} {f(cy + R * .5)}H{f(x + h * .025)}L{f(x + h * .05)} {y}Z', 'tronco', .8)
        self.risco(d + 'Z', 1.3)
        self.risco(f'M{f(x - h * .04)} {y}L{f(x - h * .02)} {f(cy + R * .5)}M{f(x + h * .05)} {y}L{f(x + h * .02)} {f(cy + R * .5)}M{x} {f(cy + R * .9)}l{f(-R * .4)} {f(-R * .5)}M{x} {f(cy + R * .8)}l{f(R * .35)} {f(-R * .6)}', 1.2)
        self.risco(f'M{f(x + R * .2)} {f(cy + R * .5)}q5-2 8-7M{f(x + R * .4)} {f(cy + R * .2)}q5-2 7-7M{f(x - R * .5)} {f(cy - R * .3)}q4-5 9-5', 1, op=.6)

    def ave(self, x, y, k=1, c='funda', lado=1, peito='ocre'):
        """Passarinho pousado, de perfil, com cauda, asa, bico curto de tentilhão e duas pernas."""
        g = f'<g transform="translate({x} {y}) scale({k * lado} {k})">'
        corpo = 'M-9-13C-9-20-3-23 2-22C7-21 9-17 9-13C12-9 12-4 6-1C1 1-6 0-10-4L-21 3L-19-3L-13-9C-12-11-10-12-9-13Z'
        self.m.append(g + f'<path d="{corpo}" fill="{C[c]}" fill-opacity=".9"/><path d="M9-13C12-9 12-4 6-1C3 0 0 0-2-2C4-5 6-9 6-14Z" fill="{C[peito]}"/></g>')
        self.t.append(g + f'<g stroke="{TINTA}" stroke-width="{f(1.3 / k)}"><path d="{corpo}M8.6-17L14-14.6L9-13M-10-8Q-3-11 2-8Q-2-2-10-4M-1 0L-2 6M3 0L3 6M-5 6H6"/></g><circle cx="4.6" cy="-17" r="1.3" fill="{TINTA}"/></g>')


def mesa():
    """O que fica em volta do caderno: a pena do tentilhão, o lápis e uma folha de aveleira."""
    p = Folha(40)
    eixo = 'M22 196C70 160 120 112 176 36'
    p.cor('M40 180C40 140 84 74 176 32C172 90 122 158 62 182C54 184 46 184 40 180Z', 'funda', .95)
    p.cor('M96 110C120 78 146 50 176 32C174 62 160 92 138 118C126 120 108 118 96 110Z', 'escuro', .9)
    p.cor('M66 140C84 134 104 140 116 146C104 158 88 170 72 177C62 168 60 152 66 140Z', 'creme', 1)
    p.risco('M40 180C40 140 84 74 176 32C172 90 122 158 62 182M' + eixo[1:], 1.6)
    p.risco(''.join(f'M{f(48 + k * 11.500)} {f(174 - k * 12.500)}l{f(16 + k * .5)} {f(1 - k)}M{f(48 + k * 11.500)} {f(174 - k * 12.500)}l{f(-1 + k * .2)} {f(-20 + k * .4)}' for k in range(1, 10)), .9, op=.55)
    p.os_dois('M132 196L262 118L271 132L141 211Z', 'sol', 1)
    p.os_dois('M132 196L141 211L116 214Z', 'creme', 1)
    p.os_dois('M262 118L271 132L282 126C286 120 280 110 273 112Z', 'coral', 1)
    p.risco('M116 214l7-1-3-5ZM136 204L267 125M252 124l9 14M256 122l9 14', 1.2)
    p.os_dois('M206 206C202 184 224 166 256 170C262 194 246 216 218 214C212 214 208 212 206 206Z', 'terra', .95)
    p.risco('M198 220C214 204 232 188 256 170M216 204l2-18M228 193l2-18M218 203l19 3M230 192l19 1', 1.1)
    return p.svg()


def lugar(n):
    p = Folha(n)
    if n == 1:  # caderno de campo aberto sobre o tronco, e o Finch anilhado ao lado
        p.chao()
        p.arvore(38, 122, 84)
        p.os_dois('M62 120C60 108 62 104 66 102H150C156 106 156 116 152 122Z', 'terra', .8)
        p.os_dois('M108 100C96 92 82 92 70 97L74 66C86 61 98 62 109 70Z', 'creme', .95)
        p.os_dois('M108 100C120 92 134 92 147 97L143 66C131 61 119 62 109 70Z', 'creme', .95)
        p.risco('M81 72q9-3 20 2M80 79q10-3 21 2M79 86q10-3 22 2M117 74q9-5 20-2M117 81q10-5 21-2', 1, op=.75)
        p.risco('M118 90l5-3 5 2 6-4', 1.2, 'coral')
        p.risco('M148 100L166 72M152 101L169 75M166 72l5-5-2 8', 1.4)
        p.ave(170, 116, .95, lado=-1)
    elif n == 2:  # um quadrado de levantamento estaqueado no campo
        p.chao(126, 'musgo', 8, 194)
        p.cor('M52 78L150 72L170 116L36 120Z', 'sol', .55)
        p.risco('M52 78L150 72L170 116L36 120Z', 1.6)
        p.risco('M84.500 76L81 119M117 74L125 118M47 92L156 86M42 105L163 100', 1, 'vinho')
        for x, y in ((52, 78), (150, 72), (170, 116), (36, 120)):
            p.risco(f'M{x} {y + 5}V{y - 13}', 2.2, 'tronco')
        for x, y in ((64, 88), (100, 84), (136, 96), (60, 112), (104, 112), (148, 110), (92, 98)):
            p.tufo(x, y, .75)
        for x, y in ((104, 92), (72, 102), (138, 82)):
            p.os_dois(f'M{x} {y}q4-6 8 0q-1 6-4 7q-3-1-4-7Z', 'coral', .9, 1)
        p.arvore(182, 74, 48)
        p.pinheiro(20, 82, 50)
    elif n == 3:  # os pinheiros plantados por altura desenham uma distribuição
        p.chao(126, 'musgo', 6, 196)
        for i, h in enumerate((22, 36, 58, 84, 98, 80, 52, 34, 20)):
            p.pinheiro(24 + i * 19, 122 + (i % 2) * 2, h, ('pinho', 'salvia', 'escuro')[i % 3])
        p.risco('M12 112C46 106 62 20 100 16S152 104 190 112', 1.4, 'coral', extra='stroke-dasharray="5 5"')
    elif n == 4:  # o pluviômetro, a nuvem e as aves
        p.chao()
        p.cor('M96 42C84 42 82 26 95 25C97 12 116 10 122 20C134 12 150 20 146 31C156 32 156 43 146 43Z', 'funda', .6)
        p.risco('M96 42C84 42 82 26 95 25C97 12 116 10 122 20C134 12 150 20 146 31C156 32 156 43 146 43Z', 1.4)
        p.risco('M100 50l-4 10M114 50l-5 13M128 50l-4 10M142 50l-5 13M106 68l-3 8M121 68l-4 9M135 68l-3 8', 1.3, 'funda')
        p.risco('M112 124V96', 3, 'tronco')
        p.os_dois('M100 78H124L121 100H103Z', 'creme', .8)
        p.cor('M102 90H122L121 100H103Z', 'funda', .8)
        p.risco('M97 78H127M106 84h5M106 89h7M106 94h5', 1.2)
        p.arvore(36, 122, 76)
        p.risco('M152 124V92M140 94H172', 2.4, 'tronco')
        p.ave(156, 88, .9)
        p.tufo(76, 124)
        p.tufo(180, 122)
    elif n == 5:  # duas câmeras presas em duas árvores, olhando a mesma trilha
        p.chao(126, 'musgo', 6, 196)
        p.cor('M76 134C88 116 94 104 92 92H108C108 104 112 118 126 134Z', 'terra', .75)
        p.risco('M76 134C88 116 94 104 92 92M126 134C112 118 108 104 108 92', 1.1)
        p.arvore(42, 122, 106)
        p.arvore(160, 122, 104, 'pinho')
        for x, l in ((46, 1), (156, -1)):
            p.cor(f'M{x + 8 * l} 92L{x + 46 * l} 100V124L{x + 8 * l} 98Z', 'sol', .6)
            p.os_dois(f'M{x - 8} 84h16v17h-16Z', 'escuro', .95)
            p.t.append(f'<circle cx="{x}" cy="92" r="3.600" fill="{C["creme"]}" stroke="{TINTA}" stroke-width="1.200"/>')
        p.risco('M96 112l3 3M103 110l3 3M99 122l3 3M107 120l3 3', 2, 'tronco')
    elif n == 6:  # o ninho com ovos
        p.cor('M8 108C40 98 80 104 112 100S176 92 194 84L192 96C170 106 150 110 112 112S40 112 8 120Z', 'tronco', .85)
        p.risco('M8 108C40 98 80 104 112 100S176 92 194 84M8 120C40 112 80 114 112 112S170 106 192 96M30 110q8 3 18 1M150 100q8 0 14-3', 1.4)
        for x, y, a in ((166, 86, -35), (180, 82, 10), (26, 104, 200), (14, 110, 150), (150, 92, -80)):
            p.t.append(f'<g transform="translate({x} {y}) rotate({a})"><path d="M0 0C6-9 18-11 28-8C24 2 12 7 0 0Z" fill="{C["salvia"]}" stroke="{TINTA}" stroke-width="1.200"/><path d="M0 0L22-6" stroke="{TINTA}" stroke-width=".9"/></g>')
        p.cor('M56 74C58 104 142 104 146 74C130 66 72 66 56 74Z', 'terra', .95)
        for x, y, r in ((82, 68, -14), (102, 64, 4), (121, 69, 16)):
            p.t.append(f'<g transform="translate({x} {y}) rotate({r})"><ellipse rx="11" ry="14.500" fill="#BFD9DE" stroke="{TINTA}" stroke-width="1.400"/><path d="M-3-5h1M3-2h1M-1 3h1M4 5h1M-5 2h1" stroke="{C["tronco"]}" stroke-width="2.200"/></g>')
        p.cor('M54 76C70 84 132 84 148 76C146 106 56 106 54 76Z', 'terra', 1)
        p.t.append(f'<path d="M52 76C70 86 132 86 150 76C146 108 58 108 52 76Z" fill="#CFAE86" stroke="{TINTA}" stroke-width="1.400"/>')
        p.risco('M58 82q26 10 50 7t36-9M62 90q22 10 42 6t34-8M70 97q22 7 60-3M46 74l14 8M156 72l-14 9M64 80l10 16M84 85l8 16M108 86l-6 16M128 84l-10 15M140 81l-10 14', 1.1, 'tronco')
    elif n == 7:  # a ponte de tábuas iguais sobre o riacho
        p.cor('M4 100C50 88 70 112 110 104S170 88 196 96V130C160 124 140 140 100 134S40 124 4 134Z', 'agua', .95)
        p.risco('M4 100C40 90 60 106 80 106M130 100C160 92 180 92 196 96M4 134C40 124 70 132 100 134S160 126 196 130', 1.2)
        p.risco('M20 114q8-3 16 0M150 112q8-3 16 0M168 121q8-3 14 0M34 124q7-3 14 0', 1, 'funda')
        p.os_dois('M34 98Q100 58 166 96L162 108Q100 72 38 110Z', 'terra', .95)
        for i in range(1, 12):
            t = i / 12
            x0, y0 = (1 - t)**2 * 34 + 2 * t * (1 - t) * 100 + t * t * 166, (1 - t)**2 * 98 + 2 * t * (1 - t) * 58 + t * t * 96
            p.risco(f'M{f(x0)} {f(y0)}l{f((.5 - t) * -7)} 13', 1.1)
        p.risco('M34 98V72M166 96V70M74 80V54M126 79V53M34 74Q100 34 166 72', 1.8, 'tronco')
        p.pinheiro(16, 96, 52)
        p.arvore(184, 92, 56)
    elif n == 8:  # a cabana do laboratório na beira do riacho, com potes de amostra
        p.chao(122)
        p.cor('M6 128C50 120 120 132 196 122V142C140 148 60 140 6 146Z', 'agua', .95)
        p.risco('M6 128C50 120 120 132 196 122M40 136q8-3 16 0M120 137q8-3 16 0', 1.1)
        p.os_dois('M56 66H132V120H56Z', 'terra', .8)
        p.os_dois('M46 70L66 38H124L142 70Z', 'vinho', .75)
        p.risco('M58 78H130M58 90H130M58 102H130M52 60H136M59 49H130', .9, op=.55)
        p.cor('M64 80H92V100H64Z', 'sol', .95)
        p.t.append(f'<path d="M64 80H92V100H64ZM78 80V100" fill="{C["creme"]}" fill-opacity=".5" stroke="{TINTA}" stroke-width="1.300"/>')
        p.os_dois('M102 120V84H122V120Z', 'escuro', .85)
        p.risco('M146 120V98H184V120M142 98H188', 1.8, 'tronco')
        for x, c in ((150, 'agua'), (162, 'salvia'), (174, 'sol')):
            p.os_dois(f'M{x} 97V86h8v11Z', c, .95, 1.1)
        p.pinheiro(28, 120, 78)
        p.risco('M110 38V26h8V38', 1.4)
    elif n == 9:  # a rede de neblina entre duas estacas: um intervalo no meio da mata
        p.chao()
        for x, h in ((20, 90), (40, 66), (184, 88), (164, 62)):
            p.pinheiro(x, 122, h, 'escuro' if h > 80 else 'pinho')
        p.cor('M56 52Q100 60 146 52V104Q100 114 56 104Z', 'ceu', .7)
        p.risco('M56 124V40M146 124V40', 2.6, 'tronco')
        p.risco('M56 52Q100 60 146 52M56 69Q100 78 146 69M56 87Q100 96 146 87M56 104Q100 114 146 104', 1.3)
        p.risco(''.join(f'M{x} {54 + (3 if 70 < x < 132 else 1)}V{105 + (4 if 70 < x < 132 else 1)}' for x in range(64, 146, 8)), .6, op=.6)
        p.risco('M56 34H146M56 29v10M146 29v10', 1.6, 'coral')
        p.t.append(f'<circle cx="101" cy="34" r="4" fill="{C["coral"]}"/>')
        p.ave(108, 84, .75, 'ocre', peito='creme')
    elif n == 10:  # filhotes na caixa-ninho: a mesma família, vista muitas vezes
        p.chao()
        p.cor('M88 128L92 14H116L122 128Z', 'tronco', .85)
        p.risco('M88 128C92 90 91 50 90 12M122 128C117 90 116 50 117 12M97 24q3 12 0 22M110 60q3 12 0 22M99 96q3 12 0 22', 1.4)
        p.t.append(f'<path d="M76 44H132V94H76Z" fill="#DDB074" stroke="{TINTA}" stroke-width="1.500"/><path d="M68 46L104 24L140 46Z" fill="#6F9484" stroke="{TINTA}" stroke-width="1.500"/>')
        p.t.append(f'<circle cx="104" cy="68" r="15" fill="{TINTA}"/>')
        # um filhote de perfil, com a cabeça para fora, pedindo comida ao adulto do galho
        p.t.append(f'<path d="M96 82C93 70 97 59 106 58C114 58 118 64 117 71C116 77 113 80 113 82C108 84 101 84 96 82Z" fill="{C["creme"]}" stroke="{TINTA}" stroke-width="1.300"/>'
                   f'<path d="M115.500 63L126 58L118 67.500L126 72L116 72.500Z" fill="{C["coral"]}" stroke="{TINTA}" stroke-width="1.100"/><circle cx="110.500" cy="65.500" r="1.900" fill="{TINTA}"/><path d="M102 58l-2-4M105 57l0-4" stroke="{TINTA}" stroke-width="1"/>')
        p.risco('M98 88h12', 2.4, 'tronco')
        p.ave(156, 70, .95, lado=-1)
        p.risco('M126 80C142 74 162 76 186 72', 3, 'tronco')
        p.pinheiro(34, 122, 84)
        p.pinheiro(58, 124, 56, 'escuro')
    elif n == 11:  # a bifurcação da trilha e a placa de duas direções
        p.cor('M84 142C92 120 94 112 88 100C78 88 52 84 24 84V96C52 96 66 102 70 112C72 124 66 134 60 142Z', 'terra', .8)
        p.cor('M84 142C92 118 104 98 176 88V100C126 108 116 126 112 142Z', 'terra', .8)
        p.risco('M60 142C66 134 72 124 70 112C66 102 52 96 24 96M24 84C52 84 78 88 90 104C108 92 140 92 176 88M112 142C116 126 126 108 176 100', 1.2)
        p.pinheiro(22, 82, 58, 'escuro')
        p.pinheiro(48, 80, 44)
        p.pinheiro(176, 84, 64, 'escuro')
        p.pinheiro(152, 88, 46)
        p.risco('M100 116V30', 3.4, 'tronco')
        p.os_dois('M100 36H64L54 45L64 54H100Z', 'creme', .95)
        p.os_dois('M100 58H138L148 67L138 76H100Z', 'sol', .9)
        p.t.append(f'<text x="74" y="51" font-family="Georgia,serif" font-style="italic" font-weight="700" font-size="15" fill="{TINTA}">H₀</text><text x="112" y="73" font-family="Georgia,serif" font-style="italic" font-weight="700" font-size="15" fill="{TINTA}">H₁</text>')
        p.tufo(130, 136)
    elif n == 12:  # três lagoas de tamanhos diferentes
        p.chao(112, 'musgo', 4, 196)
        for x, y, a, b in ((48, 98, 34, 14), (128, 84, 26, 10), (134, 122, 50, 17)):
            d = f'M{x - a} {y}C{x - a} {y - b * 1.2} {x + a * .7} {y - b * 1.4} {x + a} {y - 1}C{x + a} {y + b * 1.2} {x - a * .8} {y + b * 1.3} {x - a} {y}Z'
            p.os_dois(d, 'agua', 1)
            p.risco(f'M{f(x - a * .5)} {y}q6-3 12 0M{f(x + a * .1)} {f(y + b * .4)}q6-3 12 0', 1, 'funda')
        for x, y in ((18, 94), (24, 90), (150, 78), (188, 116), (82, 124)):
            p.risco(f'M{x} {y + 6}V{y - 18}M{x + 5} {y + 6}V{y - 12}', 1.1, 'escuro')
            p.risco(f'M{x} {y - 12}V{y - 19}M{x + 5} {y - 7}V{y - 13}', 3.4, 'tronco')
        p.pinheiro(76, 76, 48)
        p.arvore(98, 74, 44)
        p.ave(50, 97, .7, 'pedra', peito='creme')
    elif n == 13:  # a encosta: as bandeirolas ficam perto da reta, não em cima dela
        p.chao(130)
        p.cor('M6 130C30 122 46 108 58 100S84 82 98 72S124 48 138 40C152 34 158 58 168 76S186 116 198 130C140 142 60 142 6 130Z', '#C9AE7E', 1)
        p.risco('M6 130C30 122 46 108 58 100S84 82 98 72S124 48 138 40C152 34 158 58 168 76S186 116 198 130', 1.4)
        p.risco('M62 118l10-6M82 122l14-9M104 112l14-9M124 122l16-10M130 86l12-8M146 108l14-9M94 96l9-6', 1, op=.5)
        p.risco('M14 112L152 22', 1.8, 'coral')
        for x, y in ((30, 114), (46, 78), (68, 88), (84, 56), (104, 66), (122, 32), (138, 48)):
            p.risco(f'M{x} {y + 12}V{y - 8}', 1.5, 'tronco')
            p.os_dois(f'M{x} {y - 8}l12 4-12 5Z', 'funda', .95, 1)
        p.pinheiro(180, 132, 34)
        p.pinheiro(24, 134, 24)
    elif n == 14:  # canteiros sorteados em blocos
        p.chao(118, 'musgo', 4, 196)
        cores = ['salvia', 'sol', 'coral', 'sol', 'coral', 'salvia', 'coral', 'salvia', 'sol']
        for k in range(9):
            i, j = k % 3, k // 3
            x, y = 52 + i * 40 - j * 13, 60 + j * 24
            p.os_dois(f'M{x} {y}h34l-9 18h-34Z', cores[k], .9)
            for q in range(3):
                p.tufo(x + 1 + q * 10, y + 15, .6)
        p.pinheiro(186, 60, 40)
        p.arvore(20, 74, 46)
    elif n == 15:  # os cogumelos do teste do fungo, sob a lupa
        p.chao()
        for x, y, k, c in ((58, 122, 1.3, 'coral'), (92, 124, .8, 'ocre'), (30, 124, .7, 'ocre')):
            p.os_dois(f'M{f(x - 6 * k)} {y}C{f(x - 5 * k)} {f(y - 10 * k)} {f(x - 5 * k)} {f(y - 18 * k)} {f(x - 5 * k)} {f(y - 24 * k)}H{f(x + 5 * k)}C{f(x + 5 * k)} {f(y - 16 * k)} {f(x + 6 * k)} {f(y - 10 * k)} {f(x + 8 * k)} {y}Z', 'creme', .95)
            p.os_dois(f'M{f(x - 24 * k)} {f(y - 28 * k)}C{f(x - 20 * k)} {f(y - 60 * k)} {f(x + 20 * k)} {f(y - 60 * k)} {f(x + 24 * k)} {f(y - 28 * k)}C{f(x + 10 * k)} {f(y - 23 * k)} {f(x - 10 * k)} {f(y - 23 * k)} {f(x - 24 * k)} {f(y - 28 * k)}Z', c, .95)
            for a, b, r in ((-10, -38, 3), (2, -46, 3.5), (12, -36, 2.6)):
                p.t.append(f'<circle cx="{f(x + a * k)}" cy="{f(y + b * k)}" r="{f(r * k)}" fill="{C["creme"]}" stroke="{TINTA}" stroke-width="1"/>')
        p.risco('M150 92L178 124', 6, 'tronco')
        p.cor('M104 68a30 30 0 1 0 60 0a30 30 0 1 0-60 0Z', 'ceu', .85)
        p.risco('M104 68a30 30 0 1 0 60 0a30 30 0 1 0-60 0Z', 3.4)
        for x, y in ((122, 60), (140, 54), (148, 72), (128, 78), (137, 67)):
            p.os_dois(f'M{x - 5} {y}q5-7 10 0q-5 7-10 0Z', 'vinho', .8, 1)
        p.risco('M112 58q4-10 13-13', 2, '#FFFFFF')
        p.tufo(184, 124)
    else:  # o mirante do conselho
        p.cor('M2 126L46 74L70 92L112 40L150 84L170 66L198 122V136H2Z', '#C2A67A', .95)
        p.risco('M2 126L46 74L70 92L88 70M136 68L150 84L170 66L198 122', 1.2, op=.7)
        p.chao(130, 'musgo', 6, 194)
        p.risco('M84 128L96 58M136 128L124 58M88 106L130 84M132 106L92 84M86 114H134', 2, 'tronco')
        p.os_dois('M86 58H134V38H86Z', 'terra', .95)
        p.os_dois('M78 38L110 18L142 38Z', 'escuro', .9)
        p.cor('M94 42H126V52H94Z', 'sol', .95)
        p.risco('M94 42H126V52H94ZM110 42V52M82 58H138M100 128L103 60M120 128L117 60M101 72H119M100 86H120M100 100H121M100 114H121', 1.2)
        p.risco('M110 18V4', 1.6)
        p.os_dois('M110 4l18 5-18 6Z', 'coral', .95)
        p.pinheiro(30, 128, 46)
        p.pinheiro(168, 128, 54, 'escuro')
        p.pinheiro(184, 130, 36)
    return p.svg()

