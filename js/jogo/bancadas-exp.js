// Finch.stat: bancadas do Ato II em diante (chance, modelos, repetição e distribuições amostrais).
// Cada bancada devolve { el, pronta(), resumo? } como as de bancadas.js; ctx.aoMeta() avisa quando a meta é cumprida.
import { tx, L } from './i18n.js';
import { h, s, anunciar, limpar, rico } from './ui.js';
import * as M from './logica.js';
import { COR, f, seloSim, escala, eixoX, eixoY, painelStats, blocoMeta, tendencia, dispersao } from './bancadas.js';

let serial = 0;
const pct = (x, c = 1) => `${f(100 * x, c)}%`;

// Eixo X em escala logarítmica (1, 10, 100, 1000...): mostra o começo agitado e o fim calmo na mesma figura
function eixoLog(g, X, max, y, rotulo, W) {
  g.append(s('line', { x1: X(1), x2: X(max), y1: y, y2: y, stroke: COR.grafite, 'stroke-width': 1.2 }));
  for (let v = 1; v <= max + 1e-9; v *= 10) {
    g.append(s('line', { x1: X(v), x2: X(v), y1: y, y2: y + 5, stroke: COR.grafite }));
    g.append(s('text', { x: X(v), y: y + 18, 'text-anchor': 'middle', class: 'g-num' }, v >= 1000 ? f(v, 0).replace(/\B(?=(\d{3})+(?!\d))/g, L('.', ',')) : String(v)));
  }
  if (rotulo) g.append(s('text', { x: W / 2, y: y + 36, 'text-anchor': 'middle', class: 'g-rot' }, rotulo));
}

// =====================================================================
// A. Simulação: repete um experimento aleatório e acompanha a frequência relativa
//    def: { semente, resultados: [{ id, texto, p }], foco: id | [ids], rotuloFoco, unidade,
//           mostrarP = true, lotes = [1, 10, 100, 1000], sequencia?: { apos: k }, meta?: { n, apos? } }
// =====================================================================
function simulacao(def, ctx) {
  const id = `sm${++serial}`;
  const res = def.resultados;
  const foco = new Set([].concat(def.foco ?? res[0].id));
  const pFoco = M.soma(res.filter(r => foco.has(r.id)).map(r => r.p));
  const mostrarP = def.mostrarP !== false;
  const lotes = def.lotes || [1, 10, 100, 1000];
  const meta = def.meta || null;
  const apos = def.sequencia?.apos ?? 0;
  let r, cont, n, acertos, trilha, seq, casosApos, acertosApos, ultimos, feita = !meta, rodada = 0;
  function zerar() {
    r = M.rng((def.semente ?? 7) + 101 * rodada);
    cont = Object.fromEntries(res.map(x => [x.id, 0]));
    n = 0; acertos = 0; trilha = []; seq = 0; casosApos = 0; acertosApos = 0; ultimos = [];
  }
  zerar();
  const sorteia = () => {
    let u = r(), acc = 0;
    for (const x of res) { acc += x.p; if (u < acc) return x.id; }
    return res[res.length - 1].id;
  };
  function rodar(k) {
    for (let i = 0; i < k; i++) {
      const o = sorteia(), sim = foco.has(o);
      if (apos && seq >= apos) { casosApos++; if (sim) acertosApos++; }
      seq = sim ? 0 : seq + 1;
      cont[o]++; n++; if (sim) acertos++;
      trilha.push(acertos / n);
      ultimos.push(sim);
      if (ultimos.length > 20) ultimos.shift();
    }
    desenhar();
    anunciar(L(`${n} ${tx(def.unidade) || 'tentativas'}. Frequência de ${tx(def.rotuloFoco)}: ${pct(acertos / n)}.`,
      `${n} ${tx(def.unidade) || 'trials'}. Frequency of ${tx(def.rotuloFoco)}: ${pct(acertos / n)}.`));
    if (meta && !feita && n >= (meta.n || 0) && casosApos >= (meta.apos || 0)) { feita = true; ctx.aoMeta(); }
  }
  const W = 560, H = 270;
  const area = h('div', { class: 'grafico-moldura' });
  const tabelaEl = h('div', {});
  const painel = h('div', {});
  const fita = h('p', { class: 'sim-fita', 'aria-hidden': 'true' });
  const metaEl = h('div', {});
  function desenhar() {
    const max = Math.max(10, 10 ** Math.ceil(Math.log10(Math.max(n, 1) + 1e-9)));
    const X = x => escala(0, Math.log10(max), 62, W - 34)(Math.log10(Math.max(1, x)));
    const Y = escala(0, 1, H - 50, 14);
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', role: 'img',
      'aria-label': n ? L(`Frequência relativa de ${tx(def.rotuloFoco)} ao longo de ${n} repetições; agora em ${pct(acertos / n)}${mostrarP ? `, probabilidade ${pct(pFoco)}` : ''}.`,
        `Relative frequency of ${tx(def.rotuloFoco)} over ${n} repetitions; now at ${pct(acertos / n)}${mostrarP ? `, probability ${pct(pFoco)}` : ''}.`)
        : L('Gráfico vazio: ainda nenhuma repetição.', 'Empty chart: no repetitions yet.') });
    const g = s('g', { 'aria-hidden': 'true' });
    eixoLog(g, X, max, H - 44, L('repetições (escala 1, 10, 100...)', 'repetitions (scale 1, 10, 100...)'), W + 44);
    eixoY(g, Y, 0, 1, 56, L('frequência', 'frequency'), 14, H - 50);
    if (mostrarP) {
      g.append(s('line', { x1: X(1), x2: X(max), y1: Y(pFoco), y2: Y(pFoco), stroke: COR.ocre, 'stroke-width': 2, 'stroke-dasharray': '7 5' }));
      g.append(s('text', { x: W - 20, y: Y(pFoco) - 6, 'text-anchor': 'end', class: 'g-rot' }, `p = ${f(pFoco, 2)}`));
    }
    if (trilha.length) {
      // no máximo ~300 pontos, espaçados em escala log
      const idx = new Set();
      for (let i = 0; i < trilha.length; i++) if (i < 60 || i === trilha.length - 1) idx.add(i);
      for (let k = 0; k < 260; k++) idx.add(Math.min(trilha.length - 1, Math.round(10 ** (Math.log10(trilha.length) * k / 259)) - 1));
      const d = [...idx].sort((a, b) => a - b).map((i, j) => `${j ? 'L' : 'M'}${X(i + 1).toFixed(1)} ${Y(trilha[i]).toFixed(1)}`).join('');
      g.append(s('path', { d, fill: 'none', stroke: COR.verde, 'stroke-width': 2.4 }));
      g.append(s('circle', { cx: X(n), cy: Y(acertos / n), r: 5, fill: COR.verde }));
    }
    svg.append(g);
    limpar(area).append(svg);
    limpar(tabelaEl).append(h('table', { class: 'tab-dados' },
      h('caption', {}, L('Contagem de cada resultado', 'Count of each outcome')),
      h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, L('Resultado', 'Outcome')), h('th', { scope: 'col' }, L('Vezes', 'Times')), h('th', { scope: 'col' }, L('Frequência', 'Frequency')), mostrarP ? h('th', { scope: 'col' }, L('Probabilidade', 'Probability')) : null)),
      h('tbody', {}, res.map(x => h('tr', { class: foco.has(x.id) ? 'em-foco' : null }, h('th', { scope: 'row' }, tx(x.texto)), h('td', { class: 'num' }, String(cont[x.id])), h('td', { class: 'num' }, n ? pct(cont[x.id] / n) : '—'), mostrarP ? h('td', { class: 'num' }, pct(x.p)) : null)))));
    const lista = [[L('Repetições', 'Repetitions'), String(n)], [L(`Frequência: ${tx(def.rotuloFoco)}`, `Frequency: ${tx(def.rotuloFoco)}`), n ? pct(acertos / n) : '—', 'destaque']];
    if (mostrarP) lista.push([L('Probabilidade', 'Probability'), pct(pFoco)]);
    if (apos) lista.push([L(`Logo após ${apos} falhas seguidas`, `Right after ${apos} misses in a row`), casosApos ? `${pct(acertosApos / casosApos)} (${acertosApos}/${casosApos})` : '—']);
    limpar(painel).append(painelStats(lista));
    fita.textContent = ultimos.map(v => (v ? '●' : '○')).join(' ');
    if (meta) {
      const conds = [{ ok: n >= meta.n, t: L(`Repetir pelo menos ${meta.n} vezes (${Math.min(n, meta.n)}/${meta.n})`, `Repeat at least ${meta.n} times (${Math.min(n, meta.n)}/${meta.n})`) }];
      if (meta.apos) conds.push({ ok: casosApos >= meta.apos, t: L(`Ver pelo menos ${meta.apos} casos logo após ${apos} falhas (${Math.min(casosApos, meta.apos)}/${meta.apos})`, `See at least ${meta.apos} cases right after ${apos} misses (${Math.min(casosApos, meta.apos)}/${meta.apos})`) });
      limpar(metaEl).append(h('ul', { class: 'metas' }, conds.map(c => h('li', { class: c.ok ? 'ok' : '' }, h('span', { 'aria-hidden': 'true' }, c.ok ? '✓ ' : '○ '), c.t))));
    }
  }
  const botoes = lotes.map(k => h('button', { class: `btn alt sim-lote lote-${k}`, type: 'button', onclick: () => rodar(k) },
    k === 1 ? L('Repetir 1 vez', 'Repeat once') : L(`+ ${k} vezes`, `+ ${k} times`)));
  const recomecar = h('button', { class: 'btn mini perigo sim-zerar', type: 'button', onclick: () => { rodada++; zerar(); desenhar(); anunciar(L('Recomeçou do zero.', 'Started over.')); } }, L('Recomeçar', 'Start over'));
  desenhar();
  return {
    el: h('div', { class: 'bancada-simulacao', id }, seloSim(), metaEl, h('div', { class: 'acoes esq' }, botoes, recomecar), area, fita, painel, tabelaEl),
    pronta: () => feita,
    resumo: () => ({ n, freq: n ? acertos / n : NaN, freqApos: casosApos ? acertosApos / casosApos : NaN }),
  };
}

