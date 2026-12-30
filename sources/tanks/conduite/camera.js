// Camera derriere le tank, sans image : donne une position, un regard et un champ. Son cap est celui de la ville : elle ne tourne que si le joueur la tourne,
// donc rien ne glisse a l'ecran quand la caisse s'arrete de tourner. Le centre de l'ecran designe le point vise tant que la camera n'a pas monte.
// Elle ne subit pas les murs, elle les prevoit : des rayons de chaque cote disent ce que la vue va rencontrer, et la distance diminue avant, en douceur.
// Quand la place manque derriere le tank, elle monte. Les poteaux et les fils passent devant l'image ; s'ils sont sur son chemin, elle les contourne.
const DEG = Math.PI / 180, borne = (v, a, b) => v < a ? a : v > b ? b : v, lisse = t => t * t * (3 - 2 * t);
export const CAMERA = { distance: 14, min: 3, max: 16, pivot: 2.9, dessus: 1.2 * DEG, regard: -6 * DEG, haut: 25 * DEG, bas: -50 * DEG, marge: .4, retour: 4, approche: 24, pente: 8, penteFixe: 16, montee: .04, penche: .85, champ: 64, large: 45, loupe: 20, loin: 150 };
const mince = s => s.type === 'disque' ? s.r < .4 && s.h > 3 : /cable|fanions/.test(s.nom);   // poteaux et fils
const gros = s => !mince(s), TOUT = 42, PAS = 3, LEVES = [0, 5, 10, 16, 22, 28, 34, 40], EVITE = .32;

