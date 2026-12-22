// Finch.stat: as bancadas interativas das missões. Cada uma devolve { el, pronta(), resumo() }:
// - pronta(): a meta da bancada foi cumprida (algumas bancadas só servem para observar e já nascem prontas);
// - ctx.aoMeta() é chamado quando a meta é cumprida pela primeira vez.
// Tudo funciona com teclado e leitor de tela; cada gráfico tem uma alternativa em texto.
import { t, tx, L, getLang } from './i18n.js';
import { h, s, anunciar, limpar, rico, tabelaDados } from './ui.js';
import * as M from './logica.js';
import { TIPOS_EXP } from './bancadas-exp.js';

export const COR = { verde: '#386C59', ocre: '#B77A40', ardosia: '#557D9B', grafite: '#263B38', marfim: '#F7F4EA', linha: 'rgba(38,59,56,.25)' };
export const f = (x, c = 1) => M.fmt(x, c, getLang());
const NOME_STAT = {
  media: () => L('Média', 'Mean'), mediana: () => L('Mediana', 'Median'), dp: () => L('Desvio padrão', 'Standard deviation'),
  iqr: () => L('IQR (Q3 − Q1)', 'IQR (Q3 − Q1)'), amplitude: () => L('Amplitude', 'Range'), q1: () => 'Q1', q3: () => 'Q3',
  'media-mediana': () => L('Média − mediana', 'Mean − median'), var: () => L('Variância', 'Variance'), prob: () => L('Probabilidade', 'Probability'),
  ajuste: () => L('Distância até os dados', 'Distance to the data'), poder: () => L('Poder', 'Power'), estudos: () => L('Estudos simulados', 'Simulated studies'), sig: () => L('Fração com p < α', 'Share with p < α'), r: () => L('r de Pearson', 'Pearson\'s r'), rho: () => L('ρ de Spearman', 'Spearman\'s ρ'),
  sqrRel: () => L('Soma dos quadrados dos resíduos (em vezes a menor possível)', 'Sum of squared residuals (times the smallest possible)'), r2: () => 'R²' };
export const nomeStat = k => (NOME_STAT[k] || (() => k))();

// Rótulo da simulação (o GDD pede simulações explicitamente rotuladas)
export const seloSim = () => h('p', { class: 'selo-sim' }, h('span', { 'aria-hidden': 'true' }, '◇ '), L('Simulação: dados inventados para ensinar.', 'Simulation: made-up data for teaching.'));

function condTexto(c) {
  const op = c.op === '>=' ? '≥' : c.op === '<=' ? '≤' : '≈';
  return `${nomeStat(c.stat)} ${op} ${f(c.valor, 2)}`;
}
export function blocoMeta(conds, stats) {
  return h('ul', { class: 'metas' }, conds.map(c => {
    const ok = M.cumpre(stats, c);
    return h('li', { class: ok ? 'ok' : '' }, h('span', { 'aria-hidden': 'true' }, ok ? '✓ ' : '○ '), condTexto(c),
      h('span', { class: 'visualmente-oculto' }, ok ? L(' (cumprida)', ' (met)') : L(' (ainda não)', ' (not yet)')));
  }));
}

// ---------- escalas e eixos ----------
export const escala = (d0, d1, r0, r1) => x => r0 + (x - d0) * (r1 - r0) / ((d1 - d0) || 1);
export function marcas(min, max, alvo = 6) {
  const passo0 = (max - min) / alvo, p10 = 10 ** Math.floor(Math.log10(passo0 || 1));
  const passo = [1, 2, 5, 10].map(k => k * p10).find(k => k >= passo0) || p10 * 10;
  const out = [];
  for (let v = Math.ceil(min / passo) * passo; v <= max + 1e-9; v += passo) out.push(Math.round(v * 1e6) / 1e6);
  return out;
}
export function eixoX(g, X, min, max, y, rotulo, W) {
  g.append(s('line', { x1: X(min), x2: X(max), y1: y, y2: y, stroke: COR.grafite, 'stroke-width': 1.2 }));
  for (const v of marcas(min, max)) {
    g.append(s('line', { x1: X(v), x2: X(v), y1: y, y2: y + 5, stroke: COR.grafite }));
    g.append(s('text', { x: X(v), y: y + 18, 'text-anchor': 'middle', class: 'g-num' }, f(v, 1)));
  }
  if (rotulo) g.append(s('text', { x: W / 2, y: y + 36, 'text-anchor': 'middle', class: 'g-rot' }, tx(rotulo)));
}
export function eixoY(g, Y, min, max, x, rotulo, H0, H1) {
  g.append(s('line', { x1: x, x2: x, y1: Y(min), y2: Y(max), stroke: COR.grafite, 'stroke-width': 1.2 }));
  for (const v of marcas(min, max, 5)) {
    g.append(s('line', { x1: x - 5, x2: x, y1: Y(v), y2: Y(v), stroke: COR.grafite }));
    g.append(s('text', { x: x - 8, y: Y(v) + 4, 'text-anchor': 'end', class: 'g-num' }, f(v, 1)));
  }
  if (rotulo) g.append(s('text', { x: 14, y: (H0 + H1) / 2, 'text-anchor': 'middle', class: 'g-rot', transform: `rotate(-90 14 ${(H0 + H1) / 2})` }, tx(rotulo)));
}
// Formas distintas por método (pesquisa: processos diferentes precisam parecer diferentes)
export function forma(tipo, x, y, r, cor, extra = {}) {
  if (tipo === 'quadrado') return s('rect', { x: x - r, y: y - r, width: 2 * r, height: 2 * r, fill: cor, ...extra });
  if (tipo === 'triangulo') return s('path', { d: `M${x} ${y - r * 1.2}L${x + r * 1.1} ${y + r * 0.8}L${x - r * 1.1} ${y + r * 0.8}Z`, fill: cor, ...extra });
  if (tipo === 'losango') return s('path', { d: `M${x} ${y - r * 1.25}L${x + r * 1.1} ${y}L${x} ${y + r * 1.25}L${x - r * 1.1} ${y}Z`, fill: cor, ...extra });
  return s('circle', { cx: x, cy: y, r, fill: cor, ...extra });
}
export function tendencia(xs, ys) { // mínimos quadrados
  const mx = M.media(xs), my = M.media(ys);
  let sxy = 0, sxx = 0;
  xs.forEach((x, i) => { sxy += (x - mx) * (ys[i] - my); sxx += (x - mx) ** 2; });
  const b = sxx ? sxy / sxx : 0;
  return { a: my - b * mx, b };
}
export function painelStats(lista) {
  return h('dl', { class: 'stats' }, lista.map(([k, v, cls]) => h('div', { class: cls || null }, h('dt', {}, k), h('dd', {}, v))));
}

// =====================================================================
// 1. Tabela de fichas (só leitura)
// =====================================================================
function tabela(def) {
  return { el: h('div', { class: 'bancada-tabela' }, tabelaDados(def)), pronta: () => true };
}

