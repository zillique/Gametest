// La tourelle s'efface d'elle-meme : on regarde le chemin que va faire le tank, on marque a chaque endroit les directions ou le canon toucherait quelque chose,
// puis on cherche la suite de directions la plus proche du point vise que la tourelle peut suivre a sa vitesse. Sans image, sans hasard.
const DEG = Math.PI / 180, N = 180, CASE = 2 * DEG, PI = Math.PI, GROS = 1e6, borne = (v, a, b) => v < a ? a : v > b ? b : v, tour = a => Math.atan2(Math.sin(a), Math.cos(a));
const BOUCHE = 6.24, ARR = 2.85, LARG = 1.3, COIN = Math.hypot(ARR, LARG), DUR = .06, MOU = .35, RANGS = 40;

export function creeEffacement(monde, G) {
  const carte = Array.from({ length: RANGS + 1 }, () => new Uint8Array(N)), V = Array.from({ length: RANGS + 2 }, () => new Float64Array(N)), vers = Array.from({ length: RANGS + 1 }, () => new Int16Array(N)), A = new Float64Array(N), B = new Float64Array(N), src = new Int16Array(N), src2 = new Int16Array(N);
  let t0 = 0; const marque = (l, a, b, v) => { a = Math.ceil((a - t0) / CASE); b = Math.floor((b - t0) / CASE); if (b - a >= N) { a = 0; b = N - 1; } for (let i = a; i <= b; i++) { const k = ((i % N) + N) % N; if (l[k] < v) l[k] = v; } };
  const EL = [0, 0];
  const haut = (S, d0, d1, y, m) => { let lo = 1e9, hi = -1e9; for (const e of EL) for (const d of [d0, d1]) { const h = y + 1.9 + (Math.max(d, 1.02) - 1.02) * e; if (h < lo) lo = h; if (h > hi) hi = h; } return lo - G.tube - m < S.h && hi + G.tube + m > (S.bas || -9); };
  // arriere de la tourelle, pour un point a la distance d dans la direction a
  const arriere = (l, a, d, m, v) => { if (d >= COIN + m || d < .3) return; const lo = d > ARR + m ? Math.acos((ARR + m) / d) : 0, hi = Math.asin(Math.min(1, (LARG + m) / d)); if (hi < lo) return; marque(l, a + PI + lo, a + PI + hi, v); marque(l, a + PI - hi, a + PI - lo, v); };
  const CX = new Float64Array(4), CZ = new Float64Array(4), I4 = [1, 1, -1, -1], J4 = [1, -1, -1, 1];
  function rang(l, x, z, y, objets) { l.fill(0);
    for (const { S, tube, dos } of objets) { const dx = S.x - x, dz = S.z - z, d2 = dx * dx + dz * dz, lim = S.r + BOUCHE + MOU + .3; if (d2 > lim * lim) continue; const dist = Math.sqrt(d2), pres = dos && dist < S.r + COIN + MOU; if (!tube && !pres) continue;
      if (S.type === 'disque') for (let p = 0; p < 2; p++) { const m0 = p ? DUR : MOU, v = p + 1, m = m0 + G.tube, L = BOUCHE + m0, R = S.r + m, a = Math.atan2(dx, dz); if (tube && dist - R < L && haut(S, dist - R, Math.min(L, dist + R), y, p ? .12 : .2)) { const h = dist <= R ? PI : Math.sqrt(dist * dist - R * R) <= L ? Math.asin(R / dist) : Math.acos(borne((L * L + dist * dist - R * R) / (2 * L * dist), -1, 1)); marque(l, a - h, a + h, v); }
        if (pres) for (let i = 0; i < 12; i++) { const q = i / 12 * 2 * PI, X = dx + Math.sin(q) * S.r, Z = dz + Math.cos(q) * S.r; arriere(l, Math.atan2(X, Z), Math.sqrt(X * X + Z * Z), m0, v); } }
      else { const nu = -(dx * S.ux + dz * S.uz), nv = -(dz * S.ux - dx * S.uz), hx = Math.max(0, Math.abs(nu) - S.a), hz = Math.max(0, Math.abs(nv) - S.b), proche = Math.sqrt(hx * hx + hz * hz); if (proche > BOUCHE + MOU + G.tube) continue;
        for (let p = 0; p < 2; p++) { const m0 = p ? DUR : MOU, v = p + 1, m = m0 + G.tube, L = BOUCHE + m0, a = S.a + m, b = S.b + m; if (proche > L + m) break; for (let i = 0; i < 4; i++) { CX[i] = dx + S.ux * a * I4[i] - S.uz * b * J4[i]; CZ[i] = dz + S.uz * a * I4[i] + S.ux * b * J4[i]; }
          for (let i = 0; i < 4; i++) { const px = CX[i], pz = CZ[i], ex = CX[(i + 1) & 3] - px, ez = CZ[(i + 1) & 3] - pz; const A2 = ex * ex + ez * ez, B2 = px * ex + pz * ez, D = B2 * B2 - A2 * (px * px + pz * pz - L * L); if (D <= 0) continue; const r = Math.sqrt(D), u0 = Math.max(0, (-B2 - r) / A2), u1 = Math.min(1, (-B2 + r) / A2); if (u0 >= u1) continue;
            const Px = px + ex * u0, Pz = pz + ez * u0, Qx = px + ex * u1, Qz = pz + ez * u1, um = borne(-B2 / A2, u0, u1), Kx = px + ex * um, Kz = pz + ez * um, d0 = Math.sqrt(Kx * Kx + Kz * Kz);
            if (tube && haut(S, d0, Math.sqrt(Math.max(Px * Px + Pz * Pz, Qx * Qx + Qz * Qz)), y, p ? .12 : .2)) { const a0 = Math.atan2(Px, Pz), w = Math.atan2(Px * Qz * -1 + Pz * Qx, Px * Qx + Pz * Qz); marque(l, a0 + Math.min(0, w), a0 + Math.max(0, w), v); }
            if (pres && d0 < COIN + m0 + m) { const n = Math.min(24, Math.ceil(Math.sqrt(A2) * (u1 - u0) / .3)); for (let k = 0; k <= n; k++) { const u = u0 + (u1 - u0) * k / n, X = px + ex * u, Z = pz + ez * u; arriere(l, Math.atan2(X, Z), Math.sqrt(X * X + Z * Z) + G.tube, m0, v); } } } } } } }
  // une etape : tourner d'au plus n cases sans traverser une case interdite, au moindre cout
  function tourne(l, W, n) { for (let j = 0; j < N; j++) { A[j] = l[j] === 2 ? Infinity : W[j]; src[j] = j; } const maxi = Math.min(n, N); if (n >= N) { for (let t = 0; t < 2; t++) { for (let j = 0; j < 2 * N; j++) { const k = j % N, p = (k + N - 1) % N; if (l[k] !== 2 && A[p] + .02 < A[k]) { A[k] = A[p] + .02; src[k] = src[p]; } } for (let j = 2 * N; j-- > 0;) { const k = j % N, p = (k + 1) % N; if (l[k] !== 2 && A[p] + .02 < A[k]) { A[k] = A[p] + .02; src[k] = src[p]; } } } return; }
    for (let i = 0; i < maxi; i++) { let ch = false; B.set(A); src2.set(src); for (let k = 0; k < N; k++) { if (l[k] === 2) continue; const p = k ? k - 1 : N - 1, q = k < N - 1 ? k + 1 : 0; if (B[p] + .02 < A[k]) { A[k] = B[p] + .02; src[k] = src2[p]; ch = true; } if (B[q] + .02 < A[k]) { A[k] = B[q] + .02; src[k] = src2[q]; ch = true; } } if (!ch) break; } }
  const dist = new Float64Array(RANGS + 2), temps = new Float64Array(RANGS + 2), dev = new Float64Array(N);

  // s : etat ; but : vitesse visee (signee) ; dir : virage demande ; visT, visE : direction et hauteur voulues ; coque(x, z, cap) : la caisse y passe-t-elle ?
  return function prevoir(s, { but, freine, dir, visT, visE, seul }, coque) {
    const va = Math.abs(s.v), sens = Math.sign(Math.abs(s.v) > .05 ? s.v : but) || 1, vm = Math.sign(but) === sens ? Math.abs(but) : 0; let long = vm > 0 ? borne(Math.max(va, Math.min(vm, va + 2)) * 2.4 + 1, 4.5, 15) : va * va / (2 * (freine ? G.frein : G.relache)) + .3; const pas = Math.max(.38, long / RANGS), K = Math.max(1, Math.min(RANGS, Math.ceil(long / pas)));
    t0 = s.tourelle; EL[1] = Math.tan(borne(visE, -8 * DEG, G.elevMax)); EL[0] = seul ? EL[1] : Math.tan(s.elev);   // seul : comme si le canon etait deja a cette hauteur
    let x = s.x, z = s.z, cap = s.cap, v = Math.max(va, .4), w = s.w, n = 0; dist[0] = temps[0] = 0;
    const objets = monde.autour(x + Math.sin(cap) * sens * long / 2, z + Math.cos(cap) * sens * long / 2, long / 2 + BOUCHE + MOU).map(S => ({ S, tube: haut(S, 1, BOUCHE, s.y, MOU), dos: S.h > s.y + 1.5 && !(S.bas > s.y + 2.8) })).filter(o => o.tube || o.dos);
    for (let k = 0; ; k++) { rang(carte[k], x, z, s.y, objets); n = k; if (k >= K) break; const d = pas / v; dist[k + 1] = dist[k] + pas; temps[k + 1] = temps[k] + d; w += borne(dir * Math.min(G.rotation, G.lateral / v) - w, -2.4 * d, 2.4 * d); const c = cap + w * d / 2; x += Math.sin(c) * sens * pas; z += Math.cos(c) * sens * pas; cap += w * d; v = vm > v ? Math.min(vm, v + 2.8 * d) : Math.max(vm, .4, v - (freine ? G.frein : G.relache) * d); if (!coque(x, z, cap)) break; }
    for (let j = 0; j < N; j++) dev[j] = Math.abs(tour(t0 + j * CASE - visT)) / DEG;
    if (carte[0][0] === 2) { const l = carte[0], va2 = g => { let i = 1; while (i < 20 && l[(g * i + N) % N] === 2) i++; return i; }, a = va2(1), b = va2(-1); for (let i = 0; i < 20; i++) { if (i < a && (a <= b || i < 3)) l[i] = Math.min(l[i], 1); if (i < b && (b <= a || i < 3)) l[(N - i) % N] = Math.min(l[(N - i) % N], 1); } }   // deja tout pres : le depart est permis, du cote ou la sortie est la plus proche
    // la visee normale, a pleine vitesse, toucherait-elle quelque chose en chemin ? sinon rien a changer
    let gene = false; { let q = t0; for (let k = 0; k <= n && !gene; k++) { const c = a => (Math.round(tour(a - t0) / CASE) + N) % N; if (carte[k][c(q)]) gene = true; if (k < n) { const m = (temps[k + 1] - temps[k]) * G.tourelle; q += borne(tour(visT - q), -m, m); if (carte[k][c(q)]) gene = true; } } } if (!gene) return { gene, passe: true, lam: 1, arret: Infinity, choc: Infinity };
    const vitesse = .9 * G.tourelle / CASE; let r = null;
    for (const lam of [1, .7, .45, .25, 0]) { // de plus en plus lent, puis a l'arret le temps qu'il faut
      for (let j = 0; j < N; j++) V[n][j] = dev[j] * 3;
      for (let k = n; k-- > 0;) { const W = V[k + 1], l = carte[k], ls = carte[k + 1], cases = lam ? Math.floor(vitesse * temps[k + 1] / lam) - Math.floor(vitesse * temps[k] / lam) : N, X = V[k]; for (let j = 0; j < N; j++) X[j] = ls[j] === 2 ? GROS * (n - k) : W[j]; tourne(l, X, cases); for (let j = 0; j < N; j++) { X[j] = A[j] + dev[j] * .4 * pas + (l[j] === 1 ? 25 * pas : 0); if (A[j] === Infinity) X[j] = GROS * (n - k + 1); vers[k][j] = src[j]; } }
      const libre = V[0][0] < GROS; if (!libre && lam) continue;
      // suite de directions
      const suite = []; let j = 0, choc = Infinity, attend = Infinity; for (let k = 0; k < n; k++) { const q = vers[k][j]; suite.push(t0 + (q > N / 2 ? q - N : q) * CASE); j = q; if (carte[k + 1][j] === 2) { choc = dist[k]; break; } } if (!suite.length) suite.push(t0);
      let but2 = suite[0], tot = 0; if (lam < 1) { const l = carte[0], g = Math.sign(tour((suite.find(a => Math.abs(tour(a - t0)) > .01) ?? t0) - t0)); let c = 0; for (const a of suite) { const e = Math.round(tour(a - t0) / CASE) * g; if (e < c) break; while (c < e && l[((c + 1) * g + N) % N] !== 2) c++; if (c < e) break; } but2 = t0 + c * g * CASE; }   // pas le temps : elle part tout de suite, sans attendre le dernier moment
      if (!lam) for (let k = 0; k < suite.length; k++) { tot += Math.abs(tour(suite[k] - (k ? suite[k - 1] : t0))); if (tot > .02 && tot / G.tourelle > dist[k] / Math.max(va, .5)) { attend = dist[k]; break; } }
      r = { gene, but: but2, lam: lam || .25, arret: Math.min(choc, attend), choc, passe: libre }; break; }
    return r; };
}
