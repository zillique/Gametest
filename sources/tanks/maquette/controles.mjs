// node controles.mjs : verifie plan.json par le calcul. Code de sortie 1 si un point est faux.
// node controles.mjs <autre plan.json> : applique seulement la regle Boucle a ce plan.
import { readFileSync } from 'fs';
import { tousLesImmeubles, volumes, versSoleil, rayonTouche, fenetreRayon, hauteurMur, hauteurTotale } from './commun.js';
import { parcours, horaire, aDistance } from './trajet.js';
import { prise } from './conduite.js';
import { obstacles, controlerBoucle } from './boucle.js';
const fichier = process.argv[2], p = JSON.parse(readFileSync(fichier ?? new URL('./plan.json', import.meta.url)));
if (fichier) { const f = controlerBoucle(p).fautes; console.log(f.length ? `PLAN REFUSE par la regle Boucle :\n  - ${f.join('\n  - ')}` : 'PLAN ACCEPTE par la regle Boucle'); process.exit(f.length ? 1 : 0); }
let faux = 0; const dire = (ok, t) => { if (!ok) faux++; console.log((ok ? 'OK    ' : 'FAUX  ') + t); };
const tous = tousLesImmeubles(p), vols = tous.flatMap(b => volumes(b)), S = versSoleil(p);
const E = p.emprise;
// 1. nombre et emprise
dire(p.immeubles.filter(b => b.role === 'rue').length >= 24, `${p.immeubles.filter(b => b.role === 'rue').length} immeubles dans les quatre rues (24 au moins), ${p.immeubles.filter(b => b.role === 'ceinture').length} sur la ceinture`);
const dehors = [...p.immeubles, ...p.coeurs_ilot].flatMap(b => volumes(b)).filter(v => v.x0 < E.x0 - .01 || v.x1 > E.x1 + .01 || v.z0 < E.z0 - .01 || v.z1 > E.z1 + .01);
dire(!dehors.length, `immeubles qui depassent du terrain : ${dehors.map(v => v.id).join(' ') || 'aucun'}`);
// 2. chevauchements (avec les avancees des tours)
const enveloppe = b => { const a = Math.max(0, ...(b.decrochements || []).map(d => Math.max(d.avance || 0, 0) )); const g = Math.max(0, ...(b.decrochements || []).map(d => Math.abs(d.glisse || 0))); return volumes({ ...b, profil: null, hauteur: hauteurTotale(b), largeur: b.largeur + 2 * (b.modele === 'tour-boites' ? 0 : g), profondeur: b.profondeur + 2 * a })[0]; };
const env = tous.map(enveloppe), ch = [];
for (let i = 0; i < env.length; i++) for (let j = i + 1; j < env.length; j++) {
  const a = env[i], b = env[j], dx = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), dz = Math.min(a.z1, b.z1) - Math.max(a.z0, b.z0);
  if (dx > .005 && dz > .005) ch.push(`${a.id}/${b.id} ${dx.toFixed(2)}x${dz.toFixed(2)}`);
}
dire(!ch.length, `immeubles qui se traversent : ${ch.join(', ') || 'aucun'} (${env.length * (env.length - 1) / 2} paires)`);
const surRue = p.rues.flatMap(r => env.filter(v => Math.min(v.x1, r.chaussee.x1) - Math.max(v.x0, r.chaussee.x0) > .01 && Math.min(v.z1, r.chaussee.z1) - Math.max(v.z0, r.chaussee.z0) > .01 && r.id !== 'sud').map(v => v.id));
dire(!surRue.length, `immeubles posés sur une chaussée : ${surRue.join(' ') || 'aucun'}`);
const I = p.ceinture.interieur, X0 = p.ceinture.exterieur, bande = [[-X0, -X0, X0, -I], [-X0, I, X0, X0], [-X0, -X0, -I, X0], [I, -X0, X0, X0]];
const dansCeinture = env.filter(v => bande.some(b => Math.min(v.x1, b[2]) - Math.max(v.x0, b[0]) > .01 && Math.min(v.z1, b[3]) - Math.max(v.z0, b[1]) > .01)).map(v => v.id);
dire(!dansCeinture.length, `immeubles qui mordent sur la ceinture : ${dansCeinture.join(' ') || 'aucun'}`);
// 3. trous : largeur des vides entre voisins, puis echappees du regard
for (const r of p.rues) for (const c of [...new Set(p.immeubles.filter(b => b.rue === r.id).map(b => b.cote))]) {
  const l = p.immeubles.filter(b => b.rue === r.id && b.cote === c), k = (r.id === 'nord' || r.id === 'sud') ? 'z' : 'x';
  const iv = l.map(b => volumes({ ...b, profil: null, hauteur: 9 })[0]).sort((a, b) => a[k + 0] - b[k + 0]);
  let g = 0; for (let i = 1; i < iv.length; i++) g = Math.max(g, iv[i][k + 0] - iv[i - 1][k + 1]);
  dire(l.length >= 3 && g <= .3, `rue ${r.id}, cote ${c} : ${l.length} immeubles, plus grand vide entre voisins ${g.toFixed(2)} m`);
}
let fuites = 0, n = 0; const ou = {};
for (const r of p.rues) for (let i = 0; i < r.axe.length; i++) for (let a = 0; a < 720; a++) {
  const [x, z] = r.axe[i], d = [Math.sin(a * Math.PI / 360), 0, -Math.cos(a * Math.PI / 360)]; n++;
  if (!vols.some(v => rayonTouche([x, 1.7, z], d, v) < 1e9)) { fuites++; const cle = r.id; ou[cle] = (ou[cle] || 0) + 1; }
}
const rep = p.reperes.find(q => q.type === 'viaduc');
console.log(`INFO  regards a 1,7 m qui sortent du decor : ${(100 * fuites / n).toFixed(1)} % ${JSON.stringify(ou)} (fermes en vrai par le viaduc, la tour radar, le clocher et l'horizon bati)`);
// 4. voisins et modeles
const memes = []; for (const r of p.rues) {
  const l = p.immeubles.filter(b => b.rue === r.id); const m = new Set(l.map(b => b.modele));
  dire(m.size >= 4, `rue ${r.id} : ${m.size} modeles, ${new Set(l.map(b => b.couleurs.mur)).size} couleurs de mur pour ${l.length} immeubles, hauteurs ${Math.min(...l.map(hauteurMur)).toFixed(0)} a ${Math.max(...l.map(hauteurMur)).toFixed(0)} m`);
  for (const c of new Set(l.map(b => b.cote))) { const s = l.filter(b => b.cote === c); for (let i = 1; i < s.length; i++) if (s[i].modele === s[i - 1].modele || s[i].couleurs.mur === s[i - 1].couleurs.mur || Math.abs(hauteurTotale(s[i]) - hauteurTotale(s[i - 1])) < .4) memes.push(s[i - 1].id + '/' + s[i].id); }
}
for (const c of new Set(p.immeubles.filter(b => b.role === 'ceinture').map(b => b.cote))) { const k = c.startsWith('nord') || c.startsWith('sud') ? 'x' : 'z', s = p.immeubles.filter(b => b.cote === c && b.role === 'ceinture').sort((a, b) => a[k] - b[k]); for (let i = 1; i < s.length; i++) if (s[i].modele === s[i - 1].modele && s[i].etages === s[i - 1].etages || s[i].couleurs.mur === s[i - 1].couleurs.mur) memes.push(s[i - 1].id + '/' + s[i].id); }
dire(!memes.length, `voisins de meme modele, de meme couleur ou de meme hauteur : ${memes.join(' ') || 'aucun'}`);
// 5. soleil au sol (toits comptes pleins : resultat pessimiste)
const soleil = (x0, z0, x1, z1) => { let l = 0, t = 0; for (let x = x0 + .25; x < x1; x += .5) for (let z = z0 + .25; z < z1; z += .5) { t++; if (!vols.some(v => rayonTouche([x, .05, z], S, v) < 1e9)) l++; } return 100 * l / t; };
const sp = soleil(-10, -10, 10, 10), sn = soleil(-11, -45, 11, -10), se = soleil(10, -5.5, 45, 5.5), so = soleil(-45, -7, -10, 7), ss = soleil(-4, 18, 4, 45);
dire(sp >= 60, `place au soleil : ${sp.toFixed(0)} % (60 au moins)`); dire(sn >= 55, `avenue des tours au soleil : ${sn.toFixed(0)} % (55 au moins)`);
dire(se <= 10, `rue des neons au soleil : ${se.toFixed(0)} % (10 au plus)`); const c1 = p.ceinture.chaussee[0], c2 = p.ceinture.chaussee[1], coins = { no: soleil(-c2, -c2, -28, -c1), so: soleil(-c2, c1, -28, c2), ne: soleil(28, -c2, c2, -c1), se: soleil(28, c1, c2, c2) }; dire(coins.no >= 40, `coin nord-ouest au soleil : ${coins.no.toFixed(0)} % (40 au moins)`); dire(coins.so >= 25, `coin sud-ouest au soleil : ${coins.so.toFixed(0)} % (25 au moins)`); dire(coins.ne <= 40, `coin nord-est au soleil : ${coins.ne.toFixed(0)} % (ombre voulue, 40 au plus)`); console.log(`INFO  coin sud-est au soleil, sans compter les toiles : ${coins.se.toFixed(0)} %`);
console.log(`INFO  zone detruite au soleil : ${so.toFixed(0)} %, vieille ville : ${ss.toFixed(0)} %`);
// 6. la boucle
const bo = controlerBoucle(p); for (const l of bo.details) dire(!l.faux, l.texte); dire(!bo.fautes.length, `regle Boucle : ${bo.fautes.length ? bo.fautes.join(' ; ') : 'respectee'}`);
{ const q = structuredClone(p); delete q.ceinture; for (const r of q.rues) r.axe = r.axe.map(a => a.map(v => Math.max(-45, Math.min(45, v)))); const f = controlerBoucle(q).fautes; dire(f.length > 0, `contre-epreuve, meme plan sans la ceinture : ${f.length ? 'refuse (' + f[0] + ')' : 'accepte A TORT'}`); }
// 7. deux tours conduits par le programme
const O = obstacles(p), L = p.passages.longueur_tank / 2, W = p.passages.largeur_tank / 2, contour = []; for (let u = -L; u <= L + .01; u += .25) contour.push([-W, u], [W, u]); for (let u = -W; u <= W + .01; u += .3) contour.push([u, -L], [u, L]); for (let u = L; u <= 5.7; u += .25) contour.push([-.2, u], [.2, u]);
for (const [nom, pts] of Object.entries(p.trajets)) { const t = parcours(pts), h = horaire(t); let mini = 1e9, ou = null, qui = '', n = 0; for (let d = 0; d < t.longueur; d += .1) { const a = aDistance(t, d), c = Math.cos(a.cap), s = Math.sin(a.cap); n++; for (const o of O) { if (Math.hypot(o.x - a.x, o.z - a.z) > o.r + 8) continue; for (const [x, z] of contour) { const e = o.f([a.x + x * c + z * s, a.z - x * s + z * c]); if (e < mini) { mini = e; ou = [a.x.toFixed(1), a.z.toFixed(1)]; qui = o.nom; } } } }
  let saut = 0; for (let i = 0; i < t.points.length; i++) { const a = t.points[i], b = t.points[(i + 1) % t.points.length]; saut = Math.max(saut, Math.abs(Math.atan2(Math.sin(b.cap - a.cap), Math.cos(b.cap - a.cap)))); }
  dire(mini > .3 && saut < .05, `tour « ${nom} » : ${t.longueur.toFixed(0)} m, ${h.duree.toFixed(1)} s, ${n} positions controlees, ${mini > 0 ? '0 contact' : 'CONTACT'}, au plus pres ${mini.toFixed(2)} m (${qui}, en ${ou}), vitesse ${(3.6 * Math.min(...h.vitesses)).toFixed(0)} a ${(3.6 * Math.max(...h.vitesses)).toFixed(0)} km/h`); }