// =====================================================================
// 2. Classificar: cada item recebe uma categoria (botões de opção, nativos e acessíveis)
// =====================================================================
let serial = 0;
function classificar(def, ctx) {
  const id = `cl${++serial}`;
  let feita = false;
  const linhas = def.itens.map((it, i) => {
    const nome = `${id}-${i}`;
    const fb = h('p', { class: 'cl-fb', 'aria-live': 'polite' });
    const fs = h('fieldset', { class: 'cl-item' },
      h('legend', {}, rico(it.texto, 'span')),
      h('div', { class: 'cl-opcoes' }, def.categorias.map(c => h('label', { class: 'cl-op' },
        h('input', { type: 'radio', name: nome, value: c.id }), h('span', {}, tx(c.texto))))),
      fb);
    return { it, fs, fb, nome };
  });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  const conferir = h('button', { class: 'btn alt', type: 'button', onclick: () => {
    let certas = 0, vazias = 0;
    linhas.forEach(({ it, fs, fb, nome }) => {
      const v = fs.querySelector(`input[name="${nome}"]:checked`)?.value;
      fs.classList.remove('certo', 'errado');
      fb.textContent = '';
      if (!v) { vazias++; return; }
      if (v === it.certa) { certas++; fs.classList.add('certo'); }
      else { fs.classList.add('errado'); fb.textContent = tx(it.fb) || L('Releia o que cada categoria quer dizer no caderno.', 'Reread what each category means in the notebook.'); }
    });
    const total = linhas.length;
    if (certas === total) {
      limpar(ret).append(h('p', { class: 'ok' }, L(`Todas as ${total} certas.`, `All ${total} correct.`)));
      if (!feita) { feita = true; ctx.aoMeta(); }
    } else {
      const msg = vazias ? L(`${certas} de ${total} certas; faltam ${vazias} sem resposta.`, `${certas} of ${total} correct; ${vazias} still unanswered.`)
        : L(`${certas} de ${total} certas. As marcadas em vermelho têm uma explicação embaixo.`, `${certas} of ${total} correct. The ones marked in red have an explanation underneath.`);
      limpar(ret).append(h('p', {}, msg));
      ctx.aoErro?.(`classificar:${certas}/${total}`);
    }
  } }, t('conferir'));
  return { el: h('div', { class: 'bancada-classificar' }, def.legenda ? rico(def.legenda, 'p', { class: 'small' }) : null, ...linhas.map(l => l.fs), h('div', { class: 'acoes esq' }, conferir), ret), pronta: () => feita };
}

// =====================================================================
// 3. Amostragem no mapa da Reserva Avelã
// =====================================================================
const METODOS = {
  aleatoria: { forma: 'circulo', cor: COR.ardosia, nome: () => L('Aleatória simples', 'Simple random'), botao: n => L(`Sortear ${n} parcelas`, `Draw ${n} plots at random`) },
  conveniencia: { forma: 'quadrado', cor: COR.ocre, nome: () => L('Conveniência (perto da trilha)', 'Convenience (near the trail)'), botao: n => L(`As ${n} mais perto da trilha`, `The ${n} closest to the trail`) },
  estratificada: { forma: 'triangulo', cor: COR.verde, nome: () => L('Estratificada por habitat', 'Stratified by habitat'), botao: n => L(`${n} sorteadas por habitat, na proporção`, `${n} drawn per habitat, in proportion`) },
  escolha: { forma: 'losango', cor: COR.grafite, nome: () => L('Escolha sua', 'Your own pick'), botao: () => '' },
};
const NOME_HAB = { bosque: () => L('bosque', 'woodland'), campo: () => L('campo', 'meadow'), lago: () => L('lago', 'lake') };

