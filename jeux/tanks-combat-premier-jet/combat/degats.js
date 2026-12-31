// Point touche sur la forme du tank : deux boites orientees, caisse et tourelle, avec leur vraie inclinaison. Memes regles pour les deux camps.
import { sensCanon, dansVille } from '../conduite/physique.js'; import { CAISSE, TOURELLE } from './monde.js';
export const DEGATS = { avant: 25, cote: 40, arriere: 60, tourelle: 35, dessus: 40, train: 25 }, RICOCHET = 20 * Math.PI / 180;
// entree dans une boite, repere local. Rend [t, axe, sens] ou null
function boite(o, d, lo, hi, max) { let a = -1e9, b = max, axe = 0, sens = 1; for (let i = 0; i < 3; i++) { if (Math.abs(d[i]) < 1e-9) { if (o[i] < lo[i] || o[i] > hi[i]) return null; continue; } let t = (lo[i] - o[i]) / d[i], u = (hi[i] - o[i]) / d[i], g = -1; if (t > u) { [t, u] = [u, t]; g = 1; } if (t > a) { a = t; axe = i; sens = g; } if (u < b) b = u; if (a > b) return null; } return b < 0 ? null : [Math.max(0, a), axe, sens]; }
// s : etat du tank ; o, d : depart et sens de l'obus. Reperes : gauche, haut, avant
export function touche(s, o, d, max) {
  if (Math.hypot(s.x - o[0], s.z - o[2]) > max + 5) return null; const B = sensCanon(s).B, O = dansVille(s, [0, 0, 0], true, B), v = o.map((x, i) => x - O[i]), loc = q => B.map(k => k[0] * q[0] + k[1] * q[1] + k[2] * q[2]), p = loc(v), e = loc(d);
  const c = boite(p, e, [-CAISSE.large, 0, -CAISSE.long], [CAISSE.large, CAISSE.haut, CAISSE.long], max), a = s.tourelle - s.cap, C = Math.cos(a), S = Math.sin(a), tr = q => [q[0] * C - q[2] * S, q[1], q[0] * S + q[2] * C], t = boite(tr(p), tr(e), [-TOURELLE.large, TOURELLE.bas, TOURELLE.arriere], [TOURELLE.large, TOURELLE.haut, TOURELLE.avant], c ? c[0] : max);
  const [k, axe, sens] = t || c || []; if (k === undefined) return null; const q = p.map((x, i) => x + e[i] * k), dd = t ? tr(e) : e, incidence = Math.asin(Math.min(1, Math.abs(dd[axe])));
  const face = t ? 'tourelle' : axe === 1 ? (sens > 0 ? 'dessus' : 'train') : axe === 2 ? (sens > 0 ? 'avant' : 'arriere') : q[1] < CAISSE.train ? 'train' : 'cote';
  const nl = [0, 0, 0]; nl[axe] = sens; const n = t ? [nl[0] * C + nl[2] * S, nl[1], nl[2] * C - nl[0] * S] : nl, normale = [0, 1, 2].map(i => B[0][i] * n[0] + B[1][i] * n[1] + B[2][i] * n[2]);
  const ricoche = incidence < RICOCHET; return { t: k, face, cote: q[0] > 0 ? 0 : 1, incidence, ricoche, normale, degats: ricoche ? 0 : DEGATS[face] };   // cote : 0 gauche, 1 droite
}
