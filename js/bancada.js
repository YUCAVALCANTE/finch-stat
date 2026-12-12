/* Finch.stat · bancada de amostragem ("O intervalo que se move", mundo 09)
   População simulada normal (média 50, desvio padrão 10, conhecido). Cada amostra de tamanho n gera
   a média x̄ e o intervalo de 95% x̄ ± 1,96 · 10/√n. O gráfico mostra os últimos 20 intervalos;
   o placar conta a cobertura de todos. Cor nunca é o único sinal: traço contínuo/tracejado e ✓/✕. */
(function () {
  'use strict';

  var MU = 50, SIGMA = 10, Z = 1.96, MAX = 20;
  var NS = 'http://www.w3.org/2000/svg';
  var svg = document.getElementById('grafico');
  if (!svg) return;

  var L = { x0: 64, x1: 690, topo: 92, passo: 15, xmin: 30, xmax: 70 };
  var estado = { n: 25, lista: [], total: 0, acertos: 0, conta: 0 };
  var timer = null;

  var TXT = {
    pt: { vazio: 'Colete uma amostra para ver o primeiro intervalo.', media: 'média da amostra', eixo: 'valor medido (unidades)', mu: 'μ = 50 (média verdadeira)',
          ultima: function (a) { return 'Amostra ' + a.id + ' (n = ' + a.n + '): média ' + num(a.m) + ', intervalo [' + num(a.lo) + '; ' + num(a.hi) + ']. ' + (a.ok ? 'Contém o 50.' : 'Não contém o 50.'); },
          sim: 'sim', nao: 'não', pop: 'população' },
    en: { vazio: 'Draw a sample to see the first interval.', media: 'sample mean', eixo: 'measured value (units)', mu: 'μ = 50 (true mean)',
          ultima: function (a) { return 'Sample ' + a.id + ' (n = ' + a.n + '): mean ' + num(a.m) + ', interval [' + num(a.lo) + '; ' + num(a.hi) + ']. ' + (a.ok ? 'Contains 50.' : 'Misses 50.'); },
          sim: 'yes', nao: 'no', pop: 'population' }
  };
  function idioma() { return (window.FS && window.FS.idioma) || 'pt'; }
  function num(v, casas) {
    var s = v.toFixed(casas === undefined ? 2 : casas);
    return idioma() === 'pt' ? s.replace('.', ',') : s;
  }
  function el(nome, attrs, pai) {
    var e = document.createElementNS(NS, nome);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (pai) pai.appendChild(e);
    return e;
  }
  function X(v) { return L.x0 + (v - L.xmin) / (L.xmax - L.xmin) * (L.x1 - L.x0); }

  function normal() { // Box-Muller
    var u = 0, v = 0;
    while (u === 0) u = Math.random();
    while (v === 0) v = Math.random();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }

  function amostrar() {
    var n = estado.n, soma = 0, pts = [];
    for (var i = 0; i < n; i++) { var x = MU + SIGMA * normal(); pts.push(x); soma += x; }
    var m = soma / n, ep = SIGMA / Math.sqrt(n);
    var a = { id: ++estado.conta, n: n, m: m, lo: m - Z * ep, hi: m + Z * ep, pts: pts };
    a.ok = a.lo <= MU && MU <= a.hi;
    estado.total++;
    if (a.ok) estado.acertos++;
    estado.lista.unshift(a);
    if (estado.lista.length > MAX) estado.lista.pop();
    return a;
  }

  /* ---------- desenho ---------- */
  var gFixo, gAmostra, gInts;
  function desenharFixo() {
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var t = TXT[idioma()];
    gFixo = el('g', {}, svg);
    // curva da população no topo (densidade normal)
    var d = '', base = 66, alt = 46;
    for (var v = L.xmin; v <= L.xmax + 1e-9; v += 0.5) {
      var y = base - alt * Math.exp(-0.5 * Math.pow((v - MU) / SIGMA, 2));
      d += (d ? ' L' : 'M') + X(v).toFixed(1) + ' ' + y.toFixed(1);
    }
    el('path', { d: d + ' L' + X(L.xmax) + ' ' + base + ' L' + X(L.xmin) + ' ' + base + 'Z', class: 'curva' }, gFixo);
    var tp = el('text', { x: L.x0, y: 30, class: 'tit-eixo' }, gFixo); tp.textContent = t.pop;
    // grade e eixo
    var yEixo = L.topo + MAX * L.passo + 8;
    for (var k = L.xmin; k <= L.xmax; k += 5) {
      el('line', { x1: X(k), x2: X(k), y1: L.topo - 12, y2: yEixo, class: 'grade' }, gFixo);
      var tk = el('text', { x: X(k), y: yEixo + 20, 'text-anchor': 'middle', class: 'tick' }, gFixo); tk.textContent = String(k);
    }
    el('line', { x1: L.x0, x2: L.x1, y1: yEixo, y2: yEixo, class: 'eixo' }, gFixo);
    var te = el('text', { x: (L.x0 + L.x1) / 2, y: yEixo + 42, 'text-anchor': 'middle', class: 'tit-eixo' }, gFixo); te.textContent = t.eixo;
    el('line', { x1: X(MU), x2: X(MU), y1: 18, y2: yEixo, class: 'mu' }, gFixo);
    var tm = el('text', { x: X(MU) + 8, y: 16, class: 'mu-rot' }, gFixo); tm.textContent = t.mu;
    gAmostra = el('g', {}, svg);
    gInts = el('g', {}, svg);
    desenharIntervalos(false);
  }

  function desenharAmostra(a) {
    while (gAmostra.firstChild) gAmostra.removeChild(gAmostra.firstChild);
    if (!a) return;
    var y = 78;
    a.pts.forEach(function (p, i) {
      if (p < L.xmin || p > L.xmax) return;
      el('circle', { cx: X(p).toFixed(1), cy: (y + ((i * 7) % 9) - 4).toFixed(1), r: a.n > 50 ? 1.8 : 2.6, class: 'amostra' }, gAmostra);
    });
  }

  function desenharIntervalos(animarPrimeiro) {
    while (gInts.firstChild) gInts.removeChild(gInts.firstChild);
    var t = TXT[idioma()];
    if (!estado.lista.length) {
      var v = el('text', { x: (L.x0 + L.x1) / 2, y: L.topo + 140, 'text-anchor': 'middle', class: 'vazio' }, gInts); v.textContent = t.vazio;
      return;
    }
    estado.lista.forEach(function (a, i) {
      var y = L.topo + i * L.passo + 6;
      var g = el('g', { class: 'int ' + (a.ok ? 'acerta' : 'erra') + (animarPrimeiro && i === 0 ? ' novo' : '') }, gInts);
      var lo = Math.max(L.xmin, a.lo), hi = Math.min(L.xmax, a.hi);
      el('line', { x1: X(lo).toFixed(1), x2: X(hi).toFixed(1), y1: y, y2: y }, g);
      el('circle', { cx: X(Math.min(L.xmax, Math.max(L.xmin, a.m))).toFixed(1), cy: y, r: 4 }, g);
      var s = el('text', { x: L.x1 + 6, y: y + 4.5 }, g); s.textContent = a.ok ? '✓' : '✕';
    });
  }

  function atualizarPlacar(a, anunciar) {
    document.getElementById('p-total').textContent = String(estado.total);
    document.getElementById('p-acertos').textContent = String(estado.acertos);
    document.getElementById('p-taxa').textContent = estado.total ? num(100 * estado.acertos / estado.total, 1) + '%' : '—';
    var ult = document.getElementById('ultima');
    ult.setAttribute('aria-live', anunciar ? 'polite' : 'off');
    ult.textContent = a ? TXT[idioma()].ultima(a) : '';
    var t = TXT[idioma()], corpo = document.getElementById('tabela-corpo');
    corpo.textContent = '';
    estado.lista.slice(0, 10).forEach(function (x) {
      var tr = document.createElement('tr');
      [String(x.id), String(x.n), num(x.m), '[' + num(x.lo) + '; ' + num(x.hi) + ']', x.ok ? '✓ ' + t.sim : '✕ ' + t.nao].forEach(function (c) {
        var td = document.createElement('td'); td.textContent = c; tr.appendChild(td);
      });
      corpo.appendChild(tr);
    });
  }

  function coletar(qtd, anunciar) {
    var a;
    for (var i = 0; i < qtd; i++) a = amostrar();
    desenharAmostra(a);
    desenharIntervalos(qtd === 1);
    atualizarPlacar(a, anunciar);
  }

  function zerar() {
    estado.lista = []; estado.total = 0; estado.acertos = 0; estado.conta = 0;
    desenharAmostra(null);
    desenharIntervalos(false);
    atualizarPlacar(null, false);
  }

  function atualizarEP() {
    document.getElementById('ep').textContent = num(SIGMA / Math.sqrt(estado.n));
  }

  /* ---------- coleta automática (só com animações ligadas e a bancada visível) ---------- */
  var visivel = false, tocou = false;
  function agendar() {
    clearInterval(timer); timer = null;
    var parado = window.FS && window.FS.parado;
    if (!parado && visivel && !tocou) timer = setInterval(function () { coletar(1, false); }, 1600);
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (en) { visivel = en[0].isIntersecting; agendar(); }, { threshold: 0.25 }).observe(svg);
  }

  /* ---------- eventos ---------- */
  function manual() { tocou = true; agendar(); }
  document.getElementById('b-uma').addEventListener('click', function () { manual(); coletar(1, true); });
  document.getElementById('b-vinte').addEventListener('click', function () { manual(); coletar(20, true); });
  document.getElementById('b-zerar').addEventListener('click', function () { manual(); zerar(); });
  document.querySelectorAll('input[name="n"]').forEach(function (r) {
    r.addEventListener('change', function () { estado.n = parseInt(r.value, 10); atualizarEP(); manual(); zerar(); });
  });
  document.addEventListener('finch:idioma', function () { desenharFixo(); atualizarEP(); atualizarPlacar(estado.lista[0] || null, false); });
  document.addEventListener('finch:movimento', agendar);

  /* ---------- início: já mostra alguns intervalos, para o gráfico nunca abrir vazio ---------- */
  var marcado = document.querySelector('input[name="n"]:checked');
  estado.n = marcado ? parseInt(marcado.value, 10) : 25;
  desenharFixo();
  atualizarEP();
  coletar(12, false);
  window.FSBancada = { estado: estado, coletar: coletar, zerar: zerar };
})();