function amostragem(def, ctx) {
  const parcelas = M.gerarReserva(def.semente ?? 7);
  const real = M.mediaReal(parcelas);
  const ns = def.ns || [def.n || 10];
  let n = ns[0];
  const r = M.rng((def.semente ?? 7) * 31 + 1);
  let sel = new Set(), metodo = null, contadas = new Set(), revelada = false, feita = false;
  const historico = []; // { metodo, n, est }
  const repeticoes = new Map(); // `${metodo}:${n}` -> estimativas
  const meta = def.meta || { tipo: 'revelar' };

  const grade = h('div', { class: 'reserva', role: 'group', 'aria-label': L('Mapa da Reserva Avelã: 100 parcelas', 'Hazel Reserve map: 100 plots') });
  const botoes = parcelas.map(p => {
    const b = h('button', { type: 'button', class: `parcela hab-${p.hab}${p.d === 0 ? ' trilha' : ''}`, 'aria-pressed': 'false',
      onclick: () => {
        if (def.manual === false) return;
        if (sel.has(p.i)) sel.delete(p.i); else if (sel.size < n) sel.add(p.i); else { anunciar(L(`Você já escolheu ${n} parcelas.`, `You already picked ${n} plots.`)); return; }
        metodo = 'escolha'; contadas = new Set(); pintar();
      } });
    grade.append(b);
    return b;
  });
  const legenda = h('div', { class: 'reserva-legenda', 'aria-hidden': 'true' },
    ['bosque', 'campo', 'lago'].map(hb => h('span', { class: `leg hab-${hb}` }, NOME_HAB[hb]())),
    h('span', { class: 'leg trilha-leg' }, L('trilha', 'trail')));
  const info = h('div', { class: 'amostra-info', 'aria-live': 'polite' });
  const botoesMetodo = h('div', { class: 'acoes esq metodos' });
  const contar = h('button', { class: 'btn primario contar', type: 'button', onclick: () => {
    if (sel.size < n) { anunciar(L(`Escolha ${n} parcelas antes de contar (faltam ${n - sel.size}).`, `Pick ${n} plots before counting (${n - sel.size} to go).`)); return; }
    contadas = new Set(sel);
    const est = M.estimar(parcelas, [...contadas]);
    historico.push({ metodo, n, est });
    pintar();
    anunciar(L(`Média da amostra: ${f(est)} aves por parcela.`, `Sample mean: ${f(est)} birds per plot.`));
    checar();
  } }, L('Contar as aves das parcelas escolhidas', 'Count the birds in the chosen plots'));
  const revelar = h('button', { class: 'btn alt censo', type: 'button', onclick: () => {
    revelada = true; pintar();
    anunciar(L(`Censo: a média real da reserva é ${f(real)} aves por parcela.`, `Census: the reserve's true mean is ${f(real)} birds per plot.`));
    checar();
  } }, L('Fazer o censo (contar todas)', 'Run the census (count them all)'));
  const seletorN = ns.length > 1 ? h('div', { class: 'seletor-n', role: 'group', 'aria-label': L('Tamanho da amostra', 'Sample size') },
    h('span', {}, L('Tamanho da amostra:', 'Sample size:')),
    ns.map(k => h('button', { type: 'button', class: 'chip', 'aria-pressed': String(k === n), onclick: e => {
      n = k; sel = new Set(); contadas = new Set(); metodo = null;
      seletorN.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c === e.currentTarget)));
      montarMetodos(); pintar();
    } }, `n = ${k}`))) : null;

  function montarMetodos() {
    limpar(botoesMetodo).append(...(def.metodos || ['aleatoria', 'conveniencia']).map(m => h('button', { class: `btn alt mini metodo-${m}`, type: 'button', onclick: () => {
      sel = new Set(M.amostrar(m, parcelas, n, r)); metodo = m; contadas = new Set(); pintar();
      anunciar(L(`${METODOS[m].nome()}: ${n} parcelas marcadas no mapa.`, `${METODOS[m].nome()}: ${n} plots marked on the map.`));
    } }, METODOS[m].botao(n))));
  }

  // Repetir o plano: a distribuição das estimativas
  const VEZES = def.vezes || 200;
  const blocoRep = def.repetir ? h('div', { class: 'repetir' }) : null;
  const graficoRep = h('div', { class: 'grafico-rep' });
  function desenharRep() {
    const linhas = [...repeticoes.entries()];
    const W = 640, LIN = 64, H = 40 + Math.max(1, linhas.length) * LIN + 46;
    const min = 0, max = Math.max(16, ...linhas.flatMap(([, v]) => v)) ;
    const X = escala(min, max, 150, W - 20);
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', role: 'img', 'aria-label': L('Estimativas de cada plano repetido', 'Estimates from each repeated plan') });
    linhas.forEach(([chave, v], k) => {
      const [m, nn] = chave.split(':');
      const y0 = 30 + k * LIN + LIN / 2;
      svg.append(s('text', { x: 8, y: y0 - 4, class: 'g-rot-esq' }, METODOS[m].nome().split(' (')[0]), s('text', { x: 8, y: y0 + 13, class: 'g-num-esq' }, `n = ${nn}`));
      // pontos empilhados por faixa de 0,25 para não sobrepor
      const cont = new Map();
      v.forEach(e => { const bin = Math.round(e * 4) / 4; cont.set(bin, (cont.get(bin) || 0) + 1); });
      const passoY = Math.min(3.2, 40 / Math.max(...cont.values()));
      const pilhas = new Map();
      v.forEach(e => {
        const bin = Math.round(e * 4) / 4, c = pilhas.get(bin) || 0; pilhas.set(bin, c + 1);
        svg.append(forma(METODOS[m].forma, X(bin), y0 + 18 - c * passoY, 2.6, METODOS[m].cor, { opacity: 0.75 }));
      });
      if (Math.max(...cont.values()) > 12 && cont.size === 1) svg.append(s('text', { x: X([...cont.keys()][0]) + 8, y: y0 - 6, class: 'g-num-esq' }, L(`${v.length} vezes o mesmo valor`, `the same value ${v.length} times`)));
      svg.append(s('line', { x1: X(M.media(v)), x2: X(M.media(v)), y1: y0 - 22, y2: y0 + 24, stroke: METODOS[m].cor, 'stroke-width': 2.5 }));
    });
    const yb = H - 46;
    eixoX(svg, X, min, max, yb, L('média de aves por parcela na amostra', 'mean birds per plot in the sample'), W + 150);
    svg.append(s('line', { x1: X(real), x2: X(real), y1: 16, y2: yb, stroke: COR.grafite, 'stroke-width': 1.5, 'stroke-dasharray': '5 4' }),
      s('text', { x: X(real) + 4, y: 14, class: 'g-rot-esq' }, L(`média real = ${f(real)}`, `true mean = ${f(real)}`)));
    const tab = h('table', { class: 'tab-dados tab-mini' },
      h('caption', {}, L(`Resumo de ${VEZES} repetições de cada plano`, `Summary of ${VEZES} repetitions of each plan`)),
      h('thead', {}, h('tr', {}, [L('Plano', 'Plan'), 'n', L('Média das estimativas', 'Mean of estimates'), L('Erro médio (viés)', 'Average error (bias)'), L('Desvio padrão', 'Std. deviation')].map(c => h('th', { scope: 'col' }, c)))),
      h('tbody', {}, linhas.map(([chave, v]) => { const [m, nn] = chave.split(':'); return h('tr', {}, h('td', {}, METODOS[m].nome()), h('td', { class: 'num' }, nn), h('td', { class: 'num' }, f(M.media(v))), h('td', { class: 'num' }, f(M.media(v) - real)), h('td', { class: 'num' }, f(M.dp(v)))); })));
    limpar(graficoRep).append(linhas.length ? svg : h('p', { class: 'small' }, L('Nenhum plano repetido ainda.', 'No plan repeated yet.')), linhas.length ? h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Resumo das repetições', 'Repetition summary') }, tab) : null);
  }
  if (blocoRep) {
    const bts = h('div', { class: 'acoes esq' });
    const montarBts = () => limpar(bts).append(...def.repetir.map(m => h('button', { class: `btn alt mini metodo-${m}`, type: 'button', onclick: () => {
      repeticoes.set(`${m}:${n}`, M.repetir(m, parcelas, n, VEZES, 1000 + n * 7 + m.length));
      desenharRep();
      const v = repeticoes.get(`${m}:${n}`);
      anunciar(L(`${METODOS[m].nome()} com n = ${n}, repetida ${VEZES} vezes: as estimativas ficaram em média em ${f(M.media(v))}, com desvio padrão ${f(M.dp(v))}. A média real é ${f(real)}.`,
        `${METODOS[m].nome()} with n = ${n}, repeated ${VEZES} times: estimates averaged ${f(M.media(v))}, with standard deviation ${f(M.dp(v))}. The true mean is ${f(real)}.`));
      checar();
    } }, L(`Repetir “${METODOS[m].nome().split(' (')[0]}” ${VEZES} vezes`, `Repeat “${METODOS[m].nome().split(' (')[0]}” ${VEZES} times`))));
    montarBts();
    blocoRep.append(h('h4', {}, L('Repetir o plano muitas vezes', 'Repeat the plan many times')),
      h('p', { class: 'small' }, L('Uma amostra só pode ter sorte ou azar. Repetindo o mesmo plano, dá para ver para onde ele puxa (viés) e o quanto espalha (variação). Cada marca é a média de uma amostra; a linha cheia é a média dessas médias.', 'A single sample can be lucky or unlucky. Repeating the same plan shows where it pulls (bias) and how much it spreads (variation). Each mark is one sample\'s mean; the solid line is the mean of those means.')),
      bts, graficoRep);
    blocoRep._montar = montarBts;
    desenharRep();
  }

  function checar() {
    let ok = false;
    if (meta.tipo === 'revelar') ok = revelada && historico.some(x => !meta.metodos || meta.metodos.includes(x.metodo));
    else if (meta.tipo === 'amostras') ok = meta.metodos.every(m => historico.some(x => x.metodo === m));
    else if (meta.tipo === 'repetir') ok = meta.planos.every(p => repeticoes.has(p));
    if (ok && !feita) { feita = true; ctx.aoMeta(); }
  }

  function pintar() {
    botoes.forEach((b, k) => {
      const p = parcelas[k], escolhida = sel.has(k), contada = contadas.has(k);
      b.setAttribute('aria-pressed', String(escolhida));
      b.classList.toggle('escolhida', escolhida);
      b.classList.toggle('contada', contada || revelada);
      b.textContent = contada || revelada ? String(p.aves) : '';
      b.setAttribute('aria-label', L(`Parcela linha ${p.linha + 1}, coluna ${p.col + 1}, ${NOME_HAB[p.hab]()}${p.d === 0 ? ', na trilha' : ''}${contada || revelada ? `: ${p.aves} aves` : ''}`,
        `Plot row ${p.linha + 1}, column ${p.col + 1}, ${NOME_HAB[p.hab]()}${p.d === 0 ? ', on the trail' : ''}${contada || revelada ? `: ${p.aves} birds` : ''}`));
      if (metodo && escolhida) b.dataset.metodo = metodo; else delete b.dataset.metodo;
    });
    const ult = historico[historico.length - 1];
    const linhas = [
      [L('Parcelas escolhidas', 'Plots chosen'), `${sel.size} / ${n}`],
      [L('Plano', 'Plan'), metodo ? METODOS[metodo].nome() : '—'],
      [L('Média da amostra', 'Sample mean'), contadas.size ? f(M.estimar(parcelas, [...contadas])) : '—', 'destaque'],
      [L('Média real (censo)', 'True mean (census)'), revelada ? f(real) : L('? (só com o censo)', '? (census only)')],
    ];
    if (revelada && ult) linhas.push([L('Erro da última amostra', 'Error of last sample'), `${ult.est - real >= 0 ? '+' : ''}${f(ult.est - real)}`]);
    limpar(info).append(painelStats(linhas),
      historico.length ? h('details', { class: 'historico' }, h('summary', {}, L(`Amostras contadas (${historico.length})`, `Samples counted (${historico.length})`)),
        h('ol', {}, historico.map(x => h('li', {}, `${METODOS[x.metodo].nome()}, n = ${x.n}: ${f(x.est)}`)))) : null);
  }
  montarMetodos();
  pintar();
  const mapa = h('div', { class: 'mapa-reserva' },
    h('div', { class: 'reserva-moldura' }, h('span', { class: 'rosa', 'aria-hidden': 'true' }, 'N ↑'), grade, legenda),
    h('div', { class: 'reserva-lado' }, seletorN, ...(def.repetir && def.manual === false ? [h('p', { class: 'small' }, L('Neste exercício a simulação faz as coletas por você: cada repetição sorteia (ou escolhe pela trilha) um novo conjunto de parcelas deste mapa.', 'In this exercise the simulation does the collecting for you: each repetition draws (or picks by the trail) a new set of plots from this map.'))]
        : [def.manual === false ? null : h('p', { class: 'small' }, L(`Toque nas parcelas para escolher ${n} à mão, ou use um plano:`, `Tap plots to pick ${n} by hand, or use a plan:`)), botoesMetodo,
          h('div', { class: 'acoes esq' }, contar, def.censo === false ? null : revelar), info])));
  return {
    el: h('div', { class: 'bancada-amostragem' }, seloSim(), mapa, blocoRep),
    pronta: () => feita,
  };
}

