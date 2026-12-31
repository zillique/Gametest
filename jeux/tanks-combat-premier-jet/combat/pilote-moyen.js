// Joueur des essais, fixe d'avance et jamais regle pour faire passer un controle : reaction 0,6 s, ecart de visee 0,8 degre, une fois sur deux il se met a l'abri pour recharger. Il ne sait que ce que montrent sa vue et le radar.
import { creeConducteur } from './chemins.js'; import { voit, vise, aligne, oeil } from './ennemi.js';
import { hasard as graine } from '../maquette/commun.js';
const REACTION = 36, ECART = .8 * Math.PI / 180;
export function creePilote(partie, g = 1) {
  const { A, C, joueur: t } = partie, s = t.P.etat, r = graine(g * 31 + 7), K = creeConducteur(A, C, t, { pousse: e => e.poussable }), vus = new Map(); let n = 0, u = 0, v = 0, tirVu = s.tir, abri = false, connu = null, cible = null, gene = 0;
  const ecart = () => { const a = r() * 6.283, k = Math.sqrt(r()); u = Math.cos(a) * k * ECART; v = Math.sin(a) * k * ECART; }; ecart();
  return { K, commande() { n++; const T = partie.temps, L = partie.ennemis.map(e => e.t);
    if (n % 6 === 0) { for (const e of L) { const h = voit(A, t, e); if (!h) vus.delete(e); else { const o = vus.get(e); if (o) o.h = h; else vus.set(e, { h, n }); } } for (const e of vus.keys()) if (!L.includes(e)) vus.delete(e); }
    cible = null; let m = 1e9; for (const [e, o] of vus) if (n - o.n >= REACTION) { const d = Math.hypot(e.P.etat.x - s.x, e.P.etat.z - s.z); if (d < m) { m = d; cible = e; } }
    if (cible) connu = { x: cible.P.etat.x, z: cible.P.etat.z, t: T }; else for (const c of partie.radar.contacts) if (c.eclat > .3) { if (!connu || T - connu.t > 1 && Math.hypot(c.x - s.x, c.z - s.z) < Math.hypot(connu.x - s.x, connu.z - s.z) + 15) connu = { x: c.x, z: c.z, t: T }; }
    const charge = (s.charge ?? 1) >= 1; if (s.tir !== tirVu) { tirVu = s.tir; ecart(); if (r() < .5 && cible) { const c = C.abri(s, oeil(cible.P.etat), 25); if (c) { abri = true; K.va(c); } } } if (abri && (s.charge ?? 1) > .85) { abri = false; K.stop(); }
    let allure = 9, c; if (abri) allure = 11; else if (cible) { gene = s.canonBloque ? (gene >= 30 ? 120 : gene + 1) : Math.max(0, gene - 1); allure = m < 55 && gene < 30 ? 0 : 7; if (n % 60 === 0) K.va(C.pres(connu.x, connu.z)); } else if (connu && T - connu.t < 12) { if (n % 60 === 0 || !K.but || K.arrive) { const b = C.pres(connu.x, connu.z); if (Math.hypot(b.x - s.x, b.z - s.z) < 6) connu = null; else K.va(b); } } else if (!K.but || K.arrive) K.va(C.G[r() * C.G.length | 0]);
    c = allure ? K.commande(allure) : { avance: Math.abs(s.v) > .3 ? -Math.sign(s.v) : 0, tourne: 0 };
    let point = [s.x + Math.sin(s.cap) * 50, s.y + 1.9, s.z + Math.cos(s.cap) * 50], tir = false; if (cible) { point = vise(s, cible, vus.get(cible).h, u, v); tir = charge && aligne(s, point) < .009; point[1] -= 4.9 * (Math.hypot(point[0] - s.x, point[2] - s.z) / 300) ** 2; }   // le jeu corrige lui-meme la chute pour le joueur
    return { avance: c.avance, tourne: c.tourne, point, tir }; } };
}
