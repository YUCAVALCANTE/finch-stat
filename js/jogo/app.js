// Finch.stat: entrada do jogo. Carrega o conteúdo, aplica os ajustes e troca de tela pelo endereço:
// #/antes, #/mapa, #/diario, #/revisao, #/certificado, #/licao/<missao>, #/missao/<missao>.
import { t, tx, L, setLang, getLang } from './i18n.js';
import { h, s, anunciar, limpar, retrato, rico } from './ui.js';
import { finchAnimado } from './mascote.js';
import * as E from './estado.js';
import { mostrarLicao, abrirMissao } from './motor.js';
import { nivel, xp, calibracao } from './logica.js';
import { cartaoRevisao, telaRevisao } from './revisao.js';
import { secaoConquistas } from './conquistas.js';
import { iniciarConta, botaoConta } from './conta.js';
import { iniciarMetricas } from './metricas.js';
import { telaCertificado, cursoCompleto } from './certificado.js';

const raiz = document.getElementById('app');
const CHAVE_IDIOMA = 'code-fauna-idioma'; // a mesma da ementa e do hub: o idioma acompanha a pessoa
let C = null, encerrarTela = null;

async function carregarConteudo() {
  const base = new URL('../../conteudo/', import.meta.url);
  const j = await (await fetch(new URL('mundos.json', base))).json();
  const ids = j.mundos.flatMap(m => m.missoes);
  const missoes = Object.fromEntries(await Promise.all(ids.map(async id => [id, await (await fetch(new URL(`missoes/${id}.json`, base))).json()])));
  return { mundos: j.mundos, missoes, ordem: ids };
}

function aplicarAjustes() {
  const a = E.estado().ajustes;
  const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.toggle('texto-maior', !!a.textoMaior);
  document.documentElement.classList.toggle('alto-contraste', !!a.contraste);
  document.documentElement.classList.toggle('sem-movimento', a.animacoes === false || (a.animacoes == null && reduz));
}

function idiomaInicial() {
  const url = new URLSearchParams(location.search).get('lang');
  if (url === 'pt' || url === 'en') return url;
  const a = E.estado().ajustes.idioma;
  if (a) return a;
  try { const v = localStorage.getItem(CHAVE_IDIOMA); if (v === 'pt' || v === 'en') return v; } catch { /* sem armazenamento */ }
  return /^pt/i.test(navigator.language || '') ? 'pt' : 'en';
}

function trocarIdioma(l) {
  setLang(l);
  E.ajustar('idioma', l);
  try { localStorage.setItem(CHAVE_IDIOMA, l); } catch { /* sem armazenamento */ }
  montarTopo();
  rota();
}

