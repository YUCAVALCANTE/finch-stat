// Finch.stat: a Reserva Avelã desenhada no caderno de campo.
// Tudo aqui é ilustração (aria-hidden): nanquim tremido + manchas de aquarela, feitos em SVG
// com dois filtros (tinta e aquarela). Nenhum texto importante mora só no desenho.
import { s } from './ui.js';
import { L } from './i18n.js';

const TINTA = '#263B38';
const COR = {
  salvia: '#A9C4A4', salviaEsc: '#7FA28A', pinho: '#5F8C76', pinhoEsc: '#3F6B58', musgo: '#C9D9BE',
  agua: '#B9CFDF', aguaEsc: '#7FA3BE', ceu: '#E4ECEF', sol: '#F1D9A8', terra: '#C9A27A', tronco: '#8A6A4A',
  ocre: '#B77A40', creme: '#F3E7CF', pedra: '#C8C6BA',
};

// gerador de números previsível: o desenho sai igual em toda visita
function rng(semente) {
  let x = semente >>> 0 || 1;
  return () => { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return ((x >>> 0) % 10000) / 10000; };
}

// Filtros compartilhados, colocados uma vez no documento
export function garantirFiltros() {
  if (document.getElementById('cf-filtros')) return;
  const svg = s('svg', { id: 'cf-filtros', width: 0, height: 0, 'aria-hidden': 'true', focusable: 'false', class: 'filtros-ocultos' },
    s('defs', {},
      s('filter', { id: 'cf-tinta', x: '-3%', y: '-3%', width: '106%', height: '106%' },
        s('feTurbulence', { type: 'fractalNoise', baseFrequency: '0.04', numOctaves: '2', seed: '4', result: 'r' }),
        s('feDisplacementMap', { in: 'SourceGraphic', in2: 'r', scale: '2.4', xChannelSelector: 'R', yChannelSelector: 'G' })),
      s('filter', { id: 'cf-aquarela', x: '-8%', y: '-8%', width: '116%', height: '116%' },
        s('feTurbulence', { type: 'fractalNoise', baseFrequency: '0.022', numOctaves: '3', seed: '9', result: 'r' }),
        s('feDisplacementMap', { in: 'SourceGraphic', in2: 'r', scale: '11', xChannelSelector: 'R', yChannelSelector: 'G', result: 'd' }),
        s('feGaussianBlur', { in: 'd', stdDeviation: '0.7' })),
      s('pattern', { id: 'cf-hachura', width: 6, height: 6, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(35)' },
        s('line', { x1: 0, y1: 0, x2: 0, y2: 6, stroke: TINTA, 'stroke-width': 0.8, 'stroke-opacity': 0.35 }))));
  document.body.prepend(svg);
}

const tinta = (d, extra = {}) => s('path', { d, fill: 'none', stroke: TINTA, 'stroke-width': 1.4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', ...extra });
const mancha = (d, fill, op = 0.85) => s('path', { d, fill, 'fill-opacity': op });
const f = n => n.toFixed(1);

// ---------- peças do desenho ----------
function pinheiro(x, base, alt, larg, r) {
  const topo = base - alt, pts = [[x, topo]];
  const niveis = 4;
  for (let i = 1; i <= niveis; i++) {
    const y = topo + alt * i / (niveis + 0.4), w = larg * i / niveis * (0.9 + r() * 0.2);
    pts.push([x + w, y]);
    if (i < niveis) pts.push([x + w * 0.42, y - alt * 0.035]);
  }
  const dir = pts.slice(1), esq = dir.map(([px, py]) => [2 * x - px, py]).reverse();
  const d = 'M' + [pts[0], ...dir, ...esq].map(([a, b]) => `${f(a)} ${f(b)}`).join('L') + 'Z';
  return { d, tronco: `M${f(x)} ${f(base - alt * 0.08)}L${f(x)} ${f(base + 5)}` };
}

function copa(cx, cy, rx, ry, r, n = 9) {
  const pts = [];
  for (let k = 0; k < n; k++) {
    const a = (k / n) * Math.PI * 2 + r() * 0.25, j = 0.86 + r() * 0.22;
    pts.push([cx + Math.cos(a) * rx * j, cy + Math.sin(a) * ry * j]);
  }
  let d = `M${f(pts[0][0])} ${f(pts[0][1])}`;
  for (let k = 0; k < n; k++) {
    const [ax, ay] = pts[k], [bx, by] = pts[(k + 1) % n];
    const mx = (ax + bx) / 2, my = (ay + by) / 2, vx = mx - cx, vy = my - cy, m = Math.hypot(vx, vy) || 1;
    const bojo = 0.32 * Math.hypot(bx - ax, by - ay);
    d += `Q${f(mx + vx / m * bojo)} ${f(my + vy / m * bojo)} ${f(bx)} ${f(by)}`;
  }
  return d + 'Z';
}

function samambaia(x, y, alt, curva, r) {
  const linhas = [], cx = x + curva, cy = y - alt * 0.6, tx = x + curva * 1.6, ty = y - alt;
  linhas.push(`M${x} ${y}Q${f(cx)} ${f(cy)} ${f(tx)} ${f(ty)}`);
  for (let i = 1; i < 9; i++) {
    const t = i / 9, u = 1 - t;
    const px = u * u * x + 2 * u * t * cx + t * t * tx, py = u * u * y + 2 * u * t * cy + t * t * ty;
    const tam = (1 - t) * 14 + 3;
    linhas.push(`M${f(px)} ${f(py)}q${f(-tam * 0.7)} ${f(-tam * 0.2 - r() * 2)} ${f(-tam)} ${f(-tam * 0.6)}`);
    linhas.push(`M${f(px)} ${f(py)}q${f(tam * 0.7)} ${f(-tam * 0.1 - r() * 2)} ${f(tam)} ${f(-tam * 0.5)}`);
  }
  return linhas.join('');
}

const tufo = (x, y) => `M${x} ${y}l-4 -9M${x} ${y}l0 -12M${x} ${y}l5 -9M${x + 3} ${y}l8 -6`;
const seta = (x1, y1, cx, cy, x2, y2) => {
  const a = Math.atan2(y2 - cy, x2 - cx), p = (da) => `${f(x2 - Math.cos(a + da) * 8)} ${f(y2 - Math.sin(a + da) * 8)}`;
  return `M${x1} ${y1}Q${cx} ${cy} ${x2} ${y2}M${p(0.45)}L${x2} ${y2}L${p(-0.45)}`;
};

function hoje() {
  const d = new Date();
  const mesPt = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'][d.getMonth()];
  const mesEn = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][d.getMonth()];
  return L(`${d.getDate()} ${mesPt}.`, `${mesEn} ${d.getDate()}`);
}

// ---------- a cena da tela inicial ----------
// A ave (um <svg> do Finch animado) entra pousada no galho.
export function cenaFloresta(ave) {
  garantirFiltros();
  const r = rng(11);
  const W = 640, H = 420;
  // camadas de trás para a frente: cada uma com sua aquarela e seu nanquim, para o traço do fundo não aparecer na frente
  const camadas = [];
  let manchas, traco;
  const camada = () => { manchas = s('g', { filter: 'url(#cf-aquarela)' }); traco = s('g', { filter: 'url(#cf-tinta)' }); camadas.push(manchas, traco); };
  camada();

  // céu, sol e serra ao fundo
  manchas.append(
    mancha('M20 40C140 10 300 20 420 30S600 20 624 50L620 230L24 236Z', COR.ceu, 0.9),
    s('circle', { cx: 520, cy: 78, r: 34, fill: COR.sol, 'fill-opacity': 0.85 }),
    mancha('M24 196C90 150 140 136 200 160S300 112 360 128S470 96 540 132S610 150 620 160L620 240L24 240Z', '#C3D3C6', 0.9));
  traco.append(tinta('M24 196C90 150 140 136 200 160S300 112 360 128S470 96 540 132S610 150 620 160', { 'stroke-width': 1, 'stroke-opacity': 0.55 }),
    tinta('M520 32v-12M556 46l8-8M566 80h12M484 46l-8-8', { 'stroke-width': 1.1, 'stroke-opacity': 0.5 }));

  // fileira de pinheiros distantes
  camada();
  for (let i = 0; i < 17; i++) {
    const x = 34 + i * 35 + r() * 14, base = 212 + r() * 14, alt = 46 + r() * 34;
    const p = pinheiro(x, base, alt, 13 + r() * 5, r);
    manchas.append(mancha(p.d, i % 3 ? COR.pinho : COR.salviaEsc, 0.55));
    traco.append(tinta(p.d, { 'stroke-width': 0.9, 'stroke-opacity': 0.6 }), tinta(p.tronco, { 'stroke-width': 0.9, 'stroke-opacity': 0.6 }));
  }

  // chão: campo e riacho
  camada();
  manchas.append(
    mancha('M24 228C160 214 300 236 420 226S580 214 620 222L620 400L24 400Z', COR.musgo, 0.95),
    mancha('M330 400C350 360 390 330 450 312S560 282 620 276L620 304C566 312 512 326 480 344S420 380 404 400Z', COR.agua, 0.95));
  traco.append(
    tinta('M330 400C350 360 390 330 450 312S560 282 620 276', { 'stroke-width': 1.1 }),
    tinta('M404 400C420 380 448 356 480 344S566 312 620 304', { 'stroke-width': 1.1 }),
    tinta('M430 372q12-4 22 0M470 344q10-4 20 0M520 322q10-3 20 0M560 304q9-3 18 0', { 'stroke-width': 1, stroke: '#3D6381' }));

  // árvores grandes (copas em aquarela, contorno em nanquim, sombra hachurada)
  camada();
  [[96, 150, 70, 58, 250], [586, 168, 56, 52, 262], [300, 176, 46, 40, 246]].forEach(([cx, cy, rx, ry, base], k) => {
    const d = copa(cx, cy, rx, ry, r, 10);
    manchas.append(mancha(`M${cx - 7} ${base}L${cx - 4} ${cy + ry * 0.4}L${cx + 4} ${cy + ry * 0.4}L${cx + 8} ${base}Z`, COR.tronco, 0.75),
      mancha(d, k === 1 ? COR.salviaEsc : COR.salvia, 0.9),
      mancha(copa(cx + rx * 0.25, cy + ry * 0.25, rx * 0.55, ry * 0.5, r, 7), COR.pinho, 0.45));
    traco.append(tinta(d, { 'stroke-width': 1.3 }),
      tinta(`M${cx - 7} ${base}C${cx - 5} ${cy + ry * 0.9} ${cx - 4} ${cy + ry * 0.6} ${cx - 3} ${cy + ry * 0.4}M${cx + 8} ${base}C${cx + 6} ${cy + ry * 0.9} ${cx + 4} ${cy + ry * 0.6} ${cx + 3} ${cy + ry * 0.4}`),
      s('path', { d: copa(cx + rx * 0.3, cy + ry * 0.3, rx * 0.45, ry * 0.4, r, 6), fill: 'url(#cf-hachura)' }));
  });

  // samambaias, tufos e cogumelos à frente
  camada();
  traco.append(
    tinta(samambaia(40, 404, 96, 18, r) + samambaia(70, 404, 76, 30, r) + samambaia(610, 404, 84, -26, r), { 'stroke-width': 1.1, stroke: '#2F5A49' }),
    tinta([[150, 300], [214, 290], [262, 318], [372, 286], [520, 262], [300, 262]].map(([x, y]) => tufo(x, y)).join(''), { 'stroke-width': 1, 'stroke-opacity': 0.7 }));
  manchas.append(mancha('M188 330a14 9 0 0 1 28 0Z', COR.ocre, 0.8), mancha('M222 336a9 6 0 0 1 18 0Z', COR.ocre, 0.7),
    mancha('M520 380c10-14 34-16 46-4 8 10-6 18-24 18s-28-4-22-14z', COR.pedra, 0.9));
  traco.append(tinta('M188 330a14 9 0 0 1 28 0ZM200 330v12M206 330v12M222 336a9 6 0 0 1 18 0ZM231 336v8'),
    tinta('M520 380c10-14 34-16 46-4 8 10-6 18-24 18s-28-4-22-14z', { 'stroke-width': 1.1 }));

  // o galho onde o Finch pousa
  camada();
  manchas.append(mancha('M0 318C80 300 170 296 300 300C330 301 346 306 350 312C320 316 290 312 260 314C170 318 90 326 0 336Z', COR.tronco, 0.9));
  traco.append(tinta('M0 318C80 300 170 296 300 300C330 301 346 306 350 312C320 316 290 312 260 314C170 318 90 326 0 336', { 'stroke-width': 1.6 }),
    tinta('M120 310c10-14 24-22 40-26M250 302c12-10 26-14 42-14M60 316q6 4 14 2M196 306q8 3 16 1', { 'stroke-width': 1.2 }));
  [[160, 284, -30], [292, 288, 10], [130, 300, 60], [330, 300, -12]].forEach(([x, y, a], k) => {
    const d = `M${x} ${y}c6-10 18-14 28-12-2 10-12 18-28 12z`;
    const g = s('g', { transform: `rotate(${a} ${x} ${y})` }, mancha(d, k % 2 ? COR.pinho : COR.salviaEsc, 0.9), tinta(d + `M${x} ${y}l22-8`, { 'stroke-width': 1 }));
    traco.append(g);
  });

  const notasTraco = traco;
  // aves voando ao longe e uma folha caindo (as únicas partes que se mexem, fora o Finch)
  const voo = s('g', { class: 'voo' }, ...[[400, 70], [424, 58], [446, 76]].map(([x, y]) => tinta(`M${x} ${y}q6-7 12 0q6-7 12 0`, { 'stroke-width': 1.3 })));
  const folha = s('g', { class: 'folha-cai' }, s('path', { d: 'M0 0c5-9 15-12 24-10-2 9-11 15-24 10z', fill: COR.ocre, 'fill-opacity': 0.85, stroke: TINTA, 'stroke-width': 1 }));
  const folhaPos = s('g', { transform: 'translate(150 110)' }, folha);

  // anotações à mão, como num caderno de campo
  const notas = s('g', { class: 'notas-mao' },
    s('text', { x: 36, y: 62, class: 'nota-tit' }, L('Reserva Avelã', 'Hazel Reserve')),
    s('text', { x: 38, y: 86, class: 'nota' }, `${hoje()} · ${L('céu limpo', 'clear sky')} · 24°`),
    s('text', { x: 222, y: 112, class: 'nota' }, L('3 ninhos?', '3 nests?')),
    s('text', { x: 478, y: 252, class: 'nota' }, L('riacho Fundo', 'Deep creek')),
    s('text', { x: 440, y: 400, class: 'nota pequena' }, L('fig. 1 — a mata vista do galho', 'fig. 1 — the woods from the branch')));
  notasTraco.append(tinta(seta(218, 106, 170, 92, 132, 118), { 'stroke-width': 1.1 }), tinta(seta(540, 258, 560, 276, 548, 290), { 'stroke-width': 1.1 }),
    tinta('M40 392h60M40 388v8M70 390v4M100 388v8', { 'stroke-width': 1.1 }));
  notas.append(s('text', { x: 108, y: 396, class: 'nota pequena' }, '10 m'));

  // o Finch, pousado
  ave.setAttribute('x', '112'); ave.setAttribute('y', '156'); ave.setAttribute('width', '196'); ave.setAttribute('height', '166');
  return s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'floresta', 'aria-hidden': 'true', focusable: 'false' }, ...camadas, voo, folhaPos, notas, ave);
}