// =====================================================================
// 4. Distribuição: pontos arrastáveis num gráfico de pontos, com média e mediana ao vivo
// =====================================================================
function distribuicao(def, ctx) {
  const vals = [...def.valores];
  const { min, max } = def, passo = def.passo || 1;
  const mostrar = new Set(def.mostrar || ['media', 'mediana']);
  const conds = def.meta?.condicoes || [];
  let feita = !conds.length, sel = null;
  const W = 640, H = 230, BASE = 170;
  const X = escala(min, max, 30, W - 30);
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico distribuicao' });
  const camada = s('g');
  const marcadores = s('g', { 'aria-hidden': 'true' });
  const fundo = s('g', { 'aria-hidden': 'true' });
  eixoX(fundo, X, min, max, BASE + 8, def.eixo, W);
  svg.append(fundo, marcadores, camada);
  const painel = h('div', { class: 'dist-painel', 'aria-live': 'polite' });
  const metas = h('div', { class: 'dist-metas' });
  const unid = def.unidade ? ` ${tx(def.unidade)}` : '';

  const pontos = vals.map((v, i) => {
    const g = s('g', { class: 'ponto', tabindex: def.editavel === false ? null : '0', role: def.editavel === false ? null : 'slider', 'aria-valuemin': min, 'aria-valuemax': max });
    // área de toque de 28 px (WCAG 2.5.8) em volta do ponto visível
    g.append(s('circle', { r: 15, class: 'ponto-alvo', fill: 'transparent' }), s('circle', { r: 9, class: 'ponto-c' }));
    if (def.editavel !== false) {
      g.addEventListener('keydown', e => {
        const k = { ArrowRight: passo, ArrowUp: passo, ArrowLeft: -passo, ArrowDown: -passo, PageUp: 5 * passo, PageDown: -5 * passo }[e.key];
        if (k != null) { e.preventDefault(); mover(i, vals[i] + k); }
        else if (e.key === 'Home') { e.preventDefault(); mover(i, min); }
        else if (e.key === 'End') { e.preventDefault(); mover(i, max); }
      });
      g.addEventListener('pointerdown', e => {
        e.preventDefault(); g.focus(); sel = i; g.setPointerCapture?.(e.pointerId);
      });
      g.addEventListener('pointermove', e => {
        if (sel !== i) return;
        const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
        const loc = pt.matrixTransform(svg.getScreenCTM().inverse());
        mover(i, min + (loc.x - 30) * (max - min) / (W - 60), true);
      });
      const soltar = () => { if (sel === i) { sel = null; anunciarStats(); } };
      g.addEventListener('pointerup', soltar); g.addEventListener('pointercancel', soltar);
    }
    camada.append(g);
    return g;
  });

  function mover(i, v, silencioso) {
    v = Math.min(max, Math.max(min, Math.round(v / passo) * passo));
    if (v === vals[i]) return;
    vals[i] = Math.round(v * 1000) / 1000;
    desenhar();
    if (!silencioso) anunciarStats(i);
  }
  let tAnuncio = null;
  function anunciarStats(i) {
    clearTimeout(tAnuncio);
    tAnuncio = setTimeout(() => {
      const r = M.resumo(vals);
      anunciar(`${i != null ? L(`Ponto ${i + 1}: ${f(vals[i])}${unid}. `, `Point ${i + 1}: ${f(vals[i])}${unid}. `) : ''}${L('Média', 'Mean')} ${f(r.media)}, ${L('mediana', 'median')} ${f(r.mediana)}.`);
    }, 250);
  }

  function desenhar() {
    // empilha pontos de mesmo valor
    const pilhas = new Map();
    pontos.forEach((g, i) => {
      const v = vals[i], c = pilhas.get(v) || 0; pilhas.set(v, c + 1);
      g.setAttribute('transform', `translate(${X(v)} ${BASE - 10 - c * 19})`);
      g.setAttribute('aria-valuenow', v);
      g.setAttribute('aria-valuetext', `${f(v)}${unid}`);
      g.setAttribute('aria-label', L(`Ponto ${i + 1}`, `Point ${i + 1}`));
    });
    const r = M.resumo(vals);
    limpar(marcadores);
    if (mostrar.has('boxplot')) {
      const y = 28;
      const c = M.cercas(vals);
      const dentro = vals.filter(v => v >= c.baixa && v <= c.alta);
      marcadores.append(
        s('line', { x1: X(Math.min(...dentro)), x2: X(r.q1), y1: y, y2: y, stroke: COR.grafite, 'stroke-width': 1.5 }),
        s('line', { x1: X(r.q3), x2: X(Math.max(...dentro)), y1: y, y2: y, stroke: COR.grafite, 'stroke-width': 1.5 }),
        s('rect', { x: X(r.q1), y: y - 12, width: Math.max(1, X(r.q3) - X(r.q1)), height: 24, fill: '#DCE6EE', stroke: COR.grafite, 'stroke-width': 1.5 }),
        s('line', { x1: X(r.mediana), x2: X(r.mediana), y1: y - 12, y2: y + 12, stroke: COR.ardosia, 'stroke-width': 3 }));
      vals.filter(v => v < c.baixa || v > c.alta).forEach(v => marcadores.append(s('circle', { cx: X(v), cy: y, r: 4, fill: 'none', stroke: COR.ocre, 'stroke-width': 2 })));
    }
    if (mostrar.has('mediana')) marcadores.append(
      s('line', { x1: X(r.mediana), x2: X(r.mediana), y1: 48, y2: BASE + 8, stroke: COR.ardosia, 'stroke-width': 2.5, 'stroke-dasharray': '6 4' }),
      s('text', { x: X(r.mediana), y: 60, 'text-anchor': r.mediana > r.media ? 'start' : 'end', dx: r.mediana > r.media ? 6 : -6, class: 'g-mediana' }, `${L('mediana', 'median')} ${f(r.mediana)}`));
    if (mostrar.has('media')) marcadores.append(
      s('path', { d: `M${X(r.media)} ${BASE + 10}l-8 14h16z`, fill: COR.ocre }),
      s('text', { x: X(r.media), y: 82, 'text-anchor': r.mediana > r.media ? 'end' : 'start', dx: r.mediana > r.media ? -6 : 6, class: 'g-media' }, `${L('média', 'mean')} ${f(r.media)}`),
      s('line', { x1: X(r.media), x2: X(r.media), y1: 70, y2: BASE + 8, stroke: COR.ocre, 'stroke-width': 1.5 }));
    if (mostrar.has('dp')) marcadores.append(s('line', { x1: X(r.media - r.dp), x2: X(r.media + r.dp), y1: BASE + 30, y2: BASE + 30, stroke: COR.ocre, 'stroke-width': 3, opacity: 0.6 }));
    const lista = [];
    if (mostrar.has('media')) lista.push([L('Média', 'Mean'), f(r.media) + unid, 'stat-media']);
    if (mostrar.has('mediana')) lista.push([L('Mediana', 'Median'), f(r.mediana) + unid, 'stat-mediana']);
    if (mostrar.has('moda')) { const m = M.moda(vals); lista.push([L('Moda', 'Mode'), m.length ? m.map(x => f(x)).join(' e ') : L('nenhuma', 'none')]); }
    if (mostrar.has('amplitude')) lista.push([L('Amplitude', 'Range'), f(r.amplitude)]);
    if (mostrar.has('iqr') || mostrar.has('boxplot')) lista.push(['Q1 · Q3', `${f(r.q1)} · ${f(r.q3)}`], ['IQR', f(r.iqr)]);
    if (mostrar.has('dp')) lista.push([L('Desvio padrão', 'Std. deviation'), f(r.dp)]);
    limpar(painel).append(painelStats(lista), h('p', { class: 'visualmente-oculto' }, L('Valores: ', 'Values: '), [...vals].sort((a, b) => a - b).map(v => f(v)).join('; ')));
    if (conds.length) limpar(metas).append(h('p', { class: 'metas-tit' }, L('Meta da bancada', 'Bench goal')), blocoMeta(conds, r));
    if (!feita && conds.length && M.cumpreTodas(r, conds)) { feita = true; ctx.aoMeta(); }
  }
  desenhar();
  return {
    el: h('div', { class: 'bancada-distribuicao' },
      def.editavel === false ? null : h('p', { class: 'small dica-teclado' }, L('Arraste os pontos, ou use Tab para escolher um ponto e as setas para mover.', 'Drag the points, or use Tab to pick a point and the arrow keys to move it.')),
      h('div', { class: 'grafico-moldura' }, svg), painel, metas),
    pronta: () => feita, resumo: () => M.resumo(vals),
  };
}

