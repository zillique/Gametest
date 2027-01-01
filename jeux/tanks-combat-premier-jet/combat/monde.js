// mou: false : la camera ne traverse pas un autre tank (voir fondu.js).
// Le monde du combat : le decor de la conduite, plus les tanks et les epaves. Chaque tank recoit sa vue du monde, qui contient tout sauf lui-meme : sa conduite, son canon et sa camera voient donc les autres sans rien savoir du combat.
// Un tank = 3 solides mobiles : caisse, tourelle, tube (les deux derniers avec « bas », car on passe dessous). Une epave = sa caisse seule, sa tourelle au sol ne bloque pas.
import { distanceA } from '../conduite/obstacles.js'; import { creePhysique, axeCanon, PAS } from '../conduite/physique.js';
// m, repere du tank : caisse de 7 x 3,6 m ; tourelle de l'arriere du panier (-2,85) au bout des blindages (1,5). hautes de 1,45 et 2,25 m
export const CAISSE = { long: 3.5, large: 1.8, haut: 1.45, train: .66 }, TOURELLE = { avant: 1.6, arriere: -2.1, panier: -2.85, large: 1.36, bas: 1.5, haut: 2.25 }, TUBE = .19;
// obus et vue traversent feuillages et choses legeres qui pendent
export const arrete = s => s.leger ??= !/feuillage|linge|fanions|cable/.test(s.nom);
const POSE = ['x', 'z', 'cap', 'tourelle', 'elev', 'y', 'tang', 'roul', 'ctang', 'croul'];

// entree d'un rayon dans un solide (disque ou boite, entre bas et h), marge comprise. Rend la distance, ou -1
export function entre(s, o, d, max, m = 0) {
  let a = 0, b = max; const bande = (p, v, lo, hi) => { if (Math.abs(v) < 1e-9) return p >= lo && p <= hi; let t = (lo - p) / v, u = (hi - p) / v; if (t > u) { const w = t; t = u; u = w; } if (t > a) a = t; if (u < b) b = u; return a <= b; };
  const cx = o[0] - s.x, cz = o[2] - s.z; if (!bande(o[1], d[1], (s.bas ?? -5) - m, s.h + m)) return -1;
  if (s.type === 'disque') { const l2 = d[0] * d[0] + d[2] * d[2], r = s.r + m, B = cx * d[0] + cz * d[2], D = B * B - l2 * (cx * cx + cz * cz - r * r); if (D < 0 || l2 < 1e-12) return -1; const q = Math.sqrt(D); a = Math.max(a, (-B - q) / l2); b = Math.min(b, (-B + q) / l2); return a <= b ? a : -1; }
  return bande(cx * s.ux + cz * s.uz, d[0] * s.ux + d[2] * s.uz, -s.a - m, s.a + m) && bande(cz * s.ux - cx * s.uz, d[2] * s.ux - d[0] * s.uz, -s.b - m, s.b + m) ? a : -1;
}