const pendus = [[p.linge, 1.6, 'linge'], [p.fanions, .45, 'fanions'], [p.cables, .05, 'cable']].flatMap(([l, h, n]) => l.flatMap(c => Array.from({ length: 40 }, (_, i) => { const t = i / 39; return [c.de[0] + (c.a[0] - c.de[0]) * t, c.de[1] + (c.a[1] - c.de[1]) * t - c.fleche * 4 * t * (1 - t) - h, c.de[2] + (c.a[2] - c.de[2]) * t, n]; })));
for (const nom of ['circuit', 'ceinture']) { // film : camera hors des obstacles, tank jamais cache, rien de tendu dans l'image a moins de 0,5 m de la camera
  const t = parcours(p.trajets[nom]), T = { t, h: horaire(t) }; let pend = 1e9, quoi = '', pres = 1e9, qui = '', cache = 0, n = 0, haut = 1e9; for (let s = 0; s < T.h.duree; s += .1) { const v = prise(p, T, s), [x, y, z] = v.camera; n++; for (const q of pendus) if (Math.hypot(q[0] - x, q[2] - z) < 1.2 && q[1] - y < pend) { pend = q[1] - y; quoi = q[3]; } for (const o of O) { const e = o.f([x, z]); if (e < pres) { pres = e; qui = o.nom; } } const d = [v.x - x, v.y + 1.7 - y, v.z - z], l = Math.hypot(...d), u = d.map(q => q / l); if (vols.some(b => rayonTouche([x, y, z], u, b, l) < 1e9)) cache++; for (const c of p.toiles) if (x > c.x0 - .5 && x < c.x1 + .5 && z > c.z0 - .5 && z < c.z1 + .5) haut = Math.min(haut, c.y - c.creux - .5 - y); }
  dire(pres > .5 && !cache && haut > .2 && pend > .2, `camera du tour « ${nom} » a ${pres.toFixed(1)} m au moins de tout obstacle (${qui}), tank cache par un immeuble sur ${cache} instants sur ${n}${haut < 1e9 ? `, ${haut.toFixed(1)} m sous les toiles` : ''}, ${pend.toFixed(1)} m sous ce qui pend (${quoi})`); }