// =====================================================================
// 5. Boxplot à mão: a pessoa calcula Q1, mediana e Q3 e a caixa aparece com os valores dela
// =====================================================================
function boxplot(def, ctx) {
  const vals = [...def.valores].sort((a, b) => a - b);
  const q = M.quartis(vals);
  const { min, max } = def;
  let feita = false;
  const W = 640, H = 200;
  const X = escala(min, max, 30, W - 30);
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', 'aria-hidden': 'true' });
  const camadaBox = s('g');
  const fundo = s('g');
  eixoX(fundo, X, min, max, 150, def.eixo, W);
  const pilhas = new Map();
  vals.forEach(v => { const c = pilhas.get(v) || 0; pilhas.set(v, c + 1); fundo.append(s('circle', { cx: X(v), cy: 138 - c * 13, r: 6, fill: COR.verde, opacity: 0.85 })); });
  svg.append(fundo, camadaBox);
  const campos = ['q1', 'q2', 'q3'].map(k => {
    const inp = h('input', { id: `bx-${k}-${++serial}`, type: 'text', inputmode: 'decimal', autocomplete: 'off', class: 'campo-num' });
    return { k, inp, rot: { q1: 'Q1', q2: L('Mediana', 'Median'), q3: 'Q3' }[k] };
  });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  function desenharCaixa(a, m, b, certa) {
    limpar(camadaBox);
    if ([a, m, b].some(v => v == null)) return;
    const y = 40;
    camadaBox.append(s('rect', { x: X(Math.min(a, b)), y: y - 16, width: Math.abs(X(b) - X(a)), height: 32, fill: certa ? '#DCE6EE' : 'rgba(183,122,64,.18)', stroke: certa ? COR.grafite : COR.ocre, 'stroke-width': 1.6, 'stroke-dasharray': certa ? '' : '5 4' }),
      s('line', { x1: X(m), x2: X(m), y1: y - 16, y2: y + 16, stroke: certa ? COR.ardosia : COR.ocre, 'stroke-width': 3 }));
    if (certa) {
      const c = M.cercas(vals), dentro = vals.filter(v => v >= c.baixa && v <= c.alta);
      camadaBox.append(s('line', { x1: X(Math.min(...dentro)), x2: X(a), y1: y, y2: y, stroke: COR.grafite, 'stroke-width': 1.5 }),
        s('line', { x1: X(b), x2: X(Math.max(...dentro)), y1: y, y2: y, stroke: COR.grafite, 'stroke-width': 1.5 }),
        s('line', { x1: X(Math.min(...dentro)), x2: X(Math.min(...dentro)), y1: y - 8, y2: y + 8, stroke: COR.grafite, 'stroke-width': 1.5 }),
        s('line', { x1: X(Math.max(...dentro)), x2: X(Math.max(...dentro)), y1: y - 8, y2: y + 8, stroke: COR.grafite, 'stroke-width': 1.5 }));
      vals.filter(v => v < c.baixa || v > c.alta).forEach(v => camadaBox.append(s('circle', { cx: X(v), cy: y, r: 5, fill: 'none', stroke: COR.ocre, 'stroke-width': 2.2 })));
    }
  }
  const conferir = h('button', { class: 'btn alt', type: 'button', onclick: () => {
    const lidos = campos.map(c => M.lerNumero(c.inp.value));
    if (lidos.some(v => v == null)) { limpar(ret).append(h('p', {}, t('numeroInvalido'))); return; }
    const certos = campos.map((c, k) => Math.abs(lidos[k] - q[c.k]) < 0.01);
    campos.forEach((c, k) => { c.inp.setAttribute('aria-invalid', String(!certos[k])); c.inp.classList.toggle('certo', certos[k]); });
    const tudo = certos.every(Boolean);
    desenharCaixa(lidos[0], lidos[1], lidos[2], tudo);
    if (tudo) {
      const c = M.cercas(vals), fora = M.atipicos(vals);
      limpar(ret).append(h('p', { class: 'ok' }, L(`Caixa certa: Q1 = ${f(q.q1)}, mediana = ${f(q.q2)}, Q3 = ${f(q.q3)}. IQR = ${f(q.q3 - q.q1)}. Cercas: ${f(c.baixa)} e ${f(c.alta)}. ${fora.length ? `Ponto atípico: ${fora.map(v => f(v)).join(', ')}.` : 'Nenhum ponto atípico.'}`,
        `Box correct: Q1 = ${f(q.q1)}, median = ${f(q.q2)}, Q3 = ${f(q.q3)}. IQR = ${f(q.q3 - q.q1)}. Fences: ${f(c.baixa)} and ${f(c.alta)}. ${fora.length ? `Outlier: ${fora.map(v => f(v)).join(', ')}.` : 'No outliers.'}`)));
      if (!feita) { feita = true; ctx.aoMeta(); }
    } else {
      const errados = campos.filter((c, k) => !certos[k]).map(c => c.rot).join(', ');
      limpar(ret).append(h('p', {}, L(`Confira: ${errados}. Lembre: a mediana divide a lista ordenada ao meio; Q1 é a mediana da metade de baixo e Q3, a da metade de cima.`, `Check: ${errados}. Remember: the median splits the sorted list in half; Q1 is the median of the lower half and Q3 that of the upper half.`)));
      ctx.aoErro?.('boxplot');
    }
  } }, L('Desenhar a caixa', 'Draw the box'));
  return {
    el: h('div', { class: 'bancada-boxplot' },
      h('p', { class: 'lista-ordenada' }, h('span', { class: 'rot' }, L(`Os ${vals.length} valores, em ordem: `, `The ${vals.length} values, in order: `)), vals.map(v => f(v)).join(' · ')),
      h('div', { class: 'grafico-moldura' }, svg),
      h('div', { class: 'campos-box' }, campos.map(c => h('p', { class: 'campo' }, h('label', { for: c.inp.id }, c.rot), c.inp))),
      h('div', { class: 'acoes esq' }, conferir), ret),
    pronta: () => feita,
  };
}