// =====================================================================
// B. Árvore de probabilidades: dois estágios; o jogador marca as folhas que formam o evento
//    def: { raiz, ramos: [{ texto, p, filhos: [{ texto, p }] }], evento, meta?: { folhas: ['0-1', ...] } }
// =====================================================================
function arvore(def, ctx) {
  const folhas = [];
  def.ramos.forEach((ra, i) => ra.filhos.forEach((fi, j) => folhas.push({ chave: `${i}-${j}`, i, j, ra, fi, p: ra.p * fi.p })));
  const marcadas = new Set();
  let feita = !def.meta;
  const W = 560, linhas = folhas.length, H = Math.max(200, linhas * 46 + 20);
  const yF = k => 24 + k * ((H - 48) / Math.max(1, linhas - 1));
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico arvore-svg', 'aria-hidden': 'true' });
  const nos = [];
  function desenhar() {
    limpar(svg);
    const x0 = 30, x1 = 200, x2 = 380;
    const y0 = H / 2;
    let k = 0;
    def.ramos.forEach((ra, i) => {
      const ks = ra.filhos.map(() => k++);
      const y1 = (yF(ks[0]) + yF(ks[ks.length - 1])) / 2;
      svg.append(s('line', { x1: x0, y1: y0, x2: x1, y2: y1, stroke: COR.grafite, 'stroke-width': 1.5 }));
      svg.append(s('text', { x: (x0 + x1) / 2, y: (y0 + y1) / 2 + (i ? 20 : -8), 'text-anchor': 'middle', class: 'g-num' }, f(ra.p, 2)));
      svg.append(s('text', { x: x1 - 10, y: y1 + (i ? 22 : -12), 'text-anchor': 'end', class: 'g-rot' }, tx(ra.texto)));
      ra.filhos.forEach((fi, j) => {
        const fo = folhas.find(z => z.i === i && z.j === j), on = marcadas.has(fo.chave), yy = yF(ks[j]);
        svg.append(s('line', { x1: x1, y1: y1, x2: x2, y2: yy, stroke: on ? COR.ocre : COR.grafite, 'stroke-width': on ? 3 : 1.5 }));
        svg.append(s('text', { x: (x1 + x2) / 2 + 10, y: (y1 + yy) / 2 - 6, 'text-anchor': 'middle', class: 'g-num' }, f(fi.p, 2)));
        svg.append(s('circle', { cx: x2, cy: yy, r: 6, fill: on ? COR.ocre : COR.marfim, stroke: COR.grafite, 'stroke-width': 1.5 }));
        svg.append(s('text', { x: x2 + 12, y: yy + 4, class: 'g-num' }, `${tx(fi.texto)} · ${f(fo.p, 3)}`));
      });
      svg.append(s('circle', { cx: x1, cy: y1, r: 5, fill: COR.verde }));
    });
    svg.append(s('circle', { cx: x0, cy: y0, r: 6, fill: COR.grafite }));
  }
  const soma = h('output', { class: 'arv-soma', 'aria-live': 'polite' });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  function atualizar() {
    desenhar();
    const p = M.soma(folhas.filter(z => marcadas.has(z.chave)).map(z => z.p));
    const partes = folhas.filter(z => marcadas.has(z.chave)).map(z => f(z.p, 3));
    soma.textContent = marcadas.size ? `P(${tx(def.evento)}) = ${partes.length > 1 ? `${partes.join(' + ')} = ` : ''}${f(p, 3)}` : L('Nenhum caminho marcado ainda.', 'No path marked yet.');
    if (def.meta && !feita) {
      const alvo = new Set(def.meta.folhas);
      if (alvo.size === marcadas.size && [...alvo].every(c => marcadas.has(c))) {
        feita = true;
        limpar(ret).append(h('p', { class: 'ok' }, L('Esses são exatamente os caminhos do evento.', 'Those are exactly the paths of the event.')));
        ctx.aoMeta();
      }
    }
  }
  const lista = h('ul', { class: 'arv-folhas' }, folhas.map(z => {
    const b = h('button', { class: 'chip arv-folha', type: 'button', 'aria-pressed': 'false', 'data-folha': z.chave, onclick: () => {
      if (marcadas.has(z.chave)) marcadas.delete(z.chave); else marcadas.add(z.chave);
      b.setAttribute('aria-pressed', String(marcadas.has(z.chave)));
      atualizar();
    } }, `${tx(z.ra.texto)} → ${tx(z.fi.texto)}: ${f(z.ra.p, 2)} × ${f(z.fi.p, 2)} = ${f(z.p, 3)}`);
    return h('li', {}, b);
  }));
  atualizar();
  return {
    el: h('div', { class: 'bancada-arvore' },
      h('div', { class: 'grafico-moldura' }, svg),
      h('p', { class: 'arv-instr' }, def.meta ? L(`Marque os caminhos que formam o evento “${tx(def.evento)}”. Cada caminho multiplica as probabilidades dos galhos.`, `Mark the paths that make up the event “${tx(def.evento)}”. Each path multiplies the probabilities along its branches.`)
        : L('Cada caminho multiplica as probabilidades dos galhos; marque caminhos para somar.', 'Each path multiplies the probabilities along its branches; mark paths to add them up.')),
      lista, soma, ret),
    pronta: () => feita,
  };
}

// =====================================================================
// C. Modelos: escolha uma distribuição, ajuste os parâmetros e compare com os dados
//    def: { escolher?: ['binomial', 'poisson', ...], modelo, params: { nome: { min, max, passo, valor } },
//           dados?: [valores], xr?: [min, max], faixa?: { de, ate, texto }, meta?: [conds], metaModelo?, unidade? }
//    stats: media, var, dp, prob (da faixa), ajuste (distância entre dados e modelo, 0 = igual, 1 = nada a ver)
// =====================================================================
const NOME_MODELO = {
  binomial: () => L('Binomial', 'Binomial'), poisson: () => L('Poisson', 'Poisson'), normal: () => L('Normal', 'Normal'), uniforme: () => L('Uniforme', 'Uniform'),
};
const PARAMS = { binomial: ['n', 'p'], poisson: ['lambda'], normal: ['mu', 'sigma'], uniforme: ['a', 'b'] };
const DISCRETO = { binomial: true, poisson: true };
const ROT_PARAM = { n: () => L('n (tentativas)', 'n (trials)'), p: () => L('p (chance de sucesso)', 'p (success chance)'), lambda: () => L('λ (média por intervalo)', 'λ (mean per interval)'),
  mu: () => L('μ (centro)', 'μ (centre)'), sigma: () => L('σ (espalhamento)', 'σ (spread)'), a: () => L('a (mínimo)', 'a (minimum)'), b: () => L('b (máximo)', 'b (maximum)') };
const PADRAO = { n: { min: 1, max: 30, passo: 1, valor: 10 }, p: { min: 0.05, max: 0.95, passo: 0.05, valor: 0.5 }, lambda: { min: 0.5, max: 12, passo: 0.5, valor: 2 },
  mu: { min: 0, max: 40, passo: 0.5, valor: 20 }, sigma: { min: 0.5, max: 10, passo: 0.5, valor: 3 }, a: { min: 0, max: 20, passo: 1, valor: 0 }, b: { min: 1, max: 40, passo: 1, valor: 10 } };

function modelo(def, ctx) {
  const opcoes = def.escolher || [def.modelo];
  let atual = def.escolher ? null : def.modelo;
  const pr = {};
  for (const [k, v] of Object.entries({ ...Object.fromEntries(Object.keys(PADRAO).map(k => [k, PADRAO[k]])), ...(def.params || {}) })) pr[k] = Number(v.valor);
  const cfg = k => ({ ...PADRAO[k], ...(def.params?.[k] || {}) });
  let feita = !(def.meta || def.metaModelo);
  const dados = def.dados || null;
  const W = 560, H = 300;
  const area = h('div', { class: 'grafico-moldura' });
  const painel = h('div', {});
  const metaEl = h('div', {});
  const controles = h('div', { class: 'mod-params' });
  const chips = def.escolher ? h('div', { class: 'seletor-n mod-escolha', role: 'group', 'aria-label': L('Modelo', 'Model') },
    h('span', {}, L('Modelo:', 'Model:')),
    opcoes.map(m => h('button', { class: `chip modelo-${m}`, type: 'button', 'aria-pressed': 'false', onclick: ev => {
      atual = m; chips.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c === ev.currentTarget)));
      montarControles(); desenhar();
    } }, NOME_MODELO[m]()))) : null;

  function montarControles() {
    limpar(controles);
    if (!atual) { controles.append(h('p', { class: 'mod-dica' }, L('Escolha um modelo para começar.', 'Choose a model to start.'))); return; }
    for (const k of PARAMS[atual]) {
      const c = cfg(k), iid = `md${++serial}`;
      const out = h('output', { id: `${iid}-v`, for: iid, class: 'chute' }, f(pr[k], 2));
      const inp = h('input', { type: 'range', id: iid, class: `param-${k}`, min: String(c.min), max: String(c.max), step: String(c.passo), value: String(pr[k]), 'aria-describedby': `${iid}-v` });
      inp.addEventListener('input', () => { pr[k] = Number(inp.value); out.textContent = f(pr[k], 2); desenhar(); });
      controles.append(h('div', { class: 'chute-linha' }, h('label', { for: iid }, ROT_PARAM[k]()), inp, out));
    }
  }
  // probabilidade de cada valor (discreto) ou de cada faixa (contínuo)
  const pmf = k => atual === 'binomial' ? M.binomPmf(pr.n, pr.p, k) : M.poissonPmf(pr.lambda, k);
  const cdf = x => atual === 'normal' ? M.normalCdf((x - pr.mu) / pr.sigma) : Math.min(1, Math.max(0, (x - pr.a) / Math.max(1e-9, pr.b - pr.a)));
  const dens = x => atual === 'normal' ? M.normalPdf(x, pr.mu, pr.sigma) : (x >= pr.a && x <= pr.b ? 1 / Math.max(1e-9, pr.b - pr.a) : 0);
  function calcular() {
    if (!atual) return {};
    const mo = M.momentos(atual, pr);
    const st = { media: mo.media, var: mo.var, dp: Math.sqrt(mo.var) };
    if (def.faixa) {
      const { de, ate } = def.faixa;
      if (DISCRETO[atual]) { let p = 0; for (let k = Math.ceil(de); k <= Math.floor(ate); k++) p += pmf(k); st.prob = p; }
      else st.prob = cdf(ate) - cdf(de);
    }
    if (dados) {
      if (DISCRETO[atual]) {
        const kmax = Math.max(...dados, atual === 'binomial' ? pr.n : 0) + 1;
        let tv = 0, cauda = 1;
        for (let k = 0; k <= kmax; k++) { const o = dados.filter(v => v === k).length / dados.length, m = pmf(k); tv += Math.abs(o - m); cauda -= m; }
        st.ajuste = (tv + Math.max(0, cauda)) / 2;
      } else {
        const [a, b] = def.xr, nb = def.faixas || 12, w = (b - a) / nb;
        const cont = M.histograma(dados, a, b, nb);
        let tv = 0, massa = 0;
        cont.forEach((c, i) => { const m = cdf(a + (i + 1) * w) - cdf(a + i * w); massa += m; tv += Math.abs(c / dados.length - m); });
        st.ajuste = (tv + Math.max(0, 1 - massa)) / 2;
      }
    }
    return st;
  }
  function desenhar() {
    const st = calcular();
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', role: 'img' });
    const g = s('g', { 'aria-hidden': 'true' });
    let rotulo;
    if (!atual) {
      rotulo = L('Gráfico vazio: escolha um modelo.', 'Empty chart: choose a model.');
    } else if (DISCRETO[atual]) {
      const kmax = Math.max(atual === 'binomial' ? pr.n : Math.ceil(pr.lambda + 4 * Math.sqrt(pr.lambda) + 2), dados ? Math.max(...dados) : 0, def.kmax || 0);
      const ks = Array.from({ length: kmax + 1 }, (_, k) => k);
      const ps = ks.map(pmf), obs = dados ? ks.map(k => dados.filter(v => v === k).length / dados.length) : [];
      const ymax = Math.max(0.1, ...ps, ...obs) * 1.1;
      const X = escala(-0.6, kmax + 0.6, 62, W - 16), Y = escala(0, ymax, H - 50, 14);
      eixoY(g, Y, 0, ymax, 56, L('probabilidade', 'probability'), 14, H - 50);
      g.append(s('line', { x1: 62, x2: W - 16, y1: H - 44, y2: H - 44, stroke: COR.grafite, 'stroke-width': 1.2 }));
      const passoRot = Math.max(1, Math.ceil(ks.length / 16));
      const bw = Math.min(30, (W - 80) / ks.length * 0.7);
      ks.forEach(k => {
        if (k % passoRot === 0) g.append(s('text', { x: X(k), y: H - 26, 'text-anchor': 'middle', class: 'g-num' }, String(k)));
        g.append(s('rect', { x: X(k) - bw / 2, y: Y(ps[k]), width: bw, height: Math.max(0, H - 44 - Y(ps[k])), fill: COR.verde, opacity: 0.75 }));
        if (dados && obs[k] > 0) g.append(s('circle', { cx: X(k), cy: Y(obs[k]), r: 5.5, fill: COR.ocre, stroke: COR.grafite, 'stroke-width': 1 }));
      });
      g.append(s('text', { x: W / 2, y: H - 6, 'text-anchor': 'middle', class: 'g-rot' }, tx(def.eixoX) || L('valor (contagem)', 'value (count)')));
      const moda = ks.reduce((a, k) => (ps[k] > ps[a] ? k : a), 0);
      rotulo = L(`Modelo ${NOME_MODELO[atual]()} com ${PARAMS[atual].map(k => `${k} = ${f(pr[k], 2)}`).join(', ')}: valor mais provável ${moda}, média ${f(st.media, 2)}.${dados ? ` Pontos ocre mostram a frequência observada em ${dados.length} registros.` : ''}`,
        `${NOME_MODELO[atual]()} model with ${PARAMS[atual].map(k => `${k} = ${f(pr[k], 2)}`).join(', ')}: most likely value ${moda}, mean ${f(st.media, 2)}.${dados ? ` Ochre dots show the observed frequency in ${dados.length} records.` : ''}`);
    } else {
      const [a, b] = def.xr || [0, 40];
      const nb = def.faixas || 12, w = (b - a) / nb;
      const cont = dados ? M.histograma(dados, a, b, nb) : [];
      const xs = Array.from({ length: 161 }, (_, i) => a + (b - a) * i / 160);
      const ds = xs.map(dens);
      const dh = cont.map(c => c / dados.length / w);
      const ymax = Math.max(0.05, ...ds.filter(Number.isFinite), ...dh) * 1.1;
      const X = escala(a, b, 62, W - 16), Y = escala(0, ymax, H - 50, 14);
      eixoX(g, X, a, b, H - 44, def.eixoX, W + 44);
      eixoY(g, Y, 0, ymax, 56, L('densidade', 'density'), 14, H - 50);
      cont.forEach((c, i) => g.append(s('rect', { x: X(a + i * w) + 1, y: Y(dh[i]), width: Math.max(0, X(a + w) - X(a) - 2), height: Math.max(0, H - 44 - Y(dh[i])), fill: COR.ocre, opacity: 0.35 })));
      g.append(s('path', { d: xs.map((x, i) => `${i ? 'L' : 'M'}${X(x).toFixed(1)} ${Y(Math.min(ds[i], ymax)).toFixed(1)}`).join(''), fill: 'none', stroke: COR.verde, 'stroke-width': 2.8 }));
      rotulo = L(`Curva ${NOME_MODELO[atual]()} com ${PARAMS[atual].map(k => `${k} = ${f(pr[k], 2)}`).join(', ')}; média ${f(st.media, 2)}, desvio padrão ${f(st.dp, 2)}.${dados ? ` Barras ocre: histograma de ${dados.length} medidas.` : ''}`,
        `${NOME_MODELO[atual]()} curve with ${PARAMS[atual].map(k => `${k} = ${f(pr[k], 2)}`).join(', ')}; mean ${f(st.media, 2)}, standard deviation ${f(st.dp, 2)}.${dados ? ` Ochre bars: histogram of ${dados.length} measurements.` : ''}`);
    }
    if (def.faixa && atual) rotulo += L(` P(${tx(def.faixa.texto)}) = ${f(st.prob, 3)}.`, ` P(${tx(def.faixa.texto)}) = ${f(st.prob, 3)}.`);
    svg.setAttribute('aria-label', rotulo);
    svg.append(g);
    limpar(area).append(svg);
    const lista = [];
    if (atual) {
      lista.push([L('Média (valor esperado)', 'Mean (expected value)'), f(st.media, 2), 'destaque'], [L('Variância', 'Variance'), f(st.var, 2)], [L('Desvio padrão', 'Standard deviation'), f(st.dp, 2)]);
      if (def.faixa) lista.push([`P(${tx(def.faixa.texto)})`, f(st.prob, 3)]);
      if (dados) lista.push([L('Distância até os dados', 'Distance to the data'), f(st.ajuste, 2)]);
    }
    if (dados) lista.push([L('Média dos dados', 'Data mean'), f(M.media(dados), 2)], [L('Variância dos dados', 'Data variance'), f(M.variancia(dados), 2)]);
    limpar(painel).append(painelStats(lista));
    const conds = def.meta || [];
    const okModelo = !def.metaModelo || atual === def.metaModelo;
    if (conds.length || def.metaModelo) {
      limpar(metaEl).append(h('div', {},
        def.metaModelo ? h('ul', { class: 'metas' }, h('li', { class: okModelo ? 'ok' : '' }, h('span', { 'aria-hidden': 'true' }, okModelo ? '✓ ' : '○ '), L('Escolher o modelo que combina com o tipo de dado', 'Choose the model that matches the kind of data'))) : null,
        conds.length ? blocoMeta(conds.map(c => ({ ...c })), atual ? st : {}) : null));
    }
    if (!feita && atual && okModelo && M.cumpreTodas(st, conds)) { feita = true; ctx.aoMeta(); }
  }
  montarControles();
  desenhar();
  return {
    el: h('div', { class: 'bancada-modelo' }, dados ? seloSim() : null, metaEl, chips, controles, area,
      dados ? h('p', { class: 'legenda-mini' }, h('span', { class: 'cor-verde', 'aria-hidden': 'true' }, '■ '), L('modelo', 'model'), '  ', h('span', { class: 'cor-ocre', 'aria-hidden': 'true' }, '● '), L('dados observados', 'observed data')) : null,
      painel),
    pronta: () => feita,
  };
}

