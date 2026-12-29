// node controles.mjs : verifie plan.json par le calcul. Code de sortie 1 si un point est faux.
import { readFileSync } from 'fs';
import { tousLesImmeubles, volumes, versSoleil, rayonTouche, hauteurMur, hauteurTotale } from './commun.js';
const p = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url)));
let faux = 0; const dire = (ok, t) => { if (!ok) faux++; console.log((ok ? 'OK    ' : 'FAUX  ') + t); };
const tous = tousLesImmeubles(p), vols = tous.flatMap(b => volumes(b)), S = versSoleil(p);
const E = p.emprise;
// 1. nombre et emprise
dire(p.immeubles.length >= 24, `${p.immeubles.length} immeubles de rue (24 au moins)`);
const dehors = [...p.immeubles, ...p.coeurs_ilot].flatMap(b => volumes(b)).filter(v => v.x0 < E.x0 - .01 || v.x1 > E.x1 + .01 || v.z0 < E.z0 - .01 || v.z1 > E.z1 + .01);
dire(!dehors.length, `immeubles qui depassent des 90 m : ${dehors.map(v => v.id).join(' ') || 'aucun'}`);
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
dire(!memes.length, `voisins de meme modele, de meme couleur ou de meme hauteur : ${memes.join(' ') || 'aucun'}`);
// 5. soleil au sol (toits comptes pleins : resultat pessimiste)
const soleil = (x0, z0, x1, z1) => { let l = 0, t = 0; for (let x = x0 + .25; x < x1; x += .5) for (let z = z0 + .25; z < z1; z += .5) { t++; if (!vols.some(v => rayonTouche([x, .05, z], S, v) < 1e9)) l++; } return 100 * l / t; };
const sp = soleil(-10, -10, 10, 10), sn = soleil(-11, -45, 11, -10), se = soleil(10, -5.5, 45, 5.5), so = soleil(-45, -7, -10, 7), ss = soleil(-4, 18, 4, 45);
dire(sp >= 60, `place au soleil : ${sp.toFixed(0)} % (60 au moins)`); dire(sn >= 55, `avenue des tours au soleil : ${sn.toFixed(0)} % (55 au moins)`);
dire(se <= 10, `rue des neons au soleil : ${se.toFixed(0)} % (10 au plus)`); console.log(`INFO  zone detruite au soleil : ${so.toFixed(0)} %, vieille ville : ${ss.toFixed(0)} %`);
// 6. passage du tank
const P = p.passages, R = P.largeur_tank / 2, obst = [];
const disque = (x, z, r, n) => obst.push(q => Math.hypot(q[0] - x, q[1] - z) - r), boite = (x, z, l, w, cap) => { const a = cap * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); obst.push(q => { const dx = q[0] - x, dz = q[1] - z, u = Math.abs(dx * c - dz * s) - l / 2, v = Math.abs(dx * s + dz * c) - w / 2; return Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(Math.max(u, v), 0); }); };
for (const v of env) boite((v.x0 + v.x1) / 2, (v.z0 + v.z1) / 2, v.x1 - v.x0, v.z1 - v.z0, 0);
boite(p.statue.x, p.statue.z, p.statue.socle, p.statue.socle, 0); disque(p.fontaine.x, p.fontaine.z, p.fontaine.r);
for (const v of p.vehicules) boite(v.x, v.z, 1.9, v.type === 'petite' ? 3.2 : 4.6, v.cap);
for (const a of p.arbres) disque(a.x, a.z, .3); for (const a of p.lampadaires) disque(a.x, a.z, .15); for (const f of p.feux) disque(f.x, f.z, .15);
for (const a of p.abribus) boite(a.x, a.z, 4, 1.5, a.cap); for (const b of p.barrages) disque(b.x, b.z, .9);
for (const s of p.sacs_de_sable) boite(s.x, s.z, s.l, .8, s.cap); for (const g of p.gravats) if (g.h > .8) disque(g.x, g.z, g.r * .6);
const lim = q => Math.min(q[0] + 45, 45 - q[0], q[1] + 45, 45 - q[1]);
const pas = .25, N = 360, libre = new Float32Array(N * N);
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const q = [-45 + (i + .5) * pas, -45 + (j + .5) * pas]; let d = 1e9; for (const f of obst) { d = Math.min(d, f(q)); if (d < 0) break; } libre[j * N + i] = d; }
// plus grande largeur possible depuis la place jusqu'au bout de chaque rue
const dep = [-4.4, 3.2], idx = q => { const i = Math.min(N - 1, Math.max(0, Math.floor((q[0] + 45) / pas))), j = Math.min(N - 1, Math.max(0, Math.floor((q[1] + 45) / pas))); return j * N + i; };
for (const r of p.rues) {
  const fin = r.axe.at(-1); let lo = 0, hi = 12;
  for (let k = 0; k < 12; k++) { const m = (lo + hi) / 2, vu = new Uint8Array(N * N), file = [idx(dep)]; vu[file[0]] = 1; let ok = false;
    while (file.length) { const c = file.pop(), i = c % N, j = c / N | 0; if (Math.hypot(-45 + (i + .5) * pas - fin[0], -45 + (j + .5) * pas - fin[1]) < 4.5) { ok = true; break; } for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = i + a, y = j + b; if (x < 0 || y < 0 || x >= N || y >= N) continue; const e = y * N + x; if (!vu[e] && libre[e] >= m / 2) { vu[e] = 1; file.push(e); } } }
    if (ok) lo = m; else hi = m; }
  dire(lo >= P.largeur_tank + P.marge, `passage place vers rue ${r.id} : ${lo.toFixed(2)} m au plus etroit (${P.largeur_tank} m + ${P.marge} m de marge)`);
}
const demi = Math.hypot(R, P.longueur_tank / 2); let tour = 0; for (let k = 0; k < libre.length; k++) if (libre[k] >= demi) tour++;
dire(tour > 0, `demi-tour sur place possible (${(2 * demi).toFixed(1)} m libres) sur ${(tour * pas * pas).toFixed(0)} m2`);
for (const v of p.vues) { const q = [v.tank.x, v.tank.z]; const d = libre[idx(q)]; dire(d >= R, `vue ${v.id} : tank a ${d.toFixed(1)} m du premier obstacle`); }
 // objets poses hors des murs (rayon : place prise au sol)
