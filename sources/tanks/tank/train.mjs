// Calcul du train de roulement, sans dessin : tout dans le plan (f vers l'avant, z vers le haut).
// La chenille part sous la roue avant, recule au sol, remonte sur le barbotin, revient par le haut. Longueur constante : la poulie se tend.
export const NB_ROUES = 7;
export function cercles(R, dz, tension) {
  const rd = R.pas * R.dents / (2 * Math.PI), e = R.ep_int;
  return [...R.roues.map(([f, z], i) => ({ n: 'roue' + i, f, z: z + (dz[i] || 0), r: R.rr + e })), { n: 'barbotin', f: R.barbotin[0], z: R.barbotin[1], r: rd },
    ...R.rouleaux.map(([f, z]) => ({ n: 'rouleau', f, z, r: R.rt + e })).reverse(), { n: 'poulie', f: R.poulie[0] + tension, z: R.poulie[1], r: Math.hypot(R.rp + e, R.pas / 2) }];
}
function trace(C) { // points [f, z, longueur] ; note l'entree sur le barbotin
  const N = C.length, tg = C.map((a, i) => { const b = C[(i + 1) % N], dx = b.f - a.f, dz = b.z - a.z, L = Math.hypot(dx, dz), k = (a.r - b.r) / L, q = Math.sqrt(1 - k * k), u = [dx / L, dz / L]; return [u[0] * k - u[1] * q, u[1] * k + u[0] * q]; });
  const P = []; let s = 0, barb; const pose = (f, z) => { if (P.length) { const p = P.at(-1), d = Math.hypot(f - p[0], z - p[1]); if (d < 1e-7) return; s += d; } P.push([f, z, s]); };
  C.forEach((c, i) => {
    const a = tg[(i + N - 1) % N], b = tg[i], t0 = Math.atan2(a[1], a[0]); let d = t0 - Math.atan2(b[1], b[0]); while (d < -.8) d += 2 * Math.PI; while (d > 2 * Math.PI - .8) d -= 2 * Math.PI;
    if (d <= 0) { const m = [a[0] + b[0], a[1] + b[1]], q = Math.hypot(...m); pose(c.f + c.r * m[0] / q, c.z + c.r * m[1] / q); }
    else { const n = Math.max(1, Math.ceil(d / .035)), corr = d / n / 2 / Math.sin(d / n / 2); for (let k = 0; k <= n; k++) { const t = t0 - d * k / n; pose(c.f + c.r * Math.cos(t), c.z + c.r * Math.sin(t)); if (!k && c.n === 'barbotin') barb = { s, t: t0 }; } }
    const e = C[(i + 1) % N], h = c.n[0] === 'r' && c.n[3] === 'e' && c.n.length === 5 ? 0 : (c.n === 'rouleau' || c.n === 'barbotin') ? .016 : 0; // leger creux entre les rouleaux
    if (h) { const p = P.at(-1), x = e.f + e.r * b[0], y = e.z + e.r * b[1]; for (let k = 1; k < 8; k++) { const t = k / 8; pose(p[0] + (x - p[0]) * t, p[1] + (y - p[1]) * t - 4 * h * t * (1 - t)); } }
  });
  const p = P[0]; s += Math.hypot(P.at(-1)[0] - p[0], P.at(-1)[1] - p[1]); P.push([p[0], p[1], s]); return { P, L: s, barb };
}
// Un maillon est droit : entre ses deux axes il coupe un peu l'arrondi d'une roue. On pousse alors l'axe le plus haut vers l'exterieur, jusqu'a ce que le maillon touche sans entrer.
function ecarte(R, dz, tension, A, pas) {
  const N = A.length, C = cercles(R, dz, tension).filter(c => c.n !== 'barbotin').map(c => c.n === 'poulie' ? { ...c, r: R.rp + R.ep_int } : c), rb = R.pas * R.dents / (2 * Math.PI) + .004, touche = [], sol = A.map((p, i) => Math.min(p[1], A[(i + 1) % N][1], A[(i + N - 1) % N][1]) - 5e-4); // et ceux du bas ne s'enfoncent pas dans le sol
  const fixe = A.map(p => Math.hypot(p[0] - R.barbotin[0], p[1] - R.barbotin[1]) < rb ? 0 : 1); // les axes pris dans les dents ne bougent pas
  for (const c of C) for (let i = 0; i < N; i++) if (Math.hypot(A[i][0] - c.f, A[i][1] - c.z) < c.r + R.pas) touche.push([c, i], [c, (i + N - 1) % N]);
  for (let tour = 0; tour < 24; tour++) {
    for (let i = 0; i < N; i++) { const j = (i + 1) % N, a = A[i], b = A[j], x = b[0] - a[0], z = b[1] - a[1], d = Math.hypot(x, z), q = fixe[i] + fixe[j]; if (!q) continue; const h = (d - pas) / d / q; a[0] += x * h * fixe[i]; a[1] += z * h * fixe[i]; b[0] -= x * h * fixe[j]; b[1] -= z * h * fixe[j]; }
    for (const [c, i] of touche) {
      const j = (i + 1) % N, a = A[i], b = A[j], ux = b[0] - a[0], uz = b[1] - a[1], k = Math.max(0, Math.min(1, ((c.f - a[0]) * ux + (c.z - a[1]) * uz) / (ux * ux + uz * uz))), x = a[0] + ux * k - c.f, z = a[1] + uz * k - c.z, d = Math.hypot(x, z), m = c.r - d;
      if (m < 1e-4) continue;
      const pa = (1 - k) * fixe[i], pb = k * fixe[j], q = pa * (1 - k) + pb * k; if (q < .02) continue;
      const w = m / q / d; a[0] += x * w * pa; a[1] += z * w * pa; b[0] += x * w * pb; b[1] += z * w * pb; }
    for (let i = 0; i < N; i++) if (A[i][1] < sol[i]) A[i][1] = sol[i];
  }
  return A;
}
const cadre = (R, dz) => trace(cercles(R, dz, 0)).L;
export function nbMaillons(R) { return Math.round(cadre(R, []) / R.pas); }
export function chenille(R, dz = [], avance = 0, N = nbMaillons(R)) {
  let t = 0, tr; for (let k = 0; k < 5; k++) { tr = trace(cercles(R, dz, t)); const e = N * R.pas - tr.L; if (Math.abs(e) < 1e-5) break; t += e / 1.86; t = Math.max(-.09, Math.min(.09, t)); }
  const { P, L, barb } = tr, e = L / N, pos = s => { s = ((s % L) + L) % L; let a = 0, b = P.length - 1; while (b - a > 1) { const m = a + b >> 1; P[m][2] <= s ? a = m : b = m; } const p = P[a], q = P[b], k = (s - p[2]) / (q[2] - p[2] || 1); return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k]; };
  const off = ((avance % L) + L) % L, ax = ecarte(R, dz, t, Array.from({ length: N }, (_, i) => pos(off + i * e)), e), maillons = ax.map((p, i) => { const q = ax[(i + 1) % N]; return [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, Math.atan2(p[1] - q[1], p[0] - q[0])]; });
  // barbotin : un creux de dents en face de chaque axe de maillon
  const rd = R.pas * R.dents / (2 * Math.PI), pas = 2 * Math.PI / R.dents, k = Math.ceil((barb.s - off) / e), tp = barb.t - (off + k * e - barb.s) / rd, libre = -avance / rd;
  return { maillons, axes: ax, tension: t, L, N, barbotin: tp + pas * Math.round((libre - tp) / pas), roue: -avance / R.rr, poulie: -avance / Math.hypot(R.rp + R.ep_int, R.pas / 2), rouleau: -avance / R.rt };
}