// =====================================================================
// D. Laboratório de amostragem: tira muitas amostras de uma população e olha as médias
//    def: { populacao: { tipo, semente, pr, N }, ns: [..], semente, xr: [min, max], faixas, unidade, meta?: { ns: [..], amostras } }
// =====================================================================
function amostral(def, ctx) {
  const pop = M.populacao(def.populacao.tipo, def.populacao.semente ?? 3, def.populacao.N ?? 2000, def.populacao.pr || {});
  const mu = M.media(pop), sigma = M.dpPop(pop);
  const ns = def.ns || [2, 5, 10, 30];
  const [xa, xb] = def.xr || [Math.min(...pop), Math.max(...pop)];
  const nb = def.faixas || 30;
  const r = M.rng(def.semente ?? 11);
  const medias = Object.fromEntries(ns.map(n => [n, []]));
  let nAtual = ns[0], ultima = null;
  const meta = def.meta || null;
  let feita = !meta;
  const W = 560;
  const un = tx(def.unidade) || '';
  function hist(valores, H, cor, rotuloX, linhas = []) {
    const cont = M.histograma(valores, xa, xb, nb);
    const ymax = Math.max(1, ...cont);
    const X = escala(xa, xb, 62, W - 16), Y = escala(0, ymax * 1.1, H - 50, 14);
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', role: 'img' });
    const g = s('g', { 'aria-hidden': 'true' });
    eixoX(g, X, xa, xb, H - 44, rotuloX, W + 44);
    eixoY(g, Y, 0, ymax * 1.1, 56, L('quantas', 'how many'), 14, H - 50);
    const w = (xb - xa) / nb;
    cont.forEach((c, i) => c && g.append(s('rect', { x: X(xa + i * w) + 0.5, y: Y(c), width: Math.max(0, X(xa + w) - X(xa) - 1), height: Math.max(0, H - 44 - Y(c)), fill: cor, opacity: 0.8 })));
    linhas.forEach(([x, c, t]) => {
      g.append(s('line', { x1: X(x), x2: X(x), y1: 14, y2: H - 44, stroke: c, 'stroke-width': 2, 'stroke-dasharray': '6 4' }));
      if (t) g.append(s('text', { x: X(x) + 6, y: 26, class: 'g-rot' }, t));
    });
    svg.append(g);
    return { svg, cont };
  }
  const formaTexto = v => {
    const q = M.quartis(v), m = M.media(v);
    const ass = (q.q3 - q.q2) - (q.q2 - q.q1);
    const dpv = M.dp(v);
    if (Math.abs(m - q.q2) < 0.08 * dpv && Math.abs(ass) < 0.25 * (q.q3 - q.q1)) return L('quase simétrica, em forma de sino', 'nearly symmetric, bell-shaped');
    return m > q.q2 ? L('assimétrica, com cauda longa à direita', 'skewed, with a long right tail') : L('assimétrica, com cauda à esquerda', 'skewed, with a left tail');
  };
  const popH = hist(pop, 220, COR.ardosia, def.eixoX, [[mu, COR.ocre, `μ = ${f(mu, 1)}`]]);
  popH.svg.setAttribute('aria-label', L(`População de ${pop.length} valores: ${formaTexto(pop)}; média μ = ${f(mu, 2)} ${un}, desvio padrão σ = ${f(sigma, 2)} ${un}.`,
    `Population of ${pop.length} values: ${formaTexto(pop)}; mean μ = ${f(mu, 2)} ${un}, standard deviation σ = ${f(sigma, 2)} ${un}.`));
  const areaMedias = h('div', { class: 'grafico-moldura' });
  const areaAmostra = h('p', { class: 'amostra-crua' });
  const painel = h('div', {});
  const tabela = h('div', {});
  const metaEl = h('div', {});
  const seletor = h('div', { class: 'seletor-n', role: 'group', 'aria-label': L('Tamanho da amostra', 'Sample size') },
    h('span', {}, L('Tamanho de cada amostra:', 'Size of each sample:')),
    ns.map(n => h('button', { class: 'chip', type: 'button', 'aria-pressed': String(n === nAtual), onclick: ev => {
      nAtual = n; seletor.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c === ev.currentTarget))); ultima = null; desenhar();
    } }, `n = ${n}`)));
  function sortear(k) {
    for (let i = 0; i < k; i++) { ultima = M.amostraCom(r, pop, nAtual); medias[nAtual].push(M.media(ultima)); }
    desenhar();
    const v = medias[nAtual];
    anunciar(L(`${v.length} médias com n = ${nAtual}. Média das médias ${f(M.media(v), 2)}; desvio padrão das médias ${v.length > 1 ? f(M.dp(v), 2) : '—'}.`,
      `${v.length} means with n = ${nAtual}. Mean of means ${f(M.media(v), 2)}; standard deviation of means ${v.length > 1 ? f(M.dp(v), 2) : '—'}.`));
    if (meta && !feita && meta.ns.every(n => medias[n].length >= meta.amostras)) { feita = true; ctx.aoMeta(); }
  }
  function desenhar() {
    const v = medias[nAtual];
    const ep = sigma / Math.sqrt(nAtual);
    const hm = hist(v, 240, COR.verde, L(`média de cada amostra (n = ${nAtual})`, `mean of each sample (n = ${nAtual})`), [[mu, COR.ocre, 'μ']]);
    hm.svg.setAttribute('aria-label', v.length ? L(`${v.length} médias de amostras com n = ${nAtual}: ${v.length >= 30 ? formaTexto(v) : 'ainda poucas para ver a forma'}; centro ${f(M.media(v), 2)}, espalhamento (desvio padrão) ${v.length > 1 ? f(M.dp(v), 2) : '—'}.`,
      `${v.length} sample means with n = ${nAtual}: ${v.length >= 30 ? formaTexto(v) : 'still too few to see the shape'}; centre ${f(M.media(v), 2)}, spread (standard deviation) ${v.length > 1 ? f(M.dp(v), 2) : '—'}.`)
      : L('Ainda nenhuma média: sorteie amostras.', 'No means yet: draw samples.'));
    limpar(areaMedias).append(hm.svg);
    areaAmostra.textContent = ultima ? L(`Última amostra (dados crus, n = ${nAtual}): ${ultima.slice(0, 40).map(x => f(x, 1)).join('; ')}${ultima.length > 40 ? '…' : ''} → média ${f(M.media(ultima), 2)}`,
      `Last sample (raw data, n = ${nAtual}): ${ultima.slice(0, 40).map(x => f(x, 1)).join('; ')}${ultima.length > 40 ? '…' : ''} → mean ${f(M.media(ultima), 2)}`) : '';
    limpar(painel).append(painelStats([
      [L('Médias sorteadas', 'Means drawn'), String(v.length)],
      [L('Média das médias', 'Mean of means'), v.length ? f(M.media(v), 2) : '—'],
      [L('Desvio padrão das médias (EP observado)', 'SD of the means (observed SE)'), v.length > 1 ? f(M.dp(v), 2) : '—', 'destaque'],
      [L('σ ÷ √n (EP previsto)', 'σ ÷ √n (predicted SE)'), f(ep, 2)],
    ]));
    limpar(tabela).append(h('table', { class: 'tab-dados' },
      h('caption', {}, L('Comparação entre tamanhos de amostra', 'Comparison across sample sizes')),
      h('thead', {}, h('tr', {}, ['n', L('amostras', 'samples'), L('média das médias', 'mean of means'), L('EP observado', 'observed SE'), 'σ ÷ √n'].map(c => h('th', { scope: 'col' }, c)))),
      h('tbody', {}, ns.map(n => { const m = medias[n]; return h('tr', { class: n === nAtual ? 'em-foco' : null }, h('th', { scope: 'row' }, String(n)), h('td', { class: 'num' }, String(m.length)), h('td', { class: 'num' }, m.length ? f(M.media(m), 2) : '—'), h('td', { class: 'num' }, m.length > 1 ? f(M.dp(m), 2) : '—'), h('td', { class: 'num' }, f(sigma / Math.sqrt(n), 2))); }))));
    if (meta) limpar(metaEl).append(h('ul', { class: 'metas' }, meta.ns.map(n => { const ok = medias[n].length >= meta.amostras;
      return h('li', { class: ok ? 'ok' : '' }, h('span', { 'aria-hidden': 'true' }, ok ? '✓ ' : '○ '), L(`n = ${n}: pelo menos ${meta.amostras} médias (${Math.min(medias[n].length, meta.amostras)}/${meta.amostras})`, `n = ${n}: at least ${meta.amostras} means (${Math.min(medias[n].length, meta.amostras)}/${meta.amostras})`)); })));
  }
  desenhar();
  return {
    el: h('div', { class: 'bancada-amostral' }, seloSim(),
      h('p', { class: 'pop-titulo' }, L(`A população inteira (μ = ${f(mu, 2)}, σ = ${f(sigma, 2)})`, `The whole population (μ = ${f(mu, 2)}, σ = ${f(sigma, 2)})`)),
      h('div', { class: 'grafico-moldura' }, popH.svg), metaEl, seletor,
      h('div', { class: 'acoes esq' },
        h('button', { class: 'btn alt sortear-1', type: 'button', onclick: () => sortear(1) }, L('Sortear 1 amostra', 'Draw 1 sample')),
        h('button', { class: 'btn alt sortear-100', type: 'button', onclick: () => sortear(100) }, L('+ 100 amostras', '+ 100 samples'))),
      areaAmostra, areaMedias, painel, tabela),
    pronta: () => feita,
    resumo: () => ({ mu, sigma }),
  };
}

