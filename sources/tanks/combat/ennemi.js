// Tank ennemi : memes roues, memes murs, memes commandes que le joueur. Trois conduites : patrouille, attaque, repli.
import { creeConducteur } from './chemins.js'; import { corrige, VITESSE } from './obus.js'; import { axeCanon, sensCanon } from '../conduite/physique.js';
const DEG = Math.PI / 180, tour = a => Math.atan2(Math.sin(a), Math.cos(a));
export const oeil = s => [s.x, s.y + 1.9, s.z];   // axe de la tourelle : de la, la ligne vers la cible passe par la bouche une fois le canon tourne
// voit : le milieu de la caisse ou de la tourelle de l'autre est a decouvert, a moins de 120 m. Rend la hauteur a viser, ou 0
export function voit(A, t, o) { const a = oeil(t.P.etat), q = o.P.etat; if (Math.hypot(q.x - a[0], q.z - a[2]) > 120) return 0; for (const h of [1.05, 1.85]) if (A.voit(a, [q.x, q.y + h, q.z], [t, o])) return h; return 0; }
// point a viser pour toucher un tank qui roule, avec un ecart d'angle (u en travers, v en hauteur)
export function vise(s, o, h, u = 0, v = 0) { const q = o.P.etat, d = Math.hypot(q.x - s.x, q.z - s.z), t = d / VITESSE, x = q.x + Math.sin(q.cap) * q.v * t - s.x, z = q.z + Math.cos(q.cap) * q.v * t - s.z, c = Math.cos(u), n = Math.sin(u); return corrige([s.x + x * c + z * n, q.y + h + d * v, s.z + z * c - x * n], s); }
export const aligne = (s, p) => { const { d } = sensCanon(s), o = oeil(s), a = tour(Math.atan2(d[0], d[2]) - Math.atan2(p[0] - o[0], p[2] - o[2])), e = Math.asin(d[1]) - Math.atan2(p[1] - o[1], Math.hypot(p[0] - o[0], p[2] - o[2])); return Math.hypot(a, e); };

