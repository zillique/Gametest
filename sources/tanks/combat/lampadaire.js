// Les lampadaires qui tombent, cote image : decoupe de chaque lampadaire de la ville en pieces (moignon, fut avec bras et tete, calicot, eclats de verre), et place de ces pieces selon le mouvement (chute.js). Le dessin et l'ombre sont dans pieces.js, communs a tout ce qui se casse.
import * as THREE from 'three'; import { creeChute, socle, COUPE, COUCHE, ECLATS } from './chute.js'; import { creePieces } from './pieces.js';
const MOIGNON = 0, FUT = 1; export const PILOTE = 'lampadaires/5', MOBILES = 60;   // PILOTE : le premier fait, (7,6 ; -41), a droite de l'avenue, au soleil ; MOBILES : morceaux en mouvement a la fois, au plus
// tris : [{ nom, nature, T: 3 points [place, normale, couleur] }], dans le monde. Rend [[piece, triangle, nature]] : le moignon autour du pied de la cassure ; le reste dans le repere du fut debout, droit meme si le lampadaire penche
export function decoupe(tris, chute, y0) { const { p: C, d, a } = chute.base, coupe = C[1], K = Math.cos(a), S = Math.sin(a), sortie = [], toile = chute.modele.toile ? 2 : -1;
  // tourne : redresse (-1) ou repenche (1). La coupe se fait sur le fut redresse, sinon ses dents sortiraient de la surface
  const tourne = (v, s) => { if (!a) return v; const p = v[0] * d[0] + v[2] * d[1], g = p * (K - 1) + s * v[1] * S; return [v[0] + d[0] * g, v[1] * K - s * p * S, v[2] + d[1] * g]; }, pose = (T, n, k) => sortie.push([k, k ? T : T.map(([p, q, c]) => [tourne(p, 1), tourne(q, 1), c]), n]);
  // cassure dentelee, la meme des deux cotes : la hauteur depend du tour du fut
  const dent = (x, z) => .09 * Math.sin(3 * Math.atan2(z, x) + .6) - .02, borne = v => Math.max(0, Math.min(1, v));
  const tranche = (T, haut) => { const g = p => haut ? p[0][1] : -p[0][1], l = []; for (let i = 0; i < 3; i++) { const a = T[i], b = T[(i + 1) % 3], u = g(a), w = g(b), entre = t => [0, 1, 2].map(k => a[k].map((v, j) => v + (b[k][j] - v) * t)); if (u >= 0) l.push(a); if (u * w < 0) { const q = entre(u / (u - w))[0]; l.push(entre(borne((dent(q[0], q[2]) - a[0][1]) / (b[0][1] - a[0][1])))); } } const r = []; for (let i = 2; i < l.length; i++) r.push([l[0], l[i - 1], l[i]]); return r; };
  for (const { nom, nature, T: M } of tris) { const T = M.map(([p, q, c]) => [tourne([p[0] - C[0], p[1] - coupe, p[2] - C[2]], -1), tourne(q, -1), c]); if (nom === 'tissu' && toile > 0) pose(T, nature, toile); else if (T.every(p => p[0][1] > .2)) pose(T, nature, FUT); else { for (const t of tranche(T, true)) pose(t, nature, FUT); for (const t of tranche(T, false)) pose(t, nature, MOIGNON); } }
  return sortie; }
// place de chaque piece : v, l'etat du mouvement. met(piece, matrice). monde.hauteur et le pied du lampadaire debout servent quand un tank l'aplatit
const X = new THREE.Matrix4(), Y = new THREE.Matrix4(), Z = new THREE.Matrix4(), axe = new THREE.Vector3(), E = new THREE.Euler(), plat = (e, sol) => Z.makeScale(1, 1 - .65 * e, 1).setPosition(0, sol * .65 * e, 0);   // ecrase : les hauteurs au-dessus du sol sont reduites
export function places(chute, v, d, y0, hauteur, met) { const { p: C, d: d0 } = chute.base, l = Math.hypot(...d) || 1, r = chute.reste(v.a);
  met(MOIGNON, X.makeTranslation(...C).premultiply(plat(v.moignon, y0))); X.makeRotationAxis(axe.set(d[1] / l, 0, -d[0] / l), v.a); if (r) X.multiply(Z.makeRotationAxis(axe.set(d0[1], 0, -d0[0]), r)); X.setPosition(v.x, v.y, v.z).premultiply(plat(v.ecrase, chute.modele.penche ? chute.plancher : Math.max(hauteur(v.x, v.z), chute.plancher))); met(FUT, Y.copy(X).multiply(Z.makeRotationY(-v.r))); if (chute.modele.toile) met(2, X.multiply(Z.makeRotationY(-v.r - v.q)).multiply(Z.makeScale(1, 1, v.pli))); }
