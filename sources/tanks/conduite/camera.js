// Camera derriere le tank, sans image : donne une position, un regard et un champ. Son cap est celui de la ville : elle ne tourne que si le joueur la tourne,
// donc rien ne glisse a l'ecran quand la caisse s'arrete de tourner. Le centre de l'ecran designe le point vise.
const DEG = Math.PI / 180, borne = (v, a, b) => v < a ? a : v > b ? b : v, lisse = t => t * t * (3 - 2 * t);
export const CAMERA = { distance: 10, min: 3, max: 14, pivot: 2.9, dessus: 2.1 * DEG, regard: -6 * DEG, haut: 25 * DEG, bas: -50 * DEG, marge: .4, retour: 4, mur: 4, champ: 54, large: 45, loupe: 20, loin: 150 };
const mince = s => s.type === 'disque' ? s.r < .4 && s.h > 3 : /cable|fanions|bras/.test(s.nom);   // poteaux et fils : ils passent devant l'image, on evite seulement d'etre dedans
const gros = s => !mince(s);

export function creeCamera(monde, options = {}) {
  const C = { ...CAMERA, ...options }, c = { lacet: 0, regard: C.regard, distance: C.distance, vise: false, k: 0, libre: 99, leve: 0, pos: [0, 0, 0], dir: [0, 0, 1], champ: C.champ, point: [0, 0, 0], quoi: null, D: C.distance };
  c.tourne = (dx, dy) => { c.lacet -= dx; c.regard = borne(c.regard - dy, C.bas, C.haut); };
  c.recule = f => { c.distance = borne(c.distance * f, C.min, C.max); };
  c.place = cap => { c.lacet = cap; c.regard = C.regard; c.libre = 99; c.leve = 0; c.k = 0; c.vise = false; c.distance = C.distance; };
  // e : etat dessine du tank ; dt en s ; aspect = largeur / hauteur
  c.maj = (dt, e, aspect = 16 / 9) => {
    c.k = borne(c.k + (c.vise ? dt : -dt) / .18, 0, 1); const k = lisse(c.k), P = [e.x, e.y + C.pivot, e.z], veut = c.distance + (.7 - c.distance) * k, pres = borne((7.5 - c.distance) / 4, 0, 1) * (1 - k);   // pres : camera rapprochee pour regarder le tank, elle monte et se penche vers lui
    const bas = D => { const y = 1.3 + 1.9 * borne(5.5 - D, 0, 1); return Math.asin(borne((y - C.pivot) / D, -1, 1)); };   // de pres, elle reste au-dessus du tank
    const angle = (D, l) => borne(Math.max(-c.regard + (C.dessus + pres * 12 * DEG) * (1 - k), bas(D)) + l, -1, 80 * DEG);
    const vers = a => [-Math.sin(c.lacet) * Math.cos(a), Math.sin(a), -Math.cos(c.lacet) * Math.cos(a)], place = a => monde.rayon(P, vers(a), C.max + 1, { marge: C.marge, garde: gros }).t;
    // dos au mur : monter juste assez pour garder 4 m
    let but = 0; const besoin = Math.min(C.mur, veut); if (place(angle(veut, 0)) < besoin) { but = 0; let m = place(angle(veut, 0)); for (let l = 5; l <= 65; l += 5) { const t = place(angle(veut, l * DEG)); if (t > m + .05) { m = t; but = l * DEG; } if (t >= besoin) break; } }
    c.leve += borne(but - c.leve, -40 * DEG * dt, 90 * DEG * dt);
    const a = angle(veut, c.leve), d = vers(a), t = place(a); c.libre = t < c.libre ? t : Math.min(t, c.libre + C.retour * dt); let D = Math.min(veut, c.libre);
    { const r = monde.rayon(P, d, D, { marge: .3, garde: mince }); if (r.qui) { const f = monde.rayon([P[0] + d[0] * D, P[1] + d[1] * D, P[2] + d[2] * D], d.map(v => -v), D, { marge: .3, garde: mince }); if (f.qui && f.t < .01) D = c.libre = Math.max(.1, r.t - .01); } }
    c.D = D; c.pos = [0, 1, 2].map(i => P[i] + d[i] * D);
    const g = c.regard - c.leve * .35 - pres * 14 * DEG; c.dir = [Math.sin(c.lacet) * Math.cos(g), Math.sin(g), Math.cos(c.lacet) * Math.cos(g)];
    const v = Math.max(C.champ, 2 * Math.atan(Math.tan(C.large / 2 * DEG) / aspect) / DEG); c.champ = v + (v * C.loupe / C.champ - v) * k;
    // point vise : premier obstacle au centre de l'ecran, au-dela du tank, ou 150 m
    const o = [0, 1, 2].map(i => c.pos[i] + c.dir[i] * D), r = monde.rayon(o, c.dir, C.loin, { sol: true }); c.point = r.point; c.quoi = r.qui; return c;
  };
  return c;
}
// ou tombera l'obus : premier obstacle dans l'axe du tube, depuis la bouche
export const pointCanon = (monde, axe, loin = 150) => monde.rayon(axe.b, axe.d, loin, { sol: true });
