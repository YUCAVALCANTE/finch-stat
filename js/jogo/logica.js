// Finch.stat: regras puras (sem tela), testadas no Node em testes/logica.test.mjs.
// Estatística descritiva, sorteios reproduzíveis, a Reserva Avelã simulada, metas das bancadas e níveis.

// ---------- sorteio reproduzível ----------
// mulberry32: a mesma semente gera sempre a mesma sequência (as simulações podem ser refeitas e testadas).
export function rng(semente = 1) {
  let a = semente >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
// Normal padrão por Box-Muller
export function normal(r) {
  let u = 0, v = 0;
  while (u === 0) u = r();
  while (v === 0) v = r();
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}
export function sortearSem(r, n, k) { // k índices distintos de 0..n-1
  const idx = [...Array(n).keys()];
  for (let i = 0; i < k; i++) { const j = i + Math.floor(r() * (n - i)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
  return idx.slice(0, k);
}

// ---------- descritivas ----------
const ord = v => [...v].sort((a, b) => a - b);
export const soma = v => v.reduce((s, x) => s + x, 0);
export const media = v => v.length ? soma(v) / v.length : NaN;
export function mediana(v) {
  if (!v.length) return NaN;
  const s = ord(v), m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}
// Moda: lista dos valores mais frequentes (vazia se nenhum se repete)
export function moda(v) {
  const c = new Map();
  v.forEach(x => c.set(x, (c.get(x) || 0) + 1));
  const max = Math.max(0, ...c.values());
  return max < 2 ? [] : [...c].filter(([, n]) => n === max).map(([x]) => x).sort((a, b) => a - b);
}
// Quartis pelo método das metades (o que o jogo ensina): Q1 é a mediana da metade de baixo e Q3 a da metade de cima;
// com quantidade ímpar, a mediana fica de fora das duas metades.
export function quartis(v) {
  const s = ord(v), n = s.length, m = n >> 1;
  const baixo = s.slice(0, m), cima = s.slice(n % 2 ? m + 1 : m);
  return { q1: mediana(baixo), q2: mediana(s), q3: mediana(cima) };
}
export const amplitude = v => v.length ? Math.max(...v) - Math.min(...v) : NaN;
export const iqr = v => { const q = quartis(v); return q.q3 - q.q1; };
// Variância e desvio padrão amostrais (divisor n − 1)
export function variancia(v) {
  if (v.length < 2) return 0;
  const m = media(v);
  return soma(v.map(x => (x - m) ** 2)) / (v.length - 1);
}
export const dp = v => Math.sqrt(variancia(v));
// Cercas de Tukey: abaixo de Q1 − 1,5·IQR ou acima de Q3 + 1,5·IQR é ponto atípico
export function cercas(v) {
  const q = quartis(v), d = 1.5 * (q.q3 - q.q1);
  return { baixa: q.q1 - d, alta: q.q3 + d };
}
export const atipicos = v => { const c = cercas(v); return v.filter(x => x < c.baixa || x > c.alta); };

export function pearson(xs, ys) {
  const n = xs.length;
  if (n < 2) return NaN;
  const mx = media(xs), my = media(ys);
  let sxy = 0, sxx = 0, syy = 0;
  for (let i = 0; i < n; i++) { const a = xs[i] - mx, b = ys[i] - my; sxy += a * b; sxx += a * a; syy += b * b; }
  return sxx && syy ? sxy / Math.sqrt(sxx * syy) : 0;
}
// Postos com empates pela média (para Spearman)
export function postos(v) {
  const idx = v.map((x, i) => [x, i]).sort((a, b) => a[0] - b[0]);
  const p = Array(v.length);
  for (let i = 0; i < idx.length;) {
    let j = i;
    while (j + 1 < idx.length && idx[j + 1][0] === idx[i][0]) j++;
    const r = (i + j) / 2 + 1;
    for (let k = i; k <= j; k++) p[idx[k][1]] = r;
    i = j + 1;
  }
  return p;
}
export const spearman = (xs, ys) => pearson(postos(xs), postos(ys));

// Todas as medidas de uma lista, para as metas das bancadas e os painéis
export function resumo(v) {
  const q = quartis(v);
  return { n: v.length, media: media(v), mediana: q.q2, q1: q.q1, q3: q.q3, iqr: q.q3 - q.q1, dp: dp(v),
    amplitude: amplitude(v), min: Math.min(...v), max: Math.max(...v), 'media-mediana': media(v) - q.q2 };
}

// Arredonda para exibir (vírgula em PT)
export function fmt(x, casas = 1, lang = 'pt') {
  if (x == null || Number.isNaN(x)) return '—';
  const s = (Math.round(x * 10 ** casas) / 10 ** casas).toFixed(casas).replace(/\.0+$|(\.\d*?)0+$/, '$1');
  return lang === 'en' ? s : s.replace('.', ',');
}
// Lê um número digitado em PT ou EN ("12,5", "12.5", " 3 ")
export function lerNumero(txt) {
  const s = String(txt ?? '').trim().replace(/\s/g, '').replace(',', '.');
  if (!/^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)) return null;
  return Number(s);
}

// ---------- metas ----------
// Uma condição: { stat: 'media' | 'mediana' | 'dp' | 'iqr' | 'amplitude' | 'media-mediana' | 'r' | 'rho', op: '>=' | '<=' | '≈', valor, tol }
export function cumpre(stats, cond) {
  const x = stats[cond.stat];
  if (x == null || Number.isNaN(x)) return false;
  if (cond.op === '>=') return x >= cond.valor - 1e-9;
  if (cond.op === '<=') return x <= cond.valor + 1e-9;
  if (cond.op === '≈') return Math.abs(x - cond.valor) <= (cond.tol ?? 0.5) + 1e-9;
  return false;
}
export const cumpreTodas = (stats, conds = []) => conds.every(c => cumpre(stats, c));

// Valor esperado de uma resposta numérica: fixo ({ valor }) ou calculado dos dados ({ stat, valores }).
export function valorEsperado(resp) {
  if (resp.valor != null) return resp.valor;
  const v = resp.valores || [];
  const r = resumo(v);
  if (resp.stat in r) return r[resp.stat];
  if (resp.stat === 'proporcao') return resp.parte / resp.total;
  return NaN;
}
// Confere um número digitado: tolerância absoluta (tol) em torno do esperado
export function conferirNumero(txt, resp) {
  const x = lerNumero(txt);
  if (x == null) return { ok: false, motivo: 'invalido' };
  const alvo = valorEsperado(resp);
  const tol = resp.tol ?? 0.05;
  if (Math.abs(x - alvo) <= tol + 1e-9) return { ok: true, x, alvo };
  const erro = (resp.erros || []).find(e => Math.abs(x - e.valor) <= (e.tol ?? tol) + 1e-9);
  return { ok: false, motivo: erro ? 'conhecido' : 'longe', erro, x, alvo };
}

// ---------- Reserva Avelã (população simulada do mundo 02) ----------
// Grade de 10 × 10 parcelas. Linhas 0–3: bosque; 4–6: campo; 7–9: lago. A trilha corre pela última linha e sobe pela
// primeira coluna. Perto da trilha há menos aves (as pessoas espantam), e o bosque tem mais aves que o campo e o lago.
export const HABITATS = ['bosque', 'campo', 'lago'];
export const habitatDa = linha => linha <= 3 ? 'bosque' : linha <= 6 ? 'campo' : 'lago';
export const distTrilha = (linha, col) => Math.min(9 - linha, col);
export function gerarReserva(semente = 7) {
  const r = rng(semente);
  const base = { bosque: 16, campo: 10, lago: 7 };
  const parcelas = [];
  for (let linha = 0; linha < 10; linha++) for (let col = 0; col < 10; col++) {
    const hab = habitatDa(linha), d = distTrilha(linha, col);
    const espanto = 0.35 + 0.65 * Math.min(1, d / 4);
    const aves = Math.max(0, Math.round(base[hab] * espanto + normal(r) * 2.2));
    parcelas.push({ i: parcelas.length, linha, col, hab, d, aves });
  }
  return parcelas;
}
export const mediaReal = parcelas => media(parcelas.map(p => p.aves));

// Métodos de amostragem: cada um devolve índices das parcelas escolhidas
export function amostrar(metodo, parcelas, n, r) {
  if (metodo === 'conveniencia') {
    // as n mais perto da trilha (empate: a ordem da caminhada, de baixo para cima)
    return [...parcelas].sort((a, b) => a.d - b.d || b.linha - a.linha || a.col - b.col).slice(0, n).map(p => p.i);
  }
  if (metodo === 'estratificada') {
    // proporcional ao tamanho de cada habitat, sorteando dentro de cada um
    const grupos = HABITATS.map(h => parcelas.filter(p => p.hab === h));
    const cotas = grupos.map(g => Math.floor(n * g.length / parcelas.length));
    let falta = n - soma(cotas);
    const ordemResto = grupos.map((g, k) => [n * g.length / parcelas.length - cotas[k], k]).sort((a, b) => b[0] - a[0]);
    for (const [, k] of ordemResto) { if (!falta) break; cotas[k]++; falta--; }
    return grupos.flatMap((g, k) => sortearSem(r, g.length, cotas[k]).map(j => g[j].i));
  }
  return sortearSem(r, parcelas.length, n).map(j => parcelas[j].i); // aleatória simples
}
export function estimar(parcelas, idx) { return media(idx.map(i => parcelas[i].aves)); }
// Repete o mesmo plano muitas vezes: a distribuição das estimativas mostra viés (para onde puxa) e variação (quanto espalha)
export function repetir(metodo, parcelas, n, vezes, semente) {
  const r = rng(semente);
  return Array.from({ length: vezes }, () => estimar(parcelas, amostrar(metodo, parcelas, n, r)));
}

// ---------- correlação ----------
// Gera n pontos (x, y) com correlação perto de alvo; devolve também o r de verdade daquela nuvem
export function nuvem(alvo, n, semente, { mx = 50, sx = 15, my = 50, sy = 15 } = {}) {
  const r = rng(semente);
  const pts = Array.from({ length: n }, () => {
    const a = normal(r), b = normal(r);
    return { x: mx + sx * a, y: my + sy * (alvo * a + Math.sqrt(Math.max(0, 1 - alvo * alvo)) * b) };
  });
  return { pts, r: pearson(pts.map(p => p.x), pts.map(p => p.y)) };
}

// ---------- calibração das previsões ----------
// previsoes: lista de { conf: 1 | 2 | 3, certa: bool }. Devolve, por nível de certeza, quantas e quantas certas.
export function calibracao(previsoes) {
  const niveis = [1, 2, 3].map(conf => {
    const l = previsoes.filter(p => p.conf === conf);
    return { conf, total: l.length, certas: l.filter(p => p.certa).length };
  });
  const surpresas = previsoes.filter(p => p.conf === 3 && !p.certa).length;
  return { niveis, surpresas, total: previsoes.length };
}

// ---------- nível e XP (como no Sepia.lab e no Mole.sql) ----------
// 1 Reconhecer: concluiu, mas abriu algum exemplo resolvido; 2 Aplicar: sem exemplo; 3 Transferir: e resolveu a transferência sem exemplo.
export function nivel(reg, totalEtapas) {
  if (!reg || !reg.concluida) return 0;
  const etapas = Object.values(reg.etapas || {});
  if (etapas.length < totalEtapas) return 0;
  if (etapas.some(e => e.demo)) return 1;
  return reg.transf && !reg.transf.demo ? 3 : 2;
}
export function xp(reg) {
  if (!reg) return 0;
  return Object.keys(reg.etapas || {}).length * 10 + (reg.transf ? 20 : 0);
}

// ---------- probabilidade e modelos (mundos 05 a 08) ----------
// log Γ por Lanczos (para binomial, Poisson e beta com números grandes)
export function lgama(z) {
  const c = [676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
  if (z < 0.5) return Math.log(Math.PI / Math.sin(Math.PI * z)) - lgama(1 - z);
  z -= 1;
  let x = 0.99999999999980993;
  c.forEach((ci, i) => { x += ci / (z + i + 1); });
  const t = z + c.length - 0.5;
  return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(x);
}
export const comb = (n, k) => k < 0 || k > n ? 0 : Math.round(Math.exp(lgama(n + 1) - lgama(k + 1) - lgama(n - k + 1)));
export function binomPmf(n, p, k) {
  if (k < 0 || k > n || k !== Math.floor(k)) return 0;
  if (p <= 0) return k === 0 ? 1 : 0;
  if (p >= 1) return k === n ? 1 : 0;
  return Math.exp(lgama(n + 1) - lgama(k + 1) - lgama(n - k + 1) + k * Math.log(p) + (n - k) * Math.log(1 - p));
}
export function poissonPmf(l, k) {
  if (k < 0 || k !== Math.floor(k)) return 0;
  if (l <= 0) return k === 0 ? 1 : 0;
  return Math.exp(k * Math.log(l) - l - lgama(k + 1));
}
export const normalPdf = (x, mu, sd) => Math.exp(-0.5 * ((x - mu) / sd) ** 2) / (sd * Math.sqrt(2 * Math.PI));
// Função de distribuição da normal padrão (Abramowitz e Stegun 7.1.26, erro < 1,5e-7)
export function normalCdf(z) {
  const t = 1 / (1 + 0.3275911 * Math.abs(z) / Math.SQRT2);
  const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-(z * z) / 2);
  return z >= 0 ? (1 + y) / 2 : (1 - y) / 2;
}
export function betaPdf(x, a, b) {
  if (x <= 0 || x >= 1) return 0;
  return Math.exp((a - 1) * Math.log(x) + (b - 1) * Math.log(1 - x) + lgama(a + b) - lgama(a) - lgama(b));
}
// Média e variância de cada modelo, com os parâmetros que a bancada usa
export function momentos(modelo, pr) {
  if (modelo === 'binomial') return { media: pr.n * pr.p, var: pr.n * pr.p * (1 - pr.p) };
  if (modelo === 'poisson') return { media: pr.lambda, var: pr.lambda };
  if (modelo === 'normal') return { media: pr.mu, var: pr.sigma ** 2 };
  if (modelo === 'uniforme') return { media: (pr.a + pr.b) / 2, var: (pr.b - pr.a) ** 2 / 12 };
  if (modelo === 'bernoulli') return { media: pr.p, var: pr.p * (1 - pr.p) };
  return { media: NaN, var: NaN };
}

// Quantil por interpolação linear (o método mais comum em planilhas); usado nos intervalos de reamostragem
export function quantil(v, q) {
  const s = ord(v);
  if (!s.length) return NaN;
  const pos = (s.length - 1) * q, b = Math.floor(pos), r = pos - b;
  return s[b + 1] !== undefined ? s[b] + r * (s[b + 1] - s[b]) : s[b];
}
// Histograma: contagem por faixa de largura igual entre min e max
export function histograma(v, min, max, faixas) {
  const c = Array(faixas).fill(0), w = (max - min) / faixas;
  v.forEach(x => { const i = Math.min(faixas - 1, Math.max(0, Math.floor((x - min) / w))); c[i]++; });
  return c;
}
// Populações simuladas (fixas pela semente) para as bancadas de distribuição amostral
export function populacao(tipo, semente = 3, N = 2000, pr = {}) {
  const r = rng(semente);
  const gera = {
    // tempo até avistar uma ave (min): muito assimétrico, cauda longa à direita
    exponencial: () => -Math.log(1 - r()) * (pr.media ?? 8),
    normal: () => (pr.mu ?? 20) + (pr.sigma ?? 3) * normal(r),
    uniforme: () => (pr.a ?? 0) + r() * ((pr.b ?? 10) - (pr.a ?? 0)),
    // duas espécies misturadas
    bimodal: () => (r() < 0.6 ? (pr.mu1 ?? 14) : (pr.mu2 ?? 26)) + (pr.sigma ?? 2) * normal(r),
  }[tipo] || (() => r());
  const casas = pr.casas ?? 1;
  return Array.from({ length: N }, () => Math.round(gera() * 10 ** casas) / 10 ** casas);
}
// Amostra com reposição (sorteio independente) de tamanho n
export const amostraCom = (r, v, n) => Array.from({ length: n }, () => v[Math.floor(r() * v.length)]);
// Embaralha (Fisher–Yates) uma cópia
export function embaralhar(r, v) {
  const a = [...v];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// Desvio padrão populacional (divisor N), para o σ da população simulada
export const dpPop = v => { const m = media(v); return Math.sqrt(soma(v.map(x => (x - m) ** 2)) / v.length); };

// ---------- inferência (mundos 09 a 12) ----------
// Quantil da normal padrão (algoritmo de Acklam, erro relativo < 1,2e-9)
export function normalQuantil(p) {
  const a = [-3.969683028665376e1, 2.209460984245205e2, -2.759285104469687e2, 1.383577518672690e2, -3.066479806614716e1, 2.506628277459239];
  const b = [-5.447609879822406e1, 1.615858368580409e2, -1.556989798598866e2, 6.680131188771972e1, -1.328068155288572e1];
  const c = [-7.784894002430293e-3, -3.223964580411365e-1, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783];
  const d = [7.784695709041462e-3, 3.224671290700398e-1, 2.445134137142996, 3.754408661907416];
  const pl = 0.02425;
  if (p < pl) { const q = Math.sqrt(-2 * Math.log(p)); return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
  if (p > 1 - pl) return -normalQuantil(1 - p);
  const q = p - 0.5, r = q * q;
  return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
}
// Quantil do t de Student pela expansão de Cornish–Fisher (erro < 0,01 já com 4 graus de liberdade)
export function tQuantil(p, gl) {
  const z = normalQuantil(p), z3 = z ** 3, z5 = z ** 5, z7 = z ** 7, z9 = z ** 9;
  return z + (z3 + z) / (4 * gl) + (5 * z5 + 16 * z3 + 3 * z) / (96 * gl ** 2) + (3 * z7 + 19 * z5 + 17 * z3 - 15 * z) / (384 * gl ** 3)
    + (79 * z9 + 776 * z7 + 1482 * z5 - 1920 * z3 - 945 * z) / (92160 * gl ** 4);
}
// Poder de um teste z bilateral para duas médias (desvio 1 em cada grupo, n por grupo, efeito d em desvios padrão)
export function poderZ(d, n, alfa = 0.05) {
  const zc = normalQuantil(1 - alfa / 2), m = d * Math.sqrt(n / 2);
  return 1 - normalCdf(zc - m) + normalCdf(-zc - m);
}
