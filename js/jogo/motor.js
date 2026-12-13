// Finch.stat: a lição "Antes de começar" e o fluxo de uma missão
// (abertura → etapas com previsão, bancada e resposta → caso novo → resultado), com o caderno de palavras ao lado.
import { t, tx, L } from './i18n.js';
import { h, anunciar, limpar, fala, retorno, escolha, rico } from './ui.js';
import { finchAnimado } from './mascote.js';
import * as E from './estado.js';
import { criarBancada } from './bancadas.js';
import { ev } from './metricas.js';
import { idsGanhas, novasDesde, avisoNovas } from './conquistas.js';
import { conferirNumero, nivel, xp, fmt } from './logica.js';

// ---------- caderno (palavras da missão) ----------
export function cartaoTermo(tm, compacto = false) {
  return h('div', { class: `termo${compacto ? ' compacto' : ''}` },
    h('p', { class: 'termo-nome' }, tx(tm.termo)),
    rico(tm.def, 'p', { class: 'termo-def' }),
    compacto ? null : h('dl', { class: 'termo-ex' },
      tm.dia ? h('div', {}, h('dt', {}, t('noDiaADia')), rico(tm.dia, 'dd')) : null,
      tm.reserva ? h('div', {}, h('dt', {}, t('naReserva')), rico(tm.reserva, 'dd')) : null));
}

// ---------- pistas em degraus (a última é um exemplo resolvido) ----------
export function blocoPistas(pistas, { aoAbrir }) {
  let abertas = 0;
  const lista = h('ol', { class: 'pistas-lista' });
  const botao = h('button', { class: 'btn alt mini', type: 'button' });
  const atualizar = () => {
    botao.textContent = t('pista', { a: Math.min(abertas + 1, pistas.length), b: pistas.length });
    botao.hidden = abertas >= pistas.length;
  };
  botao.addEventListener('click', () => {
    const i = abertas++;
    const ultimo = i === pistas.length - 1;
    const item = h('li', { class: ultimo ? 'pista exemplo' : 'pista' }, h('p', { class: 'pista-rotulo' }, ultimo ? t('exemploComentado') : t('pistaN', { n: i + 1 })), rico(pistas[i]));
    lista.append(item);
    aoAbrir(abertas, ultimo);
    atualizar();
    anunciar(tx(pistas[i]));
    if (botao.hidden) { item.setAttribute('tabindex', '-1'); item.focus(); } else botao.focus();
  });
  atualizar();
  return h('div', { class: 'pistas' }, lista, pistas.length ? botao : null);
}