export function creeEnnemi({ A, C, t, joueur, hasard, niveau, commun }) {
  const s = t.P.etat, K = creeConducteur(A, C, t, { pousse: e => e.poussable, lourd: commun.lourd }), e = { t, conduite: 'patrouille', depuis: 0, vu: 0, vue: 0, connu: null, K }; let n = t.id * 5, u = 0, v = 0, tirVu = -99, gene = 0, degage = 0, vain = 0, perdu = 0, abri = null, ecarte = 0;
  const change = (c, T) => { if (c === e.conduite || T - e.depuis < 1.5) return false; e.conduite = c; e.depuis = T; K.stop(); abri = null; ecarte = 0; if (c !== 'attaque' && commun.tireur === t.id) commun.tireur = null; return true; };
  // une place proche, a l'ecart du joueur, sans passer devant lui ; de preference derriere ou devant soi, sans demi-tour
  const ailleurs = q => { let m = 1e9, r = null; const ux = q.x - s.x, uz = q.z - s.z, l = Math.hypot(ux, uz) || 1; for (const b of C.G) { const x = b.x - s.x, z = b.z - s.z, p = Math.hypot(x, z), o = Math.hypot(b.x - q.x, b.z - q.z); if (p < 6 || p > 32 || o < 14 || o > 38) continue; const c = p + Math.max(0, (x * ux + z * uz) / l / p) * 30 + 6 * Math.abs(Math.sin(Math.atan2(x, z) - s.cap)) + hasard() * 8; if (c < m) { m = c; r = b; } } return r; };
  const ecart = () => { const a = hasard() * 6.283, r = Math.sqrt(hasard()); u = Math.cos(a) * r; v = Math.sin(a) * r; }; ecart();
  e.entend = (x, z, T) => { if (Math.hypot(x - s.x, z - s.z) < 80 && !e.vu) { e.connu = { x, z, t: T }; if (e.conduite === 'patrouille') K.stop(); } };
  e.commande = (T, dt) => { n++; const q = joueur.P.etat, mort = joueur.vie <= 0;
    if (n % 6 === 0) { e.vu = mort ? 0 : voit(A, t, joueur); if (e.vu) { e.connu = { x: q.x, z: q.z, t: T }; perdu = 0; } } e.vue = e.vu ? e.vue + dt : 0; if (!e.vu) perdu += dt;
    const d = Math.hypot(q.x - s.x, q.z - s.z), charge = (s.charge ?? 1) >= 1;
    if (e.conduite !== 'repli' && t.vie < 40 && !charge && e.vu && n % 30 === 0 && commun.lourd()) { const c = C.abri(s, oeil(q)); if (c && change('repli', T)) { abri = c; K.va(c); } }
    if (e.conduite === 'repli' && (K.arrive || !abri) && charge) change(e.vu ? 'attaque' : 'patrouille', T);
    if (e.conduite === 'patrouille' && e.vu) change('attaque', T); if (e.conduite === 'attaque' && perdu > 2.5) change('patrouille', T);
    // ou rouler. Canon arrete par un mur ou une statue : on roule encore 2 s pour le degager, au lieu d'attendre sur place
    gene = s.canonBloque ? gene + 1 : Math.max(0, gene - 1); if (gene >= 30) { gene = 0; degage = n + 120; }
    let allure = 8; if (e.conduite === 'patrouille') { if (!K.but || K.arrive) { let b = null; if (e.connu && T - e.connu.t < 40) { b = C.pres(e.connu.x, e.connu.z); e.connu = null; } if (!b || Math.hypot(b.x - s.x, b.z - s.z) < 6) for (let i = 0; i < 8; i++) { b = C.G[hasard() * C.G.length | 0]; if (Math.hypot(b.x - s.x, b.z - s.z) > 30) break; } K.va(b); }
      if (!mort && n % 180 === 0 && !e.vu && !K.peine) K.va(C.pres(q.x, q.z)); }   // arcade : toutes les 3 s, il vient vers le joueur
    else if (e.conduite === 'attaque') { // pres du joueur, ou mal place : il va ailleurs, a 14-38 m de lui. Avant, il changeait de place en roulant vers le joueur et finissait colle a lui, canon contre canon, sans pouvoir ni tourner ni reculer
      if (d < 11 || n < degage) { if (!ecarte || K.arrive || !K.but || n > ecarte) { const b = ailleurs(q); if (b) { K.va(b); ecarte = n + 360; } } } else if (n > ecarte && (n % 60 === 0 || !K.but)) { ecarte = 0; K.va(C.pres(q.x, q.z)); } allure = !e.vu ? 6 : d < 45 && d >= 11 && n >= degage ? 0 : 8; } else allure = 11;
    const c = allure ? K.commande(allure) : (K.repos(), { avance: Math.abs(s.v) > .3 ? -Math.sign(s.v) : 0, tourne: 0 });
    // ou viser. Personne a moins de 60 m : canon dans l'axe
    let point = [s.x + Math.sin(s.cap) * 50, s.y + 1.9, s.z + Math.cos(s.cap) * 50], tir = false; if (!mort && d < 60 && e.vu && !(allure && K.peine)) {   // tank bloque : le canon revient dans l'axe, sinon il reste accroche a l'obstacle
      if (s.tir !== tirVu) { tirVu = s.tir; ecart(); }
      // la premiere attaque de la partie passe a cote : le joueur apprend qu'il est vise
      const flou = (!commun.tue && niveau.debut || niveau.visee) * DEG * (e.vue > 2 ? .5 : 1); let a = u * flou, b = v * flou; const premier = !commun.premier; if (premier) { const r = Math.atan2(q.x - s.x, q.z - s.z) - q.cap; a = Math.atan((Math.abs(Math.sin(r)) * 3.5 + Math.abs(Math.cos(r)) * 1.8 + 2) / d) * (u > 0 ? 1 : -1); b = 0; }
      point = vise(s, joueur, e.vu, a, b); const peut = !(niveau.seul || !commun.tue) || commun.tireur === null || commun.tireur === t.id; if (peut) commun.tireur = t.id;
      if (peut && e.conduite === 'attaque' && charge && e.vue >= 1.5 && !s.passe && aligne(s, point) < .5 * DEG) { tir = true; commun.premier = true; }
      // charge depuis 4 s, le joueur en vue, et jamais aligne : la place est mauvaise, il change de place pendant 3 s
      if (tir || !charge || !peut) vain = 0; else if (++vain > 240) { vain = 0; degage = n + 180; } }
    else if (commun.tireur === t.id) commun.tireur = null;
    return { avance: c.avance, tourne: c.tourne, point, tir }; };
  return e;
}
