// Donne un nom a chaque objet du decor : un arbre, une guirlande, un auvent, un balcon. L'effacement (fondu.js) travaille par groupe nomme : un groupe s'efface en entier, ou pas du tout.
// Regle unique, sans cas particulier par endroit :
//   objet autonome (arbre, lampadaire, guirlande, toile, ecran ou enseigne qui avance de plus de 35 cm) : un groupe a lui seul ;
//   ce qui avance d'un immeuble de plus de 60 cm (balcon, auvent, escalier, tourelle d'angle avec son toit) : un groupe par ensemble de pieces qui se touchent ;
//   petit relief, ce qui avance de 25 a 60 cm (jardiniere fleurie, touffe de lierre, tuiles, briques) : un groupe par ensemble qui se touche, marque « relief ». Il ne s'efface que si l'objectif le touche presque ;
//   etage qui deborde du mur de plus de 25 cm, avec ses poutres : il ne s'efface pas, la camera s'y arrete comme devant un mur ;
//   ce qui avance de moins de 25 cm (poutres, volets) : aucun groupe, il reste dessine avec son mur. La camera reste a 40 cm des murs, elle ne l'atteint pas ;
//   ce qui est pose au sol (feuilles mortes, terre au pied d'un arbre) et ce qui arrete la camera (voitures, gravats, ponts) : aucun groupe.
// La ville finale n'a pas besoin de ce fichier : il lui suffit de donner a chaque objet a effacer un nom et ses boites, comme dans groupes.json.
import { Lot } from '../maquette/formes.js'; import { construireImmeuble } from '../maquette/immeubles.js'; import { poserEnseignes } from '../maquette/enseignes.js'; import { construireSol, construireObjets, construireReperes } from '../maquette/decor.js'; import { zoneImmeuble } from '../maquette/commun.js';
import { distanceA } from './obstacles.js'; import { mou } from './fondu.js';
const AVANCE = .3, SAILLIE = .6, POSE = .35, RELIEF = .25, DEBORD = 1, SOL = .25, AXES = [0, 1, 2], grand = ({ k, b }) => { const l = Math.max(b[3] - b[0], b[5] - b[2]), h = b[4] - b[1]; return k.startsWith('mur') && l > 1 && h > .5 && Math.max(l, h) > 3.5; };   // m : milieu d'une piece qui avance ; avancee minimale d'un ensemble ; la meme pour un objet pose contre un mur, un peu moins que les 40 cm que la camera garde devant un mur ; avancee minimale d'un petit relief : il reste 15 cm devant l'objectif ; debord maximal d'un etage, au-dela c'est une tourelle d'angle, qui s'efface ; hauteur de ce qui est au sol