export function creeArene(M) {
  const A = { M, entre, tanks: [], epaves: [], ajouts: [] };   // ajouts : solides fixes propres au combat
  const boite = (nom, t) => ({ nom, mobile: true, mou: false, tank: t, type: 'boite', x: 0, z: 0, a: 0, b: 0, ux: 1, uz: 0, r: 0, h: 0 });
  const pose = (S, x, z, ux, uz, a, b, bas, h) => { S.x = x; S.z = z; S.ux = ux; S.uz = uz; S.a = a; S.b = b; S.r = Math.hypot(a, b); S.h = h; if (bas !== null) S.bas = bas; };
  function solides(t) { const s = t.P.etat, [C, T, U] = t.solides, tx = Math.sin(s.tourelle), tz = Math.cos(s.tourelle), m = (TOURELLE.avant + TOURELLE.panier) / 2, { o, b } = axeCanon(s), dx = b[0] - o[0], dz = b[2] - o[2], L = Math.hypot(dx, dz);
    pose(C, s.x, s.z, Math.sin(s.cap), Math.cos(s.cap), CAISSE.long, CAISSE.large, null, s.y + 1.5); pose(T, s.x + tx * m, s.z + tz * m, tx, tz, (TOURELLE.avant - TOURELLE.panier) / 2, TOURELLE.large, s.y + TOURELLE.bas, s.y + TOURELLE.haut);
    pose(U, (o[0] + b[0]) / 2, (o[2] + b[2]) / 2, dx / L, dz / L, L / 2 + .02, TUBE, Math.min(o[1], b[1]) - TUBE, Math.max(o[1], b[1]) + TUBE); }
  const mobiles = function* (sauf) { for (const t of A.tanks) if (t !== sauf) yield* t.solides; for (const e of A.epaves) yield* e.solides; yield* A.ajouts; };
  // relief ajoute par ce qui est ecrase ; personne n'en a besoin dans cette version
  A.hauteur = M.hauteur;
  const avec = (l, x, z, r, sauf) => { for (const s of mobiles(sauf)) if (Math.abs(s.x - x) < s.r + r && Math.abs(s.z - z) < s.r + r) l.push(s); return l; };
  A.autour = (x, z, r, sauf = null) => avec(M.autour(x, z, r), x, z, r, sauf);
  // premier objet touche. garde : comme dans obstacles.js. Les mobiles sont essayes sur leurs boites
  A.rayon = (o, d, max = 150, opt = {}, sauf = null) => { const r = M.rayon(o, d, max, opt); for (const s of mobiles(sauf)) { if (opt.garde && !opt.garde(s)) continue; const t = entre(s, o, d, r.t, opt.marge || 0); if (t >= 0 && t < r.t) { r.t = t; r.qui = s; } } r.point = o.map((v, i) => v + d[i] * r.t); return r; };
  // rien de dur entre deux points ? murs : seulement le decor
  A.voit = (a, b, sauf = [], murs = false) => { const d = b.map((v, i) => v - a[i]), l = Math.hypot(...d); if (l < .01) return true; for (let i = 0; i < 3; i++) d[i] /= l; if (!murs) for (const s of mobiles(null)) if (!sauf.includes(s.tank) && entre(s, a, d, l) >= 0) return false; return !M.rayon(a, d, l, { garde: arrete }).qui; };
  A.vue = t => { const sauf = t; return { ...M, hauteur: A.hauteur, autour: (x, z, r) => A.autour(x, z, r, sauf), rayon: (o, d, max, opt) => A.rayon(o, d, max, opt, sauf),
    pinceau(o, R, m, garde, ...k) { const f = M.pinceau(o, R, m, garde, ...k), l = avec([], o[0], o[2], R + m, sauf).filter(garde); return l.length ? (dx, dy, dz, max) => { let v = f(dx, dy, dz, max); const d = [dx, dy, dz]; for (const s of l) { const t = entre(s, o, d, v, m); if (t >= 0) v = t; } return v; } : f; },
    colle: (p, m) => M.colle(p, m) || avec([], p[0], p[2], m, sauf).some(s => p[1] < s.h + m && p[1] > (s.bas ?? -9) - m && distanceA(s, p[0], p[2]) < m),
    // l'effacement du canon ignore ce que le tank va renverser
    effacement: { hauteur: A.hauteur, autour: (x, z, r) => { const l = A.autour(x, z, r, sauf); return t.renverse?.() ? l.filter(s => !(s.tient || s).casse?.leger) : l; } } }; };
  A.tank = (id, q, elevMin, reglages) => { const t = { id, vie: 100, solides: [] }; t.solides.push(boite('tank', t), boite('tourelle', t), boite('canon', t)); t.vue = A.vue(t); t.P = creePhysique(t.vue, { ...q, elevMin, reglages }); solides(t); A.tanks.push(t); return t; };
  A.retire = t => { const i = A.tanks.indexOf(t); if (i >= 0) A.tanks.splice(i, 1); };
  const pres = t => A.tanks.filter(o => o !== t && Math.hypot(o.P.etat.x - t.P.etat.x, o.P.etat.z - t.P.etat.z) < 14);
  // un pas d'un tank. Son mouvement n'est garde que si, ensuite, les tanks voisins se jugent libres eux aussi : a deux, chacun calcule ses contacts de son cote, et sans cet arbitre l'un pourrait entrer dans l'autre
  A.pas = (t, cmd) => { const s = t.P.etat, a = {}; for (const n of POSE) a[n] = s[n]; const av = [...s.avance]; t.P.pas(cmd); solides(t); const V = pres(t); if (!V.length) return; const bon = () => t.P.libre({}) && V.every(o => o.P.libre({})); if (bon()) return;
    const apres = {}; for (const n of POSE) apres[n] = s[n]; const prend = (l, o) => { for (const n of l) s[n] = o[n]; solides(t); }, corps = ['x', 'z', 'cap', 'y', 'tang', 'roul', 'ctang', 'croul'];
    prend(['tourelle', 'elev'], a); if (bon()) return; prend(['tourelle', 'elev'], apres); prend(corps, a); s.v = s.w = s.a = 0; s.avance = av; s.touche = true; if (bon()) return; prend(['tourelle', 'elev'], a); };
  return A;
}
