// Camera derriere le tank, sans image : donne une position, un regard et un champ. Le regard suit la souris tout de suite ; il est fixe par rapport a la ville,
// donc rien ne glisse a l'ecran quand la caisse s'arrete de tourner.
// Seuls les vrais murs l'arretent (immeubles, ponts, remparts, voitures). Tout le reste, enseignes, toiles, lampadaires, balcons, s'efface devant elle : voir fondu.js.
// Elle prevoit les murs : des rayons du cote ou tourne la souris disent ce que la vue va rencontrer, et la distance diminue avant, sans jamais aller plus vite que « approche ».
// Elle s'approche a 12 m/s au plus ; plus vite, et juste ce qu'il faut, si un mur dur la retient et que le tank allait sortir de l'image.
// Si un coup d'oeil est trop rapide, la camera tourne autour du tank avec un petit retard sur le regard, au lieu de sauter.
// Elle monte peu, lentement et rarement : son calme passe avant la taille du tank a l'ecran.
import { mou } from './fondu.js';
const DEG = Math.PI / 180, borne = (v, a, b) => v < a ? a : v > b ? b : v, lisse = t => t * t * (3 - 2 * t), tour = a => Math.atan2(Math.sin(a), Math.cos(a));
export const CAMERA = { distance: 14, min: 3, max: 16, pivot: 2.9, dessus: 1.2 * DEG, regard: -6 * DEG, haut: 25 * DEG, bas: -50 * DEG, marge: .4, retour: 4, approche: 12, presse: 27, pressant: .9, pente: 6, penteFixe: 16, retard: .04, retardMax: 66 * DEG, glisse: 26, champ: 64, large: 45, loupe: 20, loin: 150,
  leves: [0, 6, 12, 18], monte: 18 * DEG, elan: 60 * DEG, gain: 2.5, montee: .06, penche: .28, pencheMax: 7 * DEG, attente: 4 };
const gros = s => !mou(s), VIDE = () => (x, y, z, m) => m;

