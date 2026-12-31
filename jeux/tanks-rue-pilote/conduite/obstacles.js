// Le monde vu par la conduite : objets solides avec leur hauteur, choses qui pendent, relief du sol. Tout vient de plan.json.
// Les formes au sol sont celles de obstacles() (maquette/boucle.js) : elles ne sont pas recopiees, on relit leur taille dans leur fonction de distance.
import { obstacles } from '../maquette/boucle.js';
import { tousLesImmeubles, hauteurTotale, rad, relief, paves } from '../maquette/commun.js';

const lisse = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const EBOULIS = [0, 0, 4.95, 5];   // eboulis du viaduc : decalage x, z, demi-tailles
const TALUS = .35;   // gravats : au-dela de cette hauteur ils sont solides, en dessous le tank roule dessus

// retrouve disque ou boite a partir de { x, z, r, f } ; r = rayon du disque ou demi-diagonale de la boite
function lisForme(o) {
  const c = o.f([o.x, o.z]); if (Math.abs(c + o.r) < 1e-9) return { type: 'disque', r: o.r };
  const petit = -c, grand = Math.sqrt(Math.max(0, o.r * o.r - petit * petit)), e = petit * 1e-3;
  // au centre, la distance monte le long du petit cote seulement : sa pente donne l'orientation
  const px = (o.f([o.x + e, o.z]) - c) / e, pz = (o.f([o.x, o.z + e]) - c) / e, pd = (o.f([o.x + e, o.z + e]) - c) / e;
  let ux = px, uz = pz; if (Math.abs(Math.abs(px + pz) - pd) > Math.abs(Math.abs(px - pz) - pd)) uz = -uz; if (grand - petit < 1e-6) { ux = 1; uz = 0; }
  const l = Math.hypot(ux, uz); return { type: 'boite', a: petit, b: grand, ux: ux / l, uz: uz / l, r: o.r };   // a : demi-cote le long de (ux, uz) ; b : l'autre
}
const boiteDe = (s, q) => { const dx = q[0] - s.x, dz = q[1] - s.z, u = Math.abs(dx * s.ux + dz * s.uz) - s.a, v = Math.abs(dz * s.ux - dx * s.uz) - s.b; return Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(Math.max(u, v), 0); };
export const distanceA = (s, x, z) => s.type === 'disque' ? Math.hypot(x - s.x, z - s.z) - s.r : boiteDe(s, [x, z]);