// ---------- vinhetas de cada ato do mapa ----------
// 0 borda da mata · 1 riacho · 2 mata fechada · 3 serra com mirante
export function vinhetaAto(k) {
  garantirFiltros();
  // duas metades de 600 lado a lado (sementes diferentes): a faixa fica larga sem esticar o traço
  const metade = (dx, semente) => {
    const r = rng(semente);
    const manchas = s('g', { filter: 'url(#cf-aquarela)' });
    const traco = s('g', { filter: 'url(#cf-tinta)' });
    const chao = 'M0 92C120 78 260 98 400 86S560 80 600 88V120H0Z';
    const pinhal = (n, x0, passo, alt, cor, base = 92) => {
      for (let i = 0; i < n; i++) {
        const x = x0 + i * passo + r() * passo * 0.3, p = pinheiro(x, base + r() * 3, alt * (0.75 + r() * 0.5), alt * 0.3, r);
        manchas.append(mancha(p.d, typeof cor === 'function' ? cor(i) : cor, 0.65)); traco.append(tinta(p.d, { 'stroke-width': 0.9 }), tinta(p.tronco, { 'stroke-width': 0.9 }));
      }
    };
    if (k === 0) {
      manchas.append(mancha(chao, COR.musgo));
      pinhal(4, 330 + r() * 120, 36, 48, COR.pinho);
      const cx = 90 + r() * 120;
      manchas.append(mancha(copa(cx, 60, 30, 24, r, 8), COR.salvia));
      traco.append(tinta(copa(cx, 60, 30, 24, r, 8)), tinta(`M${cx - 3} 92L${cx - 2} 80M${cx + 3} 92L${cx + 2} 80`),
        tinta([40, 230, 280, 520, 570].map(x => tufo(x + r() * 20, 92 + r() * 4)).join(''), { 'stroke-width': 1 }));
    } else if (k === 1) {
      manchas.append(mancha(chao, COR.musgo), mancha('M0 104C140 92 300 110 440 98S560 94 600 100V120H0Z', COR.agua));
      traco.append(tinta('M0 104C140 92 300 110 440 98S560 94 600 100'), tinta('M90 112q10-3 20 0M260 113q10-3 20 0M430 108q10-3 20 0', { stroke: '#3D6381' }));
      const px = 140 + r() * 200;
      [[px, 104], [px + 34, 108], [px + 66, 103]].forEach(([x, y]) => { const d = `M${x - 12} ${y}c4-7 20-7 24 0-4 5-20 5-24 0z`; manchas.append(mancha(d, COR.pedra)); traco.append(tinta(d, { 'stroke-width': 1 })); });
      const tx = 470 + r() * 80;
      traco.append(tinta(`M${tx} 98c-2-20 0-34 4-46M${tx + 12} 98c0-16 3-28 8-38M${tx + 24} 98c-2-14-1-24 2-32M${tx - 2} 60l6-8 5 8M${tx + 16} 62l4-6 4 6`, { 'stroke-width': 1, stroke: '#2F5A49' }));
    } else if (k === 2) {
      manchas.append(mancha(chao, '#B9CDB6'));
      pinhal(14, 8, 42, 70, i => i % 2 ? COR.pinhoEsc : COR.pinho, 100);
      manchas.append(mancha('M0 74C100 64 200 80 300 70S500 64 600 74V84C480 78 380 88 300 84S100 78 0 88Z', '#FFFFFF', 0.55));
    } else {
      const picos = dx ? 'M0 96L70 60L160 80L260 34L350 74L450 50L540 82L600 70' : 'M0 96L90 50L150 72L240 28L330 70L420 44L520 78L600 70';
      manchas.append(mancha(picos + 'V120H0Z', '#D9CBB1'), mancha(chao, '#E7D9BC'));
      traco.append(tinta(picos, { 'stroke-width': 1.1 }));
      if (!dx) traco.append(tinta('M470 92L478 48M494 92L486 48M474 78h16M476 64h12M472 48h20l-10-10z', { 'stroke-width': 1.2 }), tinta('M482 38v-10l12 4-12 4', { 'stroke-width': 1.1 }));
    }
    return s('g', { transform: `translate(${dx} 0)` }, manchas, traco);
  };
  return s('svg', { viewBox: '0 0 1200 120', class: `vinheta vinheta-${k}`, preserveAspectRatio: 'xMidYMax slice', 'aria-hidden': 'true', focusable: 'false' },
    metade(0, 31 + k * 7), metade(600, 77 + k * 13));
}

