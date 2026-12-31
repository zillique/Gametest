// Mouvement du tank, sans aucune image : utilisable dans la page, en ligne de commande, et pour plusieurs tanks a la fois.
// Avant = +z, cap = atan2(dx, dz), gauche = cap qui augmente. Tout avance par pas fixes de 1/60 s.
import { creeEffacement } from './effacement.js';
export const PAS = 1 / 60;
const DEG = Math.PI / 180, borne = (v, a, b) => v < a ? a : v > b ? b : v, vers = (v, but, d) => v < but ? Math.min(but, v + d) : Math.max(but, v - d), tour = a => Math.atan2(Math.sin(a), Math.cos(a));
export const REGLAGES = {
  vmax: 12.5, varriere: 15 / 3.6,             // m/s : 45 et 15 km/h
  accel: 3.3, essouffle: .75,                 // m/s2 au depart, puis moins quand la vitesse monte
  accelArriere: 1.8, frein: 6, relache: 2.7,  // m/s2
  montee: .2, mordant: .13,                   // s : temps pour que l'effort, puis le frein, soient complets
  attente: .2,                                // s a l'arret avant de repartir dans l'autre sens
  rotation: 35 * DEG, lateral: 4,             // rad/s au plus, et vitesse x rotation en m/s2 au plus
  etablie: .25, arretee: .2,                  // s : la rotation s'etablit, puis s'arrete
  braquage: .4,                               // en tournant a fond avec les gaz, le tank ralentit de lui-meme jusqu'a 60 % de sa vitesse
  tangage: [.0058, .0044], roulis: .004,      // rad par m/s2 : a l'acceleration, au freinage, en virage
  ressort: 5.5, amorti: .62,                  // balancement de la caisse
  assise: 8,                                  // rapidite avec laquelle le tank suit le relief
  tourelle: 40 * DEG, canon: 15 * DEG, elevMax: 18 * DEG,
  long: 3.5, large: 1.8, voie: 1.42, tube: .19, bouche: 6.22, recharge: 5, pousse: .5, redresse: 100 * DEG   // m, m, m, m, m, s, m/s et rad/s (ripage et redressement permis contre un mur)
};
// angle du canon le plus bas permis, d'apres la table de livre/reperes.json : meme calcul que T.elevMin
export const elevMinDe = t => az => { const a = ((az % 360) + 360) % 360 / 360 * t.length, i = Math.floor(a), k = a - i; return Math.max(t[i % t.length], t[(i + 1) % t.length], t[i % t.length] * (1 - k) + t[(i + 1) % t.length] * k); };

// ---- place d'un point du tank dans la ville. Repere du tank : l a gauche, y en haut, f devant
function base(s, coque) { // colonnes gauche, haut, avant ; tangage positif = nez en haut
  const M = (c, t, r) => { const C = Math.cos(c), S = Math.sin(c), a = Math.cos(t), b = Math.sin(t), d = Math.cos(r), e = Math.sin(r); const A = [S * a, b, C * a], H = [-S * b, a, -C * b], G = [C, 0, -S]; return [G.map((g, i) => g * d + H[i] * e), H.map((h, i) => h * d - G[i] * e), A]; };
  const B = M(s.cap, s.tang, s.roul); if (!coque) return B; const K = M(0, s.ctang, s.croul); return K.map(k => [0, 1, 2].map(i => B[0][i] * k[0] + B[1][i] * k[1] + B[2][i] * k[2]));
}
export function dansVille(s, [l, y, f], coque = true, B = base(s, coque)) { return [s.x + B[0][0] * l + B[1][0] * y + B[2][0] * f, s.y + B[0][1] * l + B[1][1] * y + B[2][1] * f, s.z + B[0][2] * l + B[1][2] * y + B[2][2] * f]; }
export function sensCanon(s) { const B = base(s, true), a = s.tourelle - s.cap, c = Math.cos(s.elev), d = [Math.sin(a) * c, Math.sin(s.elev), Math.cos(a) * c]; return { d: [0, 1, 2].map(i => B[0][i] * d[0] + B[1][i] * d[1] + B[2][i] * d[2]), B, a }; }
// axe du tube : du masque a la bouche
export function axeCanon(s) { const { d, B, a } = sensCanon(s), o = dansVille(s, [Math.sin(a) * 1.02, 1.9, Math.cos(a) * 1.02], true, B), L = REGLAGES.bouche - 1.02; return { o, d, b: [o[0] + d[0] * L, o[1] + d[1] * L, o[2] + d[2] * L] }; }