// ---------- topo ----------
function montarTopo() {
  const topo = document.getElementById('topo');
  limpar(topo).append(h('div', { class: 'envelope topo-linha' },
    h('a', { class: 'voltar-cf', href: '/code-fauna/', 'aria-label': L('Voltar para a Code Fauna', 'Back to Code Fauna') }, h('span', { 'aria-hidden': 'true' }, '<'), h('span', { class: 'vt', 'aria-hidden': 'true' }, ' Code Fauna')),
    h('a', { class: 'marca', href: '../' }, retrato('finch', 'marca-icone'), h('span', {}, 'Finch', h('b', {}, '.stat'))),
    h('nav', { class: 'menu', 'aria-label': L('Jogo', 'Game') },
      h('a', { href: '#/mapa' }, L('Mapa', 'Map')), h('a', { href: '#/diario' }, t('diario')), h('a', { href: '#/revisao' }, L('Revisão', 'Review'))),
    h('div', { class: 'controles' },
      botaoConta(),
      h('button', { class: 'botao-icone', type: 'button', onclick: abrirAjustes }, t('ajustes')),
      h('div', { class: 'idioma', role: 'group', 'aria-label': 'Idioma / Language' },
        ['pt', 'en'].map(l => h('button', { type: 'button', 'aria-pressed': String(getLang() === l), onclick: () => trocarIdioma(l) }, l.toUpperCase()))))));
  marcarMenu();
}
function marcarMenu() {
  const tela = (location.hash.match(/^#\/([\w-]+)/) || [])[1] || 'mapa';
  document.querySelectorAll('.menu a').forEach(a => a.toggleAttribute('aria-current', a.getAttribute('href') === `#/${tela}`));
}

function abrirAjustes() {
  const a = E.estado().ajustes;
  const voltar = document.activeElement;
  const caixa = (rotulo, valor, aoMudar) => h('label', { class: 'ajuste' },
    h('input', { type: 'checkbox', checked: valor, onchange: e => { aoMudar(e.target.checked); aplicarAjustes(); } }), h('span', {}, rotulo));
  let confirmar = false;
  const apagar = h('button', { class: 'btn perigo mini', type: 'button', onclick: () => {
    if (!confirmar) { confirmar = true; apagar.textContent = t('apagarQ'); return; }
    E.limparProgresso(); anunciar(t('apagado')); fechar(); rota();
  } }, t('apagarProgresso'));
  const fechar = () => { dlg.close(); dlg.remove(); voltar?.focus?.(); };
  const dlg = h('dialog', { class: 'ajustes', 'aria-labelledby': 'aj-t' },
    h('div', { class: 'aj-cab' }, h('h2', { id: 'aj-t' }, t('ajustes')), h('button', { class: 'botao-icone', type: 'button', 'aria-label': t('fechar'), onclick: () => fechar() }, '✕')),
    caixa(t('textoMaior'), !!a.textoMaior, v => E.ajustar('textoMaior', v)),
    caixa(t('contraste'), !!a.contraste, v => E.ajustar('contraste', v)),
    caixa(t('animacoes'), !document.documentElement.classList.contains('sem-movimento'), v => E.ajustar('animacoes', v)),
    caixa(L('Métricas anônimas', 'Anonymous metrics'), a.metricas !== false, v => E.ajustar('metricas', v)),
    h('p', { class: 'small aj-nota' }, L('Contam, sem nome nem conta, em que etapa as pessoas param e que erro mais confunde, para melhorar as missões. Nada do que você digita é enviado. Com “Não rastrear” ligado no navegador, nada sai.', 'They count, with no name or account, where people stop and which mistake confuses most, to improve the missions. Nothing you type is sent. With “Do Not Track” on in your browser, nothing is sent.')),
    h('hr'), apagar);
  dlg.addEventListener('cancel', e => { e.preventDefault(); fechar(); });
  document.body.append(dlg);
  dlg.showModal();
}

// ---------- telas ----------
function telaAntes() {
  // Abertura em cena: o Finch chega pulando e conversa em três falas curtas; o jogo começa logo depois.
  const falas = [
    L('Oi! Eu sou o Finch, o tentilhão da Reserva Avelã. Que bom que você chegou!', 'Hi! I\'m Finch, the finch of Hazel Reserve. So glad you made it!'),
    L('Os registros das aves estão uma bagunça: cada equipe conta uma história diferente. Preciso de alguém que saiba desconfiar dos números do jeito certo.', 'The bird records are a mess: every team tells a different story. I need someone who knows how to doubt numbers the right way.'),
    L('Aqui a gente aprende fazendo: você prevê, experimenta e vê se acertou. Errar não custa nada. Vamos à primeira investigação?', 'Here we learn by doing: you predict, experiment and see if you were right. Mistakes cost nothing. Shall we start the first investigation?'),
  ];
  const ave = finchAnimado({ tamanho: 'grande', chegar: true });
  let k = 0;
  const texto = h('p', { class: 'abertura-fala' });
  const passos = h('p', { class: 'abertura-passos', 'aria-hidden': 'true' }, falas.map((_, i) => h('span', { class: 'abertura-ponto' })));
  const comecar = h('a', { class: 'btn primario btn-grande', href: `#/licao/${C.ordem[0]}`, onclick: () => E.marcarAntes() }, t('comecarZero'), ' →');
  const seguir = h('button', { class: 'btn primario btn-grande', type: 'button', onclick: () => mostrar(k + 1) }, L('Continuar', 'Continue'));
  const mapa = h('a', { class: 'btn alt', href: '#/mapa', onclick: () => E.marcarAntes() }, t('jaJoguei'));
  function mostrar(i) {
    k = i;
    texto.textContent = falas[i];
    texto.classList.remove('abertura-entra'); void texto.offsetWidth; texto.classList.add('abertura-entra');
    [...passos.children].forEach((p, n) => p.classList.toggle('feito', n <= i));
    const ultimo = i === falas.length - 1;
    seguir.hidden = ultimo; comecar.hidden = !ultimo;
    ave.falar(Math.min(2600, 600 + falas[i].length * 18));
    if (ultimo) setTimeout(() => ave.reagir('feliz'), 700);
    if (i > 0) (ultimo ? comecar : seguir).focus();
  }
  limpar(raiz).append(h('article', { class: 'abertura-tela envelope' },
    h('div', { class: 'abertura-cena' },
      h('div', { class: 'abertura-ave' }, ave.el),
      h('div', { class: 'abertura-texto' },
        h('p', { class: 'sobre' }, L('Reserva Avelã · mundos 01 a 04', 'Hazel Reserve · worlds 01 to 04')),
        h('h1', { tabindex: '-1' }, L('Bem-vindo à investigação', 'Welcome to the investigation')),
        h('div', { class: 'abertura-balao', 'aria-live': 'polite' }, h('p', { class: 'fala-quem' }, 'Finch'), texto, passos),
        h('div', { class: 'acoes' }, seguir, comecar, mapa))),
    h('details', { class: 'cartao abertura-como' }, h('summary', {}, t('antesComo')),
      h('ol', { class: 'ciclo-lista' }, ['antes1', 'antes2', 'antes3', 'antes4', 'antes5'].map(n => h('li', {}, t(n)))),
      h('h2', {}, t('antesDicas')),
      h('ul', { class: 'dicas-lista' }, ['antesD1', 'antesD2', 'antesD3', 'antesD4'].map(n => h('li', {}, t(n)))))));
  mostrar(0);
}

function statusMissao(id) {
  const r = E.estado().missoes[id];
  const total = C.missoes[id].etapas.length;
  if (r?.concluida) return { classe: 'concluida', texto: `${t('concluida')} · ${t(`nivel${nivel(r, total) || 1}`)}` };
  if (r && (r.passo > 0 || Object.keys(r.etapas || {}).length)) return { classe: 'andamento', texto: t('emAndamento') };
  return { classe: 'nova', texto: t('nova') };
}

// Ilustração do mapa: a trilha da Reserva Avelã passando pelas quatro estações (os mundos do MVP)
function mapaIlustrado() {
  const st = E.estado();
  const pos = [[92, 140], [262, 82], [432, 130], [600, 80]];
  const svg = s('svg', { viewBox: '0 0 700 236', class: 'mapa-ilustrado', 'aria-hidden': 'true' });
  // relevo e água
  svg.append(
    s('path', { d: 'M0 200C120 180 200 210 320 196S560 170 700 188V236H0Z', fill: '#DCE7DD' }),
    s('path', { d: 'M520 222c30-18 90-20 126-6 22 10 8 20-30 20-46 2-112 0-96-14z', fill: '#DCE6EE', stroke: '#557D9B', 'stroke-width': 1.2 }),
    ...[0, 1, 2].map(k => s('path', { d: `M${470 + k * 6} ${60 - k * 14}c40-20 110-22 150 2`, fill: 'none', stroke: 'rgba(38,59,56,.22)', 'stroke-width': 1.2 })),
    ...[[40, 70], [70, 56], [150, 40], [190, 62], [330, 40], [360, 58]].map(([x, y]) => s('path', { d: `M${x} ${y + 26}l12-30 12 30z`, fill: '#4F8069', opacity: 0.8 })),
    s('path', { d: `M30 196C70 170 80 160 ${pos[0][0]} ${pos[0][1]}S200 100 ${pos[1][0]} ${pos[1][1]}S380 150 ${pos[2][0]} ${pos[2][1]}S540 96 ${pos[3][0]} ${pos[3][1]}S680 60 690 40`, fill: 'none', stroke: '#B77A40', 'stroke-width': 3, 'stroke-dasharray': '2 7', 'stroke-linecap': 'round' }));
  C.mundos.forEach((m, k) => {
    const feitos = m.missoes.filter(id => st.missoes[id]?.concluida).length;
    const completo = feitos === m.missoes.length;
    const [x, y] = pos[k];
    const g = s('g', { transform: `translate(${x} ${y})` });
    g.append(s('circle', { r: 30, fill: completo ? '#386C59' : '#FCFAF3', stroke: '#263B38', 'stroke-width': 1.6 }),
      s('use', { href: `../img/glifos.svg#g${m.numero}`, x: -15, y: -15, width: 30, height: 30, color: completo ? '#F7F4EA' : '#263B38', class: completo ? 'glifo-claro' : 'glifo' }),
      s('text', { y: 50, 'text-anchor': 'middle', class: 'mapa-rot' }, `${m.numero} · ${m.nome}`),
      s('text', { y: 66, 'text-anchor': 'middle', class: 'mapa-sub' }, `${feitos}/${m.missoes.length}`));
    svg.append(g);
  });
  const prox = C.mundos.findIndex(m => m.missoes.some(id => !st.missoes[id]?.concluida));
  const [fx, fy] = pos[prox < 0 ? pos.length - 1 : prox];
  const ave = finchAnimado({ tamanho: 'mapa', chegar: true });
  ave.el.setAttribute('x', fx - 33); ave.el.setAttribute('y', fy - 88); ave.el.setAttribute('width', 76); ave.el.setAttribute('height', 64);
  svg.append(ave.el);
  return svg;
}

function telaMapa() {
  const st = E.estado();
  const ult = st.ultima && C.missoes[st.ultima] && !st.missoes[st.ultima]?.concluida ? st.ultima : null;
  const totalXp = Object.values(st.missoes).reduce((n, r) => n + xp(r), 0);
  limpar(raiz).append(h('article', { class: 'mapa-jogo envelope' },
    h('div', { class: 'mapa-cab' },
      h('div', {}, h('p', { class: 'sobre' }, L('Mapa da Reserva Avelã', 'Hazel Reserve map')), h('h1', { tabindex: '-1' }, L('Por onde começa a investigação?', 'Where does the investigation start?'))),
      totalXp ? h('p', { class: 'xp-total' }, t('xp', { n: totalXp })) : null),
    mapaIlustrado(),
    ult ? h('a', { class: 'continuar', href: `#/missao/${ult}` }, retrato(C.missoes[ult].quem),
      h('span', {}, h('b', {}, t('continuarDeOnde')), h('span', {}, `${tx(C.missoes[ult].titulo)} · ${t('etapaDe', { a: (st.missoes[ult].passo || 0) + 1, b: C.missoes[ult].etapas.length + 1 })}`))) : null,
    cursoCompleto(C)
      ? h('a', { class: 'continuar cert-cta', href: '#/certificado' }, retrato('finch'),
          h('span', {}, h('b', {}, L('Você concluiu os quatro mundos!', 'You completed all four worlds!')), h('span', {}, L('Ver e emitir o certificado', 'View and issue the certificate'))))
      : null,
    cartaoRevisao(C),
    h('ol', { class: 'mundos' }, C.mundos.map(m => h('li', { class: 'mundo' },
      h('div', { class: 'mundo-cab' },
        s('svg', { class: 'mundo-glifo', 'aria-hidden': 'true', viewBox: '0 0 32 32' }, s('use', { href: `../img/glifos.svg#g${m.numero}` })),
        h('div', {}, h('h2', {}, h('span', { class: 'mundo-n' }, t('mundo', { n: m.numero })), ' · ', h('span', { lang: 'en' }, m.nome)),
          h('p', { class: 'mundo-tema' }, tx(m.tema)))),
      h('p', {}, tx(m.resumo)),
      h('ul', { class: 'mundo-missoes' }, m.missoes.map(id => {
        const sm = statusMissao(id);
        return h('li', {}, h('a', { class: `missao-link ${sm.classe}`, href: `#/missao/${id}` }, retrato(C.missoes[id].quem),
          h('span', { class: 'ml-texto' }, h('b', {}, tx(C.missoes[id].titulo)), h('span', { class: 'ml-status' }, sm.texto))));
      }))))),
    h('section', { class: 'proximos' }, h('h2', {}, L('Mais adiante na reserva', 'Further into the reserve')),
      h('p', {}, L('Os mundos 05 a 16 (probabilidade, simulação, inferência, regressão, experimentos e Bayes) estão na ementa e chegam aos poucos.', 'Worlds 05 to 16 (probability, simulation, inference, regression, experiments and Bayes) are in the syllabus and arrive gradually.'), ' ',
        h('a', { href: '../#mundos' }, L('Ver a ementa completa', 'See the full syllabus')))),
    secaoConquistas(C, st),
    h('p', { class: 'rodape-jogo' }, t('rodape'), ' ', h('a', { href: '../' }, L('Ementa completa', 'Full syllabus')), ' · ',
      h('a', { href: '/code-fauna/privacidade/' + L('', '#en') }, L('Privacidade', 'Privacy')), ' · ',
      h('a', { href: '/code-fauna/termos/' + L('', '#en') }, L('Termos de uso', 'Terms of use')))));
}

// Diário de campo: as regras de cada missão concluída e a calibração das previsões
function telaDiario() {
  const st = E.estado();
  const prevs = Object.values(st.missoes).flatMap(r => Object.values(r.previsoes || {})).filter(p => p && typeof p === 'object');
  const cal = calibracao(prevs);
  const nomes = [t('certeza1'), t('certeza2'), t('certeza3')];
  let leitura = L('Faça previsões nas missões: aqui aparece o quanto a sua certeza combina com os acertos.', 'Make predictions in the missions: this is where you see how well your confidence matches your hits.');
  const [n1, , n3] = cal.niveis;
  if (cal.total >= 4) {
    const taxa = n => n.total ? n.certas / n.total : null;
    if (n3.total >= 2 && taxa(n3) < 0.6) leitura = L('Quando você diz “tenho certeza”, ainda erra bastante. Normal: a estatística vive de intuições que enganam. Antes de cravar, procure o que poderia puxar o resultado para o outro lado.', 'When you say “I\'m sure”, you still miss quite often. That\'s normal: statistics is full of misleading intuitions. Before committing, look for what could pull the result the other way.');
    else if (n3.total >= 2 && n1.total >= 1 && taxa(n3) > taxa(n1)) leitura = L('Sua certeza está bem calibrada: você acerta mais quando diz que tem certeza. É isso que se espera de quem investiga.', 'Your confidence is well calibrated: you get more right when you say you\'re sure. That\'s what we expect from an investigator.');
    else leitura = L('Ainda poucas previsões para dizer muito. Continue registrando a sua certeza com honestidade.', 'Still too few predictions to say much. Keep recording your confidence honestly.');
  }
  const blocosRegras = C.mundos.map(m => h('section', { class: 'diario-mundo' },
    h('h2', {}, `${t('mundo', { n: m.numero })} · `, h('span', { lang: 'en' }, m.nome)),
    m.missoes.map(id => {
      const def = C.missoes[id], r = st.missoes[id];
      const regras = [...def.etapas, def.transferencia].map((et, i) => (r?.etapas?.[i] || (et === def.transferencia && r?.transf)) && et.regra ? et.regra : null).filter(Boolean);
      return h('div', { class: `pagina-diario ${r?.concluida ? '' : 'vazia'}` },
        h('h3', {}, tx(def.titulo)),
        r?.concluida && def.diario ? rico(def.diario, 'p', { class: 'diario-regra' }) : h('p', { class: 'small' }, L('Página em branco: conclua a missão para escrever aqui.', 'Blank page: complete the mission to write here.')),
        regras.length ? h('ul', { class: 'diario-notas' }, regras.map(rg => rico(rg, 'li'))) : null);
    })));
  limpar(raiz).append(h('article', { class: 'diario envelope' },
    h('a', { class: 'voltar', href: '#/mapa' }, '← ', t('voltarMapa')),
    h('p', { class: 'sobre' }, 'Finch.stat'),
    h('h1', { tabindex: '-1' }, t('diario')),
    h('p', { class: 'lead' }, L('O que você descobriu em campo, com as palavras certas. Volte aqui antes de uma missão nova.', 'What you found in the field, in the right words. Come back here before a new mission.')),
    h('section', { class: 'cartao calibracao', 'aria-labelledby': 'cal-t' },
      h('h2', { id: 'cal-t' }, L('Suas previsões', 'Your predictions')),
      h('table', { class: 'tab-dados tab-mini' },
        h('caption', {}, L('Acertos por grau de certeza', 'Hits by level of confidence')),
        h('thead', {}, h('tr', {}, [L('Certeza', 'Confidence'), L('Previsões', 'Predictions'), L('Certas', 'Right'), ''].map(c => h('th', { scope: 'col' }, c)))),
        h('tbody', {}, cal.niveis.map((n, k) => h('tr', {}, h('th', { scope: 'row' }, nomes[k]), h('td', { class: 'num' }, n.total), h('td', { class: 'num' }, n.certas),
          h('td', {}, n.total ? h('progress', { max: n.total, value: n.certas, 'aria-label': L(`${n.certas} de ${n.total}`, `${n.certas} of ${n.total}`) }) : '—'))))),
      h('p', {}, leitura),
      cal.surpresas ? h('p', { class: 'small' }, L(`Surpresas que ensinaram (tinha certeza e não era): ${cal.surpresas}.`, `Surprises that taught you (sure, but it wasn't so): ${cal.surpresas}.`)) : null),
    ...blocosRegras));
}

// ---------- rotas ----------
function rota() {
  encerrarTela?.(); encerrarTela = null;
  const [, tela, id] = (location.hash || '').match(/^#\/([\w-]+)(?:\/([\w-]+))?/) || [];
  const st = E.estado();
  const temProgresso = Object.keys(st.missoes).length > 0;
  document.title = t('titulo');
  if (tela === 'antes' || (!tela && !st.antesVisto && !temProgresso)) telaAntes();
  else if (tela === 'licao' && C.missoes[id]) {
    document.title = `${tx(C.missoes[id].titulo)} · Finch.stat`;
    encerrarTela = mostrarLicao(C, id, raiz, { aoComecar: () => { location.hash = `#/missao/${id}`; } });
  } else if (tela === 'missao' && C.missoes[id]) {
    if (!st.licoes[id] && !st.missoes[id]) { location.replace(`#/licao/${id}`); return; }
    document.title = `${tx(C.missoes[id].titulo)} · Finch.stat`;
    const prox = C.ordem[C.ordem.indexOf(id) + 1];
    encerrarTela = abrirMissao(C, id, raiz, {
      aoTerminar: () => { location.hash = '#/mapa'; },
      aoProxima: prox ? () => { location.hash = `#/missao/${prox}`; } : null,
    });
  } else if (tela === 'certificado') {
    document.title = `${L('Certificado', 'Certificate')} · Finch.stat`;
    telaCertificado(C, raiz);
  } else if (tela === 'revisao') {
    document.title = `${L('Revisão', 'Review')} · Finch.stat`;
    encerrarTela = telaRevisao(C, raiz);
  } else if (tela === 'diario') {
    document.title = `${t('diario')} · Finch.stat`;
    telaDiario();
  } else telaMapa();
  marcarMenu();
  const h1 = raiz.querySelector('h1');
  if (h1) h1.focus({ preventScroll: true });
  scrollTo(0, 0);
}

async function iniciar() {
  E.carregar();
  setLang(idiomaInicial());
  aplicarAjustes();
  montarTopo();
  try { C = await carregarConteudo(); }
  catch { limpar(raiz).append(h('p', { class: 'envelope' }, t('erroCarregar'))); return; }
  addEventListener('hashchange', rota);
  rota();
  iniciarMetricas();
  iniciarConta(() => {
    montarTopo();
    const tela = (location.hash.match(/^#\/([\w-]+)/) || [])[1];
    if (tela !== 'missao' && tela !== 'revisao') rota();
  });
}
iniciar();