for (const v of p.vues) { const d = Math.min(...O.map(o => o.f([v.tank.x, v.tank.z]))); if (v.id !== 'ensemble') dire(d >= W, `vue ${v.id} : tank a ${d.toFixed(1)} m du premier obstacle`); }
// fenetres des rayons de soleil : le soleil doit vraiment y passer
for (const q of p.rayons) { const f = fenetreRayon(p, q), o = [f.x, (f.y0 + f.y1) / 2, f.z + .3 * Math.sign(S[2])]; const m = vols.find(v => v.id !== q.immeuble && rayonTouche(o, S, v) < 1e9); dire(!m, `rayon de soleil de ${q.immeuble}, colonne ${q.colonne} : ${m ? 'cache par ' + m.id : 'le soleil passe bien par cette fenetre'}`); }
// objets poses hors des murs (rayon : place prise au sol)
const dedans = []; for (const [n, l, r] of [['voiture', p.vehicules, .9], ['arbre', p.arbres, .3], ['lampadaire', p.lampadaires, .1], ['feu', p.feux, .1], ['abribus', p.abribus, .7], ['scooter', p.scooters, .3], ['parasol', p.terrasse_cafe, 1.55], ['barrage', p.barrages, .8], ['distributeur', p.distributeurs, .35], ['etal', p.etals, .8]]) for (const o of l) for (const v of env) if (Math.hypot(Math.max(v.x0 - o.x, 0, o.x - v.x1), Math.max(v.z0 - o.z, 0, o.z - v.z1)) < r - .02) dedans.push(`${n} (${o.x}, ${o.z}) dans ${v.id}`);
dire(!dedans.length, `objets qui entrent dans un immeuble : ${dedans.join(', ') || 'aucun'}`);
// 8. enseignes dans la largeur de leur immeuble
const mal = p.enseignes.filter(e => { if (e.pose) return false; const b = p.immeubles.find(b => b.id === e.immeuble); return !b || Math.abs(e.u) + (e.type === 'drapeau' || e.type === 'fer' ? .1 : e.l / 2) > b.largeur / 2 + .05 || e.y + e.h / 2 > hauteurTotale(b); });
dire(!mal.length, `enseignes hors de leur immeuble : ${mal.map(e => e.immeuble + ' ' + e.texte).join(', ') || 'aucune'} (${p.enseignes.length} enseignes)`);
console.log(faux ? `${faux} point(s) faux` : 'TOUT EST BON'); process.exit(faux ? 1 : 0);