const N = ['x', 'y', 'z', 'a', 'r', 'q', 'pli', 'ecrase', 'moignon'];
// groupes : la liste de fondu.js, qui donne a chaque lampadaire son numero dans le dessin de la ville
export function creeLampadaires({ R, D, monde, plan, groupes, chutes }) { const P = creePieces({ R, D }), tous = new Map(), hauteur = monde.hauteur;
  plan.lampadaires.forEach((l, i) => { const n = 'lampadaires/' + i, m = socle(l), y0 = hauteur(l.x, l.z), g = groupes.filter(o => !o.relief && /^lampadaire \d+$/.test(o.n) && o.b[0] - .2 < l.x && o.b[3] + .2 > l.x && o.b[2] - .2 < l.z && o.b[5] + .2 > l.z); if (g.length !== 1 || !chutes[n]) throw new Error(n + ' : numero de dessin ou table des chutes introuvable');
    const chute = creeChute(m, monde, chutes[n]), T = chute.modele.toile ? 3 : 2, tris = decoupe(P.triangles(g[0].id), chute, y0); if (tris.length < 40) throw new Error(n + ' : triangles introuvables');
    chute.eclats.forEach((_, i) => { const l = .05 + .04 * (i % 3), b = new THREE.BoxGeometry(l * 2, .012, l).toNonIndexed(), { position: p, normal: q } = b.attributes; for (let j = 0; j < p.count; j += 3) tris.push([T + i, [j, j + 1, j + 2].map(k => [[p.getX(k), p.getY(k), p.getZ(k)], [q.getX(k), q.getY(k), q.getZ(k)], [.5, .55, .5]]), [.15, .1, 0, 0]]); b.dispose(); });
    const o = P.objet({ id: g[0].id, nb: T + chute.eclats.length, tris }); let avant = null, sale = false, vu = 'debout'; const releve = () => ({ ...Object.fromEntries(N.map(n => [n, chute[n]])), d: [...chute.d], e: chute.eclats.map(e => [...e.p]) });
    // k : part du pas en cours, pour que le lampadaire suive le tank dessine
    function pose(k = 1) { const c = releve(), a = avant || c, f = (p, q) => p + (q - p) * k; places(chute, Object.fromEntries(N.map(n => [n, f(a[n], c[n])])), [f(a.d[0], c.d[0]), f(a.d[1], c.d[1])], y0, hauteur, o.met);
      chute.eclats.forEach((e, i) => { if (!e.vu) X.makeScale(0, 0, 0).setPosition(l.x, y0 + COUPE, l.z); else { const p = a.e[i], q = c.e[i], u = e.fixe ? 0 : e.t * (5 + i); X.makeRotationFromEuler(E.set(u, i * 1.3, u * .7)).setPosition(f(p[0], q[0]), f(p[1], q[1]), f(p[2], q[2])); } o.met(T + i, X); }); o.lampe(chute.lampe); o.change(); }
    tous.set(n, { n, id: g[0].id, modele: l.modele, chute, objet: o, pose, eteint: () => chute.etat !== 'debout', mobiles: () => chute.etat === 'tombe' ? T - 1 + chute.eclats.filter(e => e.vu && !e.fixe).length : 0,
      casse(sens, vite, auteur) { avant = null; chute.casse(sens, vite, auteur); o.montre(true); vu = 'tombe'; sale = true; },
      pas(dt, tanks, place = ECLATS) { if (chute.etat === 'debout') return; const a = releve(); if (chute.pas(dt, tanks, place)) { avant = a; sale = true; } else if (avant) { avant = null; sale = true; } },
      dessine(k) { if (!sale) return; pose(k); sale = !!avant; },   // rien a faire si rien n'a bouge
      remet() { if (chute.etat === 'debout' && vu === 'debout') return; chute.remet(); avant = null; vu = 'debout'; o.montre(false); pose(); sale = false; } }); });
  P.fini(); for (const l of tous.values()) l.pose();
  const A = { P, tous, casses: [],   // casses : dans l'ordre de leur chute
    mobiles: () => A.casses.reduce((n, l) => n + l.mobiles(), 0),
    casse(n, sens, vite, auteur) { const l = tous.get(n); if (!l || A.casses.includes(l)) return null; l.casse(sens, vite, auteur); A.casses.push(l); return l; },
    // trop de morceaux : les plus anciens deja couches s'arretent sur place ; et un verre brise ne donne que les eclats qui tiennent encore dans le compte
    pas(dt, tanks) { for (const l of A.casses) { if (A.mobiles() <= MOBILES) break; if (l.chute.a > COUCHE) l.chute.arrete(); } for (const l of A.casses) l.pas(dt, tanks, Math.max(0, MOBILES - A.mobiles())); },
    dessine(k, camera) { for (const l of A.casses) l.dessine(k); P.dessine(camera); },
    remet() { for (const l of A.casses) l.remet(); A.casses.length = 0; } };
  return A; }
