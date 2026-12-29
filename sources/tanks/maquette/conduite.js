// Place du tank et de la camera a chaque instant du film. Partage entre la page et les controles.
import { aDistance } from './trajet.js';
export const RECUL = 10.5, HAUT = 4.3;
const lisse = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// les paves de la vieille ville sont bombes : le tank monte de quelques centimetres
export const hauteurSol = (x, z) => .09 * lisse(9.5, 12, z) * (1 - lisse(42.5, 45, z)) * (Math.abs(x) < 9 ? 1 : 0);
export function quartierDe(x, z) { if (Math.abs(x) < 9.5 && Math.abs(z) < 9.5) return 'place'; if (x > 34) return z > 18 ? 'vieille-ville' : 'neons'; if (z > 9) return x < -30 ? 'detruite' : 'vieille-ville'; if (z < -30) return 'tours'; if (Math.abs(x) < 11) return 'tours'; return x > 0 ? 'neons' : 'detruite'; }
export function prise(p, T, t) {
  const s = T.h.distance(t), a = aDistance(T.t, s), v = { distance: s, x: a.x, z: a.z, y: hauteurSol(a.x, a.z), cap: a.cap, quartier: quartierDe(a.x, a.z) };
  // la tourelle regarde un peu en avance dans le virage, canon toujours dans la rue
  const av = aDistance(T.t, s + 5), e = av.cap - a.cap; v.tourelle = Math.max(-.32, Math.min(.32, Math.atan2(Math.sin(e), Math.cos(e)) * .55));
  // la camera suit le chemin du tank : elle ne traverse donc aucun mur
  let cx = 0, cz = 0, vx = 0, vz = 0; for (let i = -4; i <= 4; i++) { const q = aDistance(T.t, s - RECUL + i * .5), w = aDistance(T.t, s + 4 + i * .9); cx += q.x / 9; cz += q.z / 9; vx += w.x / 9; vz += w.z / 9; } v.camera = [cx, HAUT + hauteurSol(cx, cz), cz]; v.cible = [vx, 1.9, vz]; return v; }