// Histograma simples (contagens) com linhas verticais marcadas; usado pelas bancadas do Ato III
function histo({ valores, xa, xb, faixas = 30, H = 240, cor = COR.verde, rotuloX, linhas = [], destacar }) {
  const W = 560;
  const cont = M.histograma(valores, xa, xb, faixas), w = (xb - xa) / faixas;
  const ymax = Math.max(1, ...cont) * 1.12;
  const X = escala(xa, xb, 62, W - 16), Y = escala(0, ymax, H - 50, 14);
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', role: 'img' });
  const g = s('g', { 'aria-hidden': 'true' });
  eixoX(g, X, xa, xb, H - 44, rotuloX, W + 44);
  eixoY(g, Y, 0, ymax, 56, L('quantas', 'how many'), 14, H - 50);
  cont.forEach((c, i) => {
    if (!c) return;
    const meio = xa + (i + 0.5) * w;
    g.append(s('rect', { x: X(xa + i * w) + 0.5, y: Y(c), width: Math.max(0, X(xa + w) - X(xa) - 1), height: Math.max(0, H - 44 - Y(c)), fill: destacar && destacar(meio) ? COR.ocre : cor, opacity: 0.82 }));
  });
  linhas.forEach(([x, c, t, lado]) => {
    if (x < xa || x > xb) return;
    g.append(s('line', { x1: X(x), x2: X(x), y1: 14, y2: H - 44, stroke: c, 'stroke-width': 2.2, 'stroke-dasharray': '6 4' }));
    if (t) g.append(s('text', { x: X(x) + (lado === 'e' ? -6 : 6), y: 26, 'text-anchor': lado === 'e' ? 'end' : 'start', class: 'g-rot' }, t));
  });
  svg.append(g);
  return svg;
}
const metaLista = conds => h('ul', { class: 'metas' }, conds.map(c => h('li', { class: c.ok ? 'ok' : '' }, h('span', { 'aria-hidden': 'true' }, c.ok ? '✓ ' : '○ '), c.t)));

// =====================================================================
// E. Rede de intervalos: muitas amostras de uma população conhecida, cada uma vira um intervalo de confiança
//    def: { pop: { mu, sigma }, ns: [..], niveis: [90, 95, 99], metodos?: ['z', 't'], semente, unidade, eixoX, xr,
//           meta?: [{ n, nivel, metodo, qtd }] }
//    Sem "metodos": σ conhecido (média ± z·σ/√n). Com metodos: z usa o s da amostra com 1,96 (atalho) e t usa s com o multiplicador t.
// =====================================================================
function intervalos(def, ctx) {
  const { mu, sigma } = def.pop;
  const ns = def.ns || [25], niveis = def.niveis || [95], metodos = def.metodos || null;
  const r = M.rng(def.semente ?? 91);
  let n = ns[0], nivel = niveis.includes(95) ? 95 : niveis[0], metodo = metodos ? metodos[0] : 'sigma';
  const reg = {}; // chave n|nivel|metodo → { qtd, pegou, larg }
  let ultimos = [];
  const meta = def.meta || null;
  let feita = !meta;
  const chave = () => `${n}|${nivel}|${metodo}`;
  const W = 560, H = 300;
  const [xa, xb] = def.xr || [mu - 4 * sigma / Math.sqrt(Math.min(...ns)), mu + 4 * sigma / Math.sqrt(Math.min(...ns))];
  const area = h('div', { class: 'grafico-moldura' });
  const painel = h('div', {}), tabela = h('div', {}), metaEl = h('div', {});
  const un = tx(def.unidade) || '';
  const mult = () => {
    const p = 1 - (1 - nivel / 100) / 2;
    return metodo === 't' ? M.tQuantil(p, n - 1) : M.normalQuantil(p);
  };
  function sortear(k) {
    const m = mult();
    for (let i = 0; i < k; i++) {
      const am = Array.from({ length: n }, () => mu + sigma * M.normal(r));
      const media = M.media(am), sd = metodo === 'sigma' ? sigma : M.dp(am);
      const ep = sd / Math.sqrt(n), a = media - m * ep, b = media + m * ep, pegou = a <= mu && mu <= b;
      const rg = reg[chave()] || (reg[chave()] = { qtd: 0, pegou: 0, larg: 0 });
      rg.qtd++; if (pegou) rg.pegou++; rg.larg += b - a;
      ultimos.push({ a, b, media, pegou });
    }
    ultimos = ultimos.slice(-40);
    desenhar();
    const rg = reg[chave()];
    anunciar(L(`${rg.qtd} intervalos de ${nivel}% com n = ${n}; ${rg.pegou} pegaram a média verdadeira (${pct(rg.pegou / rg.qtd)}).`,
      `${rg.qtd} intervals at ${nivel}% with n = ${n}; ${rg.pegou} caught the true mean (${pct(rg.pegou / rg.qtd)}).`));
    if (meta && !feita && meta.every(c => (reg[`${c.n}|${c.nivel}|${c.metodo || 'sigma'}`]?.qtd || 0) >= c.qtd)) { feita = true; ctx.aoMeta(); }
  }
  function desenhar() {
    const X = escala(xa, xb, 62, W - 16);
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', role: 'img' });
    const g = s('g', { 'aria-hidden': 'true' });
    eixoX(g, X, xa, xb, H - 44, def.eixoX, W + 44);
    g.append(s('line', { x1: X(mu), x2: X(mu), y1: 8, y2: H - 44, stroke: COR.grafite, 'stroke-width': 2, 'stroke-dasharray': '5 4' }));
    g.append(s('text', { x: X(mu) + 6, y: 18, class: 'g-rot' }, L(`média verdadeira μ = ${f(mu, 1)}`, `true mean μ = ${f(mu, 1)}`)));
    const passo = (H - 74) / 40;
    ultimos.forEach((it, i) => {
      const y = 28 + i * passo, cor = it.pegou ? COR.verde : COR.ocre;
      g.append(s('line', { x1: X(Math.max(xa, it.a)), x2: X(Math.min(xb, it.b)), y1: y, y2: y, stroke: cor, 'stroke-width': it.pegou ? 2.4 : 3.4 }));
      g.append(s('circle', { cx: X(Math.min(xb, Math.max(xa, it.media))), cy: y, r: 2.6, fill: cor }));
    });
    svg.append(g);
    const perdidos = ultimos.filter(it => !it.pegou).length;
    svg.setAttribute('aria-label', ultimos.length ? L(`Os últimos ${ultimos.length} intervalos: ${ultimos.length - perdidos} pegam a média verdadeira (linhas verdes) e ${perdidos} não pegam (linhas ocre, mais grossas).`,
      `The last ${ultimos.length} intervals: ${ultimos.length - perdidos} catch the true mean (green lines) and ${perdidos} miss it (thicker ochre lines).`) : L('Ainda nenhum intervalo: sorteie amostras.', 'No intervals yet: draw samples.'));
    limpar(area).append(svg);
    const rg = reg[chave()];
    const ult = ultimos[ultimos.length - 1];
    limpar(painel).append(painelStats([
      [L('Intervalos nesta configuração', 'Intervals in this setting'), String(rg?.qtd || 0)],
      [L('Pegaram a média verdadeira', 'Caught the true mean'), rg ? pct(rg.pegou / rg.qtd) : '—', 'destaque'],
      [L('Largura média', 'Average width'), rg ? `${f(rg.larg / rg.qtd, 2)} ${un}` : '—'],
      [L('Último intervalo', 'Last interval'), ult ? `[${f(ult.a, 2)}; ${f(ult.b, 2)}]` : '—'],
    ]));
    const linhas = Object.entries(reg);
    limpar(tabela).append(linhas.length ? h('table', { class: 'tab-dados' },
      h('caption', {}, L('Cobertura por configuração', 'Coverage by setting')),
      h('thead', {}, h('tr', {}, ['n', L('nível', 'level'), metodos ? L('método', 'method') : null, L('intervalos', 'intervals'), L('pegaram μ', 'caught μ'), L('largura média', 'avg. width')].filter(Boolean).map(c => h('th', { scope: 'col' }, c)))),
      h('tbody', {}, linhas.map(([k, v]) => { const [kn, kl, km] = k.split('|');
        return h('tr', { class: k === chave() ? 'em-foco' : null }, h('th', { scope: 'row' }, kn), h('td', { class: 'num' }, `${kl}%`), metodos ? h('td', {}, km === 't' ? 't' : 'z') : null,
          h('td', { class: 'num' }, String(v.qtd)), h('td', { class: 'num' }, pct(v.pegou / v.qtd)), h('td', { class: 'num' }, f(v.larg / v.qtd, 2))); }))) : '');
    if (meta) limpar(metaEl).append(metaLista(meta.map(c => { const q = reg[`${c.n}|${c.nivel}|${c.metodo || 'sigma'}`]?.qtd || 0;
      return { ok: q >= c.qtd, t: L(`${c.qtd} intervalos com n = ${c.n}, ${c.nivel}%${c.metodo ? `, método ${c.metodo}` : ''} (${Math.min(q, c.qtd)}/${c.qtd})`, `${c.qtd} intervals with n = ${c.n}, ${c.nivel}%${c.metodo ? `, ${c.metodo} method` : ''} (${Math.min(q, c.qtd)}/${c.qtd})`) }; })));
  }
  const grupo = (rot, lista, atual, nome, fmtx, aoEscolher) => lista.length < 2 ? null : h('div', { class: 'seletor-n', role: 'group', 'aria-label': rot },
    h('span', {}, `${rot}:`), lista.map(v => h('button', { class: `chip ${nome}-${v}`, type: 'button', 'aria-pressed': String(v === atual), onclick: ev => {
      aoEscolher(v); ev.currentTarget.parentElement.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c === ev.currentTarget))); ultimos = []; desenhar();
    } }, fmtx(v))));
  desenhar();
  return {
    el: h('div', { class: 'bancada-intervalos' }, seloSim(),
      h('p', { class: 'pop-titulo' }, L(`População: μ = ${f(mu, 1)} ${un}, σ = ${f(sigma, 1)} ${un}. Cada amostra vira um intervalo: média ± multiplicador × erro padrão.`, `Population: μ = ${f(mu, 1)} ${un}, σ = ${f(sigma, 1)} ${un}. Each sample becomes an interval: mean ± multiplier × standard error.`)),
      metaEl,
      grupo(L('Tamanho da amostra', 'Sample size'), ns, n, 'n', v => `n = ${v}`, v => { n = v; }),
      grupo(L('Nível de confiança', 'Confidence level'), niveis, nivel, 'nivel', v => `${v}%`, v => { nivel = v; }),
      metodos ? grupo(L('Multiplicador', 'Multiplier'), metodos, metodo, 'metodo', v => (v === 't' ? L('t de Student (com s)', 'Student\'s t (with s)') : L('z = 1,96 (com s)', 'z = 1.96 (with s)')), v => { metodo = v; }) : null,
      h('div', { class: 'acoes esq' },
        h('button', { class: 'btn alt mini int-1', type: 'button', onclick: () => sortear(1) }, L('1 amostra', '1 sample')),
        h('button', { class: 'btn alt mini int-100', type: 'button', onclick: () => sortear(100) }, L('+ 100 amostras', '+ 100 samples'))),
      area, painel, tabela),
    pronta: () => feita,
  };
}