// ---------- previsão com grau de certeza ----------
function blocoPrevisao(prev, salvo, aoRegistrar) {
  let escolhida = salvo?.op ?? null, conf = salvo?.conf ?? null;
  const msg = h('p', { class: 'small', 'aria-live': 'polite' }, salvo ? t('previsaoGuardada') : '');
  const ops = h('div', { class: 'opcoes prev-opcoes', role: 'radiogroup', 'aria-label': tx(prev.pergunta) });
  const botoesOp = prev.opcoes.map((o, i) => {
    const b = h('button', { class: 'opcao', type: 'button', role: 'radio', 'aria-checked': String(escolhida === i), disabled: salvo ? true : null,
      onclick: () => { escolhida = i; botoesOp.forEach((x, k) => x.setAttribute('aria-checked', String(k === i))); } },
    h('span', { class: 'opcao-letra', 'aria-hidden': 'true' }, 'ABCDE'[i]), rico(o.texto || o, 'span'));
    ops.append(b);
    return b;
  });
  const nomes = [t('certeza1'), t('certeza2'), t('certeza3')];
  const confs = h('div', { class: 'certezas', role: 'radiogroup', 'aria-label': t('certeza') });
  const botoesConf = nomes.map((nm, k) => {
    const b = h('button', { class: `chip certeza-${k + 1}`, type: 'button', role: 'radio', 'aria-checked': String(conf === k + 1), disabled: salvo ? true : null,
      onclick: () => { conf = k + 1; botoesConf.forEach((x, j) => x.setAttribute('aria-checked', String(j === k))); } }, nm);
    confs.append(b);
    return b;
  });
  const registrar = h('button', { class: 'btn primario', type: 'button', hidden: !!salvo, onclick: () => {
    if (escolhida == null || conf == null) { msg.textContent = t('previsaoPede'); return; }
    const p = { op: escolhida, conf, certa: escolhida === prev.certa };
    [...botoesOp, ...botoesConf].forEach(b => { b.disabled = true; });
    registrar.hidden = true;
    msg.textContent = t('previsaoGuardada');
    aoRegistrar(p);
  } }, t('registrarPrevisao'));
  return h('section', { class: 'previsao' },
    h('h3', {}, t('previsaoTitulo')), rico(prev.pergunta),
    ops, h('p', { class: 'certeza-rot' }, t('certeza')), confs, h('div', { class: 'acoes esq' }, registrar), msg);
}
function retornoPrevisao(prev, p) {
  if (!p) return null;
  const titulo = p.certa ? t('previsaoCerta') : p.conf === 3 ? t('previsaoSurpresa') : t('previsaoErrada');
  return h('div', { class: `prev-retorno ${p.certa ? 'certa' : 'errada'}` }, h('p', { class: 'prev-tit' }, titulo),
    h('p', {}, L('Você previu: ', 'You predicted: '), h('b', {}, tx(prev.opcoes[p.op].texto || prev.opcoes[p.op])), '. ', L('O certo: ', 'Correct: '), h('b', {}, tx(prev.opcoes[prev.certa].texto || prev.opcoes[prev.certa])), '.'),
    prev.explica ? rico(prev.explica) : null);
}

// ---------- lição ----------
export function mostrarLicao(C, id, raiz, { aoComecar }) {
  const def = C.missoes[id];
  const L0 = def.licao;
  const confRet = h('div', { 'aria-live': 'polite' });
  const sair = () => { E.marcarLicao(id); aoComecar(); };
  let demo = null;
  try { demo = L0.exemplo.bancada ? criarBancada({ ...L0.exemplo.bancada, editavel: L0.exemplo.bancada.editavel ?? true }) : null; } catch { demo = null; }
  ev('licao_inicio', { licao: id, detalhe: 'licao' });
  limpar(raiz).append(h('article', { class: 'licao envelope' },
    h('a', { class: 'voltar', href: '#/mapa' }, '← ', t('voltarMapa')),
    h('p', { class: 'sobre' }, `${t('mundo', { n: def.mundo })} · ${t('licaoTitulo')}`),
    h('h1', { tabindex: '-1' }, tx(def.titulo)),
    h('section', { class: 'cartao' }, h('h2', {}, t('licaoIdeia')), fala(def.quem, ...[].concat(L0.ideia).map(p => rico(p)))),
    L0.termos?.length ? h('section', { class: 'cartao' }, h('h2', {}, t('termosTitulo')), h('div', { class: 'termos' }, L0.termos.map(tm => cartaoTermo(tm)))) : null,
    h('section', { class: 'cartao' }, h('h2', {}, t('exemploResolvido')),
      rico(L0.exemplo.contexto),
      L0.exemplo.passos ? h('ol', { class: 'passos-exemplo' }, L0.exemplo.passos.map(p => rico(p, 'li'))) : null,
      demo ? demo.el : null,
      L0.exemplo.conclusao ? rico(L0.exemplo.conclusao, 'p', { class: 'conclusao' }) : null),
    h('section', { class: 'cartao' }, h('h2', {}, t('confira')), rico(L0.confira.pergunta),
      escolha(L0.confira.opcoes, (o, i, b) => {
        b.classList.add(o.ok ? 'certa' : 'errada');
        limpar(confRet).append(retorno(o.ok ? 'ok' : 'nao', o.ok ? t('ok') : t('nao'), o.fb));
      }), confRet),
    h('div', { class: 'acoes' },
      h('button', { class: 'btn primario', type: 'button', onclick: sair }, t('comecarMissao')),
      h('button', { class: 'btn alt', type: 'button', onclick: sair }, t('pularLicao')))));
  return () => {};
}

