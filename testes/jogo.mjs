// Finch.stat · ponta a ponta do jogo: um navegador joga as 8 missões do MVP até o fim, com as respostas
// tiradas do próprio conteúdo (e das contas da logica.js), e confere diário, certificado, revisão,
// métricas sem envio em localhost, ausência de erros no console e acessibilidade (axe, se instalado).
// Uso: node testes/jogo.mjs http://localhost:8765/   (servidor na raiz do repositório)
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import * as M from '../js/jogo/logica.js';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
let AXE = null;
try { AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8'); } catch { /* axe opcional localmente */ }

const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const ler = f => JSON.parse(fs.readFileSync(path.join(RAIZ, f), 'utf8'));
const MUNDOS = ler('conteudo/mundos.json').mundos;
const IDS = MUNDOS.flatMap(m => m.missoes);
const DEF = Object.fromEntries(IDS.map(id => [id, ler(`conteudo/missoes/${id}.json`)]));

let falhas = 0, oks = 0;
const ok = (cond, msg) => { if (cond) { oks++; } else { falhas++; console.log('  FALHOU:', msg); } };

// Como cumprir a meta das bancadas que pedem mexer em pontos (teclas por ponto)
const MOVER = {
  'o-centro-que-engana:0': [[9, 'End']],
  'o-centro-que-engana:1': [[7, 'End'], [8, 'End'], [9, 'End']],
  'duas-estacoes:2': [[8, 'End']],
};

async function cumprirBancada(p, b, chave) {
  const corpo = p.locator('.bancada-bloco .bancada-corpo').last();
  if (b.tipo === 'classificar') {
    const itens = corpo.locator('.cl-item');
    for (let i = 0; i < b.itens.length; i++) await itens.nth(i).locator(`input[value="${b.itens[i].certa}"]`).check();
    await corpo.locator('.acoes button').click();
  } else if (b.tipo === 'amostragem') {
    const meta = b.meta;
    if (meta.tipo === 'revelar') {
      for (const m of meta.metodos) {
        await corpo.locator(`.metodos .metodo-${m}`).click();
        await corpo.locator('.contar').click();
      }
      await corpo.locator('.censo').click();
    } else if (meta.tipo === 'repetir') {
      for (const plano of meta.planos) {
        const [m, n] = plano.split(':');
        if (b.ns) await corpo.locator('.seletor-n .chip', { hasText: `n = ${n}` }).click();
        await corpo.locator(`.repetir .metodo-${m}`).click();
      }
    }
  } else if (b.tipo === 'distribuicao') {
    for (const [i, tecla] of MOVER[chave] || []) {
      const pt = corpo.locator('.ponto').nth(i);
      await pt.focus();
      await p.keyboard.press(tecla);
    }
  } else if (b.tipo === 'boxplot') {
    const q = M.quartis(b.valores);
    const ins = corpo.locator('.campos-box input');
    await ins.nth(0).fill(String(q.q1).replace('.', ','));
    await ins.nth(1).fill(String(q.q2).replace('.', ','));
    await ins.nth(2).fill(String(q.q3).replace('.', ','));
    await corpo.locator('.acoes button').click();
  } else if (b.tipo === 'correlacao') {
    for (let k = 0; k < b.meta.acertos; k++) {
      const rd = b.rodadas[k];
      const r = M.nuvem(rd.alvo, rd.n || 40, rd.semente).r;
      const v = Math.round(r * 20) / 20;
      await corpo.locator('input[type=range]').evaluate((el, val) => { el.value = String(val); el.dispatchEvent(new Event('input')); }, v);
      await corpo.locator('.acoes .btn.primario').click();
      if (k < b.meta.acertos - 1) await corpo.locator('.acoes .btn.primario').click();
    }
  } else if (b.tipo === 'arrastar') {
    const pt = corpo.locator('.ponto.movel');
    await pt.focus();
    for (let i = 0; i < 4; i++) await p.keyboard.press('Shift+ArrowRight');
    for (let i = 0; i < 17; i++) await p.keyboard.press('Shift+ArrowDown');
  } else if (b.tipo === 'grupos' || b.tipo === 'contingencia') {
    await corpo.locator('.acoes button').first().click();
  }
}

async function responder(p, r) {
  if (!r || r.tipo === 'meta') return;
  const bloco = p.locator('.resposta');
  if (r.tipo === 'escolha') {
    const certa = r.opcoes.findIndex(o => o.ok);
    // primeiro uma errada (se houver), para exercitar o retorno de erro
    const errada = r.opcoes.findIndex(o => !o.ok);
    if (errada >= 0) await bloco.locator('.opcao').nth(errada).click();
    await bloco.locator('.opcao').nth(certa).click();
  } else if (r.tipo === 'numero') {
    const alvo = M.valorEsperado(r);
    await bloco.locator('input').fill('abc');
    await bloco.locator('button').click();
    ok(await p.locator('.retorno-aviso').count() > 0, 'número inválido avisa');
    await bloco.locator('input').fill(M.fmt(alvo, 2));
    await bloco.locator('input').press('Enter');
  }
}

async function jogarMissao(p, id) {
  const def = DEF[id];
  await p.goto(`${BASE}jogar/#/licao/${id}`);
  await p.waitForSelector('.licao h1');
  ok((await p.locator('.termo').count()) === def.licao.termos.length, `${id}: lição mostra os termos`);
  await p.locator('.licao .acoes .btn.primario').click();
  await p.waitForSelector('.missao h1');
  const etapas = [...def.etapas, def.transferencia];
  for (let i = 0; i < etapas.length; i++) {
    const et = etapas[i];
    await p.waitForSelector('.etapa-rotulo');
    ok(!(await p.locator('.bancada-area > .acoes .btn.primario').isVisible()), `${id}.${i}: “Seguir” só aparece depois de resolver`);
    if (et.previsao) {
      ok(await p.locator('.bancada-bloco').isHidden(), `${id}.${i}: bancada escondida antes da previsão`);
      await p.locator('.previsao .opcao').nth(et.previsao.certa === 0 ? 1 : 0).click(); // previsão errada de propósito
      await p.locator('.previsao .certeza-3').click();
      await p.locator('.previsao .btn.primario').click();
    }
    if (et.bancada) await cumprirBancada(p, et.bancada, `${id}:${i}`);
    await responder(p, et.resposta);
    const seguir = p.locator('.bancada-area > .acoes .btn.primario');
    await seguir.waitFor({ state: 'visible', timeout: 5000 }).catch(() => {});
    ok(await seguir.isVisible(), `${id}: etapa ${i + 1} resolvida`);
    if (!(await seguir.isVisible())) { console.log(await p.locator('.bancada-area').innerText()); return false; }
    if (et.previsao) ok(await p.locator('.prev-retorno').count() === 1, `${id}.${i}: retorno da previsão aparece`);
    if (et.regra) ok(await p.locator('.regra').count() >= 1, `${id}.${i}: regra para o diário`);
    if (et.resposta) ok(await p.locator('.bancada-area .retorno-ok.retorno-com-ave .finch-vivo').count() >= 1, `${id}.${i}: Finch reage ao acerto`);
    await seguir.click();
  }
  await p.waitForSelector('.resultado h2');
  ok(/Nível|Level/.test(await p.locator('.resultado h2').innerText()), `${id}: tela de resultado`);
  ok(await p.locator('.resultado .finch-vivo').count() === 1, `${id}: Finch comemora no resultado`);
  return true;
}

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale: 'pt-BR', viewport: { width: 1280, height: 900 } });
  const p = await ctx.newPage();
  const erros = [], envios = [];
  p.on('pageerror', e => erros.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/404|Failed to load resource/.test(m.text())) erros.push(m.text()); });
  p.on('request', r => { if (/supabase\.co/.test(r.url())) envios.push(r.url()); });

  await p.goto(`${BASE}jogar/`);
  await p.waitForSelector('.abertura-tela h1');
  // abertura em cena: três falas do Finch e só então o botão da primeira missão
  ok(await p.locator('.abertura-tela .finch-vivo').count() === 1, 'abertura mostra o Finch animado');
  ok(await p.locator('.abertura-tela a.btn.primario').isHidden(), 'botão de começar aparece só depois das falas');
  await p.click('.abertura-tela button.btn.primario');
  await p.click('.abertura-tela button.btn.primario');
  ok(await p.locator('.abertura-tela a.btn.primario').isVisible(), 'na última fala aparece o botão de começar');
  ok((await p.locator('.abertura-tela a.btn.primario').getAttribute('href')) === '#/licao/fichas-da-bruma', 'começar leva à primeira lição');
  ok(await p.locator('html').getAttribute('lang') === 'pt-BR', 'idioma inicial PT');
  for (const id of IDS) { console.log('·', id); if (!(await jogarMissao(p, id))) break; }

  // estado depois de jogar tudo
  const st = await p.evaluate(() => JSON.parse(localStorage.getItem('finch-stat:v1')));
  ok(IDS.every(id => st.missoes[id]?.concluida), 'todas as missões concluídas no progresso');
  ok(Object.values(st.missoes).some(r => Object.values(r.previsoes).some(x => x.conf === 3 && !x.certa)), 'previsões com certeza guardadas');

  await p.goto(`${BASE}jogar/#/mapa`);
  await p.waitForSelector('.cert-cta');
  ok(await p.locator('.mapa-ilustrado .finch-vivo').count() === 1, 'Finch pousado no mapa');
  ok(await p.locator('.missao-link.concluida').count() === IDS.length, 'mapa mostra as missões concluídas');
  ok(await p.locator('.conq.ganha').count() >= 5, 'insígnias de mundo e de surpresa ganhas');

  await p.goto(`${BASE}jogar/#/diario`);
  await p.waitForSelector('.diario-regra');
  ok(await p.locator('.diario-regra').count() === IDS.length, 'diário com uma regra por missão');
  ok(await p.locator('.calibracao table tbody tr').count() === 3, 'calibração por grau de certeza');

  await p.goto(`${BASE}jogar/#/certificado`);
  await p.waitForSelector('.certificado');
  ok(/8 missões/.test(await p.locator('.certificado').innerText()), 'certificado cita as 8 missões');

  // revisão: um dia depois, as perguntas vencem
  await p.evaluate(() => { const s = JSON.parse(localStorage.getItem('finch-stat:v1')); for (const r of Object.values(s.missoes)) r.concluidaEm -= 2 * 86400000; localStorage.setItem('finch-stat:v1', JSON.stringify(s)); });
  await p.goto(`${BASE}jogar/#/revisao`);
  await p.reload();
  await p.waitForSelector('.rev-item');
  ok(/Revisão do dia|Daily review/.test(await p.locator('h1').innerText()), 'revisão espaçada abre com perguntas vencidas');

  // inglês
  await p.goto(`${BASE}jogar/?lang=en#/mapa`);
  await p.waitForSelector('.mundos');
  ok(/Where does the investigation start/.test(await p.locator('h1').innerText()), 'tela em inglês');

  // celular sem rolagem lateral, numa missão com mapa
  const cel = await b.newContext({ viewport: { width: 375, height: 800 }, locale: 'pt-BR', reducedMotion: 'reduce' });
  const pc = await cel.newPage();
  await pc.goto(`${BASE}jogar/#/licao/censo-ou-amostra`);
  await pc.waitForSelector('.licao');
  await pc.locator('.licao .acoes .btn.primario').click();
  await pc.waitForSelector('.etapa-rotulo');
  ok(await pc.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'celular sem rolagem lateral');
  await pc.goto(`${BASE}jogar/#/antes`);
  await pc.waitForSelector('.abertura-tela .m-corpo');
  ok(await pc.evaluate(() => getComputedStyle(document.querySelector('.m-corpo')).animationName) === 'none', 'com reduzir movimento o Finch fica parado');
  ok(await pc.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'abertura no celular sem rolagem lateral');

  // acessibilidade (axe), se disponível
  if (AXE) {
    const actx = await b.newContext({ locale: 'pt-BR', bypassCSP: true, reducedMotion: 'reduce' });
    const salvo = await p.evaluate(() => localStorage.getItem('finch-stat:v1'));
    await actx.addInitScript(v => { if (!localStorage.getItem('finch-stat:v1')) localStorage.setItem('finch-stat:v1', v); }, salvo);
    const pa = await actx.newPage();
    for (const url of ['jogar/#/antes', 'jogar/#/mapa', 'jogar/#/diario', 'jogar/#/licao/o-centro-que-engana', 'jogar/#/missao/censo-ou-amostra', 'jogar/#/certificado']) {
      await pa.goto(BASE + url); await pa.waitForTimeout(500);
      await pa.addScriptTag({ content: AXE });
      const r = await pa.evaluate(() => window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] } }));
      const graves = r.violations.filter(v => ['serious', 'critical'].includes(v.impact));
      graves.forEach(v => console.log('  axe', url, v.id, v.nodes.slice(0, 3).map(n => n.target.join(' ')).join(' | ')));
      ok(!graves.length, `acessibilidade sem violações graves em ${url}`);
    }
  } else console.log('  (axe-core não instalado: pulando acessibilidade)');

  ok(!envios.length, `nada enviado ao Supabase em localhost (${envios.length})`);
  ok(!erros.length, `sem erros no console: ${erros.slice(0, 3).join(' | ')}`);
  await b.close();
  console.log(`${oks} verificações ok, ${falhas} falharam`);
  process.exit(falhas ? 1 : 0);
})();
