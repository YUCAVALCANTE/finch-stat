/* Finch.stat · página da ementa
   Idioma (PT/EN), animações pausáveis (respeitando "reduzir movimento"), revelação ao rolar e menu ativo.
   Outros scripts escutam o evento "finch:idioma" e "finch:movimento". */
(function () {
  'use strict';

  var CHAVE_IDIOMA = 'code-fauna-idioma';   // a mesma chave do hub: o idioma acompanha a pessoa
  var CHAVE_MOVIMENTO = 'finch-stat-movimento';
  var doc = document.documentElement;
  doc.classList.add('js');

  var FS = window.FS = { idioma: 'pt', parado: false };

  var TEXTOS = {
    pt: {
      titulo: 'Curso de estatística grátis, do zero · Finch.stat',
      descricao: 'Aprenda estatística do zero, de graça e jogando: amostragem, gráficos, probabilidade, intervalos de confiança, testes e regressão. 16 mundos, sem programar.',
      trocaIdioma: 'Switch to English', rotuloIdioma: 'EN',
      pausar: 'Pausar animações', retomar: 'Retomar animações'
    },
    en: {
      titulo: 'Free statistics course, from zero · Finch.stat',
      descricao: 'Learn statistics from zero, for free and by playing: sampling, charts, probability, confidence intervals, tests and regression. 16 worlds, no coding.',
      trocaIdioma: 'Mudar para português', rotuloIdioma: 'PT',
      pausar: 'Pause animations', retomar: 'Resume animations'
    }
  };

  function guardar(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* modo privado */ } }
  function ler(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function avisar(nome) { document.dispatchEvent(new CustomEvent(nome)); }

  /* ---------- idioma ---------- */
  var bIdioma = document.getElementById('b-idioma');
  var bMov = document.getElementById('b-movimento');
  var rotMov = document.getElementById('movimento-rotulo');

  function rotuloMovimento() {
    var T = TEXTOS[FS.idioma];
    var txt = FS.parado ? T.retomar : T.pausar;
    rotMov.textContent = txt;
    bMov.setAttribute('title', txt);
    bMov.setAttribute('aria-pressed', FS.parado ? 'true' : 'false');
  }

  FS.aplicarIdioma = function (lang) {
    FS.idioma = lang;
    var T = TEXTOS[lang];
    doc.lang = lang === 'en' ? 'en' : 'pt-BR';
    document.querySelectorAll('[data-' + lang + ']').forEach(function (el) { el.textContent = el.getAttribute('data-' + lang); });
    document.querySelectorAll('[data-' + lang + '-aria-label]').forEach(function (el) { el.setAttribute('aria-label', el.getAttribute('data-' + lang + '-aria-label')); });
    document.title = T.titulo;
    var md = document.querySelector('meta[name="description"]');
    if (md) md.setAttribute('content', T.descricao);
    bIdioma.textContent = T.rotuloIdioma;
    bIdioma.setAttribute('aria-label', T.rotuloIdioma + ': ' + T.trocaIdioma);
    bIdioma.setAttribute('lang', lang === 'en' ? 'pt-BR' : 'en');
    rotuloMovimento();
    avisar('finch:idioma');
  };

  bIdioma.addEventListener('click', function () {
    var novo = FS.idioma === 'en' ? 'pt' : 'en';
    guardar(CHAVE_IDIOMA, novo);
    FS.aplicarIdioma(novo);
  });

  /* ---------- movimento ---------- */
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function definirParado(v) {
    FS.parado = v;
    doc.classList.toggle('parado', v);
    rotuloMovimento();
    avisar('finch:movimento');
  }
  bMov.addEventListener('click', function () {
    var v = !FS.parado;
    guardar(CHAVE_MOVIMENTO, v ? 'parado' : 'livre');
    definirParado(v);
  });
  if (mq.addEventListener) mq.addEventListener('change', function (ev) { if (!ler(CHAVE_MOVIMENTO)) definirParado(ev.matches); });

  /* ---------- revelação ao rolar ---------- */
  var revelar = document.querySelectorAll('.revela, .rubrica');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('visivel'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    revelar.forEach(function (el) { io.observe(el); });
  } else {
    revelar.forEach(function (el) { el.classList.add('visivel'); });
  }

  /* ---------- menu ativo ---------- */
  var links = Array.prototype.slice.call(document.querySelectorAll('.menu a'));
  if ('IntersectionObserver' in window && links.length) {
    var mapa = {};
    links.forEach(function (a) { mapa[a.getAttribute('href').slice(1)] = a; });
    var ioMenu = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) {
        if (en.isIntersecting && mapa[en.target.id]) {
          links.forEach(function (a) { a.classList.remove('ativo'); a.removeAttribute('aria-current'); });
          mapa[en.target.id].classList.add('ativo');
          mapa[en.target.id].setAttribute('aria-current', 'true');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(mapa).forEach(function (id) { var s = document.getElementById(id); if (s) ioMenu.observe(s); });
  }

  /* ---------- início ---------- */
  var salvoMov = ler(CHAVE_MOVIMENTO);
  definirParado(salvoMov ? salvoMov === 'parado' : !!mq.matches);

  var pedido = new URLSearchParams(location.search).get('lang');
  var salvo = ler(CHAVE_IDIOMA);
  var navegador = (navigator.language || 'pt').toLowerCase();
  var inicial = pedido === 'en' || pedido === 'pt' ? pedido : (salvo === 'en' || salvo === 'pt' ? salvo : (navegador.indexOf('pt') === 0 ? 'pt' : 'en'));
  FS.aplicarIdioma(inicial);
})();
