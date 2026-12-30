// Conduite simulee de 20 s pour la video : seulement des commandes de joueur (avancer, tourner, tirer) et des mouvements de souris (camera).
import { creePilote } from './pilote.js';
const tour = a => Math.atan2(Math.sin(a), Math.cos(a)), lisse = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
export const DUREE = 20;
export function creeScenario(plan, depart = 146) {
  const L = creePilote(plan, 'circuit'), d = L.depart(depart); let lac = d.cap;
  return { depart: d, commande(n, e) { const t = n / 60; let c; if (t < 12.2) c = L.commande(e); else if (t < 14.6) c = { avance: Math.abs(e.v) > .05 && e.v > 0 ? -1 : 0, tourne: 0 }; else if (t < 18) c = { avance: 0, tourne: 1 }; else c = { avance: 0, tourne: 0 };
    // regard : suit la caisse en souplesse ; un coup d'oeil rapide de 90 degres a droite (0,45 s a l'aller, 0,45 s au retour) entre 0,9 et 2,6 s, puis regarde a gauche a 75 degres en roulant le long des lampadaires entre 5 et 11,5 s, puis reste fixe pendant le pivot
    const ecart = 1.31 * (lisse((t - 5) / 1.1) - lisse((t - 11) / 1.1)), but = t < 14.4 ? e.cap + ecart : lac; lac += Math.max(-1.6 / 60, Math.min(1.6 / 60, tour(but - lac) * .12));
    const vif = -Math.PI / 2 * (Math.max(0, Math.min(1, (t - .9) / .45)) - Math.max(0, Math.min(1, (t - 2.15) / .45)));
    return { avance: c.avance, tourne: c.tourne, tir: Math.abs(t - 3.6) < .01 || Math.abs(t - 18.8) < .01, lacet: lac + vif + (t > 14.6 ? .55 * lisse((t - 14.6) / 4) : 0), regard: -.105 + .05 * (lisse((t - .6) / 1) - lisse((t - 4) / 1)) }; } };
}
