// Calculs partages entre la page et les controles. Aucune mesure ici : tout vient de plan.json.
// morceau du decor (9 en tout) auquel appartient un point
export function zoneDe(x, z) { if (Math.max(Math.abs(x), Math.abs(z)) <= 10) return 'place'; if (Math.abs(x) <= 11 && Math.abs(z) > Math.abs(x)) return z < 0 ? 'nord' : 'sud'; if (Math.abs(z) <= 11) return x > 0 ? 'est' : 'ouest'; return 'coin-' + (z < 0 ? 'n' : 's') + (x > 0 ? 'e' : 'o'); }
export const zoneImmeuble = b => b.role === 'rue' ? b.rue : zoneDe(b.x, b.z);
export const rad = d => d * Math.PI / 180;
export const tousLesImmeubles = p => [...p.immeubles, ...p.coeurs_ilot, ...p.lointains];
export function hauteurMur(b) {
  if (b.hauteur) return b.hauteur;
  if (b.profil) return b.h_rdc + (Math.max(...b.profil) - 1) * b.h_etage;
  return b.h_rdc + b.etages * b.h_etage;
}
export const hauteurTotale = b => hauteurMur(b) + (b.toit.h || 0);
// Boites (x0,x1,y0,y1,z0,z1) d'un immeuble, dans le monde. Rotations par quarts de tour seulement.
export function volumes(b, avecToit = true) {
  const o = rad(b.orientation), c = Math.round(Math.cos(o)), s = Math.round(Math.sin(o));
  if (Math.abs(b.orientation % 90) > 1e-6) throw new Error(b.id + ' : orientation non multiple de 90');
  const monde = (u0, u1, w0, w1, y0, y1) => {
    const X = [u0, u1].flatMap(u => [w0, w1].map(w => b.x + u * c + w * s));
    const Z = [u0, u1].flatMap(u => [w0, w1].map(w => b.z - u * s + w * c));
    return { id: b.id, x0: Math.min(...X), x1: Math.max(...X), z0: Math.min(...Z), z1: Math.max(...Z), y0, y1 };
  };
  const L = b.largeur / 2, P = b.profondeur / 2;
  if (b.profil) {
    const n = b.profil.length, l = b.largeur / n;
    return b.profil.map((e, i) => monde(-L + i * l, -L + (i + 1) * l, -P, P, 0, b.h_rdc + (e - 1) * b.h_etage));
  }
  return [monde(-L, L, -P, P, 0, avecToit ? hauteurTotale(b) : hauteurMur(b))];
}
// ouverture de fenetre d'une facade en ruine, dans le monde (immeubles tournes vers le nord ou le sud)
export function fenetreRayon(p, q) { const b = p.immeubles.find(b => b.id === q.immeuble), n = b.profil.length, l = b.largeur / n, o = rad(b.orientation), u = -b.largeur / 2 + (q.colonne + .5) * l, w = b.profondeur / 2, y = b.h_rdc + (q.etage - 1) * b.h_etage; return { x: b.x + u * Math.cos(o) + w * Math.sin(o), z: b.z - u * Math.sin(o) + w * Math.cos(o), y0: y + b.h_etage * .28, y1: y + b.h_etage * .8, l: l * .46 }; }
export function versSoleil(p) {
  const a = rad(p.soleil.azimut_ouest_du_sud), h = rad(p.soleil.hauteur);
  return [-Math.sin(a) * Math.cos(h), Math.sin(h), Math.cos(a) * Math.cos(h)];
}
export function rayonTouche(o, d, v, max = 1e9) {
  let a = 1e-4, b = max;
  for (const [k, lo, hi] of [[0, v.x0, v.x1], [1, v.y0, v.y1], [2, v.z0, v.z1]]) {
    if (Math.abs(d[k]) < 1e-9) { if (o[k] < lo || o[k] > hi) return Infinity; continue; }
    let t0 = (lo - o[k]) / d[k], t1 = (hi - o[k]) / d[k]; if (t0 > t1) [t0, t1] = [t1, t0];
    a = Math.max(a, t0); b = Math.min(b, t1); if (a > b) return Infinity;
  }
  return a;
}
export function hasard(graine) {
  let a = (graine * 2654435761) >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
