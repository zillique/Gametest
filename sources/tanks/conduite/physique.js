// Mouvement du tank, sans aucune image : utilisable dans la page, en ligne de commande, et pour plusieurs tanks a la fois.
// Avant = +z, cap = atan2(dx, dz), gauche = cap qui augmente. Tout avance par pas fixes de 1/60 s.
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

  // --- contacts d'une position : caisse, arriere de la tourelle, tube a sa vraie hauteur
  function contacts(q, voisins, quoi = 3) {
    const l = [], ux = Math.sin(q.cap), uz = Math.cos(q.cap); let H, T, C;
    if (quoi & 1) { H = rect(q.x, q.z, ux, uz, G.long, G.large); for (const S of voisins) { if (S.bas) continue; const c = rencontre(H, S); if (c) { c.S = S; l.push(c); } } }
    if (quoi & 2) { const tx = Math.sin(q.tourelle), tz = Math.cos(q.tourelle); T = rect(q.x - tx * 1.75, q.z - tz * 1.75, tx, tz, 1.1, 1.3); const { o, b } = axeCanon(q), dx = b[0] - o[0], dz = b[2] - o[2], L = Math.hypot(dx, dz), hx = dx / L, hz = dz / L, bas = q.y - .05;
      for (const S of voisins) { let c = S.h > bas + 1.6 && !(S.bas > bas + 2.75) ? rencontre(T, S) : null; if (c) { c.S = S; c.haut = 1; l.push(c); }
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
    s.touche = false;
    // 3. relief et balancement : s'ils poussaient le canon dans un mur, ils attendent
    { const g = [s.y, s.tang, s.roul], o = G.assise, av = 2 / o * s.v, p = plan({ x: s.x + Math.sin(s.cap) * av, z: s.z + Math.cos(s.cap) * av, cap: s.cap + s.w * 2 / o });   // le relief est lu un peu en avance, pour que l'adoucissement ne fasse pas retard
      const suit = (v, b, r) => { const e = v - b, t = (r + o * e) * d, k = Math.exp(-o * d); return [b + (e + t) * k, (r - o * t) * k]; }; [s.y, s.vy] = suit(s.y, p.y, s.vy); [s.tang, s.vt] = suit(s.tang, p.t, s.vt); [s.roul, s.vr] = suit(s.roul, p.r, s.vr);
      if (!libre(s, V, 2)) { const q = { ...s }; if (repousse(q, V, 1, .3, 0, .01)) { s.x = q.x; s.z = q.z; s.tourelle = q.tourelle; s.touche = true; } else { [s.y, s.tang, s.roul] = g; s.vy = s.vt = s.vr = 0; } }
      const am = s.acc || 0, bt = (am * s.v < 0 ? G.tangage[1] : G.tangage[0]) * am, br = G.roulis * s.v * s.w, h = [s.ctang, s.croul]; for (const [k, r, b] of [['ctang', 'vct', bt], ['croul', 'vcr', br]]) { s[r] += (G.ressort ** 2 * (b - s[k]) - 2 * G.amorti * G.ressort * s[r]) * d; s[k] += s[r] * d; }
      if (!libre(s, V, 2)) { [s.ctang, s.croul] = h; s.vct = s.vcr = 0; } }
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
    s.acc = borne((s.v - v0) / d, -9, 9);
    // coince (canon pris entre deux objets) : en marche inverse, le tank ressort par la ou il est entre, au pas
    { const t = trace[trace.length - 1], loin = t ? Math.hypot(s.x - t.x, s.z - t.z) + Math.abs(tour(s.cap - t.cap)) * 2 + Math.abs(tour(s.tourelle - t.tourelle)) : 9; if (!bute || !gaz || Math.abs(faitV) > 1e-4 || Math.abs(s.cap - q0.cap) > 1e-4) s.pris = 0; else s.pris = (s.pris || 0) + d;
      const c = Math.sign(gaz), la = o => o && Math.hypot(o.x - s.x, o.z - s.z) < .15 && Math.abs(tour(o.cap - s.cap)) < .1; if (s.pris > .1) murs[c] = { x: s.x, z: s.z, cap: s.cap };   // ou il a ete arrete, dans chaque sens
      if (s.pris > .4 && !s.sort && (c * s.entree < 0 || la(murs[-c]))) { s.sort = 1; s.sens2 = c; delete murs[1]; delete murs[-1]; } if (s.sort && c !== s.sens2) s.sort = 0; if (s.sort < 0 || (s.sort > 0 && !t)) { s.sort = 0; s.entree = c; }
      if (s.sort > 0 && t) { // la pose entiere d'alors etait libre : on y revient par petits pas, ou d'un cran de quelques cm quand le chemin droit entre les deux accroche
        const duree = Math.max(Math.hypot(s.x - t.x, s.z - t.z), Math.abs(tour(s.cap - t.cap)) / (25 * DEG), Math.abs(tour(s.tourelle - t.tourelle)) / G.tourelle, Math.abs(s.elev - t.elev) / G.canon, 1e-6), va = k => { const q = { ...s }; for (const n of POSE) q[n] = s[n] + (/cap|tourelle/.test(n) ? tour(t[n] - s[n]) : t[n] - s[n]) * k; return q; };
        s.cran = (s.cran || 0) + d; let q = va(Math.min(1, d / duree)), fini = d >= duree; if (!libre(q, V)) { q = null; if (s.cran >= duree) { q = va(1); fini = true; } } if (q && libre(q, V)) { s.touche = true; s.sort -= Math.hypot(q.x - s.x, q.z - s.z) + 1e-4; for (const n of POSE) s[n] = q[n]; s.vy = s.vt = s.vr = s.vct = s.vcr = 0; s.butT = undefined; s.cran = 0; } if (fini) trace.pop(); }
      else if (loin > .06) { trace.push(Object.fromEntries(POSE.map(n => [n, s[n]]))); if (trace.length > 80) trace.shift(); }
      if (Math.abs(faitV) > .005 && !(s.sort > 0)) s.entree = Math.sign(s.v); }
    // 5. chenilles : le chemin vraiment fait au sol, chaque cote pour lui
    { const c = (s.cap + q0.cap) / 2, f = (s.x - q0.x) * Math.sin(c) + (s.z - q0.z) * Math.cos(c), r = (s.cap - q0.cap) * G.voie; s.avance[0] += f - r; s.avance[1] += f + r; s.derive = ((s.x - q0.x) * Math.cos(c) - (s.z - q0.z) * Math.sin(c)) / d; }
    { const tt = Math.tan(s.tang), tr = Math.tan(s.roul); plan(s); for (let c = 0; c < 2; c++) for (let i = 0; i < 7; i++) s.dz[c][i] = vers(s.dz[c][i], borne(sols[c][i] - (s.y + tt * ROUES[i] + tr * (c ? -G.voie : G.voie)), -.03, .06), .012); }
    // 6. tourelle et canon : vers le point vise, a leur vitesse, sans entrer dans un mur
    s.canonBloque = false; if (cmd.point && !s.coupe) {
      const B = base(s, true), P = [cmd.point[0] - s.x, cmd.point[1] - s.y, cmd.point[2] - s.z], l = B[0][0] * P[0] + B[0][1] * P[1] + B[0][2] * P[2], y = B[1][0] * P[0] + B[1][1] * P[1] + B[1][2] * P[2], f = B[2][0] * P[0] + B[2][1] * P[1] + B[2][2] * P[2], r = Math.hypot(l, f); if (r > .5) { s.butT = s.cap + Math.atan2(l, f); s.butE = Math.atan2(y - 1.9, Math.max(1.5, r - 1.02)); } }
    if (s.butT !== undefined && !s.coupe) { const e = tour(s.butT - s.tourelle), dt = borne(e, -G.tourelle * d, G.tourelle * d), a = s.tourelle - s.cap, sg = Math.sign(e); let bas = -90; for (const k of [0, 4, 8]) bas = Math.max(bas, elevMin((a + dt) / DEG + k * sg)); const de = borne(borne(s.butE, bas * DEG, G.elevMax) - s.elev, -G.canon * d, G.canon * d);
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
  const place = (x, z, cap) => { Object.assign(s, { x, z, cap, v: 0, w: 0, a: 0, acc: 0, vy: 0, vt: 0, vr: 0, ctang: 0, croul: 0, vct: 0, vcr: 0, tourelle: cap, elev: 0, sens: 0, arret: 1, recul: 0, tir: -99, butT: undefined, sort: 0, pris: 0, entree: 0 }); trace.length = 0; delete murs[1]; delete murs[-1]; const p = plan(s); s.y = p.y; s.tang = p.t; s.roul = p.r; avant = copie(); };
  return { etat: s, voir: q => contacts(q, monde.autour(q.x, q.z, 7.2)), pas, entre, place, contacts: () => contacts(s, monde.autour(s.x, s.z, 7.2)), libre: q => libre({ ...s, ...q }, monde.autour(q.x ?? s.x, q.z ?? s.z, 7.2)), plan, sols, reglages: G };
}

// Horloge a pas fixe : cadence(dt) dit combien de pas faire, 5 au plus par image ; le temps en trop est oublie (page en pause).
export function creeHorloge() { let reste = 0; return { avance(dt) { reste += Math.max(0, dt); let n = Math.floor(reste / PAS + 1e-6); reste = Math.max(0, reste - n * PAS); if (n > 5) { n = 5; reste = 0; } return n; }, get part() { return Math.min(1, reste / PAS); } }; }