// Trilha tracejada que liga as quatro clareiras de um ato (só nas telas largas)
export function trilhaAto() {
  return s('svg', { viewBox: '0 0 400 140', class: 'trilha-fundo', preserveAspectRatio: 'none', 'aria-hidden': 'true', focusable: 'false' },
    s('path', { d: 'M0 46C25 46 30 46 50 46S110 96 150 96S210 46 250 46S310 96 350 96S390 80 400 80', fill: 'none', stroke: COR.ocre, 'stroke-width': 3, 'stroke-dasharray': '2 9', 'stroke-linecap': 'round', 'vector-effect': 'non-scaling-stroke' }));
}

// Folha prensada decorativa (margens das páginas)
export function folhaPrensada(classe = '') {
  return s('svg', { viewBox: '0 0 60 90', class: `folha-prensada ${classe}`, 'aria-hidden': 'true', focusable: 'false' },
    s('path', { d: 'M30 86C30 70 30 40 30 6', fill: 'none', stroke: '#6B5440', 'stroke-width': 1.6 }),
    s('path', { d: 'M30 10C48 22 54 44 46 64C40 76 34 80 30 82C26 80 20 76 14 64C6 44 12 22 30 10Z', fill: '#C9A864', 'fill-opacity': 0.75, stroke: '#6B5440', 'stroke-width': 1.2 }),
    s('path', { d: 'M30 30L44 22M30 44L46 36M30 58L42 52M30 30L16 22M30 44L14 36M30 58L18 52', fill: 'none', stroke: '#6B5440', 'stroke-width': 0.9, 'stroke-opacity': 0.7 }));
}