// =====================================================================
// 6. Comparar distribuições (pontos + caixa + resumo), só leitura
// =====================================================================
function comparar(def) {
  const W = 640, LIN = 92, H = 24 + def.grupos.length * LIN + 40;
  const todos = def.grupos.flatMap(g => g.valores);
  const min = def.min ?? Math.min(...todos), max = def.max ?? Math.max(...todos);
  const X = escala(min, max, 130, W - 20);
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico', 'aria-hidden': 'true' });
  const cores = [COR.verde, COR.ardosia, COR.ocre];
  def.grupos.forEach((g, k) => {
    const y0 = 20 + k * LIN, r = M.resumo(g.valores), c = M.cercas(g.valores);
    svg.append(s('text', { x: 6, y: y0 + 40, class: 'g-rot-esq' }, tx(g.rotulo)));
    const pilhas = new Map();
    g.valores.forEach(v => { const n = pilhas.get(v) || 0; pilhas.set(v, n + 1); svg.append(s('circle', { cx: X(v), cy: y0 + 36 - n * 9, r: 4, fill: cores[k % 3], opacity: 0.85 })); });
    const dentro = g.valores.filter(v => v >= c.baixa && v <= c.alta), yb = y0 + 62;
    svg.append(s('line', { x1: X(Math.min(...dentro)), x2: X(Math.max(...dentro)), y1: yb, y2: yb, stroke: COR.grafite, 'stroke-width': 1.4 }),
      s('rect', { x: X(r.q1), y: yb - 10, width: Math.max(1, X(r.q3) - X(r.q1)), height: 20, fill: '#F7F4EA', stroke: COR.grafite, 'stroke-width': 1.4 }),
      s('line', { x1: X(r.mediana), x2: X(r.mediana), y1: yb - 10, y2: yb + 10, stroke: cores[k % 3], 'stroke-width': 3 }));
    g.valores.filter(v => v < c.baixa || v > c.alta).forEach(v => svg.append(s('circle', { cx: X(v), cy: yb, r: 4, fill: 'none', stroke: COR.ocre, 'stroke-width': 2 })));
  });
  eixoX(svg, X, min, max, H - 36, def.eixo, W + 130);
  const campos = def.campos || ['media', 'mediana', 'dp', 'iqr', 'amplitude'];
  const tab = h('table', { class: 'tab-dados tab-mini' },
    h('caption', {}, L('Resumo de cada grupo', 'Summary of each group')),
    h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, L('Grupo', 'Group')), h('th', { scope: 'col' }, 'n'), campos.map(k => h('th', { scope: 'col' }, nomeStat(k))))),
    h('tbody', {}, def.grupos.map(g => { const r = M.resumo(g.valores); return h('tr', {}, h('th', { scope: 'row' }, tx(g.rotulo)), h('td', { class: 'num' }, r.n), campos.map(k => h('td', { class: 'num' }, f(r[k])))); })));
  return {
    el: h('div', { class: 'bancada-comparar' }, def.simulacao === false ? null : seloSim(), h('div', { class: 'grafico-moldura' }, svg),
      h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Resumo dos grupos', 'Group summary') }, tab),
      h('details', { class: 'valores-brutos' }, h('summary', {}, L('Ver os valores', 'See the values')), def.grupos.map(g => h('p', {}, h('b', {}, tx(g.rotulo), ': '), [...g.valores].sort((a, b) => a - b).map(v => f(v)).join(' · '))))),
    pronta: () => true,
  };
}

// =====================================================================
// Dispersão (base para as bancadas de correlação)
// =====================================================================
export function dispersao({ pts, xr, yr, eixoX: ex, eixoY: ey, W = 560, H = 380 }) {
  const X = escala(xr[0], xr[1], 60, W - 16), Y = escala(yr[0], yr[1], H - 50, 14);
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'grafico dispersao' });
  const fundo = s('g', { 'aria-hidden': 'true' });
  eixoX(fundo, X, xr[0], xr[1], H - 44, ex, W + 44);
  eixoY(fundo, Y, yr[0], yr[1], 54, ey, 14, H - 50);
  svg.append(fundo);
  return { svg, X, Y, W, H, pts };
}

// =====================================================================
// 7. Adivinhe a correlação
// =====================================================================
function correlacao(def, ctx) {
  const rodadas = def.rodadas;
  const precisa = def.meta?.acertos ?? 3, tol = def.tol ?? 0.2;
  let k = 0, acertos = 0, feita = false, conferida = false;
  const area = h('div', { class: 'grafico-moldura' });
  const slider = h('input', { type: 'range', min: '-1', max: '1', step: '0.05', value: '0', id: `cr${++serial}`, 'aria-describedby': `cr${serial}-v` });
  const saida = h('output', { id: `cr${serial}-v`, for: slider.id, class: 'chute' }, '0');
  slider.addEventListener('input', () => { saida.textContent = f(Number(slider.value), 2); });
  const placar = h('p', { class: 'placar', 'aria-live': 'polite' });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  const historico = h('ol', { class: 'hist-correl' });
  let atual = null;
  const botao = h('button', { class: 'btn primario', type: 'button' }, t('conferir'));
  function nova() {
    const rd = rodadas[k % rodadas.length];
    atual = M.nuvem(rd.alvo, rd.n || 40, rd.semente);
    const xs = atual.pts.map(p => p.x), ys = atual.pts.map(p => p.y);
    const pad = 5;
    const d = dispersao({ pts: atual.pts, xr: [Math.floor(Math.min(...xs) - pad), Math.ceil(Math.max(...xs) + pad)], yr: [Math.floor(Math.min(...ys) - pad), Math.ceil(Math.max(...ys) + pad)], eixoX: def.eixoX, eixoY: def.eixoY });
    d.svg.setAttribute('role', 'img');
    d.svg.setAttribute('aria-label', L(`Nuvem ${k + 1}: ${atual.pts.length} pontos. Descrição em texto: ${descreverNuvem(atual.r)}`, `Cloud ${k + 1}: ${atual.pts.length} points. Text description: ${descreverNuvem(atual.r)}`));
    atual.pts.forEach(p => d.svg.append(s('circle', { cx: d.X(p.x), cy: d.Y(p.y), r: 4.5, fill: COR.verde, opacity: 0.8 })));
    atual.d = d;
    limpar(area).append(d.svg);
    slider.value = '0'; saida.textContent = '0'; conferida = false; slider.disabled = false;
    botao.textContent = t('conferir');
    limpar(ret);
    pintarPlacar();
  }
  function pintarPlacar() { placar.textContent = L(`Nuvem ${k + 1} · acertos (erro até ${f(tol, 2)}): ${acertos} de ${precisa}`, `Cloud ${k + 1} · hits (error up to ${f(tol, 2)}): ${acertos} of ${precisa}`); }
  botao.addEventListener('click', () => {
    if (conferida) { k++; nova(); slider.focus(); return; }
    const chute = Number(slider.value), erro = Math.abs(chute - atual.r);
    const ok = erro <= tol + 1e-9;
    if (ok) acertos++;
    conferida = true; slider.disabled = true;
    const { a, b } = tendencia(atual.pts.map(p => p.x), atual.pts.map(p => p.y));
    const x0 = Math.min(...atual.pts.map(p => p.x)), x1 = Math.max(...atual.pts.map(p => p.x));
    atual.d.svg.append(s('line', { x1: atual.d.X(x0), x2: atual.d.X(x1), y1: atual.d.Y(a + b * x0), y2: atual.d.Y(a + b * x1), stroke: COR.ocre, 'stroke-width': 2.5, 'stroke-dasharray': '7 5' }));
    historico.append(h('li', {}, L(`Você: ${f(chute, 2)} · r real: ${f(atual.r, 2)} · erro ${f(erro, 2)}`, `You: ${f(chute, 2)} · actual r: ${f(atual.r, 2)} · error ${f(erro, 2)}`), ok ? ' ✓' : ''));
    limpar(ret).append(h('p', { class: ok ? 'ok' : '' }, ok ? L(`Boa! O r desta nuvem é ${f(atual.r, 2)}; você errou por ${f(erro, 2)}.`, `Nice! This cloud's r is ${f(atual.r, 2)}; you were off by ${f(erro, 2)}.`)
      : L(`O r desta nuvem é ${f(atual.r, 2)}; você errou por ${f(erro, 2)}. ${chute * atual.r < 0 ? 'Repare na direção: subindo para a direita é positivo, descendo é negativo.' : Math.abs(chute) < Math.abs(atual.r) ? 'A relação era mais forte do que pareceu: os pontos ficam perto de uma reta.' : 'A relação era mais fraca do que pareceu: os pontos se espalham bastante em volta da reta.'}`,
        `This cloud's r is ${f(atual.r, 2)}; you were off by ${f(erro, 2)}. ${chute * atual.r < 0 ? 'Check the direction: rising to the right is positive, falling is negative.' : Math.abs(chute) < Math.abs(atual.r) ? 'The relationship was stronger than it looked: the points sit close to a line.' : 'The relationship was weaker than it looked: the points spread widely around the line.'}`)));
    pintarPlacar();
    botao.textContent = L('Próxima nuvem', 'Next cloud');
    if (acertos >= precisa && !feita) { feita = true; ctx.aoMeta(); }
    else if (!ok) ctx.aoErro?.('correlacao');
  });
  nova();
  return {
    el: h('div', { class: 'bancada-correlacao' }, seloSim(), area,
      h('div', { class: 'chute-linha' }, h('label', { for: slider.id }, L('Seu palpite para r:', 'Your guess for r:')), h('span', { class: 'extremo', 'aria-hidden': 'true' }, '−1'), slider, h('span', { class: 'extremo', 'aria-hidden': 'true' }, '+1'), saida),
      h('div', { class: 'acoes esq' }, botao), placar, ret, historico),
    pronta: () => feita,
  };
}
function descreverNuvem(r) {
  const a = Math.abs(r);
  const forca = a > 0.8 ? L('muito alinhada', 'tightly aligned') : a > 0.5 ? L('com tendência clara', 'with a clear trend') : a > 0.2 ? L('com tendência fraca', 'with a weak trend') : L('sem tendência visível', 'with no visible trend');
  const dir = a <= 0.2 ? '' : r > 0 ? L(', subindo para a direita', ', rising to the right') : L(', descendo para a direita', ', falling to the right');
  return `${forca}${dir}.`;
}