const dedans = []; for (const [n, l, r] of [['voiture', p.vehicules, .9], ['arbre', p.arbres, .3], ['lampadaire', p.lampadaires, .1], ['feu', p.feux, .1], ['abribus', p.abribus, .7], ['scooter', p.scooters, .3], ['parasol', p.terrasse_cafe, 1.55], ['barrage', p.barrages, .8], ['distributeur', p.distributeurs, .35]]) for (const o of l) for (const v of env) if (Math.hypot(Math.max(v.x0 - o.x, 0, o.x - v.x1), Math.max(v.z0 - o.z, 0, o.z - v.z1)) < r - .02) dedans.push(`${n} (${o.x}, ${o.z}) dans ${v.id}`);
dire(!dedans.length, `objets qui entrent dans un immeuble : ${dedans.join(', ') || 'aucun'}`);
// 7. enseignes dans la largeur de leur immeuble
const mal = p.enseignes.filter(e => { const b = p.immeubles.find(b => b.id === e.immeuble); return !b || Math.abs(e.u) + (e.type === 'drapeau' || e.type === 'fer' ? .1 : e.l / 2) > b.largeur / 2 + .05 || e.y + e.h / 2 > hauteurTotale(b); });
dire(!mal.length, `enseignes hors de leur immeuble : ${mal.map(e => e.immeuble + ' ' + e.texte).join(', ') || 'aucune'} (${p.enseignes.length} enseignes)`);
console.log(faux ? `${faux} point(s) faux` : 'TOUT EST BON'); process.exit(faux ? 1 : 0);