// ---- rencontres au sol : rectangles et disques exacts
const rect = (x, z, ux, uz, a, b) => ({ x, z, ux, uz, a, b });
function coins(r) { const o = []; for (const i of [-1, 1]) for (const j of [-1, 1]) o.push([r.x + r.ux * r.a * i - r.uz * r.b * j, r.z + r.uz * r.a * i + r.ux * r.b * j]); return o; }
const appui = (P, nx, nz) => { let m = 1e9, x = 0, z = 0, n = 0; for (const p of P) { const d = p[0] * nx + p[1] * nz; if (d < m - .02) { m = d; x = p[0]; z = p[1]; n = 1; } else if (d < m + .02) { x += p[0]; z += p[1]; n++; } } return [x / n, z / n]; };
// enfoncement de R dans le solide S, avec la direction qui en fait sortir R ; null s'ils ne se touchent pas
export function rencontre(R, S) {
  if (S.type === 'disque') { const dx = S.x - R.x, dz = S.z - R.z, u = dx * R.ux + dz * R.uz, v = dz * R.ux - dx * R.uz, cu = borne(u, -R.a, R.a), cv = borne(v, -R.b, R.b), eu = cu - u, ev = cv - v, d = Math.hypot(eu, ev); let nu, nv, prof; if (d > 1e-9) { prof = S.r - d; if (prof <= 0) return null; nu = eu / d; nv = ev / d; } else { const a = R.a - Math.abs(u), b = R.b - Math.abs(v); if (a < b) { nu = -Math.sign(u) || -1; nv = 0; prof = a + S.r; } else { nu = 0; nv = -Math.sign(v) || -1; prof = b + S.r; } } return { prof, nx: nu * R.ux - nv * R.uz, nz: nu * R.uz + nv * R.ux, px: R.x + cu * R.ux - cv * R.uz, pz: R.z + cu * R.uz + cv * R.ux }; }
  const dx = R.x - S.x, dz = R.z - S.z, c = Math.abs(R.ux * S.ux + R.uz * S.uz), e = Math.abs(R.ux * S.uz - R.uz * S.ux); let m = 1e9, nx = 0, nz = 0, deR = false;
  for (const [ax, az, t, r] of [[S.ux, S.uz, S.a + R.a * c + R.b * e, 0], [-S.uz, S.ux, S.b + R.a * e + R.b * c, 0], [R.ux, R.uz, R.a + S.a * c + S.b * e, 1], [-R.uz, R.ux, R.b + S.a * e + S.b * c, 1]]) { const d = dx * ax + dz * az, p = t - Math.abs(d); if (p <= 0) return null; if (p < m - 1e-6) { m = p; const g = d < 0 ? -1 : 1; nx = ax * g; nz = az * g; deR = !!r; } }
  const [px, pz] = deR ? appui(coins(S), -nx, -nz) : appui(coins(R), nx, nz); return { prof: m, nx, nz, px, pz };
}

