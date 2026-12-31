// Obus : trajet avance par pas de 1/60 s et coupe en segments, donc jamais de mur saute, quel que soit le nombre d'images par seconde.
import { PAS, axeCanon } from '../conduite/physique.js'; import { arrete } from './monde.js'; import { touche } from './degats.js'; import { distanceA } from '../conduite/obstacles.js';
export const VITESSE = 300, G = 9.8, DUREE = 2;   // m/s, m/s2, s
// point a viser pour que la chute amene l'obus sur p
export const corrige = (p, s) => { const t = Math.hypot(p[0] - s.x, p[2] - s.z) / VITESSE; return [p[0], p[1] + G / 2 * t * t, p[2]]; };
export function creeObus(tank) { const { o, d, b } = axeCanon(tank.P.etat); return { de: tank, p: o, d, sortie: b, v: d.map(x => x * VITESSE), age: 0, depart: true }; }
// un segment : premier obstacle entre a et b. Rend null, ou { point, t, solide | tank + face, incidence, degats | sol }
function segment(A, de, a, b) {
  const d = b.map((v, i) => v - a[i]), l = Math.hypot(...d); if (l < 1e-9) return null; for (let i = 0; i < 3; i++) d[i] /= l;
  let m = l, r = null; const q = A.M.rayon(a, d, l, { garde: arrete }); if (q.qui) { m = q.t; r = { solide: q.qui }; }
  for (const s of A.ajouts.concat(A.epaves.flatMap(e => e.solides))) { const c = A.entre(s, a, d, m); if (c >= 0 && c < m) { m = c; r = { solide: s }; } }
  for (const t of A.tanks) if (t !== de) { const c = touche(t.P.etat, a, d, m); if (c) { m = c.t; r = { tank: t, ...c }; } }
  // sol : pres de la rue seulement, tous les 25 cm, puis au millimetre
  if (Math.min(a[1], a[1] + d[1] * m) < 1) { const sous = t => a[1] + d[1] * t < A.hauteur(a[0] + d[0] * t, a[2] + d[2] * t), n = Math.max(1, Math.ceil(m / .25)); for (let i = 1; i <= n; i++) if (sous(m * i / n)) { let x = m * (i - 1) / n, y = m * i / n; for (let k = 0; k < 9; k++) { const c = (x + y) / 2; sous(c) ? y = c : x = c; } m = y; r = { sol: true }; break; } }
  if (!r) return null; r.t = m; r.sens = d; r.point = a.map((v, i) => v + d[i] * m); return r;
}
// de quel cote regarde la surface touchee (pour les effets) : le dessus, ou le cote dont le point est le plus pres
export function normale(A, c) { const [x, y, z] = c.point, s = c.solide; if (!s) return [0, 1, 0]; if (s.x0 !== undefined) { const f = [[x - s.x0, [-1, 0, 0]], [s.x1 - x, [1, 0, 0]], [y - s.y0, [0, -1, 0]], [s.y1 - y, [0, 1, 0]], [z - s.z0, [0, 0, -1]], [s.z1 - z, [0, 0, 1]]]; return f.reduce((a, b) => Math.abs(b[0]) < Math.abs(a[0]) ? b : a)[1]; }
  if (s.h - y < .02) return [0, 1, 0]; const e = .01, D = (a, b) => distanceA(s, x + a, z + b), n = [D(e, 0) - D(-e, 0), 0, D(0, e) - D(0, -e)], l = Math.hypot(...n); return l > 1e-6 ? n.map(v => v / l) : c.sens.map(v => -v); }
// avance l'obus d'un pas. Rend le coup, ou null ; o.fini si l'obus est perdu au loin. Le premier segment va de la tourelle a la bouche : un canon passe dans un angle ne tire pas a travers le mur
export function avance(A, o) {
  if (o.depart) { o.depart = false; const c = segment(A, o.de, o.p, o.sortie); o.p = o.sortie; if (c) return c; }
  const a = o.p, b = [a[0] + o.v[0] * PAS, a[1] + o.v[1] * PAS - G / 2 * PAS * PAS, a[2] + o.v[2] * PAS]; o.v = [o.v[0], o.v[1] - G * PAS, o.v[2]]; o.age += PAS;
  const c = segment(A, o.de, a, b); o.p = c ? c.point : b; if (!c && (o.age > DUREE || Math.abs(b[0]) > 110 || Math.abs(b[2]) > 110)) o.fini = true; return c;
}
// ou tomberait un obus tire maintenant : c'est le repere du canon. Meme calcul que le vrai trajet
export function prevois(A, tank) { const o = creeObus(tank); for (let i = 0; i < DUREE / PAS + 2; i++) { const c = avance(A, o); if (c) return c; if (o.fini) break; } return { point: o.p, t: 0, loin: true }; }