export function creeCamera(monde, options = {}) {
  const C = { ...CAMERA, ...options }, c = { lacet: 0, regard: C.regard, distance: C.distance, vise: false, k: 0, leve: 0, pos: [0, 0, 0], dir: [0, 0, 1], champ: C.champ, point: [0, 0, 0], quoi: null, D: C.distance }; let pente = 16, lac0 = null; const plus = [0, 1].map(() => new Float64Array(LEVES.length).fill(99)), vit = [0, 0]; let avant = null, tour2 = 0, D = null, but = 0, vl = 0, tourne = 0, u = 0, w = 0; const place = new Float64Array(LEVES.length).fill(99);
  c.tourne = (dx, dy) => { c.lacet -= dx; c.regard = borne(c.regard - dy, C.bas, C.haut); };
  c.recule = f => { c.distance = borne(c.distance * f, C.min, C.max); };
  c.place = cap => { c.lacet = cap; c.regard = C.regard; D = avant = null; vit[0] = vit[1] = 0; c.leve = but = vl = u = w = 0; c.k = 0; c.vise = false; c.distance = C.distance; };
  // e : etat dessine du tank ; dt en s ; aspect = largeur / hauteur
  c.maj = (dt, e, aspect = 16 / 9) => {
    c.k = borne(c.k + (c.vise ? dt : -dt) / .18, 0, 1); const k = lisse(c.k), P = [e.x, e.y + C.pivot, e.z], loin = c.distance, veut = loin + (.7 - loin) * k, pres = borne((7.5 - loin) / 4, 0, 1) * (1 - k);   // pres : camera rapprochee pour regarder le tank, elle monte et se penche vers lui
    const bas = D => { const y = 1.3 + 1.9 * borne(5.5 - D, 0, 1); return Math.asin(borne((y - C.pivot) / D, -1, 1)); };   // de pres, elle reste au-dessus du tank
    const angle = l => borne(Math.max(-c.regard + (C.dessus + pres * 12 * DEG) * (1 - k), bas(loin)) + l, -1, 80 * DEG), X = -Math.sin(c.lacet), Z = -Math.cos(c.lacet), jet0 = monde.pinceau?.(P, C.max + 1, C.marge, gros, X, Z) || ((x, y, z, m) => m);
    // plus la vue tourne vite, plus il faut prevoir de loin sur les cotes
    { const t = lac0 === null || !dt ? 0 : Math.abs(c.lacet - lac0) / dt / DEG, v = borne(C.penteFixe - (t - 4) * .5, C.pente, C.penteFixe); pente = D === null ? C.penteFixe : pente + borne(v - pente, -30 * dt, 6 * dt); lac0 = c.lacet; }
    // distance permise a cette hauteur : la plus courte des distances libres autour, d'autant moins contraignante qu'elle est loin de cote. Les rayons restent fixes par rapport a la ville
    const permis = (a, pas, tout, jet = jet0) => { const C1 = Math.cos(a), S1 = Math.sin(a); let m = jet(X * C1, S1, Z * C1, loin + .01); const i0 = Math.ceil((c.lacet / DEG - tout) / pas), i1 = Math.floor((c.lacet / DEG + tout) / pas); for (let i = i0; i <= i1; i++) { const q = i * pas * DEG, s = Math.max(0, Math.abs(q - c.lacet) - .02) * pente; if (s + 1 >= m) continue; const t = jet(-Math.sin(q) * C1, S1, -Math.cos(q) * C1, m - s) + s; if (t < m) m = t; } // ce qui pend passe d'abord au-dessus du tank, puis arrive sur la camera par le haut
      for (const h of [8, 16, 25, 35, 46]) { const b = a + h * DEG; if (b > 88 * DEG) break; const s = (h - 2) * DEG * pente, cb = Math.cos(b), sb = Math.sin(b); for (const q of tout === TOUT ? [-16, -8, 0, 8, 16] : []) { const s2 = s + Math.abs(q) * DEG * 4; if (s2 + 1 >= m) continue; const l = c.lacet + q * DEG, t = jet(-Math.sin(l) * cb, sb, -Math.cos(l) * cb, m - s2) + s2; if (t < m) m = t; } } return m; };
    // choisir de combien monter : une hauteur essayee par image, la premiere fois toutes
    // on regarde aussi la ou sera le tank dans 0,7 et 1,5 s : la camera redescend avant de passer sous un pont ou une toile
    if (avant && dt > 0) for (const i of [0, 1]) vit[i] += ((P[i * 2] - avant[i * 2]) / dt - vit[i]) * Math.min(1, dt * 6); avant = P;
    if (D === null) for (let i = 0; i < LEVES.length; i++) place[i] = plus[0][i] = plus[1][i] = permis(angle(LEVES[i] * DEG), 6, TOUT);
    else { const i = tourne = (tourne + 1) % LEVES.length, j = i & 1 ^ (tour2 ^= i === 0 ? 1 : 0), t = j ? 1.5 : .7; place[i] = permis(angle(LEVES[i] * DEG), 6, TOUT); if (Math.hypot(...vit) < .5) plus[0][i] = plus[1][i] = 99; else if (monde.pinceau) plus[j][i] = permis(angle(LEVES[i] * DEG), 6, 24, monde.pinceau([P[0] + vit[0] * t, P[1], P[2] + vit[1] * t], C.max + 1, C.marge, gros, X, Z, 1)); }
    { const cout = i => Math.max(0, loin - Math.min(place[i], plus[0][i], plus[1][i])) + LEVES[i] * C.montee; let b = 0; for (let i = 1; i < LEVES.length; i++) if (cout(i) < cout(b)) b = i; const n = LEVES.indexOf(Math.round(but / DEG)); if (n < 0 || cout(b) < cout(n) - .5) but = LEVES[b] * DEG; if (k > .5) but = 0; }
    if (D === null) c.leve = but; { const v = borne((but - c.leve) * 3, -45 * DEG, 45 * DEG); vl += borne(v - vl, -150 * DEG * dt, 150 * DEG * dt); c.leve += vl * dt; if (c.leve < 0) c.leve = vl = 0; }
    const a = angle(c.leve), C1 = Math.cos(a), S1 = Math.sin(a), d = [X * C1, S1, Z * C1], libre = Math.min(permis(a, PAS, TOUT), permis(a + 5 * DEG, 6, 24) + .4, permis(a - 5 * DEG, 6, 24) + .4), droit = jet0(...d, loin + .01), cible = Math.max(.3, Math.min(veut, libre));
    if (D === null) D = cible; else if (D > cible) D = Math.max(cible, D - Math.max(C.approche, Math.abs(veut - loin) > .01 ? 200 : 0) * dt); else D = Math.min(cible, D + C.retour * dt * (c.k > 0 && c.k < 1 ? 20 : 1)); D = Math.min(D, droit);
    // contourner poteaux et fils : le point est pousse hors d'eux, puis revient a sa place
    const cote = [Z, 0, -X], haut = [-X * S1, C1, -Z * S1]; u -= borne(u, -3 * dt, 3 * dt); w -= borne(w, -3 * dt, 3 * dt); let p = [0, 1, 2].map(i => P[i] + d[i] * D + cote[i] * u + haut[i] * w);
    if (monde.autour && k < .5) { const ecarte = q => { for (let n = 0; n < 2; n++) { for (const s of monde.autour(q[0], q[2], .6)) if (!s.bas && mince(s) && q[1] < s.h + EVITE) { const x = q[0] - s.x, z = q[2] - s.z, l = Math.hypot(x, z), R = s.r + EVITE + (s.nom === 'lampadaire' ? .1 : 0); if (l < R) { const f = l > 1e-3 ? R / l : 0; q[0] = f ? s.x + x * f : s.x + cote[0] * R; q[2] = f ? s.z + z * f : s.z + cote[2] * R; } }
        for (const s of monde.fils?.(q[0], q[2]) || []) { const y0 = s.y0 - EVITE - q[1], y1 = s.y1 + EVITE - q[1]; if (q[0] < s.x0 - EVITE || q[0] > s.x1 + EVITE || q[2] < s.z0 - EVITE || q[2] > s.z1 + EVITE || y0 > 0 || y1 < 0) continue; const i = s.x1 - s.x0 < s.z1 - s.z0 ? 0 : 2, a0 = (i ? s.z0 : s.x0) - EVITE - q[i], a1 = (i ? s.z1 : s.x1) + EVITE - q[i], y = -y0 < y1 ? y0 : y1, a = -a0 < a1 ? a0 : a1; if (Math.abs(y) < Math.abs(a)) q[1] += y; else q[i] += a; } } return q; }, q = ecarte([...p]);
      if (q[0] !== p[0] || q[1] !== p[1] || q[2] !== p[2]) { const v = q.map((t, i) => t - P[i]); u = v[0] * cote[0] + v[2] * cote[2]; w = v[0] * haut[0] + v[1] * haut[1] + v[2] * haut[2]; p = q; }
      if (u || w) { const v = p.map((t, i) => t - P[i]), l = Math.hypot(...v), t = monde.rayon(P, v.map(x => x / l), l, { marge: .3, garde: gros }).t; if (t < l) { p = ecarte(P.map((x, i) => x + v[i] / l * t)); D *= t / l; u *= t / l; w *= t / l; } } }
    if (monde.colle && k < .5) { let n = 0; const v = p.map((t, i) => t - P[i]), l = Math.hypot(...v); while (l - n * .1 > 1 && monde.colle(p, .22)) { n++; p = P.map((t, i) => t + v[i] * (1 - n * .1 / l)); } }   // pris entre un fil et un mur : quelques cm vers le tank
    c.D = D; c.pos = p;
    const g0 = c.regard - pres * 14 * DEG, ecart = (e.cap ?? 0) - c.lacet, dos = 3.6 * Math.abs(Math.cos(ecart)) + 1.8 * Math.abs(Math.sin(ecart)), arriere = Math.atan2(p[1] - e.y, Math.max(1, Math.hypot(p[0] - P[0], p[2] - P[2]) - dos)), g = g0 - borne(arriere + g0 - c.champ / 2 * DEG * .95, 0, c.leve * C.penche),   // elle se penche juste assez pour garder le tank entier dans l'image
       vers = g => [Math.sin(c.lacet) * Math.cos(g), Math.sin(g), Math.cos(c.lacet) * Math.cos(g)]; c.dir = vers(g);
    // de pres, le champ s'ouvre un peu, sans depasser 108 degres de large
    const large = 2 * Math.atan(Math.min(Math.tan(C.champ / 2 * DEG) * borne((C.distance / Math.max(1, D)) ** .9, 1, D < loin - .01 ? 1.26 : 1), Math.tan(54 * DEG) / aspect)) / DEG, v = Math.max(large, 2 * Math.atan(Math.tan(C.large / 2 * DEG) / aspect) / DEG); c.champ = v + (v * C.loupe / C.champ - v) * k;
    // point vise : premier obstacle au centre de l'ecran, au-dela du tank, ou 150 m. Quand la camera monte pour eviter un mur, le point vise ne descend pas avec elle : le repere quitte alors le centre
    const a0 = angle(0), vise = vers(g0), o = c.leve ? [P[0] + X * Math.cos(a0) * D + vise[0] * D, P[1] + Math.sin(a0) * D + vise[1] * D, P[2] + Z * Math.cos(a0) * D + vise[2] * D] : [0, 1, 2].map(i => c.pos[i] + c.dir[i] * D), r = monde.rayon(o, vise, C.loin, { sol: true }); c.point = r.point; c.quoi = r.qui; return c;
  };
  return c;
}
// ou tombera l'obus : premier obstacle dans l'axe du tube, depuis la bouche
export const pointCanon = (monde, axe, loin = 150) => monde.rayon(axe.b, axe.d, loin, { sol: true });