// =====================================================================
// F. Reamostragem: bootstrap (um grupo), permutação (dois grupos) ou troca de sinal (pares)
//    def: { modo: 'bootstrap' | 'permutacao' | 'pareado', dados | grupos | pares, stat: 'media' | 'mediana', semente,
//           nivel = 95, xr?, eixoX, unidade, meta?: { n } }
// =====================================================================
function reamostrar(def, ctx) {
  const modo = def.modo || 'bootstrap';
  const r = M.rng(def.semente ?? 101);
  const est = v => (def.stat === 'mediana' ? M.mediana(v) : M.media(v));
  const nomeEst = def.stat === 'mediana' ? L('mediana', 'median') : L('média', 'mean');
  let obs, gerar, descricao;
  if (modo === 'bootstrap') {
    obs = est(def.dados);
    gerar = () => { const a = M.amostraCom(r, def.dados, def.dados.length); return { v: est(a), txt: a.map(x => f(x, 1)).join('; ') }; };
    descricao = L(`Cada reamostragem sorteia ${def.dados.length} valores **com reposição** dos dados originais e calcula a ${nomeEst}.`, `Each resample draws ${def.dados.length} values **with replacement** from the original data and computes the ${nomeEst}.`);
  } else if (modo === 'permutacao') {
    const [A, B] = def.grupos, todos = [...A.valores, ...B.valores], na = A.valores.length;
    obs = est(A.valores) - est(B.valores);
    gerar = () => { const e = M.embaralhar(r, todos); return { v: est(e.slice(0, na)) - est(e.slice(na)), txt: L(`${tx(A.rotulo)}: ${e.slice(0, na).map(x => f(x, 1)).join('; ')} | ${tx(B.rotulo)}: ${e.slice(na).map(x => f(x, 1)).join('; ')}`, `${tx(A.rotulo)}: ${e.slice(0, na).map(x => f(x, 1)).join('; ')} | ${tx(B.rotulo)}: ${e.slice(na).map(x => f(x, 1)).join('; ')}`) }; };
    descricao = L(`Se o grupo não importasse, os rótulos “${tx(A.rotulo)}” e “${tx(B.rotulo)}” seriam trocáveis. Cada embaralhamento redistribui os ${todos.length} valores ao acaso e calcula a diferença de ${nomeEst}s.`,
      `If the group didn't matter, the labels “${tx(A.rotulo)}” and “${tx(B.rotulo)}” would be interchangeable. Each shuffle redistributes the ${todos.length} values at random and computes the difference in ${nomeEst}s.`);
  } else {
    const dif = def.pares.map(([a, b]) => b - a);
    obs = M.media(dif);
    gerar = () => { const d = dif.map(x => (r() < 0.5 ? -x : x)); return { v: M.media(d), txt: d.map(x => f(x, 1)).join('; ') }; };
    descricao = L(`Se não houvesse efeito, cada diferença (depois − antes) teria a mesma chance de ser positiva ou negativa. Cada rodada troca o sinal de cada par ao acaso e calcula a média das diferenças.`,
      `If there were no effect, each difference (after − before) would be equally likely to be positive or negative. Each round flips each pair's sign at random and averages the differences.`);
  }
  const res = [];
  let ultimo = null;
  const meta = def.meta || null;
  let feita = !meta;
  const nivel = def.nivel ?? 95;
  const area = h('div', { class: 'grafico-moldura' }), painel = h('div', {}), metaEl = h('div', {});
  const crua = h('p', { class: 'amostra-crua' });
  const unid = tx(def.unidade) || '';
  function calcula() {
    const out = { n: res.length };
    if (!res.length) return out;
    out.ep = res.length > 1 ? M.dp(res) : NaN;
    if (modo === 'bootstrap') { out.a = M.quantil(res, (1 - nivel / 100) / 2); out.b = M.quantil(res, 1 - (1 - nivel / 100) / 2); }
    else out.p = res.filter(v => Math.abs(v) >= Math.abs(obs) - 1e-9).length / res.length;
    return out;
  }
  function rodar(k) {
    for (let i = 0; i < k; i++) { ultimo = gerar(); res.push(ultimo.v); }
    desenhar();
    const c = calcula();
    anunciar(modo === 'bootstrap' ? L(`${c.n} reamostragens; intervalo percentil de ${nivel}%: ${f(c.a, 2)} a ${f(c.b, 2)}.`, `${c.n} resamples; ${nivel}% percentile interval: ${f(c.a, 2)} to ${f(c.b, 2)}.`)
      : L(`${c.n} rodadas; proporção tão ou mais extrema que a observada: ${f(c.p, 3)}.`, `${c.n} rounds; proportion as or more extreme than observed: ${f(c.p, 3)}.`));
    if (meta && !feita && res.length >= meta.n) { feita = true; ctx.aoMeta(); }
  }
  function desenhar() {
    const c = calcula();
    const [xa, xb] = def.xr || (modo === 'bootstrap' ? [obs - 4 * (M.dp(def.dados) / Math.sqrt(def.dados.length)), obs + 4 * (M.dp(def.dados) / Math.sqrt(def.dados.length))] : [-2 * Math.abs(obs) - 1, 2 * Math.abs(obs) + 1]);
    const linhas = [[obs, COR.grafite, L(`observado ${f(obs, 2)}`, `observed ${f(obs, 2)}`)]];
    if (modo === 'bootstrap' && res.length >= 100) linhas.push([c.a, COR.ocre, `${f(c.a, 2)}`, 'e'], [c.b, COR.ocre, `${f(c.b, 2)}`]);
    if (modo !== 'bootstrap') linhas.push([-obs, COR.grafite, '', 'e']);
    const svg = histo({ valores: res, xa, xb, faixas: def.faixas || 36, rotuloX: def.eixoX, linhas,
      destacar: modo === 'bootstrap' ? null : x => Math.abs(x) >= Math.abs(obs) });
    svg.setAttribute('aria-label', !res.length ? L('Ainda nenhuma reamostragem.', 'No resamples yet.')
      : modo === 'bootstrap' ? L(`${res.length} ${nomeEst}s reamostradas, em volta de ${f(M.media(res), 2)}; ${res.length >= 100 ? `95% do meio ficam entre ${f(c.a, 2)} e ${f(c.b, 2)}` : 'ainda poucas para o intervalo'}.`, `${res.length} resampled ${nomeEst}s, around ${f(M.media(res), 2)}; ${res.length >= 100 ? `the middle 95% lie between ${f(c.a, 2)} and ${f(c.b, 2)}` : 'still too few for the interval'}.`)
        : L(`${res.length} diferenças sob “nenhum efeito”, centradas em zero; ${f(100 * c.p, 1)}% são tão ou mais extremas que a observada (${f(obs, 2)}), barras ocre.`, `${res.length} differences under “no effect”, centred on zero; ${f(100 * c.p, 1)}% are as or more extreme than the observed one (${f(obs, 2)}), ochre bars.`));
    limpar(area).append(svg);
    crua.textContent = ultimo ? L(`Última rodada: ${ultimo.txt} → ${f(ultimo.v, 2)}`, `Last round: ${ultimo.txt} → ${f(ultimo.v, 2)}`) : '';
    const lista = [[L('Rodadas', 'Rounds'), String(res.length)], [modo === 'bootstrap' ? L(`${nomeEst} observada`, `observed ${nomeEst}`) : L('Diferença observada', 'Observed difference'), `${f(obs, 2)} ${unid}`]];
    if (modo === 'bootstrap') lista.push([L('Erro padrão (bootstrap)', 'Standard error (bootstrap)'), res.length > 1 ? f(c.ep, 2) : '—'], [L(`Intervalo percentil ${nivel}%`, `${nivel}% percentile interval`), res.length >= 100 ? `[${f(c.a, 2)}; ${f(c.b, 2)}]` : '—', 'destaque']);
    else lista.push([L('Proporção tão ou mais extrema (valor-p)', 'Proportion as or more extreme (p-value)'), res.length ? f(c.p, 3) : '—', 'destaque']);
    limpar(painel).append(painelStats(lista));
    if (meta) limpar(metaEl).append(metaLista([{ ok: res.length >= meta.n, t: L(`Fazer pelo menos ${meta.n} rodadas (${Math.min(res.length, meta.n)}/${meta.n})`, `Run at least ${meta.n} rounds (${Math.min(res.length, meta.n)}/${meta.n})`) }]));
  }
  desenhar();
  const original = modo === 'bootstrap' ? h('p', { class: 'amostra-crua' }, L('Dados originais: ', 'Original data: '), def.dados.map(x => f(x, 1)).join('; '))
    : modo === 'permutacao' ? h('div', {}, def.grupos.map(g => h('p', { class: 'amostra-crua' }, h('b', {}, `${tx(g.rotulo)}: `), g.valores.map(x => f(x, 1)).join('; '), ` → ${nomeEst} ${f(est(g.valores), 2)}`)))
      : h('p', { class: 'amostra-crua' }, L('Diferenças (depois − antes): ', 'Differences (after − before): '), def.pares.map(([a, b]) => f(b - a, 1)).join('; '));
  return {
    el: h('div', { class: 'bancada-reamostrar' }, seloSim(), rico(descricao, 'p', { class: 'mod-dica' }), original, metaEl,
      h('div', { class: 'acoes esq' },
        h('button', { class: 'btn alt mini ream-1', type: 'button', onclick: () => rodar(1) }, L('1 rodada', '1 round')),
        h('button', { class: 'btn alt mini ream-100', type: 'button', onclick: () => rodar(100) }, L('+ 100', '+ 100')),
        h('button', { class: 'btn alt mini ream-1000', type: 'button', onclick: () => rodar(1000) }, L('+ 1000', '+ 1000'))),
      crua, area, painel),
    pronta: () => feita,
    resumo: () => calcula(),
  };
}

