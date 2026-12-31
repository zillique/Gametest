// Sons du jeu, choisis à l'oreille par le commanditaire (REGLES.md, demande 19). Le son suit l'état du tank, il ne change jamais la conduite.
// ctx peut être le son de la machine ou un OfflineAudioContext (bande-son d'une vidéo) : tout est daté avec t, l'heure du contexte.
export const NOMS = ['moteur', 'chenilles', 'tourelle', 'tir', 'recharge', 'explosion', 'mur', 'blindage', 'lointain'];
const borne = (x, a, b) => Math.max(a, Math.min(b, x)), VSON = 340, RECHARGE = 1.32;   // m/s ; durée du bruit de culasse, qui finit quand le canon est prêt
export async function chargeSons(ctx, base = './sons/') { const B = {}; await Promise.all(NOMS.map(async n => { const r = await fetch(base + n + '.mp3'); if (!r.ok) throw new Error('son absent : ' + n); const a = await r.arrayBuffer(); B[n] = await new Promise((o, k) => ctx.decodeAudioData(a, o, k)); })); return B; }
export function creeSons(ctx, B, { hasard = Math.random } = {}) {
  const sortie = ctx.createGain(), frein = ctx.createDynamicsCompressor(); frein.threshold.value = -12; frein.ratio.value = 5; frein.attack.value = .002; frein.release.value = .22; const marge = ctx.createGain(); marge.gain.value = .76; const bute = ctx.createWaveShaper(), cb = new Float32Array(32769); for (let i = 0; i < cb.length; i++) { const x = (i / 16384 - 1) * 4, a = Math.abs(x); cb[i] = a <= .86 ? x : Math.sign(x) * (.86 + .032 * Math.tanh((a - .86) / .1)); } bute.curve = cb; const quart = ctx.createGain(); quart.gain.value = .25; sortie.connect(frein).connect(marge).connect(quart).connect(bute).connect(ctx.destination);   // marge : l'attaque du canon passe le frein. bute : rien ne change sous 0,86 ; au-dessus, la crete est arrondie sous 0,9 (trois tanks qui tirent ensemble)
  const vivants = new Set(); let suite = null, tir = -99, tour = null, cap = null, pt = null, rTour = 0, loin = null;
  // bruit des autres tanks : quand plusieurs partent dans le meme quart de seconde, chacun baisse un peu
  let recents = []; const autre = (n, t, g = 1, ...k) => { recents = recents.filter(q => Math.abs(q - t) < .25); const v = g * .8 / Math.sqrt(1 + recents.length); recents.push(t); return coup(n, t, v, ...k); };
  const boucle = (n, t) => { const s = ctx.createBufferSource(), v = ctx.createGain(); s.buffer = B[n]; s.loop = true; v.gain.value = 0; s.connect(v).connect(sortie); s.start(t, hasard() * B[n].duration * .9); return { s, v }; };
  // un bruit : volume, départ, côté (-1 gauche, 1 droite), éloignement en m (plus sourd et plus faible)
  function coup(n, t, g = 1, cote = 0, dist = 0) { const s = ctx.createBufferSource(), v = ctx.createGain(), f = ctx.createBiquadFilter(), p = ctx.createStereoPanner?.(); s.buffer = B[n]; f.type = 'lowpass'; f.frequency.value = borne(18000 / (1 + dist / 45), 900, 18000); v.gain.value = g / (1 + dist / 60); s.connect(f).connect(v); if (p) { p.pan.value = borne(cote, -.85, .85); v.connect(p).connect(sortie); } else v.connect(sortie); s.start(t); vivants.add(s); s.onended = () => { vivants.delete(s); v.disconnect(); }; return s; }
  const cote = (e, lacet, q) => Math.sin(lacet - Math.atan2(q[0] - e.x, q[2] - e.z));   // de quel côté de l'image se trouve q
  return {
    sortie, coup, autre, get reglages() { return suite && Object.fromEntries(Object.entries(suite).map(([k, x]) => [k, [x.v.gain.value, x.s.playbackRate.value]])); },
    // e : état du tank ; gaz de -1 à 1 ; lacet : direction du regard ; impact : point touché par l'obus ou null
    maj(t, e, { gaz = 0, tourne = 0, lacet = 0, impact = null, recharge = 5 } = {}) {
      if (!suite) { suite = { moteur: boucle('moteur', t), chenilles: boucle('chenilles', t), tourelle: boucle('tourelle', t) }; loin = t + 6 + hasard() * 8; tir = e.tir; }
      const V = Math.abs(e.v) + Math.abs(e.w) * 1.42, r = borne(V / 12.5, 0, 1), force = Math.max(Math.abs(gaz), Math.abs(tourne) * .7), M = suite.moteur, C = suite.chenilles, T = suite.tourelle;
      M.v.gain.setTargetAtTime(.36 + .26 * r + .2 * force, t, .16); M.s.playbackRate.setTargetAtTime(.8 + .5 * r + .14 * force, t, .28);
      C.v.gain.setTargetAtTime(.8 * borne(V / 4, 0, 1) ** .8, t, .08); C.s.playbackRate.setTargetAtTime(.55 + .6 * r, t, .1);
      if (pt !== null && t > pt) { const a = x => Math.atan2(Math.sin(x), Math.cos(x)), k = 1 - Math.exp(-(t - pt) / .06); rTour += (Math.abs(a(e.tourelle - tour - (e.cap - cap))) / (t - pt) - rTour) * k; } pt = t; tour = e.tourelle; cap = e.cap;   // vitesse de la tourelle par rapport à la caisse
      const q = borne((rTour - .02) / .68, 0, 1); T.v.gain.setTargetAtTime(.55 * borne(q * 4, 0, 1), t, .05); T.s.playbackRate.setTargetAtTime(.78 + .3 * q, t, .08);
      if (e.tir !== tir) { tir = e.tir; if (tir > 0) { coup('tir', t, 1); coup('recharge', t + recharge - RECHARGE, .5); if (impact) { const d = Math.hypot(impact[0] - e.x, impact[2] - e.z); coup('explosion', t + .06 + d / VSON, .8, cote(e, lacet, impact), d); } } }
      if (t > loin) { loin = t + 14 + hasard() * 18; coup('lointain', t, .3, hasard() * 1.6 - .8, 90); }
    },
    silence(e) { tir = e.tir; pt = null; },   // son coupé : on suit les tirs sans les jouer, sinon ils partent au retour du son
    stop() { for (const s of vivants) try { s.stop(); } catch {} vivants.clear(); if (suite) for (const x of Object.values(suite)) { x.s.stop(); x.v.disconnect(); } suite = null; pt = null; tir = -99; }
  };
}
// Son de la page : démarre au toucher de « Jouer », se tait quand la page est cachée, bouton « Son ». Une panne de son n'arrête jamais le jeu.
export function creeSonsPage(bouton, dossier) {   // dossier : celui des sons, si la page n'est pas dans conduite/
  let ctx = null, X = null, veut = true, etat = 'attente'; try { veut = localStorage.getItem('tanks-son') !== 'non'; } catch {}
  const montre = () => { bouton.textContent = veut ? 'Son : oui' : 'Son : non'; bouton.setAttribute('aria-pressed', veut); }, regle = () => { if (!ctx) return; veut && !document.hidden ? ctx.resume().catch(() => {}) : ctx.suspend().catch(() => {}); };
  bouton.onclick = () => { veut = !veut; try { localStorage.setItem('tanks-son', veut ? 'oui' : 'non'); } catch {} montre(); if (veut) o.demarre(); regle(); bouton.blur(); }; document.addEventListener('visibilitychange', regle); addEventListener('pointerdown', () => { if (ctx && ctx.state !== 'running') regle(); }, true); montre();
  const o = { get etat() { return etat; }, get ctx() { return ctx; }, get sons() { return X; },
    async demarre() { if (ctx || !veut) return; try { try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {} ctx = new (window.AudioContext || window.webkitAudioContext)(); regle(); X = creeSons(ctx, await chargeSons(ctx, dossier)); etat = 'pret'; } catch (e) { etat = 'panne : ' + e.message; console.warn('son', e.message); } },
    maj(e, k) { if (!X) return; if (ctx.state === 'running') X.maj(ctx.currentTime, e, k); else X.silence(e); }, recommence() { X?.stop(); } };
  return o;
}
