// Pilote d'essai : suit un trajet de plan.json avec les seules commandes du joueur (avancer ou freiner, tourner). clavier : touches tout ou rien.
import { parcours, aDistance } from '../maquette/trajet.js';
export function creePilote(plan, nom, { clavier = false, vmax = 12.5, tranquille = 1 } = {}) {
  const T = parcours(plan.trajets[nom]), P = T.points; let s = 0; const o = { trajet: T, ecart: 0, fait: 0, get s() { return s; }, set s(v) { s = v; } };
  o.commande = e => {
    let m = 1e9, b = s; for (let k = -1.2; k <= 1.2; k += .04) { const q = aDistance(T, s + k), d = (q.x - e.x) ** 2 + (q.z - e.z) ** 2; if (d < m) { m = d; b = s + k; } } s = b; o.fait = s; const q = aDistance(T, s), cap = Math.atan2(Math.sin(e.cap - q.cap), Math.cos(e.cap - q.cap)), lat = (e.x - q.x) * Math.cos(q.cap) - (e.z - q.z) * Math.sin(q.cap); o.ecart = Math.abs(lat);
    const courbe = d => { const a = aDistance(T, s + d - .3), b = aDistance(T, s + d + .3); return Math.atan2(Math.sin(b.cap - a.cap), Math.cos(b.cap - a.cap)) / .6; };
    let v = vmax; for (let d = 0; d < 22; d += .4) { const k = Math.abs(courbe(d)); if (k > .01) v = Math.min(v, Math.sqrt(Math.min(.53 / k, Math.sqrt(3.4 / k)) ** 2 * tranquille ** 2 + 2 * 3.6 * Math.max(0, d - .8))); }
    const va = Math.abs(e.v), w = va * courbe(va * .14 + .05) - 1.1 * va ** .5 * lat - 2.6 * va ** .5 * cap, wm = Math.min(35 * Math.PI / 180, 4 / Math.max(.01, va)); let t = Math.max(-1, Math.min(1, w / wm)), a = v / (12.5 * (1 - .4 * Math.abs(t))); if (va > v + .25) a = -Math.min(1, .35 + (va - v) * .3); a = Math.min(1, a);
    if (clavier) { t = Math.abs(t) > .5 ? Math.sign(t) : 0; a = va > v + .5 ? -1 : va < v - .2 ? 1 : 0; if (a < 0 && va < 1) a = 0; } return { avance: a, tourne: t, v, q };
  };
  o.depart = (d = 0) => { s = d; return aDistance(T, d); }; return o;
}
