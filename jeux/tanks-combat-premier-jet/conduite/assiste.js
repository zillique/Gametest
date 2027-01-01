// Direction assistee (demande 22) : plusieurs trajets possibles sont essayes « dans la tete » 15 fois par seconde, et le tank prend celui qui avance le plus du cote demande sans toucher un mur.
// Il freine donc juste ce qu'il faut avant un virage, redresse le long des murs, et attend le coin de la rue si l'on appuie un peu trop tot.
const DEG = Math.PI / 180, borne = (v, a, b) => v < a ? a : v > b ? b : v, tour = a => Math.atan2(Math.sin(a), Math.cos(a));
const PASC = .5, LOIN = 3, DT = .1, DUREE = 2.2, DISQUES = [-2, 0, 2], R = 1.95;
// distance au solide le plus proche, calculee une fois sur une grille de 50 cm
export function creeCarte(monde, distanceA, garde = () => true) {
  const S = [...monde.solides, ...monde.basses].filter(s => (s.bas || 0) < 2.6 && s.h > .35 && garde(s));   // les auvents tres bas touchent la tourelle, un peu moins large que la caisse
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const s of S) { x0 = Math.min(x0, s.x - s.r); x1 = Math.max(x1, s.x + s.r); z0 = Math.min(z0, s.z - s.r); z1 = Math.max(z1, s.z + s.r); }
  x0 -= 4; z0 -= 4; const nx = Math.ceil((x1 + 4 - x0) / PASC), nz = Math.ceil((z1 + 4 - z0) / PASC), D = new Float32Array(nx * nz).fill(LOIN);
  for (const s of S) { const l = s.r + LOIN, i0 = Math.max(0, Math.floor((s.x - l - x0) / PASC)), i1 = Math.min(nx - 1, Math.ceil((s.x + l - x0) / PASC)), j0 = Math.max(0, Math.floor((s.z - l - z0) / PASC)), j1 = Math.min(nz - 1, Math.ceil((s.z + l - z0) / PASC)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const d = distanceA(s, x0 + i * PASC, z0 + j * PASC) + (s.bas ? .35 : 0); if (d < D[j * nx + i]) D[j * nx + i] = d; } }
  return (x, z) => { const a = (x - x0) / PASC, b = (z - z0) / PASC, i = Math.floor(a), j = Math.floor(b); if (i < 0 || j < 0 || i >= nx - 1 || j >= nz - 1) return -1; const u = a - i, v = b - j, k = j * nx + i; return (D[k] * (1 - u) + D[k + 1] * u) * (1 - v) + (D[k + nx] * (1 - u) + D[k + nx + 1] * u) * v; };
}
// G : reglages du tank ; mobiles() : disques { x, z, r } des autres tanks
export function creeGuide(carte, G, mobiles = () => []) {
  const ECARTS = [0, 8, -8, 16, -16, 26, -26, 38, -38, 50, -50], ALLURES = [1, .7, .48, .3, .16]; let garde = null;
  const g = { oublie() { garde = null; },
    // rend { but, allure, attend } ; but : cap a prendre ; tout : cap demande par le joueur
    choisis(e, tout, droit) { const M = mobiles(), ecart = Math.abs(tour(tout - e.cap)); let mieux = null, note = -1e9;
      const essai = (but, attend, al) => { let x = e.x, z = e.z, c = e.cap, v = Math.max(0, e.v), w = e.w, fait = 0, p = 0; const vc = G.vmax * al;
        const gene = (x, z, c) => { const s = Math.sin(c), k = Math.cos(c); let m = 9; for (const f of DISQUES) { const a = x + s * f, b = z + k * f; m = Math.min(m, carte(a, b) - R); for (const o of M) m = Math.min(m, Math.hypot(a - o.x, b - o.z) - o.r - R); } return m; };
        const deb = Math.min(0, gene(x, z, c)) - .05; let serre = 0;   // deja colle a un mur : on ne compte que ce qui empire
        for (let t = 0; t < DUREE; t += DT) { const d = tour((fait < attend ? droit : but) - c), wm = Math.min(G.rotation, G.lateral / Math.max(.01, v)), wv = borne(d / .18, -wm, wm); w += borne(wv - w, -wm * DT / G.etablie, wm * DT / G.etablie); w = borne(w, -wm, wm); c += w * DT; v += borne(vc - v, -G.frein * .85 * DT, G.accel * .8 * DT); x += Math.sin(c) * v * DT; z += Math.cos(c) * v * DT; fait += v * DT; const m = gene(x, z, c); if (m < deb) { p -= 2 + v * .9 + (DUREE - t) * 1.5; break; } if (m < .3) serre += DT; p += v * DT * Math.cos(tour(c - tout)); }
        return p - serre * 1.2; };
      const pese = (k, attend, al) => { const but = tout + k * DEG; let n = essai(but, attend, al) - Math.abs(k) * .035 - attend * .12 - (1 - al) * .4; if (garde && garde.k === k && Math.abs(garde.attend - attend) < 1.6) n += .5; if (n > note) { note = n; mieux = { but, k, attend, al }; } };
      for (const k of ECARTS) for (const al of ALLURES) pese(k, 0, al);
      if (ecart > 40 * DEG && (e.v > 3 || garde?.attend)) for (const a of [1.5, 3, 4.5, 6, 8, 10, 12]) for (const k of [0, 12, -12]) for (const al of ALLURES.slice(0, 4)) pese(k, a, al);
      garde = mieux; return { but: mieux.attend > .8 ? droit : mieux.but, allure: G.vmax * mieux.al, attend: mieux.attend, note }; } };
  return g;
}