// =====================================================================
// G. Poder: simula muitos estudos de dois grupos e conta quantos dão p < α
//    def: { efeito: { min, max, passo, valor }, n: { ... }, alfa = 0.05, semente, meta?: [conds] (stats: poder, estudos, sig) }
//    A média de n valores N(μ, 1) é N(μ, 1/n): sorteamos a diferença de médias direto, sem gerar cada valor.
// =====================================================================
function poder(def, ctx) {
  const alfa = def.alfa ?? 0.05;
  const r = M.rng(def.semente ?? 111);
  const pr = { efeito: Number(def.efeito.valor), n: Number(def.n.valor) };
  let ps = [];
  let feita = !def.meta;
  const area = h('div', { class: 'grafico-moldura' }), painel = h('div', {}), metaEl = h('div', {});
  const controles = h('div', { class: 'mod-params' }, [['efeito', L('Efeito verdadeiro (em desvios padrão)', 'True effect (in standard deviations)')], ['n', L('Aves por grupo (n)', 'Birds per group (n)')]].map(([k, rot]) => {
    const c = def[k], iid = `pd${++serial}`;
    const out = h('output', { id: `${iid}-v`, for: iid, class: 'chute' }, f(pr[k], 2));
    if (c.min === c.max) return h('p', { class: 'chute-linha' }, h('b', {}, `${rot}: `), f(pr[k], 2));
    const inp = h('input', { type: 'range', id: iid, class: `param-${k}`, min: String(c.min), max: String(c.max), step: String(c.passo), value: String(pr[k]), 'aria-describedby': `${iid}-v` });
    inp.addEventListener('input', () => { pr[k] = Number(inp.value); out.textContent = f(pr[k], 2); ps = []; desenhar(); });
    return h('div', { class: 'chute-linha' }, h('label', { for: iid }, rot), inp, out);
  }));
  const stats = () => ({ poder: M.poderZ(pr.efeito, pr.n, alfa), estudos: ps.length, sig: ps.length ? ps.filter(p => p < alfa).length / ps.length : NaN, efeito: pr.efeito, n: pr.n });
  function rodar(k) {
    const ep = Math.sqrt(2 / pr.n);
    for (let i = 0; i < k; i++) { const z = (pr.efeito + ep * M.normal(r)) / ep; ps.push(2 * (1 - M.normalCdf(Math.abs(z)))); }
    desenhar();
    const st = stats();
    anunciar(L(`${st.estudos} estudos simulados; ${pct(st.sig)} deram p < ${f(alfa, 2)}.`, `${st.estudos} simulated studies; ${pct(st.sig)} gave p < ${f(alfa, 2)}.`));
  }
  function desenhar() {
    const st = stats();
    const svg = histo({ valores: ps, xa: 0, xb: 1, faixas: 20, rotuloX: L('valor-p de cada estudo', 'p-value of each study'), linhas: [[alfa, COR.ocre, `α = ${f(alfa, 2)}`]], destacar: x => x < alfa });
    svg.setAttribute('aria-label', ps.length ? L(`${ps.length} valores-p simulados com efeito ${f(pr.efeito, 2)} e n = ${pr.n} por grupo; ${pct(st.sig)} ficam abaixo de ${f(alfa, 2)} (barra ocre).`, `${ps.length} simulated p-values with effect ${f(pr.efeito, 2)} and n = ${pr.n} per group; ${pct(st.sig)} fall below ${f(alfa, 2)} (ochre bar).`)
      : L('Ainda nenhum estudo simulado.', 'No simulated studies yet.'));
    limpar(area).append(svg);
    limpar(painel).append(painelStats([
      [L('Estudos simulados', 'Simulated studies'), String(ps.length)],
      [L(`Deram p < ${f(alfa, 2)}`, `Gave p < ${f(alfa, 2)}`), ps.length ? pct(st.sig) : '—', 'destaque'],
      [pr.efeito === 0 ? L('Taxa de erro tipo I esperada', 'Expected type I error rate') : L('Poder (calculado)', 'Power (calculated)'), pct(st.poder)],
    ]));
    if (def.meta) limpar(metaEl).append(blocoMeta(def.meta, st));
    if (!feita && def.meta && M.cumpreTodas(st, def.meta)) { feita = true; ctx.aoMeta(); }
  }
  desenhar();
  return {
    el: h('div', { class: 'bancada-poder' }, seloSim(), metaEl, controles,
      h('div', { class: 'acoes esq' },
        h('button', { class: 'btn alt mini estudos-100', type: 'button', onclick: () => rodar(100) }, L('+ 100 estudos', '+ 100 studies')),
        h('button', { class: 'btn alt mini estudos-1000', type: 'button', onclick: () => rodar(1000) }, L('+ 1000 estudos', '+ 1000 studies'))),
      area, painel),
    pronta: () => feita,
  };
}

// =====================================================================
// H. Reta de regressão: ajuste intercepto e inclinação à mão, veja resíduos, SQR e R²
//    def: { pts: [[x, y]], xr, yr, eixoX, eixoY, a: { min, max, passo, valor }, b: { ... }, meta?: [conds] (stats: sqrRel, r2, a, b) }
// =====================================================================
function reta(def, ctx) {
  const xs = def.pts.map(p => p[0]), ys = def.pts.map(p => p[1]);
  const mq = tendencia(xs, ys);
  const my = M.media(ys), sst = M.soma(ys.map(y => (y - my) ** 2));
  const sqrDe = (a, b) => M.soma(def.pts.map(([x, y]) => (y - (a + b * x)) ** 2));
  const sqrMin = sqrDe(mq.a, mq.b);
  const pr = { a: Number(def.a.valor), b: Number(def.b.valor) };
  let mostrarMQ = false, feita = !def.meta;
  const area = h('div', { class: 'grafico-moldura' }), painel = h('div', {}), metaEl = h('div', {});
  const eq = (a, b) => `y = ${f(a, 2)} ${b < 0 ? '−' : '+'} ${f(Math.abs(b), 2)}·x`;
  const stats = () => { const sqr = sqrDe(pr.a, pr.b); return { sqr, sqrRel: sqr / sqrMin, r2: 1 - sqr / sst, r2Min: 1 - sqrMin / sst, a: pr.a, b: pr.b }; };
  const controles = h('div', { class: 'mod-params' }, [['a', L('Intercepto a (valor de y quando x = 0)', 'Intercept a (y value when x = 0)')], ['b', L('Inclinação b (quanto y muda por unidade de x)', 'Slope b (how much y changes per unit of x)')]].map(([k, rot]) => {
    const c = def[k], iid = `rt${++serial}`;
    const out = h('output', { id: `${iid}-v`, for: iid, class: 'chute' }, f(pr[k], 2));
    const inp = h('input', { type: 'range', id: iid, class: `param-${k}`, min: String(c.min), max: String(c.max), step: String(c.passo), value: String(pr[k]), 'aria-describedby': `${iid}-v` });
    inp.addEventListener('input', () => { pr[k] = Number(inp.value); out.textContent = f(pr[k], 2); desenhar(); });
    return h('div', { class: 'chute-linha' }, h('label', { for: iid }, rot), inp, out);
  }));
  function desenhar() {
    const st = stats();
    const d = dispersao({ pts: def.pts, xr: def.xr, yr: def.yr, eixoX: def.eixoX, eixoY: def.eixoY });
    const g = s('g', { 'aria-hidden': 'true' });
    def.pts.forEach(([x, y]) => g.append(s('line', { x1: d.X(x), x2: d.X(x), y1: d.Y(y), y2: d.Y(pr.a + pr.b * x), stroke: COR.ocre, 'stroke-width': 1.6, opacity: 0.8 })));
    const [x0, x1] = def.xr;
    if (mostrarMQ) g.append(s('line', { x1: d.X(x0), x2: d.X(x1), y1: d.Y(mq.a + mq.b * x0), y2: d.Y(mq.a + mq.b * x1), stroke: COR.ardosia, 'stroke-width': 2.4, 'stroke-dasharray': '8 5' }));
    const clip = v => Math.max(def.yr[0], Math.min(def.yr[1], v));
    const xa = pr.b ? Math.max(x0, Math.min(x1, (clip(pr.a + pr.b * x0) - pr.a) / pr.b)) : x0, xb = pr.b ? Math.max(x0, Math.min(x1, (clip(pr.a + pr.b * x1) - pr.a) / pr.b)) : x1;
    g.append(s('line', { x1: d.X(xa), x2: d.X(xb), y1: d.Y(clip(pr.a + pr.b * xa)), y2: d.Y(clip(pr.a + pr.b * xb)), stroke: COR.verde, 'stroke-width': 3 }));
    def.pts.forEach(([x, y]) => g.append(s('circle', { cx: d.X(x), cy: d.Y(y), r: 5, fill: COR.grafite, opacity: 0.85 })));
    d.svg.append(g);
    d.svg.setAttribute('role', 'img');
    d.svg.setAttribute('aria-label', L(`${def.pts.length} pontos e a sua reta ${eq(pr.a, pr.b)}. Soma dos quadrados dos resíduos ${f(st.sqr, 1)}, ${f(st.sqrRel, 2)} vezes a menor possível.${mostrarMQ ? ` Reta de mínimos quadrados tracejada: ${eq(mq.a, mq.b)}.` : ''}`,
      `${def.pts.length} points and your line ${eq(pr.a, pr.b)}. Sum of squared residuals ${f(st.sqr, 1)}, ${f(st.sqrRel, 2)} times the smallest possible.${mostrarMQ ? ` Dashed least-squares line: ${eq(mq.a, mq.b)}.` : ''}`));
    limpar(area).append(d.svg);
    const lista = [[L('Sua reta', 'Your line'), eq(pr.a, pr.b), 'destaque'], [L('Soma dos quadrados dos resíduos', 'Sum of squared residuals'), f(st.sqr, 1)], [L('R² da sua reta', 'Your line\'s R²'), f(st.r2, 2)]];
    if (mostrarMQ) lista.push([L('Mínimos quadrados', 'Least squares'), `${eq(mq.a, mq.b)} · R² = ${f(st.r2Min, 2)}`]);
    limpar(painel).append(painelStats(lista));
    if (def.meta) limpar(metaEl).append(blocoMeta(def.meta, st));
    if (!feita && def.meta && M.cumpreTodas(st, def.meta)) { feita = true; ctx.aoMeta(); }
  }
  const botaoMQ = h('button', { class: 'btn alt mini mostrar-mq', type: 'button', 'aria-pressed': 'false', onclick: () => { mostrarMQ = !mostrarMQ; botaoMQ.setAttribute('aria-pressed', String(mostrarMQ)); desenhar(); } }, L('Mostrar a reta de mínimos quadrados', 'Show the least-squares line'));
  desenhar();
  return {
    el: h('div', { class: 'bancada-reta' }, seloSim(), metaEl, controles, area,
      h('p', { class: 'legenda-mini' }, h('span', { class: 'cor-verde', 'aria-hidden': 'true' }, '— '), L('sua reta', 'your line'), '  ', h('span', { class: 'cor-ocre', 'aria-hidden': 'true' }, '| '), L('resíduos (distância de cada ponto até a reta)', 'residuals (each point\'s distance to the line)'), '  ', h('span', { class: 'cor-ardosia', 'aria-hidden': 'true' }, '- - '), L('mínimos quadrados, quando mostrada', 'least squares, when shown')),
      h('div', { class: 'acoes esq' }, botaoMQ), painel),
    pronta: () => feita,
  };
}