// =====================================================================
// 8. Arrastar um ponto: um único ponto pode mudar r (e o ρ de Spearman resiste mais)
// =====================================================================
function arrastar(def, ctx) {
  const pts = def.pontos.map(([x, y]) => ({ x, y }));
  const iM = def.movel ?? pts.length - 1;
  const conds = def.meta?.condicoes || [];
  const mostrar = new Set(def.mostrar || ['r', 'tendencia']);
  let feita = !conds.length;
  const d = dispersao({ pts, xr: def.xr, yr: def.yr, eixoX: def.eixoX, eixoY: def.eixoY });
  const camada = s('g', { 'aria-hidden': 'true' }), linhaT = s('line', { stroke: COR.ocre, 'stroke-width': 2.5, 'stroke-dasharray': '7 5' });
  d.svg.append(linhaT, camada);
  const passo = def.passo || 1;
  const movel = s('g', { class: 'ponto movel', tabindex: '0', role: 'application', 'aria-roledescription': L('ponto arrastável', 'draggable point') });
  movel.append(s('circle', { r: 15, class: 'ponto-alvo', fill: 'transparent' }), s('circle', { r: 11, class: 'halo' }), s('circle', { r: 7, class: 'ponto-c' }));
  d.svg.append(movel);
  const painel = h('div', { class: 'dist-painel', 'aria-live': 'polite' }), metas = h('div', { class: 'dist-metas' });
  let arrastando = false;
  const mover = (x, y, falar) => {
    const p = pts[iM];
    p.x = Math.min(def.xr[1], Math.max(def.xr[0], Math.round(x / passo) * passo));
    p.y = Math.min(def.yr[1], Math.max(def.yr[0], Math.round(y / passo) * passo));
    desenhar(falar);
  };
  movel.addEventListener('keydown', e => {
    const p = pts[iM], k = e.shiftKey ? 5 * passo : passo;
    const dx = { ArrowRight: k, ArrowLeft: -k }[e.key] || 0, dy = { ArrowUp: k, ArrowDown: -k }[e.key] || 0;
    if (dx || dy) { e.preventDefault(); mover(p.x + dx, p.y + dy, true); }
  });
  const loc = e => { const pt = d.svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; return pt.matrixTransform(d.svg.getScreenCTM().inverse()); };
  const invX = px => def.xr[0] + (px - 60) * (def.xr[1] - def.xr[0]) / (d.W - 76);
  const invY = py => def.yr[0] + (d.H - 50 - py) * (def.yr[1] - def.yr[0]) / (d.H - 64);
  movel.addEventListener('pointerdown', e => { e.preventDefault(); movel.focus(); arrastando = true; movel.setPointerCapture?.(e.pointerId); });
  movel.addEventListener('pointermove', e => { if (!arrastando) return; const l = loc(e); mover(invX(l.x), invY(l.y), false); });
  const soltar = () => { if (arrastando) { arrastando = false; desenhar(true); } };
  movel.addEventListener('pointerup', soltar); movel.addEventListener('pointercancel', soltar);

  function desenhar(falar) {
    const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
    const st = { r: M.pearson(xs, ys), rho: M.spearman(xs, ys) };
    limpar(camada);
    pts.forEach((p, i) => { if (i !== iM) camada.append(s('circle', { cx: d.X(p.x), cy: d.Y(p.y), r: 4.5, fill: COR.verde, opacity: 0.8 })); });
    const p = pts[iM];
    movel.setAttribute('transform', `translate(${d.X(p.x)} ${d.Y(p.y)})`);
    movel.setAttribute('aria-label', L(`Ponto destacado em x ${f(p.x)}, y ${f(p.y)}. Setas movem; Shift + setas move mais.`, `Highlighted point at x ${f(p.x)}, y ${f(p.y)}. Arrow keys move it; Shift + arrows move further.`));
    if (mostrar.has('tendencia')) {
      const { a, b } = tendencia(xs, ys);
      linhaT.setAttribute('x1', d.X(def.xr[0])); linhaT.setAttribute('x2', d.X(def.xr[1]));
      linhaT.setAttribute('y1', d.Y(a + b * def.xr[0])); linhaT.setAttribute('y2', d.Y(a + b * def.xr[1]));
    }
    const lista = [[L('Ponto destacado', 'Highlighted point'), `(${f(p.x)}; ${f(p.y)})`]];
    if (mostrar.has('r')) lista.push([nomeStat('r'), f(st.r, 2), 'destaque']);
    if (mostrar.has('rho')) lista.push([nomeStat('rho'), f(st.rho, 2)]);
    limpar(painel).append(painelStats(lista));
    if (falar) anunciar(`${L('Ponto em', 'Point at')} ${f(p.x)}; ${f(p.y)}. r = ${f(st.r, 2)}${mostrar.has('rho') ? `, ρ = ${f(st.rho, 2)}` : ''}.`);
    if (conds.length) limpar(metas).append(h('p', { class: 'metas-tit' }, L('Meta da bancada', 'Bench goal')), blocoMeta(conds, st));
    if (!feita && conds.length && M.cumpreTodas(st, conds)) { feita = true; ctx.aoMeta(); }
  }
  desenhar(false);
  return {
    el: h('div', { class: 'bancada-arrastar' }, seloSim(), h('p', { class: 'small dica-teclado' }, L('Arraste o ponto laranja, ou dê Tab até ele e use as setas.', 'Drag the orange point, or Tab to it and use the arrow keys.')),
      h('div', { class: 'grafico-moldura' }, d.svg), painel, metas),
    pronta: () => feita,
  };
}