// saillies : contenu de saillies.json, balcons, auvents et feuillages : [x0, y0, z0, x1, y1, z1, genre] ; genre 0 : dur, 1 : feuillage, 2 : relief au ras du sol, qui arrete la caisse et la camera
// groupes : contenu de groupes.json, ce qui peut s'effacer devant la camera (fondu.js)
export function creeMonde(p, saillies, groupes = null) {
  if (!saillies) throw new Error('il manque saillies.json');
  const R = t => (p.reperes || []).filter(r => r.type === t), ims = Object.fromEntries(tousLesImmeubles(p).map(b => [b.id, b])), pres = (l, o) => (l || []).find(v => Math.hypot(v.x - o.x, v.z - o.z) < .01);
  // hauteur de chaque objet, d'apres le dessin de la maquette
  const haut = o => { const n = o.nom; if (ims[n]) return hauteurTotale(ims[n]); if (/^(taxi|berline|petite|camionnette) /.test(n)) return n[0] === 'c' ? 2.25 : n[0] === 't' ? 1.75 : 1.55;
    if (n.startsWith('gravats')) { const g = pres(p.gravats, o); return g.h * 1.1; } if (n === 'cloture') { const c = p.clotures.find(c => Math.hypot((c.x0 + c.x1) / 2 - o.x, (c.z0 + c.z1) / 2 - o.z) < .01); return c.h + .15; }
    if (n === 'tour du rempart') return R('rempart')[0].tours.find(t => Math.hypot(t[0] - o.x, t[1] - o.z) < .01)[3] + 5; if (n === "immeuble de l'anneau") return R('anneau-neon')[0].immeuble.h; if (n === 'arbre') return pres(p.arbres, o).h;
    const h = { statue: 8, fontaine: 3.4, lampadaire: 7.8, feu: 4.1, abribus: 2.7, bloc: .95, herisson: 1.55, sacs: 1.1, scooter: 1.2, distributeur: 2.05, banc: 1.1, table: 3, etal: 2.65, portique: 9.6, 'pile du pont': 7.1, viaduc: 13, rempart: 5.95, eglise: 24 }[n]; if (!h) throw new Error('hauteur inconnue : ' + n); return h; };
  const solides = obstacles(p).map(o => { const s = { nom: o.nom, x: o.x, z: o.z, ...lisForme(o), h: 0 }; s.h = haut(o); for (let i = 0; i < 40; i++) { const a = i * 2.4, d = o.r * (.2 + i / 25), q = [o.x + Math.cos(a) * d, o.z + Math.sin(a) * d]; if (Math.abs(distanceA(s, ...q) - o.f(q)) > 1e-6) throw new Error('forme mal relue : ' + o.nom); } return s; });
  // gravats : le tas s'affine vers le bord. Solide tant qu'il depasse TALUS, relief en dessous ; les petits tas absents de obstacles() sont ajoutes
  const tas = p.gravats.map(g => { const k = Math.max(0, 1 - (TALUS / g.h) ** 1.25); let s = solides.find(s => s.nom.startsWith('gravats') && Math.hypot(s.x - g.x, s.z - g.z) < .01); const rs = g.r * k; if (!s && rs > .15) { s = { nom: `gravats ${g.immeuble}`, x: g.x, z: g.z, type: 'disque', r: 0, h: g.h * 1.1, ajoute: true }; solides.push(s); } if (s) s.r = Math.max(s.r, rs); return { ...g, plafond: TALUS }; });

  // ajout de la conduite : eboulis au pied de la breche du viaduc
  { for (const v of R('viaduc')) solides.push({ nom: 'eboulis du viaduc', x: v.x + EBOULIS[0], z: (v.breche[0] + v.breche[1]) / 2 + EBOULIS[1], type: 'boite', a: EBOULIS[2], b: EBOULIS[3], ux: 1, uz: 0, r: Math.hypot(EBOULIS[2], EBOULIS[3]), h: 1.7, ajoute: true }); }

  // ce qui pend au-dessus de la rue : boites alignees sur les axes, pour la camera et le canon
  const pendus = [], pend = (nom, x0, y0, z0, x1, y1, z1) => pendus.push({ nom, x0: Math.min(x0, x1), x1: Math.max(x0, x1), y0: Math.min(y0, y1), y1: Math.max(y0, y1), z0: Math.min(z0, z1), z1: Math.max(z0, z1) });
  for (const [l, bas, nom] of [[p.cables, .05, 'cable'], [p.linge, 1.6, 'linge'], [p.fanions, .45, 'fanions']]) for (const c of l) { const n = 12, q = i => { const t = i / n; return [0, 1, 2].map(k => c.de[k] + (c.a[k] - c.de[k]) * t - (k === 1 ? c.fleche * 4 * t * (1 - t) : 0)); }; for (let i = 0; i < n; i++) { const a = q(i), b = q(i + 1); pend(nom, a[0] - .05, Math.min(a[1], b[1]) - bas, a[2] - .05, b[0] + .05, Math.max(a[1], b[1]) + .05, b[2] + .05); } }
  for (const t of p.toiles) { const long = t.sens === 'z', a0 = long ? t.z0 : t.x0, a1 = long ? t.z1 : t.x1, n = 6; for (let i = 0; i < n; i++) { const u0 = i / n, u1 = (i + 1) / n, y = u => t.y - t.creux * 4 * u * (1 - u), A = a0 + (a1 - a0) * u0, B = a0 + (a1 - a0) * u1, m = u0 < .5 && u1 > .5 ? t.y - t.creux : Math.min(y(u0), y(u1)); long ? pend('toile', t.x0, m - .75, A, t.x1, Math.max(y(u0), y(u1)) + .4, B) : pend('toile', A, m - .75, t.z0, B, Math.max(y(u0), y(u1)) + .4, t.z1); } }
  for (const r of R('pont-routier')) pend('pont routier', r.x0, r.y - .85, r.z - r.l / 2 - .1, r.x1, r.y + 1.5, r.z + r.l / 2 + .1);
  for (const r of R('portique')) pend('poutre du portique', r.x - .7, r.h - 3.05, -r.l / 2 - .8, r.x + .7, r.h + 1.3, r.l / 2 + .8);
  for (const r of R('anneau-neon')) pend('anneau de neon', r.x - .9, r.y - r.r - .3, r.z - r.r - .3, r.x + .6, r.y + r.r + .3, r.z + r.r + .3);
  for (const l of p.lampadaires) if (l.modele === 'moderne') { const s = l.x < 0 ? 1 : -1; pend('bras de lampadaire', l.x, 7.2, l.z - .15, l.x + s * 2.15, 7.8, l.z + .15); }
  for (const e of p.enseignes) if (e.type === 'drapeau' && !e.pose && ims[e.immeuble]) { const b = ims[e.immeuble], o = rad(b.orientation), c = Math.cos(o), s = Math.sin(o), w = b.profondeur / 2, P = (u, d) => [b.x + u * c + d * s, b.z - u * s + d * c], A = P(e.u - .2, w - .1), B = P(e.u + .2, w + e.l + .45); pend('enseigne en drapeau', A[0], e.y - e.h / 2 - .1, A[1], B[0], e.y + e.h / 2 + .1, B[1]); }
  for (const e of p.enseignes) if (e.type === 'fer' && !e.pose && ims[e.immeuble]) { const b = ims[e.immeuble], o = rad(b.orientation), c = Math.cos(o), s = Math.sin(o), w = b.profondeur / 2, P = (u, d) => [b.x + u * c + d * s, b.z - u * s + d * c], A = P(e.u - .2, w - .1), B = P(e.u + .2, w + e.l + .62); pend('enseigne en fer', A[0], e.y - e.h / 2 - .1, A[1], B[0], e.y + e.h / 2 + .85, B[1]); }   // enseignes en fer de la vieille ville

  // le canon et l'arriere de la tourelle sont arretes par ce qui pend assez bas, sauf les feuillages et le tissu leger
  for (const [x0, y0, z0, x1, y1, z1, f] of saillies) if (f < 2) pend(f ? 'feuillage' : 'saillie', x0, y0, z0, x1, y1, z1);
  const basses = pendus.filter(o => o.y0 < 4.3 && !/feuillage|linge|fanions|cable/.test(o.nom)).map(o => { const a = (o.x1 - o.x0) / 2, b = (o.z1 - o.z0) / 2; return { nom: o.nom, x: (o.x0 + o.x1) / 2, z: (o.z0 + o.z1) / 2, type: 'boite', a, b, ux: 1, uz: 0, r: Math.hypot(a, b), h: o.y1, bas: o.y0, de: o }; });

  const pieds = saillies.filter(s => s[6] === 2).map(([x0, , z0, x1, y1, z1]) => ({ nom: 'relief de facade', x: (x0 + x1) / 2, z: (z0 + z1) / 2, type: 'boite', a: Math.max(.01, (x1 - x0) / 2), b: Math.max(.01, (z1 - z0) / 2), ux: 1, uz: 0, r: Math.hypot(x1 - x0, z1 - z0) / 2 + .01, h: y1, pied: 1 }));

  // recherche rapide : cases de 8 m
  const C = 8, cases = new Map(), cle = (i, j) => i * 4096 + j; [...solides, ...basses, ...pieds].forEach((s, i) => { s.i = i; for (let x = Math.floor((s.x - s.r) / C); x <= Math.floor((s.x + s.r) / C); x++) for (let z = Math.floor((s.z - s.r) / C); z <= Math.floor((s.z + s.r) / C); z++) { const k = cle(x, z); if (!cases.has(k)) cases.set(k, []); cases.get(k).push(s); } });
  const autour = (x, z, r) => { const v = new Set(); for (let i = Math.floor((x - r) / C); i <= Math.floor((x + r) / C); i++) for (let j = Math.floor((z - r) / C); j <= Math.floor((z + r) / C); j++) for (const s of cases.get(cle(i, j)) || []) if (Math.abs(s.x - x) < s.r + r && Math.abs(s.z - z) < s.r + r) v.add(s); return [...v]; };

  // ce qui pend, par cases de 4 m, pour les rayons ; un rayon ne regarde que les cases qu'il longe
  const Q = 4, casesP = new Map(); for (const s of pendus) { s.vu = 0; for (let x = Math.floor(s.x0 / Q); x <= Math.floor(s.x1 / Q); x++) for (let z = Math.floor(s.z0 / Q); z <= Math.floor(s.z1 / Q); z++) { const k = cle(x, z); if (!casesP.has(k)) casesP.set(k, []); casesP.get(k).push(s); } }
  // etages qui debordent (groupes.json, repere 2) : la camera s'y arrete comme devant un mur ; ni le tank, ni le canon, ni les rayons ne les voient
  for (const [n, B, r] of groupes || []) if (r === 2) for (const [x0, y0, z0, x1, y1, z1] of B) { const s = { nom: 'etage de ' + n, x0, y0, z0, x1, y1, z1, vu: 0, camera: true }; for (let x = Math.floor(x0 / Q); x <= Math.floor(x1 / Q); x++) for (let z = Math.floor(z0 / Q); z <= Math.floor(z1 / Q); z++) { const k = cle(x, z); if (!casesP.has(k)) casesP.set(k, []); casesP.get(k).push(s); } }
  let tourP = 0; function pendusSur(x0, z0, x1, z1, m) { const l = [], n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 2)), vues = new Set(); tourP++; for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, z = z0 + (z1 - z0) * i / n; for (let a = Math.floor((x - 1.2 - m) / Q); a <= Math.floor((x + 1.2 + m) / Q); a++) for (let b = Math.floor((z - 1.2 - m) / Q); b <= Math.floor((z + 1.2 + m) / Q); b++) { const k = cle(a, b); if (vues.has(k)) continue; vues.add(k); for (const s of casesP.get(k) || []) if (s.vu !== tourP) { s.vu = tourP; if (!s.camera) l.push(s); } } } return l; }

  // une seule fonction de hauteur : crateres, paves bombes, trottoirs, pieds de gravats
  const ht = relief(p), pav = paves(p), PENTE = .5;   // une roue de 0,40 m commence a monter 0,29 m avant une marche de 12 cm, et la chenille tendue encore un peu avant
  const hauteur = (x, z) => { let y = ht(x, z); if (z > 9.4 && z < 45.6 && x > -9.5 && x < 12.5) { const e = Math.abs(x - pav.c(z)); if (e < 7.4) y = Math.max(y, (pav.bombe(x, z) + .05) * lisse((z - 9.6) / .6) * lisse((45.5 - z) / .6) * lisse((7.4 - e) / .5)); }
    for (const t of p.trottoirs) { const dx = Math.max(t.x0 - x, x - t.x1, 0), dz = Math.max(t.z0 - z, z - t.z1, 0); if (dx > PENTE || dz > PENTE) continue; const d = Math.hypot(dx, dz); if (d < PENTE) y = Math.max(y, t.h * lisse(1 - d / PENTE)); }
    for (const g of tas) { const dx = x - g.x, dz = z - g.z; if (Math.abs(dx) > g.r || Math.abs(dz) > g.r) continue; const d = Math.hypot(dx, dz) / g.r; if (d < 1) y += Math.min(g.plafond, g.h * (1 - d) ** .8) * lisse((1 - d) * 4); } return y; };

  // premier solide ou objet pendu rencontre par un rayon [ox,oy,oz] + t [dx,dy,dz] ; marge : epaisseur ajoutee autour de tout
  const bandes = (t, o, d, lo, hi) => { if (Math.abs(d) < 1e-9) return o < lo || o > hi ? null : t; let a = (lo - o) / d, b = (hi - o) / d; if (a > b) [a, b] = [b, a]; a = Math.max(t[0], a); b = Math.min(t[1], b); return a > b ? null : [a, b]; };
  function rayon(o, d, max = 150, { marge = 0, pendent = true, sol = false, garde = null } = {}) {   // garde : ne retenir que certains objets
    let m = max, qui = null; for (const s of solides) { if (garde && !garde(s)) continue; // puis elimination rapide
      const cx = s.x - o[0], cz = s.z - o[2], l2 = d[0] * d[0] + d[2] * d[2], k = l2 ? Math.max(0, Math.min(m, (cx * d[0] + cz * d[2]) / l2)) : 0, R0 = s.r + marge; if ((cx - d[0] * k) ** 2 + (cz - d[2] * k) ** 2 > R0 * R0) continue;
      let t = bandes([0, m], o[1], d[1], -5, s.h + marge); if (!t) continue;
      if (s.type === 'disque') { if (!l2) continue; const b = -(cx * d[0] + cz * d[2]), c = cx * cx + cz * cz - R0 * R0, D = b * b - l2 * c; if (D < 0) continue; const q = Math.sqrt(D), a0 = Math.max(t[0], (-b - q) / l2), a1 = Math.min(t[1], (-b + q) / l2); if (a0 > a1) continue; t = [a0, a1]; }
      else { t = bandes(t, -(cx * s.ux + cz * s.uz), d[0] * s.ux + d[2] * s.uz, -s.a - marge, s.a + marge); if (!t) continue; t = bandes(t, -(cz * s.ux - cx * s.uz), d[2] * s.ux - d[0] * s.uz, -s.b - marge, s.b + marge); if (!t) continue; }
      if (t[0] < m) { m = t[0]; qui = s; } }
    if (pendent) for (const s of pendusSur(o[0], o[2], o[0] + d[0] * m, o[2] + d[2] * m, marge)) { if (garde && !garde(s)) continue; let t = bandes([0, m], o[0], d[0], s.x0 - marge, s.x1 + marge); if (t) t = bandes(t, o[1], d[1], s.y0 - marge, s.y1 + marge); if (t) t = bandes(t, o[2], d[2], s.z0 - marge, s.z1 + marge); if (t && t[0] < m) { m = t[0]; qui = s; } }
    if (sol && d[1] < 0) { let t = o[1] / -d[1]; for (let i = 0; i < 6; i++) t = (o[1] - hauteur(o[0] + d[0] * t, o[2] + d[2] * t)) / -d[1]; if (t > 0 && t < m) { m = t; qui = { nom: 'sol' }; } }
    return { t: m, qui, point: [o[0] + d[0] * m, o[1] + d[1] * m, o[2] + d[2] * m] };
  }
  // meme chose pour beaucoup de rayons partant du meme point o, jusqu'a R metres : les objets proches ne sont tries qu'une fois. Rend coup(dx, dy, dz, max) = distance libre
  const tampons = [0, 1].map(() => new Float64Array(4096 * 11));
  function pinceau(o, R, marge, garde, vx = 0, vz = 0, serie = 0) { let n = 0; const T = tampons[serie]; // vx, vz : ne garder que ce qui est a moins de 50 degres environ de cette direction
    const hors = (cx, cz, r) => { if (!vx && !vz) return false; const f = cx * vx + cz * vz, l = Math.abs(cx * vz - cz * vx); return l * .62 - f * .78 > r * 1.01; };
    for (const s of autour(o[0], o[2], R + marge)) { if (s.bas || !garde(s)) continue; const cx = s.x - o[0], cz = s.z - o[2], disque = s.type === 'disque'; if (Math.hypot(cx, cz) - s.r > R + marge || hors(cx, cz, s.r + marge)) continue; const k = n++ * 11; T[k] = disque ? 0 : 1; T[k + 1] = cx; T[k + 2] = cz; T[k + 3] = s.h + marge - o[1]; if (disque) { T[k + 4] = cx * cx + cz * cz - (s.r + marge) ** 2; } else { T[k + 4] = s.ux; T[k + 5] = s.uz; T[k + 6] = -(cx * s.ux + cz * s.uz); T[k + 7] = -(cz * s.ux - cx * s.uz); T[k + 8] = s.a + marge; T[k + 9] = s.b + marge; } T[k + 10] = s.r + marge; if (n > 4000) break; }
    const I = Math.floor((o[0] - R) / Q), I1 = Math.floor((o[0] + R) / Q), J0 = Math.floor((o[2] - R) / Q), J1 = Math.floor((o[2] + R) / Q); tourP++; for (let i = I; i <= I1; i++) for (let j = J0; j <= J1; j++) for (const s of casesP.get(cle(i, j)) || []) { if (s.vu === tourP) continue; s.vu = tourP; if (!garde(s) || s.y0 - marge > o[1] + R || s.y1 + marge < o[1] - 3 || n > 4000 || hors((s.x0 + s.x1) / 2 - o[0], (s.z0 + s.z1) / 2 - o[2], Math.hypot(s.x1 - s.x0, s.z1 - s.z0) / 2 + marge * 1.5)) continue; const k = n++ * 11; T[k] = 2; T[k + 1] = s.x0 - marge - o[0]; T[k + 2] = s.x1 + marge - o[0]; T[k + 3] = s.y0 - marge - o[1]; T[k + 4] = s.y1 + marge - o[1]; T[k + 5] = s.z0 - marge - o[2]; T[k + 6] = s.z1 + marge - o[2]; }
    return (dx, dy, dz, max) => { let m = max; const ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); for (let k = 0, f = n * 11; k < f; k += 11) { let a, b, u, v;
      if (T[k] === 2) { u = T[k + 1] * ix; v = T[k + 2] * ix; if (u < v) { a = u; b = v; } else { a = v; b = u; } u = T[k + 3] * iy; v = T[k + 4] * iy; if (u > v) { const w = u; u = v; v = w; } if (u > a) a = u; if (v < b) b = v; if (a > b || a > m) continue; u = T[k + 5] * iz; v = T[k + 6] * iz; if (u > v) { const w = u; u = v; v = w; } if (u > a) a = u; if (v < b) b = v; }
      else { const cx = T[k + 1], cz = T[k + 2], e = cx * dx + cz * dz, l2 = dx * dx + dz * dz, h = T[k + 3]; const r = T[k + 10], w = cx * dz - cz * dx; if (w * w > r * r * l2) continue;
        if (T[k] === 0) { const D = e * e - l2 * T[k + 4]; if (D < 0 || !l2) continue; const q = Math.sqrt(D); a = (e - q) / l2; b = (e + q) / l2; }
        else { const p = 1 / (dx * T[k + 4] + dz * T[k + 5] || 1e-12), q = 1 / (dz * T[k + 4] - dx * T[k + 5] || 1e-12); u = (T[k + 6] * -1 - T[k + 8]) * p; v = (-T[k + 6] + T[k + 8]) * p; if (u < v) { a = u; b = v; } else { a = v; b = u; } u = (-T[k + 7] - T[k + 9]) * q; v = (-T[k + 7] + T[k + 9]) * q; if (u > v) { const w2 = u; u = v; v = w2; } if (u > a) a = u; if (v < b) b = v; }
        if (dy > 0) { if (h * iy < b) b = h * iy; } else if (h < 0 && h * iy > a) a = h * iy; }
      if (a > b || b < 0) continue; if (a < 0) a = 0; if (a < m) m = a; } return m; }; }
  // un point est-il a moins de m d'un solide ou d'une chose qui pend (m : 1,2 au plus)
  const colle = ([x, y, z], m) => { for (const s of autour(x, z, m)) if (!s.bas && y < s.h + m && distanceA(s, x, z) < m) return true; for (let i = Math.floor((x - m) / Q); i <= Math.floor((x + m) / Q); i++) for (let j = Math.floor((z - m) / Q); j <= Math.floor((z + m) / Q); j++) for (const s of casesP.get(cle(i, j)) || []) if (!s.camera && x > s.x0 - m && x < s.x1 + m && y > s.y0 - m && y < s.y1 + m && z > s.z0 - m && z < s.z1 + m) return true; return false; };
  // combat : un objet casse n'existe plus pour personne au meme instant (autour, rayon, pinceau, colle), avec ce qui pend de lui (s.lies : bras de lampadaire, auvent d'etal). remet() rend tout, dans l'ordre d'origine
  const intacts = new Map(), ote = (l, s) => { const i = l ? l.indexOf(s) : -1; if (i < 0) return; if (!intacts.has(l)) intacts.set(l, l.slice()); l.splice(i, 1); };
  const oteDe = (cs, t, s, x0, z0, x1, z1) => { for (let i = Math.floor(x0 / t); i <= Math.floor(x1 / t); i++) for (let j = Math.floor(z0 / t); j <= Math.floor(z1 / t); j++) ote(cs.get(cle(i, j)), s); };
  const retire = s => { for (const o of [s, ...(s.lies || [])]) if (o.x0 === undefined) { ote(solides, o); ote(basses, o); ote(pieds, o); oteDe(cases, C, o, o.x - o.r, o.z - o.r, o.x + o.r, o.z + o.r); } else { ote(pendus, o); oteDe(casesP, Q, o, o.x0, o.z0, o.x1, o.z1); } };
  const remet = () => { for (const [l, v] of intacts) { l.length = 0; for (const s of v) l.push(s); } intacts.clear(); };
  const fils = (x, z) => (casesP.get(cle(Math.floor(x / Q), Math.floor(z / Q))) || []).filter(s => /cable|fanions/.test(s.nom));
  const liste = () => { const n = {}; for (const s of solides) { const k = ims[s.nom] ? 'immeuble' : s.nom.replace(/^(gravats) .*/, '$1').replace(/^(taxi|berline|petite|camionnette) .*/, 'voiture $1'); (n[k] ||= []).push(s.h); } return Object.entries(n).map(([k, l]) => `${k} : ${l.length}, hauteur ${Math.min(...l).toFixed(1)}${Math.max(...l) - Math.min(...l) > .05 ? ' a ' + Math.max(...l).toFixed(1) : ''} m`); };
  return { plan: p, groupes, solides, pendus, basses, pieds, autour, hauteur, rayon, pinceau, fils, colle, liste, retire, remet };
}