// =====================================================================
// I. Sorteio das parcelas: simples × em blocos, com o desequilíbrio entre habitats
//    def: { habitats: [{ id, texto, n }], tratamento, controle, semente, meta?: { simples, blocos } }
// =====================================================================
function alocar(def, ctx) {
  const r = M.rng(def.semente ?? 121);
  const hab = def.habitats;
  const parcelas = hab.flatMap((hb, k) => Array.from({ length: hb.n }, (_, i) => ({ k, i })));
  const metade = parcelas.length / 2;
  let trat = new Set(), tipo = null;
  const hist = { simples: [], blocos: [] };
  const meta = def.meta || null;
  let feita = !meta;
  const grade = h('div', { class: 'aloc-grade', role: 'img' });
  const painel = h('div', {}), metaEl = h('div', {}), lista = h('p', { class: 'amostra-crua' });
  const tratadosEm = k => parcelas.filter((p, j) => p.k === k && trat.has(j)).length;
  function sortear(modo) {
    if (modo === 'simples') trat = new Set(M.embaralhar(r, parcelas.map((_, j) => j)).slice(0, metade));
    else { trat = new Set(); hab.forEach((hb, k) => { const ids = parcelas.map((p, j) => (p.k === k ? j : -1)).filter(j => j >= 0); M.embaralhar(r, ids).slice(0, hb.n / 2).forEach(j => trat.add(j)); }); }
    tipo = modo;
    hist[modo].push(tratadosEm(0));
    desenhar();
    anunciar(L(`Sorteio ${modo === 'simples' ? 'simples' : 'em blocos'}: ${tratadosEm(0)} de ${hab[0].n} parcelas de ${tx(hab[0].texto)} e ${tratadosEm(1)} de ${hab[1].n} de ${tx(hab[1].texto)} receberam ${tx(def.tratamento)}.`,
      `${modo === 'simples' ? 'Simple' : 'Blocked'} draw: ${tratadosEm(0)} of ${hab[0].n} ${tx(hab[0].texto)} plots and ${tratadosEm(1)} of ${hab[1].n} ${tx(hab[1].texto)} plots got ${tx(def.tratamento)}.`));
    if (meta && !feita && hist.simples.length >= meta.simples && hist.blocos.length >= meta.blocos) { feita = true; ctx.aoMeta(); }
  }
  function desenhar() {
    limpar(grade);
    hab.forEach((hb, k) => grade.append(h('div', { class: `aloc-hab aloc-hab-${k}` }, h('p', { class: 'aloc-rot' }, tx(hb.texto)),
      h('div', { class: 'aloc-linha' }, parcelas.map((p, j) => (p.k !== k ? null : h('span', { class: `aloc-p${trat.has(j) ? ' t' : tipo ? ' c' : ''}` }, trat.has(j) ? 'T' : tipo ? 'C' : '·')))))));
    grade.setAttribute('aria-label', tipo ? L(`${tx(hab[0].texto)}: ${tratadosEm(0)} tratadas e ${hab[0].n - tratadosEm(0)} controle; ${tx(hab[1].texto)}: ${tratadosEm(1)} tratadas e ${hab[1].n - tratadosEm(1)} controle.`, `${tx(hab[0].texto)}: ${tratadosEm(0)} treated and ${hab[0].n - tratadosEm(0)} control; ${tx(hab[1].texto)}: ${tratadosEm(1)} treated and ${hab[1].n - tratadosEm(1)} control.`)
      : L(`${parcelas.length} parcelas ainda sem sorteio.`, `${parcelas.length} plots not yet assigned.`));
    const desb = v => Math.abs(v - hab[0].n / 2) >= 2;
    limpar(painel).append(painelStats([
      [L('Sorteios simples', 'Simple draws'), String(hist.simples.length)],
      [L('Simples com desequilíbrio (diferença de 2+)', 'Simple with imbalance (2+ off)'), hist.simples.length ? `${hist.simples.filter(desb).length} de ${hist.simples.length}` : '—', 'destaque'],
      [L('Sorteios em blocos', 'Blocked draws'), String(hist.blocos.length)],
      [L('Blocos com desequilíbrio', 'Blocked with imbalance'), hist.blocos.length ? `${hist.blocos.filter(desb).length} de ${hist.blocos.length}` : '—'],
    ]));
    lista.textContent = hist.simples.length ? L(`Tratadas em ${tx(hab[0].texto)} nos sorteios simples: ${hist.simples.slice(-20).join(', ')} (equilíbrio = ${hab[0].n / 2})`, `Treated in ${tx(hab[0].texto)} in simple draws: ${hist.simples.slice(-20).join(', ')} (balance = ${hab[0].n / 2})`) : '';
    if (meta) limpar(metaEl).append(metaLista([
      { ok: hist.simples.length >= meta.simples, t: L(`Fazer ${meta.simples} sorteios simples (${Math.min(hist.simples.length, meta.simples)}/${meta.simples})`, `Run ${meta.simples} simple draws (${Math.min(hist.simples.length, meta.simples)}/${meta.simples})`) },
      { ok: hist.blocos.length >= meta.blocos, t: L(`Fazer ${meta.blocos} sorteio em blocos (${Math.min(hist.blocos.length, meta.blocos)}/${meta.blocos})`, `Run ${meta.blocos} blocked draw (${Math.min(hist.blocos.length, meta.blocos)}/${meta.blocos})`) }]));
  }
  desenhar();
  return {
    el: h('div', { class: 'bancada-alocar' }, metaEl,
      h('p', { class: 'mod-dica' }, L(`T = ${tx(def.tratamento)}; C = ${tx(def.controle)}. Metade das parcelas recebe o tratamento.`, `T = ${tx(def.tratamento)}; C = ${tx(def.controle)}. Half the plots get the treatment.`)),
      h('div', { class: 'acoes esq' },
        h('button', { class: 'btn alt mini sorteio-simples', type: 'button', onclick: () => sortear('simples') }, L('Sorteio simples (12 de 24)', 'Simple draw (12 of 24)')),
        h('button', { class: 'btn alt mini sorteio-blocos', type: 'button', onclick: () => sortear('blocos') }, L('Sorteio em blocos (6 em cada habitat)', 'Blocked draw (6 in each habitat)'))),
      grade, lista, painel),
    pronta: () => feita,
  };
}

