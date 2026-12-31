// Finch.stat: os sons do jogo, calculados na hora com Web Audio, sem nenhum arquivo. Lápis no caderno de campo e assobio.
// Dois controles nos ajustes: os sons do jogo e a voz do bicho. Nada toca antes do primeiro toque da pessoa.
let ligado = true, voz = true, a = null, ultimo = 0;
export const somLigado = () => ligado;
export const vozLigada = () => voz;
export function ligarSons(sons, bicho) { ligado = !!sons; voz = !!bicho; }

const vezes = (n, f) => { for (let i = 0; i < n; i++) f(i); };
const mesa = (a, saida) => {
  const tom = (f, t, d, v, tipo = 'sine', { ate = f, ataque = 0.006, meio = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(); o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (meio) o.frequency.exponentialRampToValueAtTime(meio, t + d * 0.4);
    o.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(g).connect(saida); o.start(t); o.stop(t + d + 0.03);
  };
  const sopro = (t, d, v, f, { ate = f, q = 1, ataque = 0.01, tipo = 'bandpass' } = {}) => {
    const n = Math.ceil(a.sampleRate * d), b = a.createBuffer(1, n, a.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1;
    const s = a.createBufferSource(), k = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; k.type = tipo; k.Q.value = q; k.frequency.setValueAtTime(f, t); k.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    s.connect(k).connect(g).connect(saida); s.start(t);
  };
  return { tom, sopro, a, saida };
};
const VOLUME = {certo: 0.3, erro: 0.38, pagina: 0.66, fim: 0.27, bicho: 0.46};
const SONS = {
  pagina: ({ sopro }, t) => { sopro(t, .16, .35, 2600, { ate: 1500, ataque: .05 }); vezes(2, i => sopro(t + .2 + i * .07, .05, .5, 4300, { q: 2 })); return .4; },
  certo: ({ tom, sopro }, t) => { sopro(t, .06, .4, 4300, { q: 2 }); tom(1175, t + .08, .16, .35, 'sine', { ate: 1230, ataque: .02 }); tom(1568, t + .25, .45, .35, 'sine', { meio: 1600, ate: 1560, ataque: .03 }); return .8; },
  erro: ({ tom, sopro }, t) => { vezes(3, i => sopro(t + i * .07, .06, .4, 3000 + i * 400, { q: 2 })); tom(1175, t + .22, .4, .3, 'sine', { ate: 830, ataque: .03 }); return .7; },
  fim: ({ tom, sopro }, t) => { [1047, 1319, 1568, 1319, 1760, 2093].forEach((f, i) => { tom(f, t + i * .17, i > 4 ? .9 : .19, .32, 'sine', { ate: f * 1.02, ataque: .02 }); sopro(t + i * .17, .1, .06, f * 2); }); return 1.9; },
  bicho: ({ tom }, t) => { vezes(9, i => tom(3100 + (i % 2) * 500, t + i * .085, .06, .3, 'sine', { ate: 4300 - (i % 3) * 500 })); vezes(6, i => tom(5000 - i * 260, t + .85 + i * .055, .045, .28, 'sine', { ate: 3400 - i * 120 })); tom(2600, t + 1.25, .3, .32, 'sine', { meio: 4400, ate: 2900, ataque: .02 }); return 1.6; } 
};
function tocar(nome) {
  if (document.hidden || (navigator.userActivation && !navigator.userActivation.hasBeenActive)) return;
  try {
    a ||= new (window.AudioContext || window.webkitAudioContext)();
    if (a.state === 'suspended') a.resume();
    const g = a.createGain(); g.gain.value = VOLUME[nome]; g.connect(a.destination);
    SONS[nome](mesa(a, g), a.currentTime + 0.02);
  } catch { /* sem áudio, sem problema */ }
}
/** certo, erro, pagina ou fim. Dois sons no mesmo instante viram um só. */
export function som(nome) {
  if (!ligado || performance.now() - ultimo < 250) return;
  ultimo = performance.now(); tocar(nome);
}
let falou = 0;
export function vozDoBicho() {
  if (!voz || performance.now() - falou < 900) return;
  falou = performance.now(); tocar('bicho');
}