// ---------- missão ----------
export function abrirMissao(C, id, raiz, { aoTerminar, aoProxima }) {
  const def = C.missoes[id];
  const etapas = [...def.etapas, { ...def.transferencia, transferencia: true }];
  const total = def.etapas.length;
  const reg = E.missao(id);
  let passo = reg.passo > 0 && reg.passo < etapas.length ? reg.passo : 0;
  const retomou = passo > 0;
  const conquistasAntes = idsGanhas(C, E.estado());
  const exercicio = i => `${id.slice(0, 16)}.${i < total ? i + 1 : 'T'}`;
  ev('licao_inicio', { licao: id, detalhe: retomou ? 'retomou' : '' });

  const caderno = h('aside', { class: 'caderno', 'aria-labelledby': 'cad-t' },
    h('h2', { id: 'cad-t', class: 'painel-titulo' }, t('caderno')), h('p', { class: 'painel-ajuda' }, t('cadernoTx')),
    ...(def.licao.termos || []).map(tm => h('details', { class: 'termo-det' }, h('summary', {}, tx(tm.termo)), cartaoTermo(tm, true))),
    h('p', { class: 'small' }, h('a', { href: `#/licao/${id}` }, L('Rever a lição', 'Review the lesson'))));
  const progresso = h('ol', { class: 'passos', 'aria-label': L('Etapas da missão', 'Mission steps') });
  const area = h('section', { class: 'bancada-area' });
  limpar(raiz).append(h('div', { class: 'missao' },
    h('header', { class: 'missao-topo envelope' },
      h('a', { class: 'voltar', href: '#/mapa' }, '← ', t('voltarMapa')),
      h('p', { class: 'sobre' }, t('mundo', { n: def.mundo })),
      h('h1', { tabindex: '-1' }, tx(def.titulo)),
      progresso),
    h('div', { class: 'missao-grade envelope' }, area, caderno)));

  const atualizarPassos = () => {
    limpar(progresso).append(...etapas.map((e, i) => h('li', {
      class: i < passo ? 'feito' : i === passo ? 'atual' : '', 'aria-current': i === passo ? 'step' : null,
    }, h('span', { class: 'visualmente-oculto' }, e.transferencia ? t('transferencia') : t('etapa', { a: i + 1, b: total })),
      h('span', { 'aria-hidden': 'true' }, e.transferencia ? '★' : String(i + 1)))));
  };

  function mostrar(i) {
    passo = i;
    E.salvarPasso(id, i);
    atualizarPassos();
    const et = etapas[i];
    let pistaMax = 0, demo = false, resolvida = false;
    const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
    const seguir = h('button', { class: 'btn primario', type: 'button', hidden: true, onclick: () => (i + 1 < etapas.length ? mostrar(i + 1) : terminar()) }, i + 1 < etapas.length ? t('seguir') : L('Ver o resultado', 'See the result'));
    const falhou = detalhe => ev('resposta', { licao: id, exercicio: exercicio(i), acertou: false, detalhe });
    let previsto = reg.previsoes?.[i] || null;
    const resolver = (extra = []) => {
      if (resolvida) return;
      resolvida = true;
      E.registrarEtapa(id, i, { pista: pistaMax, demo, transf: !!et.transferencia });
      ev('resposta', { licao: id, exercicio: exercicio(i), acertou: true, detalhe: demo ? 'exemplo' : `pistas:${pistaMax}` });
      limpar(ret).append(retorno('ok', t('ok'), ...extra, et.concluir),
        et.previsao ? retornoPrevisao(et.previsao, previsto) : null,
        et.regra ? h('div', { class: 'regra' }, h('p', { class: 'regra-tit' }, t('regraTitulo')), rico(et.regra)) : null);
      seguir.hidden = false;
      seguir.focus();
    };
    const pistas = blocoPistas(et.pistas || [], { aoAbrir: (n, ultimo) => { pistaMax = n; if (ultimo) demo = true; } });

    const cabeca = [];
    if (i === 0) cabeca.push(rico(def.abertura, 'p', { class: 'abertura' }));
    if (et.transferencia) cabeca.push(h('div', { class: 'transf-aviso' }, h('h2', {}, t('transfTitulo')), h('p', {}, t('transfTx'))));
    const rotulo = h('p', { class: 'etapa-rotulo' }, et.transferencia ? t('transferencia') : t('etapa', { a: i + 1, b: total }));

    // resposta (escolha ou número); com bancada que tem meta, a pergunta aparece depois da meta
    const blocoResposta = h('div', { class: 'resposta' });
    const montarResposta = () => {
      const r = et.resposta || { tipo: 'meta' };
      if (r.tipo === 'escolha') {
        const grupo = escolha(r.opcoes, (o, k, b) => {
          if (b.classList.contains('errada') || resolvida) return;
          if (o.ok) {
            b.classList.add('certa');
            grupo.querySelectorAll('button').forEach(x => x.setAttribute('aria-disabled', 'true'));
            resolver([o.fb]);
          } else {
            b.classList.add('errada'); b.setAttribute('aria-disabled', 'true');
            E.registrarErro(id, tx(o.fb));
            falhou(`escolha:${'ABCDE'[k]}`);
            limpar(ret).append(retorno('nao', t('nao'), o.fb));
          }
        }, tx(r.pergunta) || null);
        limpar(blocoResposta).append(r.pergunta ? rico(r.pergunta, 'p', { class: 'pergunta-final' }) : null, grupo);
      } else if (r.tipo === 'numero') {
        const inp = h('input', { id: `num-${i}`, type: 'text', inputmode: 'decimal', autocomplete: 'off', class: 'campo-num' });
        const enviar = () => {
          if (resolvida) return;
          const c = conferirNumero(inp.value, r);
          if (c.motivo === 'invalido') { limpar(ret).append(retorno('aviso', t('quase'), t('numeroInvalido'))); inp.focus(); return; }
          if (c.ok) { inp.setAttribute('aria-invalid', 'false'); resolver([L(`${fmt(c.alvo, r.casas ?? 2)}${r.unidade ? ` ${tx(r.unidade)}` : ''}.`, `${fmt(c.alvo, r.casas ?? 2, 'en')}${r.unidade ? ` ${tx(r.unidade)}` : ''}.`)]); return; }
          inp.setAttribute('aria-invalid', 'true');
          E.registrarErro(id, `${inp.value}`);
          falhou(c.erro ? `numero:conhecido:${c.erro.valor}` : 'numero:longe');
          limpar(ret).append(retorno('nao', t('nao'), c.erro ? c.erro.fb : (r.fb || L('Ainda não. Refaça a conta com calma; as pistas ajudam a ver onde está o desvio.', 'Not yet. Redo the calculation calmly; the hints help you see where it went off.'))));
        };
        inp.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); enviar(); } });
        limpar(blocoResposta).append(r.pergunta ? rico(r.pergunta, 'p', { class: 'pergunta-final' }) : null,
          h('p', { class: 'campo' }, h('label', { for: inp.id }, t('suaResposta')), inp, r.unidade ? h('span', { class: 'unidade' }, tx(r.unidade)) : null,
            h('button', { class: 'btn primario', type: 'button', onclick: enviar }, t('responder'))));
      }
    };

    let bancada = null;
    const blocoBancada = h('div', { class: 'bancada-bloco' });
    const montarBancada = () => {
      if (!et.bancada) return;
      bancada = criarBancada(et.bancada, {
        aoMeta: () => {
          anunciar(t('metaFeita'));
          if (!et.resposta || et.resposta.tipo === 'meta') resolver([t('metaFeita')]);
          else { montarResposta(); blocoResposta.hidden = false; blocoResposta.querySelector('button, input')?.focus(); }
        },
        aoErro: d => { falhou(d); },
      });
      limpar(blocoBancada).append(h('h3', { class: 'bancada-tit' }, et.bancada.titulo ? tx(et.bancada.titulo) : t('bancada')), et.bancada.instrucao ? rico(et.bancada.instrucao, 'p', { class: 'instrucao' }) : null, bancada.el);
      if (bancada.pronta() && et.resposta && et.resposta.tipo !== 'meta') { montarResposta(); blocoResposta.hidden = false; }
    };

    const temMeta = et.bancada && (!et.resposta || et.resposta.tipo === 'meta' || et.esperarMeta);
    if (!temMeta) montarResposta(); else blocoResposta.hidden = true;

    const prevBloco = et.previsao ? blocoPrevisao(et.previsao, previsto, p => {
      previsto = p;
      E.registrarPrevisao(id, i, p);
      blocoBancada.hidden = false;
      if (!temMeta) blocoResposta.hidden = false;
      montarBancada();
      blocoBancada.querySelector('button, input, [tabindex="0"]')?.focus();
    }) : null;
    if (et.previsao && !previsto) { blocoBancada.hidden = true; if (!temMeta) blocoResposta.hidden = true; }
    else montarBancada();

    limpar(area).append(...cabeca, rotulo, fala(et.quem || def.quem, ...[].concat(et.pergunta).map(p => rico(p))),
      et.dados ? criarBancada({ tipo: 'tabela', ...et.dados }).el : null,
      prevBloco, blocoBancada, blocoResposta, ret, pistas, h('div', { class: 'acoes' }, seguir));
    const foco = prevBloco && !previsto ? prevBloco.querySelector('.opcao') : area.querySelector('.opcao, input, .bancada-corpo button');
    if (i > 0 || retomou) foco?.focus?.();
  }

  function terminar() {
    E.concluirMissao(id);
    ev('licao_fim', { licao: id, acertou: true });
    const r = E.estado().missoes[id];
    const nv = nivel(r, total) || 1;
    const prevs = Object.values(r.previsoes || {});
    const novas = novasDesde(C, E.estado(), conquistasAntes);
    passo = etapas.length; atualizarPassos();
    const ave = finchAnimado({ tamanho: 'medio', chegar: true });
    setTimeout(() => ave.reagir('feliz', 1400), 950);
    const festa = h('div', { class: 'festa', 'aria-hidden': 'true' }, Array.from({ length: 14 }, (_, n) => h('span', { class: `folha folha-${n % 7}` })));
    limpar(area).append(h('div', { class: 'resultado resultado-com-ave' },
      h('div', { class: 'resultado-ave' }, festa, ave.el),
      h('div', { class: 'resultado-corpo' },
      h('p', { class: 'sobre' }, t('resultadoTitulo')),
      h('h2', { tabindex: '-1' }, t('nivelTitulo', { n: t(`nivel${nv}`) })),
      h('p', {}, t(`nivelExp${nv}`)),
      h('p', { class: 'xp' }, t('xp', { n: xp(r) })),
      prevs.length ? h('p', {}, t('previsoesAcertos', { a: prevs.filter(p => p.certa).length, b: prevs.length })) : null,
      def.diario ? h('div', { class: 'regra grande' }, h('p', { class: 'regra-tit' }, `${t('diario')} · ${tx(def.titulo)}`), rico(def.diario)) : null,
      avisoNovas(novas),
      h('div', { class: 'acoes' },
        aoProxima ? h('button', { class: 'btn primario', type: 'button', onclick: aoProxima }, t('proximaMissao')) : null,
        h('a', { class: 'btn alt', href: '#/diario' }, L('Abrir o diário de campo', 'Open the field journal')),
        h('button', { class: 'btn alt', type: 'button', onclick: () => { E.missao(id).passo = 0; E.salvar(); mostrar(0); } }, t('jogarDeNovo')),
        h('button', { class: 'btn alt', type: 'button', onclick: aoTerminar }, t('voltarMapa'))))));
    area.querySelector('h2').focus();
    anunciar(`${t('resultadoTitulo')}. ${t('nivelTitulo', { n: t(`nivel${nv}`) })}`);
  }

  mostrar(passo);
  if (retomou) anunciar(t('retomando'));
  return () => {};
}
