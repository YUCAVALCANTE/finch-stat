// Finch.stat: tela focada das lições, missões e do diagnóstico (o mesmo jeito do Coral.py e do Silk.web):
// topo com "fechar", trilha e contador; barra de progresso; conteúdo no centro; botão principal fixo embaixo.
import { L } from './i18n.js';
import { nomeCurto } from './nomes.js';
import { h, limpar } from './ui.js';
import { imagemLugar } from './mapa.js';
import { finchAnimado } from './mascote.js';
import { gestoDeEspera } from './espera.js';
import { som } from './sons.js';

export function abrirFoco(raiz, { trilha, contador, fechar = '#/', mundo }) {
  document.body.classList.add('em-foco');
  const barra = h('div', { class: 'foco-barra-int' });
  const corpo = h('div', { class: 'foco-corpo' });
  const rodape = h('div', { class: 'foco-rodape-int' });
  rodape.addEventListener('click', e => { if (e.target.closest('.btn.primario')) som('pagina'); }); // se o botão já tocou acerto, erro ou fim, este fica quieto
  const cont = h('p', { class: 'foco-contador' }, contador || '');
  // o Finch pousado na foto do lugar: dá um oi para quem fica parado
  const ave = finchAnimado({ tamanho: 'pouso' });
  const poleiro = h('div', { class: 'lugar-finch' }, ave.el);
  limpar(raiz).append(h('div', { class: 'foco' },
    h('header', { class: 'foco-topo' },
      h('a', { class: 'foco-fechar', href: fechar, 'aria-label': L('Fechar e voltar ao início', 'Close and go back home') }, h('span', { 'aria-hidden': 'true' }, '×')),
      h('a', { class: 'voltar-cf foco-cf', href: '/code-fauna/', 'aria-label': L('Voltar para a Code Fauna', 'Back to Code Fauna') }, h('span', { 'aria-hidden': 'true' }, '<'), h('span', { class: 'vt', 'aria-hidden': 'true' }, ' Code Fauna')),
      h('p', { class: 'foco-trilha' }, h('b', {}, 'Finch.stat'), h('span', { 'aria-hidden': 'true' }, ' / '), h('span', { class: 'visualmente-oculto' }, ' · '), trilha || ''),
      cont),
    h('div', { class: 'foco-barra', role: 'progressbar', 'aria-label': L('Progresso', 'Progress'), 'aria-valuemin': '0', 'aria-valuemax': '100', 'aria-valuenow': '0' }, barra),
    h('div', { class: 'foco-conteudo' }, corpo,
      // o lugar do mapa onde a pessoa está, como desenho solto entre as páginas
      mundo ? h('figure', { class: 'foco-lugar', 'aria-hidden': 'true' }, poleiro, h('img', { src: imagemLugar(mundo.numero), alt: '', width: 440, height: 330 }), h('figcaption', {}, nomeCurto(mundo.nome))) : null),
    h('footer', { class: 'foco-rodape' }, rodape)));
  if (mundo) gestoDeEspera(poleiro, () => true, () => { ave.reagir('feliz'); ave.falar(); });
  const caixaBarra = barra.parentElement;
  return {
    corpo, rodape,
    progresso(frac) {
      const p = Math.max(0, Math.min(1, frac));
      barra.style.width = `${(p * 100).toFixed(1)}%`;
      caixaBarra.setAttribute('aria-valuenow', String(Math.round(p * 100)));
    },
    contador(txt) { cont.textContent = txt; },
  };
}

export function fecharFoco() { document.body.classList.remove('em-foco'); }
