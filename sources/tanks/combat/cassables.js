// Ce qui se casse : etat et regles, sans dessin. Premiere version : objets legers seulement (le reste de la liste de la fiche viendra ensuite).
export const LEGERS = /^(lampadaire|banc|etal|table|scooter|distributeur|feu)$/, SEUIL = 8 / 3.6;   // m/s : au-dessus, l'objet tombe sans arreter le tank
// marque les objets cassables du monde et ce qui pend d'eux. Rend leur liste, numerotee toujours dans le meme ordre
export function creeCassables(M) {
  const L = M.solides.filter(s => LEGERS.test(s.nom)); L.forEach((s, n) => { s.casse = { n, leger: true, nom: s.nom }; });
  if (!M.lie) { M.lie = true; const durs = M.solides.filter(s => !s.casse), loin = (o, x, z) => durs.every(d => Math.hypot(d.x - x, d.z - z) > d.r + .5 || Math.abs((x - d.x) * d.ux + (z - d.z) * d.uz) > d.a + .5 || Math.abs((z - d.z) * d.ux - (x - d.x) * d.uz) > d.b + .5);
    for (const s of L) { s.lies = []; for (const o of M.pendus) { const x = (o.x0 + o.x1) / 2, z = (o.z0 + o.z1) / 2, bras = o.nom === 'bras de lampadaire'; if (Math.hypot(x - s.x, z - s.z) > s.r + (bras ? 1.3 : .9) || !bras && (o.nom !== 'saillie' || o.y1 > s.h + .6)) continue; if (bras ? s.nom === 'lampadaire' : loin(o, x, z)) s.lies.push(o, ...M.basses.filter(b => b.de === o)); } } }
  return L;
}
// objets legers que le tank va toucher au prochain pas : caisse, tourelle et tube, un peu plus loin que sa vitesse
export function vaRenverser(t, dt) { const s = t.P.etat, V = Math.abs(s.v); if (V <= SEUIL) return []; const l = new Set(), d = Math.sign(s.v) * (V * dt + .05), g = .7 * dt * 1.5, q = (k, a, r) => ({ ...s, passe: false, x: s.x + Math.sin(s.cap) * d * k, z: s.z + Math.cos(s.cap) * d * k, cap: s.cap + s.w * dt * 1.3 * k + r, tourelle: s.tourelle + a }); for (const p of [q(1, 0, 0), q(1, g, .006), q(1, -g, -.006), q(.2, 0, 0)]) for (const c of t.P.voir(p)) if (c.S.casse?.leger) l.add(c.S); return [...l]; }