export class LotNomme extends Lot {
  constructor() { super(); this.pieces = []; this.dans = 0; this.qui = null; }
  de(nom, immeuble = false) { this.qui = { nom, immeuble, pieces: [] }; }
  ici(x, z) { super.ici(x, z); if (!this.fige) this.de(`suspendu ${this.rang = (this.rang || 0) + 1}`), this.qui.x = x, this.qui.z = z; } libre() { super.libre(); if (!this.fige) this.qui = null; }
  piece(k, f) { if (this.dans) return f(); this.dans++; const g = this.g(k), n = g.p.length; f(); this.dans--; if (!this.qui || /^(sol|rayon)/.test(k) || g.p.length === n) return; const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = n; i < g.p.length; i++) { const e = (i - n) % 3; if (g.p[i] < b[e]) b[e] = g.p[i]; if (g.p[i] > b[e + 3]) b[e + 3] = g.p[i]; }
    const l = this.qui.pieces, d = l.at(-1), p = { k, b, t: [[n / 9, g.p.length / 9]], qui: this.qui }; if (!l.length) this.pieces.push(this.qui);
    if (k === 'feuille' && d?.k === k && AXES.every(i => b[i] < d.b[i + 3] + .5 && b[i + 3] > d.b[i] - .5)) { d.t[0][1] = g.p.length / 9; for (const i of AXES) { d.b[i] = Math.min(d.b[i], b[i]); d.b[i + 3] = Math.max(d.b[i + 3], b[i + 3]); } } else l.push(p); }   // des feuilles voisines font un seul feuillage
  boite(...a) { this.piece(a[0], () => super.boite(...a)); } cyl(...a) { this.piece(a[0], () => super.cyl(...a)); } boule(...a) { this.piece(a[0], () => super.boule(...a)); } extrude(...a) { this.piece(a[0], () => super.extrude(...a)); } quad(...a) { this.piece(a[0], () => super.quad(...a)); } tri(...a) { this.piece(a[0], () => super.tri(...a)); }
}
// construit la maquette en disant a qui appartient chaque piece
export function construitVille(L, p, uv) {
  construireSol(L, p); L.fige = true;
  for (const b of [...p.immeubles, ...p.coeurs_ilot]) { L.zone = zoneImmeuble(b); L.de(b.id, true); construireImmeuble(L, b); }
  p.enseignes.forEach((e, i) => { L.de(`enseigne ${i + 1}`); poserEnseignes(L, { ...p, enseignes: [e] }, [uv[i]]); });
  L.qui = null; L.fige = false; construireObjets(L, p); L.fige = true; for (const q of p.reperes) { L.de(q.type, true); construireReperes(L, { ...p, reperes: [q] }); } L.qui = null;
}
// rend la liste des groupes : { nom, pieces, relief } ; durs : pieces des etages qui debordent
export function trouveGroupes(L, monde) {
  const durs = monde.solides.filter(s => !mou(s)), pend = monde.pendus.filter(s => !mou(s)), boite = (b, c) => Math.hypot(...AXES.map(i => Math.max(b[i] - c[i], 0, c[i] - b[i + 3]))), G = Object.assign([], { durs: [] });
  for (const q of L.pieces) { const P = q.pieces.filter(p => p.b[4] > SOL); if (!P.length) continue;
    // une voiture, un tas : la camera s'y arrete, il ne s'efface donc jamais
    const pied = !q.immeuble && q.x !== undefined && monde.solides.find(s => Math.hypot(s.x - q.x, s.z - q.z) < .02); if (pied && !mou(pied)) continue; if (pied) q.nom = q.nom.replace('suspendu', pied.nom);
    const u = [0, 2, 3, 5].map(i => (i < 3 ? Math.min : Math.max)(...P.map(p => p.b[i]))), D = durs.filter(s => s.x + s.r > u[0] - 1 && s.x - s.r < u[2] + 1 && s.z + s.r > u[1] - 1 && s.z - s.r < u[3] + 1);
    let murs = pend.map(s => [s.x0, s.y0, s.z0, s.x1, s.y1, s.z1]); const loin = c => { let m = 99; for (const s of D) m = Math.min(m, Math.hypot(Math.max(0, distanceA(s, c[0], c[2])), Math.max(0, c[1] - s.h))); for (const b of murs) m = Math.min(m, boite(b, c)); return m; }, vrais = murs, milieu = b => AXES.map(i => (b[i] + b[i + 3]) / 2), bout = b => { let m = 0; for (const x of [b[0], b[3]]) for (const y of [b[1], b[4]]) for (const z of [b[2], b[5]]) m = Math.max(m, loin([x, y, z])); return m; }, deborde = b => { let m = 0; for (const x of [b[0], b[3]]) for (const z of [b[2], b[5]]) { let e = 99; for (const s of D) e = Math.min(e, Math.max(0, distanceA(s, x, z))); for (const s of murs) e = Math.min(e, Math.hypot(Math.max(s[0] - x, 0, x - s[3]), Math.max(s[2] - z, 0, z - s[5]))); m = Math.max(m, e); } return m; };
    // un etage ou un toit qui deborde fait partie du mur : ses grandes pieces de mur prolongent l'immeuble
    if (q.immeuble) for (const bas of [true, false]) murs = [...murs, ...P.filter(p => grand(p) && p.b[1] < 1 === bas && loin(milieu(p.b)) < .5 && (bas || deborde(p.b) < DEBORD)).map(p => p.b)];   // d'abord ce qui pose au sol, puis ce qui tient dessus
    for (const p of P) { p.d = loin(milieu(p.b)); const large = !!q.immeuble && p.k.startsWith('mur') && deborde(p.b) > DEBORD; p.tour = large && p.b[4] - p.b[1] > 3; p.a = large || p.d > AVANCE; } const l = P.filter(p => p.a).sort((a, b) => b.tour - a.tour);
    if (!q.immeuble) { if (P.some(p => bout(p.b) > POSE)) G.push({ nom: q.nom, pieces: P }); continue; }
    // ensembles de pieces qui se touchent
    const voisins = (p, l) => { const E = [p]; p.vu = 1; for (let i = 0; i < E.length; i++) for (const r of l) if (!r.vu && AXES.every(j => r.b[j] < E[i].b[j + 3] + .03 && r.b[j + 3] > E[i].b[j] - .03)) { r.vu = 1; E.push(r); } return E; };
    let n = 0; const petits = []; for (const p of l) { if (p.vu) continue; const E = voisins(p, l);
      if (!E.some(p => bout(p.b) > SAILLIE)) { petits.push(...E); continue; } const c = AXES.map(j => Math.min(...E.map(p => p.b[j])) - .1).concat(AXES.map(j => Math.max(...E.map(p => p.b[j + 3])) + .1));
      const haut = c[4]; if (E.some(p => p.tour)) c[4] = 99;   // une tourelle part avec son toit
      for (const r of P) if (!r.vu && (r.b[1] > haut - .2 || !r.a && r.d > .08) && AXES.every(j => r.b[j] > c[j] && r.b[j + 3] < c[j + 3])) { r.vu = 1; E.push(r); }   // ce qu'il porte ou ce qui l'attache
      G.push({ nom: `${q.nom} saillie ${++n}`, pieces: E }); }
    for (const p of petits) p.vu = 0; n = 0; const reste = P.filter(p => !p.vu && !grand(p) && bout(p.b) > RELIEF); for (const p of reste) if (!p.vu) G.push({ nom: `${q.nom} relief ${++n}`, pieces: voisins(p, reste), relief: true });
    // un etage qui deborde reste dessine : la camera s'y arrete comme devant un mur
    murs = vrais; for (const p of P) if (!p.vu && p.b[4] > 2 && bout(p.b) > RELIEF) G.durs.push([q.nom, p.b]); }
  return G;
}