// =====================================================================
// 9. Separar por grupos: a terceira variável escondida (confundimento)
// =====================================================================
function grupos(def, ctx) {
  const pts = def.pontos.map(([x, y, g]) => ({ x, y, g }));
  let separado = false, feita = false;
  const formas = ['circulo', 'triangulo', 'quadrado'], cores = [COR.ardosia, COR.ocre, COR.verde];
  const d = dispersao({ pts, xr: def.xr, yr: def.yr, eixoX: def.eixoX, eixoY: def.eixoY });
  d.svg.setAttribute('role', 'img');
  const camada = s('g');
  d.svg.append(camada);
  const painel = h('div', { class: 'dist-painel', 'aria-live': 'polite' });
  const botao = h('button', { class: 'btn alt', type: 'button', 'aria-pressed': 'false', onclick: () => {
    separado = !separado; botao.setAttribute('aria-pressed', String(separado)); desenhar();
    anunciar(separado ? descrever() : L('Todos os pontos juntos de novo.', 'All points together again.'));
    if (separado && !feita) { feita = true; ctx.aoMeta(); }
  } }, tx(def.botao) || L('Separar por grupo', 'Split by group'));
  const linhaReta = (xs, ys, cor, larg, tracejado) => {
    const { a, b } = tendencia(xs, ys), x0 = Math.min(...xs), x1 = Math.max(...xs);
    return s('line', { x1: d.X(x0), x2: d.X(x1), y1: d.Y(a + b * x0), y2: d.Y(a + b * x1), stroke: cor, 'stroke-width': larg, 'stroke-dasharray': tracejado ? '7 5' : null });
  };
  const rDe = l => M.pearson(l.map(p => p.x), l.map(p => p.y));
  function descrever() {
    return def.grupos.map((g, k) => { const l = pts.filter(p => p.g === k); return L(`${tx(g)}: ${l.length} pontos, r = ${f(rDe(l), 2)}`, `${tx(g)}: ${l.length} points, r = ${f(rDe(l), 2)}`); }).join('. ') + '.';
  }
  function desenhar() {
    limpar(camada);
    const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
    pts.forEach(p => camada.append(separado ? forma(formas[p.g], d.X(p.x), d.Y(p.y), 4.8, cores[p.g], { opacity: 0.85 }) : s('circle', { cx: d.X(p.x), cy: d.Y(p.y), r: 4.5, fill: COR.grafite, opacity: 0.7 })));
    camada.append(linhaReta(xs, ys, COR.grafite, separado ? 1.5 : 2.5, true));
    const lista = [[L('Todos juntos: r', 'All together: r'), f(rDe(pts), 2), 'destaque']];
    if (separado) def.grupos.forEach((g, k) => {
      const l = pts.filter(p => p.g === k);
      camada.append(linhaReta(l.map(p => p.x), l.map(p => p.y), cores[k], 3, false));
      lista.push([L(`Só ${tx(g)}: r`, `${tx(g)} only: r`), f(rDe(l), 2)]);
    });
    d.svg.setAttribute('aria-label', separado ? descrever() : L(`${pts.length} pontos juntos, r = ${f(rDe(pts), 2)}.`, `${pts.length} points together, r = ${f(rDe(pts), 2)}.`));
    limpar(painel).append(painelStats(lista),
      separado ? h('ul', { class: 'legenda-grupos', 'aria-hidden': 'true' }, def.grupos.map((g, k) => h('li', { class: `lg lg-${k}` }, tx(g)))) : null);
  }
  desenhar();
  return {
    el: h('div', { class: 'bancada-grupos' }, seloSim(), h('div', { class: 'grafico-moldura' }, d.svg), h('div', { class: 'acoes esq' }, botao), painel),
    pronta: () => feita,
  };
}

// =====================================================================
// 10. Tabela de contingência: contagens × porcentagens por linha
// =====================================================================
function contingencia(def, ctx) {
  let pct = false, feita = !def.meta;
  const area = h('div', { 'aria-live': 'polite' });
  const botao = h('button', { class: 'btn alt', type: 'button', 'aria-pressed': 'false', onclick: () => {
    pct = !pct; botao.setAttribute('aria-pressed', String(pct)); desenhar();
    if (pct && !feita) { feita = true; ctx.aoMeta(); }
  } }, L('Mostrar % de cada linha', 'Show % within each row'));
  function desenhar() {
    const tot = def.contagens.map(l => M.soma(l));
    const cel = (v, i) => pct ? `${f(100 * v / tot[i], 0)}%` : String(v);
    const tab = h('table', { class: 'tab-dados tab-cont' },
      h('caption', {}, tx(def.legenda), pct ? L(' (porcentagem dentro de cada linha)', ' (percentage within each row)') : L(' (contagens)', ' (counts)')),
      h('thead', {}, h('tr', {}, h('td'), def.colunas.map(c => h('th', { scope: 'col' }, tx(c))), h('th', { scope: 'col' }, 'Total'))),
      h('tbody', {}, def.linhas.map((rl, i) => h('tr', {}, h('th', { scope: 'row' }, tx(rl)), def.contagens[i].map(v => h('td', { class: 'num' }, cel(v, i))), h('td', { class: 'num' }, pct ? '100%' : String(tot[i]))))));
    const barras = h('div', { class: 'barras-cont', 'aria-hidden': 'true' }, def.linhas.map((rl, i) => h('div', { class: 'barra-linha' },
      h('span', { class: 'bl-rot' }, tx(rl)),
      h('span', { class: 'bl-barra' }, def.contagens[i].map((v, j) => { const e = h('i', { class: `seg seg-${j}` }); e.style.width = `${100 * v / tot[i]}%`; return e; })))));
    limpar(area).append(h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': tx(def.legenda) }, tab), pct ? barras : null,
      pct ? h('p', { class: 'legenda-seg', 'aria-hidden': 'true' }, def.colunas.map((c, j) => h('span', { class: `seg-leg seg-${j}` }, tx(c)))) : null);
  }
  desenhar();
  return { el: h('div', { class: 'bancada-contingencia' }, def.simulacao === false ? null : seloSim(), area, h('div', { class: 'acoes esq' }, botao)), pronta: () => feita };
}

// =====================================================================
// 11. Nuvem de pontos só para ler (com r e ρ)
// =====================================================================
function pontos(def) {
  const pts = def.pontos.map(([x, y]) => ({ x, y }));
  const d = dispersao({ pts, xr: def.xr, yr: def.yr, eixoX: def.eixoX, eixoY: def.eixoY });
  const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
  const r = M.pearson(xs, ys), rho = M.spearman(xs, ys);
  d.svg.setAttribute('role', 'img');
  d.svg.setAttribute('aria-label', tx(def.descricao) || L(`${pts.length} pontos, r = ${f(r, 2)}.`, `${pts.length} points, r = ${f(r, 2)}.`));
  pts.forEach(p => d.svg.append(s('circle', { cx: d.X(p.x), cy: d.Y(p.y), r: 4.5, fill: COR.verde, opacity: 0.85 })));
  if (def.tendencia) {
    const { a, b } = tendencia(xs, ys);
    d.svg.append(s('line', { x1: d.X(def.xr[0]), x2: d.X(def.xr[1]), y1: d.Y(a + b * def.xr[0]), y2: d.Y(a + b * def.xr[1]), stroke: COR.ocre, 'stroke-width': 2.5, 'stroke-dasharray': '7 5', 'aria-hidden': 'true' }));
  }
  return { el: h('div', { class: 'bancada-pontos' }, seloSim(), h('div', { class: 'grafico-moldura' }, d.svg), painelStats([[nomeStat('r'), f(r, 2), 'destaque'], [nomeStat('rho'), f(rho, 2)]])), pronta: () => true };
}

const TIPOS = { tabela, classificar, amostragem, distribuicao, boxplot, comparar, correlacao, arrastar, grupos, contingencia, pontos, ...TIPOS_EXP };
export const tiposBancada = Object.keys(TIPOS);

export function criarBancada(def, ctx = {}) {
  const fn = TIPOS[def.tipo];
  if (!fn) throw new Error(`bancada desconhecida: ${def.tipo}`);
  const b = fn(def, { aoMeta: () => {}, ...ctx });
  b.el.classList.add('bancada-corpo');
  alvosMinimos(b.el);
  return b;
}

// Pontos arrastáveis num SVG que encolhe no celular: o círculo de toque cresce
// para continuar com pelo menos 27 px na tela (WCAG 2.5.8 pede 24 px).
function alvosMinimos(raiz) {
  if (typeof ResizeObserver === 'undefined') return;
  const ajustar = svg => {
    const vb = svg.viewBox?.baseVal, larg = svg.getBoundingClientRect().width;
    if (!vb || !vb.width || !larg) return;
    const r = Math.max(15, 13.5 / (larg / vb.width));
    svg.querySelectorAll('.ponto-alvo').forEach(c => c.setAttribute('r', r.toFixed(1)));
  };
  const ro = new ResizeObserver(itens => itens.forEach(i => ajustar(i.target)));
  const vigiar = () => raiz.querySelectorAll('svg').forEach(svg => { if (svg.querySelector('.ponto-alvo') && !svg.dataset.alvos) { svg.dataset.alvos = '1'; ro.observe(svg); ajustar(svg); } });
  vigiar();
  new MutationObserver(vigiar).observe(raiz, { childList: true, subtree: true });
}