// =====================================================================
// J. Bayes: priori Beta, dados de sucesso/fracasso, posteriori e intervalo de credibilidade
//    def: { prioris: [{ id, texto, a, b }], lotes: [{ s, f, texto }], meta?: { prioris: [ids], lotes } }
// =====================================================================
function bayes(def, ctx) {
  let pri = def.prioris[0], lotes = 0;
  const vistos = new Set();
  const meta = def.meta || null;
  let feita = !meta;
  const area = h('div', { class: 'grafico-moldura' }), painel = h('div', {}), metaEl = h('div', {});
  const dados = () => def.lotes.slice(0, lotes).reduce((acc, l) => ({ s: acc.s + l.s, f: acc.f + l.f }), { s: 0, f: 0 });
  const grade = Array.from({ length: 401 }, (_, i) => (i + 0.5) / 401);
  function quantisBeta(a, b) {
    const ds = grade.map(x => M.betaPdf(x, a, b)), tot = M.soma(ds);
    let acc = 0, lo = NaN, hi = NaN;
    ds.forEach((d, i) => { acc += d / tot; if (Number.isNaN(lo) && acc >= 0.025) lo = grade[i]; if (Number.isNaN(hi) && acc >= 0.975) hi = grade[i]; });
    return [lo, hi];
  }
  const stats = () => { const d = dados(), a = pri.a + d.s, b = pri.b + d.f, [lo, hi] = quantisBeta(a, b);
    return { a, b, media: a / (a + b), lo, hi, s: d.s, f: d.f, priMedia: pri.a / (pri.a + pri.b) }; };
  function desenhar() {
    const st = stats(), d = dados();
    const W = 560, H = 280;
    const X = escala(0, 1, 62, W - 16);
    const fPri = grade.map(x => M.betaPdf(x, pri.a, pri.b)), fPos = grade.map(x => M.betaPdf(x, st.a, st.b));
    const fVer = d.s + d.f ? grade.map(x => M.betaPdf(x, d.s + 1, d.f + 1)) : null;
    const ymax = Math.max(...fPri, ...fPos, ...(fVer || [0])) * 1.1;
    const Y = escala(0, ymax, H - 50, 14);
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', role: 'img' });
    const g = s('g', { 'aria-hidden': 'true' });
    eixoX(g, X, 0, 1, H - 44, def.eixoX || L('chance (de 0 a 1)', 'chance (0 to 1)'), W + 44);
    eixoY(g, Y, 0, ymax, 56, L('plausibilidade', 'plausibility'), 14, H - 50);
    const caminho = fs => grade.map((x, i) => `${i ? 'L' : 'M'}${X(x).toFixed(1)} ${Y(fs[i]).toFixed(1)}`).join('');
    if (d.s + d.f) {
      g.append(s('rect', { x: X(st.lo), y: 14, width: Math.max(0, X(st.hi) - X(st.lo)), height: H - 58, fill: COR.verde, opacity: 0.1 }));
      g.append(s('path', { d: caminho(fVer), fill: 'none', stroke: COR.ocre, 'stroke-width': 2, 'stroke-dasharray': '2 4' }));
    }
    g.append(s('path', { d: caminho(fPri), fill: 'none', stroke: COR.ardosia, 'stroke-width': 2.2, 'stroke-dasharray': '8 5' }));
    g.append(s('path', { d: caminho(fPos), fill: 'none', stroke: COR.verde, 'stroke-width': 3 }));
    svg.append(g);
    svg.setAttribute('aria-label', L(`Priori ${tx(pri.texto)} (tracejada, centro ${f(st.priMedia, 2)}). ${d.s + d.f ? `Com ${d.s} sucessos e ${d.f} fracassos, a posteriori (linha cheia) fica em volta de ${f(st.media, 2)}, com 95% de credibilidade entre ${f(st.lo, 2)} e ${f(st.hi, 2)}.` : 'Ainda sem dados: a posteriori é igual à priori.'}`,
      `${tx(pri.texto)} prior (dashed, centre ${f(st.priMedia, 2)}). ${d.s + d.f ? `With ${d.s} successes and ${d.f} failures, the posterior (solid line) sits around ${f(st.media, 2)}, with 95% credibility between ${f(st.lo, 2)} and ${f(st.hi, 2)}.` : 'No data yet: the posterior equals the prior.'}`));
    limpar(area).append(svg);
    limpar(painel).append(painelStats([
      [L('Dados juntados', 'Data added'), `${d.s} ✓ · ${d.f} ✗`],
      [L('Priori', 'Prior'), `Beta(${f(pri.a, 1)}; ${f(pri.b, 1)}) · ${L('centro', 'centre')} ${f(st.priMedia, 2)}`],
      [L('Posteriori', 'Posterior'), `Beta(${f(st.a, 1)}; ${f(st.b, 1)})`],
      [L('Média da posteriori', 'Posterior mean'), f(st.media, 3), 'destaque'],
      [L('Credibilidade 95%', '95% credible interval'), `[${f(st.lo, 2)}; ${f(st.hi, 2)}]`],
    ]));
    if (meta) limpar(metaEl).append(metaLista([
      ...meta.prioris.map(id => { const p = def.prioris.find(x => x.id === id); return { ok: vistos.has(id), t: L(`Ver a posteriori com a priori “${tx(p.texto)}” e todos os dados`, `See the posterior with the “${tx(p.texto)}” prior and all the data`) }; })]));
  }
  function conferir() {
    if (lotes >= def.lotes.length) vistos.add(pri.id);
    desenhar();
    if (meta && !feita && meta.prioris.every(id => vistos.has(id))) { feita = true; ctx.aoMeta(); }
  }
  const chips = h('div', { class: 'seletor-n', role: 'group', 'aria-label': L('Priori', 'Prior') }, h('span', {}, L('Priori:', 'Prior:')),
    def.prioris.map(p => h('button', { class: `chip priori-${p.id}`, type: 'button', 'aria-pressed': String(p === pri), onclick: ev => {
      pri = p; chips.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c === ev.currentTarget))); conferir();
    } }, tx(p.texto))));
  const btLote = h('button', { class: 'btn alt mini juntar-dados', type: 'button', onclick: () => {
    if (lotes < def.lotes.length) lotes++;
    const l = def.lotes[lotes - 1];
    anunciar(L(`Entraram ${l.s} sucessos e ${l.f} fracassos.`, `Added ${l.s} successes and ${l.f} failures.`));
    if (lotes >= def.lotes.length) btLote.disabled = true;
    conferir();
  } }, L('Juntar o próximo lote de dados', 'Add the next batch of data'));
  const btZerar = h('button', { class: 'btn mini perigo', type: 'button', onclick: () => { lotes = 0; btLote.disabled = false; desenhar(); anunciar(L('Dados retirados.', 'Data removed.')); } }, L('Tirar os dados', 'Remove the data'));
  desenhar();
  return {
    el: h('div', { class: 'bancada-bayes' }, seloSim(), metaEl, chips,
      h('ol', { class: 'lotes' }, def.lotes.map(l => h('li', {}, rico(l.texto, 'span')))),
      h('div', { class: 'acoes esq' }, btLote, btZerar), area,
      h('p', { class: 'legenda-mini' }, h('span', { class: 'cor-ardosia', 'aria-hidden': 'true' }, '- - '), L('priori', 'prior'), '  ', h('span', { class: 'cor-ocre', 'aria-hidden': 'true' }, '··· '), L('o que os dados dizem sozinhos', 'what the data say alone'), '  ', h('span', { class: 'cor-verde', 'aria-hidden': 'true' }, '— '), L('posteriori (faixa: 95% de credibilidade)', 'posterior (band: 95% credibility)')),
      painel),
    pronta: () => feita,
  };
}

// =====================================================================
// K. Gráfico de floresta: vários estudos, estimativa combinada por variância inversa
//    def: { estudos: [{ id, nome, est, ep, nota? }], xr, eixoX, ref = 0, relevancia?, meta?: { fora: [ids] } }
// =====================================================================
function estudos(def, ctx) {
  const dentro = new Set(def.estudos.map(e => e.id));
  const meta = def.meta || null;
  let feita = !meta;
  const varios = def.estudos.length > 1;
  const area = h('div', { class: 'grafico-moldura' }), painel = h('div', {}), metaEl = h('div', {});
  const combinar = () => {
    const es = def.estudos.filter(e => dentro.has(e.id));
    if (!es.length) return null;
    const w = es.map(e => 1 / e.ep ** 2), sw = M.soma(w);
    const est = M.soma(es.map((e, i) => e.est * w[i])) / sw, ep = Math.sqrt(1 / sw);
    return { est, ep, lo: est - 1.96 * ep, hi: est + 1.96 * ep, k: es.length };
  };
  function desenhar() {
    const c = combinar();
    const W = 560, LIN = 30, H = 40 + (def.estudos.length + 1) * LIN + 46;
    const X = escala(def.xr[0], def.xr[1], 150, W - 16);
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', role: 'img' });
    const g = s('g', { 'aria-hidden': 'true' });
    eixoX(g, X, def.xr[0], def.xr[1], H - 44, def.eixoX, W + 150);
    const ref = def.ref ?? 0;
    g.append(s('line', { x1: X(ref), x2: X(ref), y1: 10, y2: H - 44, stroke: COR.grafite, 'stroke-width': 1.4 }));
    if (def.relevancia != null) {
      g.append(s('line', { x1: X(def.relevancia), x2: X(def.relevancia), y1: 18, y2: H - 44, stroke: COR.ocre, 'stroke-width': 1.6, 'stroke-dasharray': '6 4' }));
      g.append(s('text', { x: X(def.relevancia) - 6, y: 12, 'text-anchor': 'end', class: 'g-rot' }, L(`mínimo relevante = ${f(def.relevancia, 2)}`, `minimum relevant = ${f(def.relevancia, 2)}`)));
    }
    def.estudos.forEach((e, i) => {
      const y = 30 + i * LIN, on = dentro.has(e.id), cor = on ? COR.verde : '#9aa5a2';
      const lo = Math.max(def.xr[0], e.est - 1.96 * e.ep), hi = Math.min(def.xr[1], e.est + 1.96 * e.ep);
      g.append(s('text', { x: 6, y: y + 4, class: 'g-rot-esq' }, tx(e.nome)));
      g.append(s('line', { x1: X(lo), x2: X(hi), y1: y, y2: y, stroke: cor, 'stroke-width': 2 }));
      const lado = Math.max(7, Math.min(16, 6 / e.ep));
      g.append(s('rect', { x: X(e.est) - lado / 2, y: y - lado / 2, width: lado, height: lado, fill: cor }));
    });
    if (c && varios) {
      const y = 30 + def.estudos.length * LIN + 6;
      g.append(s('text', { x: 6, y: y + 4, class: 'g-rot-esq' }, L('Combinado', 'Combined')));
      g.append(s('path', { d: `M${X(c.lo)} ${y}L${X(c.est)} ${y - 8}L${X(c.hi)} ${y}L${X(c.est)} ${y + 8}Z`, fill: COR.ocre }));
    }
    svg.append(g);
    const relTxt = def.relevancia != null ? [` Linha tracejada no mínimo relevante, ${f(def.relevancia, 2)}.`, ` Dashed line at the minimum relevant value, ${f(def.relevancia, 2)}.`] : ['', ''];
    if (!varios) { const e = def.estudos[0]; svg.setAttribute('aria-label', L(`${tx(e.nome)}: estimativa ${f(e.est, 2)}, IC 95% de ${f(e.est - 1.96 * e.ep, 2)} a ${f(e.est + 1.96 * e.ep, 2)}.${relTxt[0]}`, `${tx(e.nome)}: estimate ${f(e.est, 2)}, 95% CI from ${f(e.est - 1.96 * e.ep, 2)} to ${f(e.est + 1.96 * e.ep, 2)}.${relTxt[1]}`)); } else
    svg.setAttribute('aria-label', L(`Gráfico de floresta com ${def.estudos.length} estudos (${dentro.size} incluídos). ${c ? `Estimativa combinada ${f(c.est, 2)}, IC 95% de ${f(c.lo, 2)} a ${f(c.hi, 2)}.` : 'Nenhum estudo incluído.'}`,
      `Forest plot with ${def.estudos.length} studies (${dentro.size} included). ${c ? `Combined estimate ${f(c.est, 2)}, 95% CI from ${f(c.lo, 2)} to ${f(c.hi, 2)}.` : 'No study included.'}`));
    limpar(area).append(svg);
    if (varios) limpar(painel).append(painelStats([
      [L('Estudos incluídos', 'Studies included'), String(dentro.size)],
      [L('Estimativa combinada', 'Combined estimate'), c ? f(c.est, 2) : '—', 'destaque'],
      [L('IC 95% combinado', 'Combined 95% CI'), c ? `[${f(c.lo, 2)}; ${f(c.hi, 2)}]` : '—'],
    ]));
    if (meta) limpar(metaEl).append(metaLista(meta.fora.map(id => { const e = def.estudos.find(x => x.id === id); return { ok: !dentro.has(id), t: L(`Tirar da análise o estudo com problema de desenho`, `Remove the study with a design problem from the analysis`) }; }).slice(0, 1)));
    if (meta && !feita && meta.fora.every(id => !dentro.has(id)) && def.estudos.every(e => meta.fora.includes(e.id) || dentro.has(e.id))) { feita = true; ctx.aoMeta(); }
  }
  const tabela = h('table', { class: 'tab-dados' },
    h('caption', {}, varios ? L('Os estudos (clique para incluir ou tirar da análise)', 'The studies (click to include or remove from the analysis)') : L('O estudo', 'The study')),
    h('thead', {}, h('tr', {}, [L('Estudo', 'Study'), L('Estimativa [IC 95%]', 'Estimate [95% CI]'), L('Notas', 'Notes'), varios ? L('Na análise', 'In the analysis') : null].filter(Boolean).map(t0 => h('th', { scope: 'col' }, t0)))),
    h('tbody', {}, def.estudos.map(e => h('tr', {}, h('th', { scope: 'row' }, tx(e.nome)), h('td', { class: 'num' }, `${f(e.est, 2)} [${f(e.est - 1.96 * e.ep, 2)}; ${f(e.est + 1.96 * e.ep, 2)}]`), h('td', { class: 'quebra' }, tx(e.nota) || '—'),
      !varios ? null : h('td', {}, h('button', { class: `chip estudo-${e.id}`, type: 'button', 'aria-pressed': 'true', onclick: ev => {
        if (dentro.has(e.id)) dentro.delete(e.id); else dentro.add(e.id);
        ev.currentTarget.setAttribute('aria-pressed', String(dentro.has(e.id)));
        ev.currentTarget.querySelector('.est-estado').textContent = dentro.has(e.id) ? L('incluído', 'included') : L('fora', 'out');
        desenhar();
      } }, h('span', { class: 'est-estado' }, L('incluído', 'included')), h('span', { class: 'visualmente-oculto' }, ` · ${tx(e.nome)}`)))))));
  desenhar();
  return {
    el: h('div', { class: 'bancada-estudos' }, seloSim(), metaEl, area, h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Tabela dos estudos', 'Study table') }, tabela), painel),
    pronta: () => feita,
  };
}

export const TIPOS_EXP = { simulacao, arvore, modelo, amostral, intervalos, reamostrar, poder, reta, alocar, bayes, estudos };