export function creeCamera(monde, options = {}) {
  const C = { ...CAMERA, ...options }, LEVES = C.leves, pinceau = monde.pinceau || VIDE, c = { lacet: 0, regard: C.regard, distance: C.distance, vise: false, k: 0, leve: 0, retard: 0, penche: 0, pos: [0, 0, 0], dir: [0, 0, 1], champ: C.champ, point: [0, 0, 0], quoi: null, D: C.distance };
  const neuf = () => new Float64Array(LEVES.length).fill(99), place = neuf(), plus = [neuf(), neuf()], vit = [0, 0]; let D = null, lac0 = null, avant = null, vite = 0, but = 0, vl = 0, tourne = 0, butP = 0, Dl = 0, tour2 = 0, depuis = 99;
  c.tourne = (dx, dy) => { c.lacet -= dx; c.regard = borne(c.regard - dy, C.bas, C.haut); };
  c.recule = f => { c.distance = borne(c.distance * f, C.min, C.max); };
  c.place = cap => { c.lacet = cap; c.regard = C.regard; D = lac0 = avant = null; vit[0] = vit[1] = 0; c.leve = c.retard = vite = but = vl = 0; depuis = 99; c.k = 0; c.vise = false; c.distance = C.distance; };
  // e : etat dessine du tank ; dt en s ; aspect = largeur / hauteur
  c.maj = (dt, e, aspect = 16 / 9) => {
    c.k = borne(c.k + (c.vise ? dt : -dt) / .18, 0, 1); const k = lisse(c.k), P = [e.x, e.y + C.pivot, e.z], loin = c.distance, veut = loin + (.7 - loin) * k, pres = borne((7.5 - loin) / 4, 0, 1) * (1 - k);   // pres : camera rapprochee pour regarder le tank, elle monte et se penche vers lui
    const bas = D => { const y = 1.3 + 1.9 * borne(5.5 - D, 0, 1); return Math.asin(borne((y - C.pivot) / D, -1, 1)); };   // de pres, elle reste au-dessus du tank
    const angle = l => borne(Math.max(-c.regard + (C.dessus + pres * 12 * DEG) * (1 - k), bas(loin)) + l, -1, 80 * DEG), jet0 = pinceau(P, C.max + 1, C.marge, gros);
    // vitesse de la souris : prise en compte tout de suite, oubliee en un dixieme de seconde
    const bouge = lac0 === null ? 0 : tour(c.lacet - lac0); { const v = dt > 0 ? bouge / dt : 0; vite *= Math.exp(-dt / .12); if (Math.abs(v) > Math.abs(vite) || v * vite < 0 && Math.abs(v) > .3) vite = v; lac0 = c.lacet; }
    const pente = borne(C.approche / Math.max(.01, Math.abs(vite)), C.pente, C.penteFixe), cote = Math.sign(vite), grand = pente < C.penteFixe ? 105 : 42, dep = c.lacet - c.retard - bouge;   // dep : ou se trouve la camera autour du tank
    // distance permise a cette hauteur : la plus courte des distances libres autour, d'autant moins contraignante qu'elle est loin de cote
    const permis = (a, pas, jet = jet0, large = 1) => { const C1 = Math.cos(a), S1 = Math.sin(a), de = Math.min(dep, c.lacet), fin = Math.max(dep, c.lacet), g = (cote < 0 ? grand : 42) * large, h = (cote > 0 ? grand : 42) * large; let m = loin + .01; const i0 = Math.ceil((de / DEG - g) / pas), i1 = Math.floor((fin / DEG + h) / pas);
      for (let i = i0; i <= i1; i++) { const q = i * pas * DEG, d = q - dep, s = q > de && q < fin ? 0 : Math.max(0, Math.min(Math.abs(q - de), Math.abs(q - fin)) - .02) * (d * cote > 0 ? pente : C.penteFixe); if (s + 1 >= m) continue; const t = jet(-Math.sin(q) * C1, S1, -Math.cos(q) * C1, m - s) + s; if (t < m) m = t; } return Math.min(m, jet(-Math.sin(dep) * C1, S1, -Math.cos(dep) * C1, m)); };
    // de combien monter : une hauteur essayee par image, la premiere fois toutes. On regarde aussi la ou sera le tank dans 0,7 et 1,5 s
    if (avant && dt > 0) for (const i of [0, 1]) vit[i] += ((P[i * 2] - avant[i * 2]) / dt - vit[i]) * Math.min(1, dt * 6); avant = P;
    if (D === null) for (let i = 0; i < LEVES.length; i++) place[i] = plus[0][i] = plus[1][i] = permis(angle(LEVES[i] * DEG), 6);
    else { const i = tourne = (tourne + 1) % LEVES.length; if (i === 0) tour2 ^= 1; const t = tour2 ? 1.5 : .7; place[i] = permis(angle(LEVES[i] * DEG), 6); if (Math.hypot(...vit) < .5) plus[0][i] = plus[1][i] = 99; else plus[tour2][i] = permis(angle(LEVES[i] * DEG), 6, pinceau([P[0] + vit[0] * t, P[1], P[2] + vit[1] * t], C.max + 1, C.marge, gros, 0, 0, 1), .6); }
    depuis += dt; { const libre = i => Math.min(place[i], plus[0][i], plus[1][i]), cout = i => Math.max(0, loin - libre(i)) + LEVES[i] * C.montee; let b = 0; for (let i = 1; i < LEVES.length; i++) if (cout(i) < cout(b)) b = i; const n = Math.max(0, LEVES.indexOf(Math.round(but / DEG)));
      if (D === null) { but = LEVES[b] * DEG; c.leve = but; } else if (cout(b) < cout(n) - C.gain && depuis > C.attente || but && k > .5) { but = k > .5 ? 0 : LEVES[b] * DEG; depuis = 0; } }
    { const v = borne((but - c.leve) * 2, -C.monte, C.monte); vl += borne(v - vl, -C.elan * dt, C.elan * dt); c.leve = Math.max(0, c.leve + vl * dt); }
    const a = angle(c.leve), C1 = Math.cos(a), S1 = Math.sin(a), droit = q => jet0(-Math.sin(q) * C1, S1, -Math.cos(q) * C1, loin + .01);
    const cible = Math.max(.3, Math.min(veut, permis(a, 3), vl > .02 || but > c.leve + .02 ? permis(a + 4 * DEG, 6) + .4 : 99, vl < -.02 ? permis(a - 4 * DEG, 6) + .4 : 99));
    const neuve = D === null; if (neuve) { D = cible; c.retard = 0; } else { const reste0 = Math.max(.02, (C.retardMax * C.pressant - Math.abs(c.retard)) / Math.max(.2, Math.abs(vite))), vif = borne((D - cible) / reste0, C.approche, C.presse), zoom = Math.abs(veut - loin) > .01 || c.k > 0 && c.k < 1, D1 = D > cible ? Math.max(cible, D - (zoom ? 200 : vif) * dt) : Math.min(cible, D + C.retour * dt * (zoom ? 20 : 1));
      // la camera tourne autour du tank jusqu'au regard, mais seulement aussi loin que la distance deja prise le permet
      const reste = c.lacet - dep, lim = Math.abs(bouge) + C.glisse * dt / Math.max(2, D), voulu = borne(reste * (1 - Math.exp(-dt / C.retard)), -lim, lim); let f = 1; while (f > .05 && droit(dep + voulu * f) < D1) f -= .125; if (f <= .05) f = 0; let q = dep + voulu * f;
      // le tank avance et un coin de mur entre dans l'axe : la camera se decale de quelques degres du cote libre, plutot que de foncer sur le tank
      if (!f) { const sens = Math.sign(reste) || cote || 1; let bon = droit(q); if (bon < D1 - .05) for (const g of [.5, -.5, 1, -1, 1.5, -1.5, 2, -2, 3, -3, 4, -4, 5, -5]) { if (Math.abs(g) * DEG > lim) break; const p = dep - sens * g * DEG, t = droit(p); if (Math.abs(c.lacet - p) <= C.retardMax && t > bon + .1) { bon = t; q = p; if (t >= D1 - .05) break; } } } if (Math.abs(c.lacet - q) > C.retardMax) q = c.lacet - Math.sign(reste) * C.retardMax; c.retard = c.lacet - q; D = Math.min(D1, droit(q)); }
    const q = c.lacet - c.retard; c.D = D; c.pos = [P[0] - Math.sin(q) * C1 * D, P[1] + S1 * D, P[2] - Math.cos(q) * C1 * D];
    const vers = g => [Math.sin(c.lacet) * Math.cos(g), Math.sin(g), Math.cos(c.lacet) * Math.cos(g)], g0 = c.regard - pres * 14 * DEG; 
    // de pres ou de haut, elle se penche un peu pour garder le bas du tank a l'ecran : 7 degres au plus, lentement, et seulement si l'ecart en vaut la peine
    { Dl = neuve ? D : Dl + (D - Dl) * Math.min(1, dt / 2); const vp = (1 - k) * Math.min(C.pencheMax, c.leve * C.penche + C.pencheMax * borne((10.5 - Dl) / 3.5, 0, 1) * (1 - pres)); if (neuve) { c.penche = butP = vp; } if (Math.abs(vp - butP) > 3.5 * DEG || k > 0) butP = vp; c.penche += borne((butP - c.penche) * Math.min(1, dt / .8), -12 * DEG * dt, 12 * DEG * dt) * (k > 0 ? 4 : 1); }
    c.dir = vers(g0 - c.penche);
    // de pres, le champ s'ouvre un peu, sans depasser 108 degres de large
    const large = 2 * Math.atan(Math.min(Math.tan(C.champ / 2 * DEG) * borne((C.distance / Math.max(1, D)) ** .9, 1, D < loin - .01 ? 1.26 : 1), Math.tan(54 * DEG) / aspect)) / DEG, v = Math.max(large, 2 * Math.atan(Math.tan(C.large / 2 * DEG) / aspect) / DEG); c.champ = v + (v * C.loupe / C.champ - v) * k;
    // point vise : premier obstacle dans la direction de la souris, au-dela du tank, ou 150 m. Le repere quitte le centre seulement de l'angle dont la camera se penche
    const vise = vers(g0), r = monde.rayon([0, 1, 2].map(i => c.pos[i] + vise[i] * D), vise, C.loin, { sol: true }); c.point = r.point; c.quoi = r.qui; return c;
  };
  return c;
}
// ou tombera l'obus : premier obstacle dans l'axe du tube, depuis la bouche
export const pointCanon = (monde, axe, loin = 150) => monde.rayon(axe.b, axe.d, loin, { sol: true });