export function creePhysique(monde, { x = 0, z = 0, cap = 0, elevMin = () => -8, reglages = {} } = {}) {
  const G = { ...REGLAGES, ...reglages }, ROUES = [2.12, 1.42, .72, .02, -.68, -1.38, -2.08], FM = .02, SF = ROUES.reduce((a, f) => a + (f - FM) ** 2, 0) * 2;
  const s = { x, z, cap, v: 0, w: 0, a: 0, y: 0, tang: 0, roul: 0, vy: 0, vt: 0, vr: 0, ctang: 0, croul: 0, vct: 0, vcr: 0, tourelle: cap, elev: 0, avance: [0, 0], dz: [Array(7).fill(0), Array(7).fill(0)], recul: 0, tir: -99, sens: 0, arret: 1, touche: false, canonBloque: false, n: 0 };
  const eMin = q => { const a = (q.tourelle - q.cap) / DEG; return elevMin(a) * DEG; };

  // Branchements du combat, sans effet quand ils ne servent pas. S.mobile : morceau d'un autre tank, que le canon ne traverse jamais, et dont un tube baisse peut toucher la caisse.
  // monde.effacement : le meme monde sans les objets que le tank va renverser. reglages.quand(s) : dit a quels pas refaire l'effacement, au lieu de tous les 4 pas et a chaque changement de commande.
  const E = monde.effacement || monde;
  // --- contacts d'une position : caisse, arriere de la tourelle, tube a sa vraie hauteur
  function contacts(q, voisins, quoi = 3) {
    if (q.passe && !(voisins = voisins.filter(S => S.mobile || (quoi & 1 && !S.bas))).some(S => S.mobile)) quoi &= 1;   // la tourelle revient vers la vue a travers un obstacle : voir retour()
    const l = [], ux = Math.sin(q.cap), uz = Math.cos(q.cap); let H, T, C;
    if (quoi & 1) { H = rect(q.x, q.z, ux, uz, G.long, G.large); for (const S of voisins) { if (S.bas && !(S.mobile && S.bas < q.y + 1.45)) continue; const c = rencontre(H, S); if (c && S.pied && q.foule) c.prof -= .08; if (c && c.prof > 0) { c.S = S; l.push(c); } } }
    if (quoi & 2) { const tx = Math.sin(q.tourelle), tz = Math.cos(q.tourelle); T = rect(q.x - tx * 1.75, q.z - tz * 1.75, tx, tz, 1.1, 1.3); const { o, b } = axeCanon(q), dx = b[0] - o[0], dz = b[2] - o[2], L = Math.hypot(dx, dz), hx = dx / L, hz = dz / L, bas = q.y - .05;
      for (const S of voisins) { if (q.passe && !S.mobile) continue; let c = S.h > bas + 1.6 && !(S.bas > bas + 2.75) ? rencontre(T, S) : null; if (c) { c.S = S; c.haut = 1; l.push(c); }
        let t0 = 0, t1 = 1; const y0 = o[1], y1 = b[1], couvre = (h, sens) => { const e0 = (y0 - h) * sens - G.tube, e1 = (y1 - h) * sens - G.tube; if (Math.min(e0, e1) >= 0) return false; if (e0 >= 0) t0 = Math.max(t0, e0 / (e0 - e1)); else if (e1 >= 0) t1 = Math.min(t1, e0 / (e0 - e1)); return true; };   // morceau du tube a la hauteur de l'objet
        if (!couvre(S.h, 1) || (S.bas && !couvre(S.bas, -1)) || t0 >= t1) continue;
        C = rect(o[0] + dx * (t0 + t1) / 2, o[2] + dz * (t0 + t1) / 2, hx, hz, L * (t1 - t0) / 2 + .02, G.tube); c = rencontre(C, S); if (c) { c.S = S; c.haut = 1; l.push(c); } } }
    return l;
  }
  const libre = (q, V, quoi) => !contacts(q, V, quoi).length;
  // repousse q hors des solides. pl, pt, pr : facilite a bouger en long, de cote, en rotation
  function repousse(q, V, pl, pt, pr, limite = 1e9, pivot = 1, part = 1) {   // pivot : rotation permise, en rad
    const x0 = q.x, z0 = q.z, c0 = q.cap, t0 = q.tourelle; for (let i = 0; i < 14; i++) { const C = contacts(q, V); if (!C.length) return Math.hypot(q.x - x0, q.z - z0) <= limite; let c = C[0]; for (const e of C) if (e.prof > c.prof) c = e;
      if (c.haut ) { // le tube accroche de cote : il s'efface a la vitesse de la tourelle, sinon il bloquerait le tank derriere un poteau
        const rx = c.px - q.x, rz = c.pz - q.z, J = c.nx * rz - c.nz * rx, m = (c.prof + 2e-4) / J; if (Math.abs(J) > 1.2 && Math.abs(q.tourelle + m - t0) <= G.tourelle * PAS / part) { q.tourelle += m; continue; } }
      const fx = Math.sin(q.cap), fz = Math.cos(q.cap), nf = c.nx * fx + c.nz * fz, nl = c.nx * fz - c.nz * fx, rx = c.px - q.x, rz = c.pz - q.z, J = c.haut ? 0 : c.nx * rz - c.nz * rx, k = borne((.9 - Math.abs(nf)) / .3, 0, 1);   // de front, ni glissade ni rotation : le tank s'arrete
      const wl = pl, wt = pt * k, wr = Math.abs(q.cap - c0) >= pivot ? 0 : pr * k, W = wl * nf * nf + wt * nl * nl + wr * J * J; if (W < 1e-6) return false; const m = (c.prof + 2e-5) / W; q.x += m * (wl * nf * fx + wt * nl * fz); q.z += m * (wl * nf * fz - wt * nl * fx); q.cap = borne(q.cap + m * wr * J, c0 - pivot, c0 + pivot); if (Math.hypot(q.x - x0, q.z - z0) > limite + .5) return false; }
    return !contacts(q, V).length;
  }

  // --- le relief : plan sous les 14 roues, releve pour qu'aucune roue ne s'enfonce de plus de 6 cm
  const sols = [new Float64Array(7), new Float64Array(7)];
  function plan(q) { const C = Math.cos(q.cap), S = Math.sin(q.cap); let m = 0, pf = 0, pl = 0; for (let c = 0; c < 2; c++) { const l = c ? -G.voie : G.voie; for (let i = 0; i < 7; i++) { const f = ROUES[i], h = monde.hauteur(q.x + C * l + S * f, q.z - S * l + C * f); sols[c][i] = h; m += h; pf += (f - FM) * h; pl += l * h; } } m /= 14; pf /= SF; pl /= 14 * G.voie * G.voie; let e = 0; for (let c = 0; c < 2; c++) for (let i = 0; i < 7; i++) e = Math.max(e, sols[c][i] - (m + pf * (ROUES[i] - FM) + pl * (c ? -G.voie : G.voie))); return { y: m - pf * FM + Math.max(0, e - .05), t: Math.atan(pf), r: Math.atan(pl) }; }
  { const p = plan(s); s.y = p.y; s.tang = p.t; s.roul = p.r; }
  const copie = () => ({ ...s, avance: [...s.avance], dz: s.dz.map(l => [...l]) }); let avant = copie(); const POSE = ['x', 'z', 'cap', 'tourelle', 'elev', 'y', 'tang', 'roul', 'ctang', 'croul'], trace = [], murs = {};
  const ACC = v => G.accel * (1 - G.essouffle * borne(v / G.vmax, 0, 1));

  const prevoir = creeEffacement(E, G); let vue = null, haute = false, man = null, essaiMan = 0, degage = 0, dernier = -99, fx = { x: 1e9 }, inverse = null, der = 0, tours = 0, deg = false, L = { k: '', x: 0, z: 0, c: 0, t: 0, n: 0, d: 0 }, fait = 0, cle = '';

  // coince, touche tenue : cherche de combien tourner la tourelle (et, s'il le faut, un petit biais de la caisse) pour que le tank reparte de 50 cm dans le sens demande.
  // Rend la suite de poses, toutes libres, ou null. Appele rarement.
  function cherche(c, V, biais) {
    const pose = (r, t, k) => { const a = s.cap + r * k, m = s.cap + r * k / 2, l = .5 * k * c, e = t * Math.min(1, 2 * k); return { ...s, x: s.x + Math.sin(m) * l + Math.cos(m) * e, z: s.z + Math.cos(m) * l - Math.sin(m) * e, cap: a }; }, K = 10, voies = [];
    for (const r of biais ? [0, .06, -.06, .14, -.14, .26, -.26, .45, -.45] : [0]) for (const t of biais ? [0, .06, -.06, .16, -.16, .3, -.3] : [0]) { let ok = true; for (let k = 1; k <= K && ok; k++) ok = libre(pose(r, t, k / K), V, 1); if (ok) voies.push([Math.abs(r) * 2 + Math.abs(t) * 3, r, t]); } voies.sort((a, b) => a[0] - b[0]);
    for (const [, r, t] of voies.slice(0, 8)) for (const elev of [s.elev, G.elevMax]) { const bon = q => { for (let k = 1; k <= K; k++) { const a = pose(r, t, k / K); a.tourelle = q.tourelle; a.elev = q.elev; if (!libre(a, V, 2)) return false; } return true; }; const vif = [1, 1];
      { let ok = true; for (let e = s.elev; e < elev && ok; e += .03) ok = libre({ ...s, elev: e }, V, 2); if (!ok) continue; }
      for (let j = 0; j <= 90; j++) for (const g of j ? [1, -1] : [1]) { if (!vif[g > 0 ? 0 : 1]) continue; const q = { ...s, tourelle: s.tourelle + g * j * 2 * DEG, elev }; q.elev = Math.max(q.elev, eMin(q)); if (!libre(q, V, 2)) { vif[g > 0 ? 0 : 1] = 0; continue; } if (bon(q)) return { c, r, t, elev: q.elev, tourelle: q.tourelle, k: 0, x: s.x, z: s.z, cap: s.cap }; } }
    return null; }

  // Le canon ne reste jamais retourne : quand un obstacle le separe de la vue, il revient au plus court a travers cet obstacle, sans le toucher, jusqu'a la direction libre la plus proche de la vue.
  // Trois cas, vrais partout, quel que soit l'obstacle : regard devant et canon a plus de 35 degres qui ne revient pas depuis 0,4 s ; ailleurs, plus de 80 degres pendant 1,5 s ; ou tank retenu une demi-seconde par son seul canon.
  function retour(d, gaz) {
    const vit = gaz ? Math.sign(gaz) * Math.max(1.5, Math.abs(s.v)) : s.v, pose = (a, t) => { const c = s.cap + s.w * t / 2, l = vit * t, cap = s.cap + s.w * t; return { ...s, passe: false, x: s.x + Math.sin(c) * l, z: s.z + Math.cos(c) * l, cap, tourelle: a, elev: Math.max(s.elev, eMin({ cap, tourelle: a })) }; };
    const cible = () => { for (let i = 0; i <= 45; i++) for (const g of i ? [1, -1] : [1]) { const a = s.butT + g * i * 2 * DEG, t = Math.abs(tour(a - s.tourelle)) / G.tourelle; if ([0, .25, .5].every(k => { const q = pose(a, t + k); return libre(q, monde.autour(q.x, q.z, 7.2), 2); })) return a; } return null; };
    if (s.butT === undefined || s.coupe || man || s.sort > 0) { s.loin = s.tenu = 0; return; } const e = Math.abs(tour(s.butT - s.tourelle));
    if (s.passe) { if (s.n % 6 === 0) s.vise = cible() ?? s.vise; const r = tour(s.vise - s.tourelle), n = Math.ceil(Math.abs(r) / .05); let ouvert = true; for (let i = 0; i <= n && ouvert; i++) for (const t of [0, .3, .6]) { const q = pose(s.tourelle + r * i / (n || 1), t); if (!libre(q, monde.autour(q.x, q.z, 7.2), 2)) { ouvert = false; break; } } if (ouvert) { s.passe = false; s.loin = s.tenu = 0; s.ecart0 = undefined; vue = null; } return; }
    const recule = (s.ecart0 ?? e) - e < G.tourelle * d * .5, devant = Math.abs(tour(s.butT - s.cap)) < 35 * DEG && Math.abs((s.butV || 0) - s.w) < 30 * DEG; s.ecart0 = e; s.loin = recule && e > (devant ? 35 : 80) * DEG ? (s.loin || 0) + d : Math.max(0, (s.loin || 0) - d); s.tenu = gaz && Math.abs(s.v) < .1 && !s.touche ? (s.tenu || 0) + d : 0;
    if ((s.loin > (devant ? .4 : 1.5) || s.tenu > .5) && s.n % 6 === 0) { const a = cible(); if (a !== null && (s.tenu > .5 || Math.abs(tour(s.butT - a)) < e - 10 * DEG)) { s.passe = true; s.vise = a; } }
  }

  // cmd : { avance -1..1, tourne -1..1 (gauche +), point: [x, y, z] vise ou null, tir }
  function pas(cmd = {}) {
    avant = copie(); s.n++; const d = PAS, gaz = s.coupe ? 0 : borne(cmd.avance || 0, -1, 1), dir = s.coupe ? 0 : borne(cmd.tourne || 0, -1, 1);
    // 1. vitesse : gaz, frein, ou rien
    let but = 0, force = G.relache; const roule = Math.abs(s.v) > .02; if (!roule) s.arret += d; else s.arret = 0;
    if (gaz && roule && Math.sign(gaz) !== Math.sign(s.v)) { but = 0; force = G.frein * Math.max(.35, Math.abs(gaz)); s.sens = Math.sign(s.v); }
    else if (gaz && (roule || s.arret >= G.attente || !s.sens || Math.sign(gaz) === s.sens)) { s.sens = Math.sign(gaz); const vm = (gaz > 0 ? G.vmax : G.varriere) * Math.abs(gaz) * (1 - G.braquage * Math.abs(dir)); but = vm * s.sens; if (Math.abs(s.v) < vm) force = gaz > 0 ? ACC(s.v) : G.accelArriere; }
    const v0 = s.v, ecart = but - s.v, voulu = Math.abs(ecart) < 1e-6 ? 0 : Math.sign(ecart) * force, freine = voulu * s.v < 0; s.a = vers(s.a, voulu, (freine ? G.frein / G.mordant : G.accel / G.montee) * d); if (s.a * ecart < 0) s.a = 0;
    s.v = Math.abs(s.a * d) >= Math.abs(ecart) ? but : s.v + s.a * d; if (s.v === but) s.a = 0;
    // 2. rotation demandee
    const wm = Math.min(G.rotation, G.lateral / Math.max(.01, Math.abs(s.v))), wb = dir * wm, plusVite = wb * s.w >= 0 && Math.abs(wb) > Math.abs(s.w); s.w = vers(s.w, wb, (plusVite ? wm / G.etablie : Math.max(wm, Math.abs(s.w)) / G.arretee) * d); if (Math.abs(s.w) > wm) s.w = Math.sign(s.w) * wm;
    const V = monde.autour(s.x, s.z, 7.2), q0 = { x: s.x, z: s.z, cap: s.cap };
    retour(d, gaz); s.touche = false; if (s.passe) { vue = null; haute = false; }
    // la tourelle regarde ou va le tank et s'efface devant ce que le canon toucherait ; le tank ne ralentit que si elle n'a pas le temps, et ne s'arrete que si aucune direction ne passe
    { const n = Math.sign(gaz) + '/' + Math.sign(dir); if (!s.passe && !s.coupe && s.butT !== undefined && (Math.abs(s.v) > .05 || gaz) && !(s.sort > 0)) { if (G.quand ? G.quand(s) : !vue || n !== cle || s.n % 4 === 0) { s.prevu = s.n; cle = n; fait = 0; const o = { but, freine: but === 0 && gaz !== 0, dir, visT: s.butT, visE: s.butE || 0, suit: Math.sign(s.w) * Math.max(0, Math.min(Math.abs(s.w) * 1.2, (s.butV || 0) * Math.sign(s.w))) }, coque = (x, z, cap) => libre({ ...s, x, z, cap }, E.autour(x, z, 4.2), 1); vue = prevoir(s, { ...o, seul: haute }, coque);
          if (haute && vue.lam >= .7) haute = false; else if (haute || !vue.passe) { const h = prevoir(s, { ...o, visE: G.elevMax, seul: true }, coque); haute = h.passe; if (haute) { if (s.elev < G.elevMax - .02) h.arret = Math.min(h.arret, vue.arret); h.gene = true; h.but ??= s.butT; h.elev = G.elevMax; vue = h; } } } } else { vue = null; haute = false; }
      s.efface = !!vue?.gene; if (vue && (vue.gene || vue.arret < 1e9) && !(s.fixe > .3)) { let l = Infinity; if (vue.lam < 1) l = Math.max(.6, vue.lam * (Math.abs(v0) + 2), Math.abs(v0) - (vue.lam > .6 ? 0 : vue.lam > .4 ? 3 : G.frein) * d); if (vue.arret < 1e9) l = Math.min(l, Math.max(0, (vue.arret - fait - .1) / .3)); l = Math.max(l, Math.abs(v0) - Math.max(10, Math.abs(v0) / .2) * d); if (Math.abs(s.v) > l) { s.v = Math.sign(s.v) * l; s.a = 0; } } }
    // 3. relief et balancement : s'ils poussaient le canon dans un mur, ils attendent
    { const g = [s.y, s.tang, s.roul], o = G.assise, av = 2 / o * s.v, p = plan({ x: s.x + Math.sin(s.cap) * av, z: s.z + Math.cos(s.cap) * av, cap: s.cap + s.w * 2 / o });   // le relief est lu un peu en avance, pour que l'adoucissement ne fasse pas retard
      const suit = (v, b, r) => { const e = v - b, t = (r + o * e) * d, k = Math.exp(-o * d); return [b + (e + t) * k, (r - o * t) * k]; }; [s.y, s.vy] = suit(s.y, p.y, s.vy); [s.tang, s.vt] = suit(s.tang, p.t, s.vt); [s.roul, s.vr] = suit(s.roul, p.r, s.vr);
      if (!libre(s, V, 2)) { const q = { ...s }; if (repousse(q, V, 1, .3, 0, .01)) { s.x = q.x; s.z = q.z; s.tourelle = q.tourelle; s.touche = true; } else { [s.y, s.tang, s.roul] = g; s.vy = s.vt = s.vr = 0; } }
      const am = s.acc || 0, bt = (am * s.v < 0 ? G.tangage[1] : G.tangage[0]) * am, br = G.roulis * s.v * s.w, h = [s.ctang, s.croul]; for (const [k, r, b] of [['ctang', 'vct', bt], ['croul', 'vcr', br]]) { s[r] += (G.ressort ** 2 * (b - s[k]) - 2 * G.amorti * G.ressort * s[r]) * d; s[k] += s[r] * d; }
      if (!libre(s, V, 2)) { [s.ctang, s.croul] = h; s.vct = s.vcr = 0; } }
    if (gaz && Math.sign(gaz) !== der) { if (der) inverse = { x: s.x, z: s.z }; s.serre = 0; der = Math.sign(gaz); tours = 0; deg = false; }   // la ou le joueur a change de sens
    // il a change de sens et n'a pas bouge de 60 cm en 4 s : les petits reliefs au pied des murs et des tas cedent de 8 cm, jusqu'a ce qu'il en soit sorti. Les vrais murs, si
    if (s.foule) { if ((Math.sign(gaz) !== s.foule || Math.hypot(inverse.x - s.x, inverse.z - s.z) > .6) && libre({ ...s, foule: 0 }, V, 1)) s.foule = 0; } else { const pres = gaz && inverse && Math.hypot(inverse.x - s.x, inverse.z - s.z) < .6; s.serre = pres ? (s.serre || 0) + d : 0; if (s.serre > 4 && V.some(o => o.pied && Math.hypot(o.x - s.x, o.z - s.z) < o.r + 4.5)) { s.foule = Math.sign(gaz); s.serre = 0; man = null; s.sort = 0; } }
    // coince : la tourelle se redresse, puis le tank se degage
    if (man && (Math.sign(gaz) !== man.c)) man = null; if (gaz && Math.sign(gaz) !== degage && degage) degage = 0; if (!man && gaz && s.fixe > (s.sort > 0 ? .9 : .4) && s.n >= essaiMan) { essaiMan = s.n + 45; const c = Math.sign(gaz); const o = inverse; if (c * (s.entree || c) < 0 || o && Math.hypot(o.x - s.x, o.z - s.z) < .6) degage = c; man = cherche(c, V, degage === c); if (man) s.sort = 0; }
    if (man) { s.v = Math.sign(gaz) * 1e-3; s.w = s.a = 0; }
    // 4. deplacement, en petits morceaux de 7 cm au plus
    if (s.sort > 0) { s.v = Math.sign(gaz) * 1e-3; s.w = 0; s.a = 0; }   // en train de ressortir : la marche normale attend
    let bute = false; const n = Math.max(1, Math.ceil(Math.abs(s.v) * d / .07)); let faitV = 0, faitW = 0;
    for (let i = 0; i < n; i++) {
      const dl = s.v * d / n, dc = s.w * d / n, c = s.cap + dc / 2, q = { ...s, x: s.x + Math.sin(c) * dl, z: s.z + Math.cos(c) * dl, cap: s.cap + dc }; if (libre(q, V)) { s.x = q.x; s.z = q.z; s.cap = q.cap; s.tourelle = q.tourelle; faitV += dl; faitW += dc; continue; }
      s.touche = bute = true;
      if (dl) { const q = { ...s, x: s.x + Math.sin(s.cap) * dl, z: s.z + Math.cos(s.cap) * dl }; let ok = repousse(q, V, 1, .15, .19, Math.abs(dl) * 1.5 + .002, G.redresse * d / n, 2 * n); if (!ok) { let a = 0, b = 1; for (let k = 0; k < 7; k++) { const m = (a + b) / 2, t = { ...s, x: s.x + Math.sin(s.cap) * dl * m, z: s.z + Math.cos(s.cap) * dl * m }; libre(t, V) ? a = m : b = m; } q.x = s.x + Math.sin(s.cap) * dl * a; q.z = s.z + Math.cos(s.cap) * dl * a; q.cap = s.cap; q.tourelle = s.tourelle; }
        const f = (q.x - s.x) * Math.sin(s.cap) + (q.z - s.z) * Math.cos(s.cap); faitV += f * dl > 0 ? f : 0; if (f * dl <= 0 && Math.abs(f) < .002 || Math.abs(dl) < .003 && Math.abs(f) < .4 * Math.abs(dl)) { q.x = s.x; q.z = s.z; q.cap = s.cap; q.tourelle = s.tourelle; } s.x = q.x; s.z = q.z; s.cap = q.cap; s.tourelle = q.tourelle; }
      if (dc) { const essai = m => { const q = { ...s, cap: s.cap + dc * m }; return repousse(q, V, 1, 1, 0, G.pousse * d / n, 1, 2 * n) ? q : null; }; let q = essai(1), a = 1; if (!q) { a = 0; let b = 1; for (let k = 0; k < 6; k++) { const m = (a + b) / 2, t = essai(m); if (t) { a = m; q = t; } else b = m; } } if (q) { s.x = q.x; s.z = q.z; s.cap = q.cap; s.tourelle = q.tourelle; } faitW += dc * a; }
    }
    if (bute) { // choc de front : arret net ; en biais, le tank perd peu a peu sa vitesse en raclant
      const f = faitV / d; if (Math.abs(f) < Math.abs(s.v) - 1e-6) { const k = f / s.v; if (k < .4) { s.a = 0; s.v = Math.abs(f) < .01 ? 0 : f; } else s.v -= (s.v - f) * .35; } if (Math.abs(faitW) < Math.abs(s.w * d) - 1e-9) s.w = faitW / d; }
    // touches tenues contre un mur : un aller-retour est refuse, le tank attend un peu puis repart en douceur dans l'autre sens ; s'il hesite sur place, il attend de plus en plus
    { const k = Math.sign(gaz) + '/' + Math.sign(dir), dx = s.x - q0.x, dz = s.z - q0.z, dc = s.cap - q0.cap, l = Math.hypot(dx, dz); if (s.touche) dernier = s.n; if (k !== L.k || s.n - dernier > 20 || s.sort > 0) { L.k = k; L.x = L.z = L.c = L.t = L.n = L.d = 0; }
      const rev = dx * L.x + dz * L.z < 0 && l > 1e-5 || dc * L.c < 0 && Math.abs(dc) > 2e-6; if (rev && L.t < .3 * 2 ** L.n && libre({ ...s, ...q0, tourelle: avant.tourelle }, V)) { L.t += d; s.x = q0.x; s.z = q0.z; s.cap = q0.cap; s.tourelle = avant.tourelle; s.v = s.a = s.w = 0; faitV = faitW = 0; }
      else { if (rev) { L.n = L.d < .05 ? Math.min(6, L.n + 1) : 0; L.x = L.z = L.c = L.t = L.d = 0; } L.d += l + Math.abs(dc) * 2; if (l > 1e-6) { L.x = dx / l; L.z = dz / l; } if (Math.abs(dc) > 1e-6) L.c = Math.sign(dc); }
      if (gaz && Math.hypot(s.x - fx.x, s.z - fx.z) < .03 && Math.abs(tour(s.cap - fx.c)) < .03 && Math.sign(gaz) === fx.g) s.fixe = (s.fixe || 0) + d; else { s.fixe = 0; fx = { x: s.x, z: s.z, c: s.cap, g: Math.sign(gaz) }; } }
    fait += Math.abs(faitV);
    if (man) { s.touche = true; const q = { ...s, elev: vers(s.elev, man.elev, G.canon * d), tourelle: s.tourelle + borne(tour(man.tourelle - s.tourelle), -G.tourelle * d, G.tourelle * d) }; q.elev = Math.max(q.elev, eMin(q));
      if (Math.abs(q.elev - man.elev) < .002 && Math.abs(tour(q.tourelle - man.tourelle)) < .002) { man.k = Math.min(1, man.k + (man.va = Math.min(1.2, (man.va || 0) + 3 * d)) * d / .5 / (1 + Math.abs(man.r) * 3 + Math.abs(man.t) * 3)); const a = man.cap + man.r * man.k, m = man.cap + man.r * man.k / 2, l = .5 * man.k * man.c, e = man.t * Math.min(1, 2 * man.k); q.x = man.x + Math.sin(m) * l + Math.cos(m) * e; q.z = man.z + Math.cos(m) * l - Math.sin(m) * e; q.cap = a; }
      if (libre(q, V)) { faitV = Math.hypot(q.x - s.x, q.z - s.z) * man.c; for (const n of ['x', 'z', 'cap', 'tourelle', 'elev']) s[n] = q[n]; if (man.k >= 1) { deg = true; s.v = man.va * .5 / (1 + Math.abs(man.r) * 3 + Math.abs(man.t) * 3) * man.c; man = null; } } else man = null; }
    s.acc = borne((s.v - v0) / d, -9, 9);
    // coince (canon pris entre deux objets) : en marche inverse, le tank ressort par la ou il est entre, au pas
    { const t = trace[trace.length - 1], loin = t ? Math.hypot(s.x - t.x, s.z - t.z) + Math.abs(tour(s.cap - t.cap)) * 2 + Math.abs(tour(s.tourelle - t.tourelle)) : 9; if (!bute || !gaz || Math.abs(faitV) > 1e-4 || Math.abs(s.cap - q0.cap) > 1e-4) s.pris = 0; else s.pris = (s.pris || 0) + d;
      const c = Math.sign(gaz), la = o => o && Math.hypot(o.x - s.x, o.z - s.z) < .15 && Math.abs(tour(o.cap - s.cap)) < .1; if (s.pris > .1) murs[c] = { x: s.x, z: s.z, cap: s.cap };   // ou il a ete arrete, dans chaque sens
      if (s.pris > .4 && !s.sort && !man && s.fixe > .9 && tours < 2 && (inverse && Math.hypot(inverse.x - s.x, inverse.z - s.z) < .3) && (c * s.entree < 0 || degage === c || la(murs[-c]))) { s.sort = 1; s.elan = { x: 0, z: 0, c: 0, k: .05 }; if (deg) tours++; /* deja degage deux fois : il reste ou il est, sans va-et-vient */ s.sens2 = c; delete murs[1]; delete murs[-1]; } if (s.sort && c !== s.sens2) s.sort = 0; if (s.sort < 0 || (s.sort > 0 && !t)) { s.sort = 0; s.entree = c; }
      if (s.sort > 0 && t) { // la pose entiere d'alors etait libre : on y revient par petits pas, ou d'un cran de quelques cm quand le chemin droit entre les deux accroche
        const duree = Math.max(Math.hypot(s.x - t.x, s.z - t.z), Math.abs(tour(s.cap - t.cap)) / (25 * DEG), Math.abs(tour(s.tourelle - t.tourelle)) / G.tourelle, Math.abs(s.elev - t.elev) / G.canon, 1e-6), va = k => { const q = { ...s }; for (const n of POSE) q[n] = s[n] + (/cap|tourelle/.test(n) ? tour(t[n] - s[n]) : t[n] - s[n]) * k; return q; };
        // quand le chemin memorise fait demi-tour, le tank repart en douceur, sans a-coup d'une image
        const es = s.elan || (s.elan = { x: 0, z: 0, c: 0, k: 1 }); if ((t.x - s.x) * es.x + (t.z - s.z) * es.z < 0 || tour(t.cap - s.cap) * es.c < 0) es.k = .05; es.k = Math.min(1, es.k + 3 * d); const pas = d * es.k;
        s.cran = (s.cran || 0) + d; let q = va(Math.min(1, pas / duree)), fini = pas >= duree; if (!libre(q, V)) { q = null; if (s.cran >= duree) { if (t.via?.length && Math.abs(tour(s.tourelle - t.tourelle)) > .1) { trace.push(...t.via); t.via = null; s.cran = 0; fini = false; } else { q = va(1); fini = true; } } } if (q && libre(q, V)) { s.touche = true; { const x = q.x - s.x, z = q.z - s.z; if (Math.hypot(x, z) > 1e-6) { es.x = x; es.z = z; } const c = tour(q.cap - s.cap); if (Math.abs(c) > 1e-5) es.c = c; } s.sort -= Math.hypot(q.x - s.x, q.z - s.z) + 1e-4; for (const n of POSE) s[n] = q[n]; s.vy = s.vt = s.vr = s.vct = s.vcr = 0; s.butT = undefined; s.cran = 0; } if (fini) trace.pop(); }
      else if (loin > .06 && !s.passe) { // la tourelle seule a tourne : on ne garde que le depart et l'arrivee, si le balayage direct entre les deux est libre ; sinon ces poses chassent le vrai chemin de la memoire
        let m = trace.length; while (m && Math.hypot(trace[m - 1].x - s.x, trace[m - 1].z - s.z) < .03 && Math.abs(tour(trace[m - 1].cap - s.cap)) < .015) m--;
        const direct = u => { const e = tour(s.tourelle - u.tourelle), n = Math.ceil(Math.abs(e) / .04); for (let i = 1; i < n; i++) { const q = { ...s }; for (const k of POSE) q[k] = u[k] + (/cap|tourelle/.test(k) ? tour(s[k] - u[k]) : s[k] - u[k]) * i / n; if (!libre(q, V)) return false; } return true; };
        for (const saut = Math.max(1, Math.ceil((trace.length - 1 - m) / 5)); m < trace.length - 1; m += saut) if (direct(trace[m])) { const u = trace[m]; u.via = [...(u.via || []), ...trace.slice(m + 1).flatMap(o => [o, ...(o.via || [])])].slice(-60); trace.length = m + 1; break; }   // les poses otees restent notees, au cas ou le raccourci accrocherait
        trace.push(Object.fromEntries(POSE.map(n => [n, s[n]]))); if (trace.length > 80) trace.shift(); }
      if (Math.abs(faitV) > .005 && !(s.sort > 0)) s.entree = Math.sign(s.v); }
    // 5. chenilles : le chemin vraiment fait au sol, chaque cote pour lui
    { const c = (s.cap + q0.cap) / 2, f = (s.x - q0.x) * Math.sin(c) + (s.z - q0.z) * Math.cos(c), r = (s.cap - q0.cap) * G.voie; s.avance[0] += f - r; s.avance[1] += f + r; s.derive = ((s.x - q0.x) * Math.cos(c) - (s.z - q0.z) * Math.sin(c)) / d; }
    { const tt = Math.tan(s.tang), tr = Math.tan(s.roul); plan(s); for (let c = 0; c < 2; c++) for (let i = 0; i < 7; i++) s.dz[c][i] = vers(s.dz[c][i], borne(sols[c][i] - (s.y + tt * ROUES[i] + tr * (c ? -G.voie : G.voie)), -.03, .06), .012); }
    // 6. tourelle et canon : vers le point vise, a leur vitesse, sans entrer dans un mur
    s.canonBloque = false; if (cmd.point && !s.coupe) {
      const B = base(s, true), P = [cmd.point[0] - s.x, cmd.point[1] - s.y, cmd.point[2] - s.z], l = B[0][0] * P[0] + B[0][1] * P[1] + B[0][2] * P[2], y = B[1][0] * P[0] + B[1][1] * P[1] + B[1][2] * P[2], f = B[2][0] * P[0] + B[2][1] * P[1] + B[2][2] * P[2], r = Math.hypot(l, f); if (r > .5) { const t1 = s.cap + Math.atan2(l, f); s.butV = (s.butV || 0) + (borne(s.butT === undefined ? 0 : tour(t1 - s.butT) / d, -1.5, 1.5) - (s.butV || 0)) * Math.min(1, d * 4); s.butT = t1; s.butE = Math.atan2(y - 1.9, Math.max(1.5, r - 1.02)); } }
    if (s.butT !== undefined && !s.coupe && !man && !(s.sort > 0)) { const e = tour((s.passe ? s.vise : s.efface ? vue.but : s.butT) - s.tourelle), dt = borne(e, -G.tourelle * d, G.tourelle * d), a = s.tourelle - s.cap, sg = Math.sign(e); let bas = -90; for (const k of [0, 4, 8]) bas = Math.max(bas, elevMin((a + dt) / DEG + k * sg)); const de = borne(borne(s.efface && vue.elev || s.butE, bas * DEG, G.elevMax) - s.elev, -G.canon * d, G.canon * d);
      const essai = (kt, ke) => { const q = { ...s, tourelle: s.tourelle + dt * kt, elev: s.elev + de * ke }; q.elev = borne(Math.max(q.elev, eMin(q)), -Math.PI, G.elevMax); return q.elev - s.elev <= G.canon * d + 1e-9 && libre(q, V, 2) ? q : null; };
      let q = essai(1, 1); if (!q) { if (Math.abs(e) > .003) s.canonBloque = true; let k = 0; for (const m of [.5, .25, .125]) if (essai(k + m, 1)) k += m; q = (k && essai(k, 1)) || essai(1, 0) || essai(0, 1); } if (q) { s.tourelle = q.tourelle; s.elev = q.elev; } }
    { const m = eMin(s); if (s.elev < m) s.elev = Math.min(m, G.elevMax); }
    // 7. tir : recul du tube et leger coup sur la caisse
    if (cmd.tir && !s.coupe && (s.n * d - s.tir) >= G.recharge - 1e-9) { s.tir = s.n * d; const a = s.tourelle - s.cap; s.vct += .05 * Math.cos(a); s.vcr += .035 * Math.sin(a); }
    { const t = s.n * d - s.tir; s.recul = t < 0 || t > 1.1 ? 0 : t < .07 ? t / .07 : (k => k * k * (3 - 2 * k))(1 - (t - .07) / 1.03); s.charge = Math.min(1, t / G.recharge); }
    return s;
  }
  // position dessinee, entre l'avant-dernier et le dernier pas ; k de 0 a 1
  const NOMS = ['x', 'z', 'cap', 'y', 'tang', 'roul', 'ctang', 'croul', 'tourelle', 'elev', 'recul', 'v', 'w'];
  function entre(k) { const o = { ...s, avance: [0, 1].map(i => avant.avance[i] + (s.avance[i] - avant.avance[i]) * k), dz: s.dz.map((l, c) => l.map((v, i) => avant.dz[c][i] + (v - avant.dz[c][i]) * k)) }; for (const n of NOMS) o[n] = avant[n] + (s[n] - avant[n]) * k; return o; }
  const place = (x, z, cap) => { Object.assign(s, { x, z, cap, v: 0, w: 0, a: 0, acc: 0, vy: 0, vt: 0, vr: 0, ctang: 0, croul: 0, vct: 0, vcr: 0, tourelle: cap, elev: 0, sens: 0, arret: 1, recul: 0, tir: -99, butT: undefined, butV: 0, elan: undefined, passe: false, foule: 0, serre: 0, loin: 0, tenu: 0, vise: undefined, ecart0: undefined, sort: 0, pris: 0, entree: 0 }); trace.length = 0; vue = man = null; haute = false; degage = essaiMan = 0; inverse = null; der = tours = 0; deg = false; delete murs[1]; delete murs[-1]; const p = plan(s); s.y = p.y; s.tang = p.t; s.roul = p.r; avant = copie(); };
  return { etat: s, voir: q => contacts(q, monde.autour(q.x, q.z, 7.2)), pas, entre, place, contacts: () => contacts(s, monde.autour(s.x, s.z, 7.2)), libre: q => libre({ ...s, ...q }, monde.autour(q.x ?? s.x, q.z ?? s.z, 7.2)), plan, sols, reglages: G };
}

// Horloge a pas fixe : cadence(dt) dit combien de pas faire, 5 au plus par image ; le temps en trop est oublie (page en pause).
export function creeHorloge() { let reste = 0; return { avance(dt) { reste += Math.max(0, dt); let n = Math.floor(reste / PAS + 1e-6); reste = Math.max(0, reste - n * PAS); if (n > 5) { n = 5; reste = 0; } return n; }, get part() { return Math.min(1, reste / PAS); } }; }
