// Ce qui passe entre la camera et le tank, ou tout pres de l'objectif, s'efface en 0,2 s, puis revient. Sans image : la liste des groupes a effacer et leur part effacee.
// Un groupe nomme (groupes.json, voir groupes.js) s'efface toujours en entier : une guirlande, un arbre, un auvent. Ce qui n'a pas de groupe reste toujours dessine.
// Les vrais murs ne s'effacent jamais, ni ce qui est plaque dessus : on ne voit donc jamais l'interieur vide d'un immeuble, ni un volet sans son mur. La camera les evite.
const DUR = /^(etage de |[A-Z]\d+$|taxi|berline|petite|camionnette|gravats|eboulis|viaduc|rempart|tour du|immeuble|eglise|pile du pont|pont routier|fontaine|herisson|bloc|sacs|relief de facade)/, borne = (v, a, b) => v < a ? a : v > b ? b : v;
export const mou = s => s.mou ??= !DUR.test(s.nom);   // vrai : la camera le traverse
export const DUREE = .2, PRES = 3.6, TIENT = 3.5, FROLE = 1.2;   // s, trois fois moins si l'objet est a moins de 60 cm de l'objectif ; m ; s ; m pour un petit relief : un objet efface le reste au moins ce temps, sinon il clignote. Il ne revient qu'une fois nettement hors de la zone genante
// points du tank, [vers la droite, hauteur, vers l'avant] en m. Chacun couvre ECART autour de lui : ensemble, ils remplissent juste le gabarit du tank (3,4 x 6,7 m, de 0,4 a 2,4 m). Un objet a cote du tank ne s'efface donc pas
const TANK = [], ECART = .85; for (const y of [1.25, 1.6]) for (const x of [-.85, .85]) for (const z of [-2.5, -.85, .85, 2.5]) TANK.push([x, y, z]);

// monde.groupes : [[nom, [boites x0, y0, z0, x1, y1, z1], relief], ...] ; relief = 1 : petit relief d'un mur, efface seulement s'il touche presque l'objectif ; 2 : etage qui deborde, jamais efface
function objets(monde) {
  if (!monde.groupes) throw new Error('il manque groupes.json');
  const T = 2, G = new Map(), O = monde.groupes.filter(g => g[2] !== 2).map(([n, B, relief = 0], i) => { const o = { id: i + 1, n, B, relief, b: [0, 1, 2, 3, 4, 5].map(j => (j < 3 ? Math.min : Math.max)(...B.map(b => b[j]))), k: 0, vu: 0, tient: 0 }; for (const b of B) for (let x = Math.floor((b[0] - .1) / T); x <= Math.floor((b[3] + .1) / T); x++) for (let z = Math.floor((b[2] - .1) / T); z <= Math.floor((b[5] + .1) / T); z++) { const k = x * 4096 + z; let l = G.get(k); if (!l) G.set(k, l = new Set()); l.add(o); } return o; });
  return { O, G, T };
}
export function creeFondu(monde) {
  const { O, G, T } = objets(monde), actifs = new Set(), f = { liste: [], objets: O }; let tour = 0, avant = null;
  // distance d'un point a une boite, puis au groupe
  const ecart = (b, p) => Math.hypot(Math.max(b[0] - p[0], 0, p[0] - b[3]), Math.max(b[1] - p[1], 0, p[1] - b[4]), Math.max(b[2] - p[2], 0, p[2] - b[5])), loin = (o, p) => { let m = 99; for (const b of o.B) m = Math.min(m, ecart(b, p)); return m; };
  // la boite, grossie de m au depart et de m + ECART au bout, coupe-t-elle le segment a, a + d * l ?
  const coupe = (b, a, d, l, m) => { let t0 = 0, t1 = l; const g = ECART / l; for (let i = 0; i < 3; i++) { const v = d[i] + g, w = d[i] - g, p = b[i] - m - a[i], q = b[i + 3] + m - a[i]; if (v > 1e-9) t0 = Math.max(t0, p / v); else if (v < -1e-9) t1 = Math.min(t1, p / v); else if (p > 0) return false; if (w > 1e-9) t1 = Math.min(t1, q / w); else if (w < -1e-9) t0 = Math.max(t0, q / w); else if (q < 0) return false; if (t0 > t1) return false; } return true; };
  // pos, dir : camera ; e : tank. Rend la liste des groupes { n, B, k } ; k = 1 : tout a fait efface
  f.maj = (dt, pos, dir, e) => {
    const but = [e.x, e.y + 1.5, e.z], S = Math.sin(e.cap), C = Math.cos(e.cap), L = Math.hypot(...but.map((t, i) => t - pos[i])), vus = new Set(); tour++;
    // lignes de vue : de la camera a chaque point du tank. Un groupe qui en coupe une est devant le tank
    const vues = TANK.map(([x, y, z]) => { const d = [e.x + x * C + z * S - pos[0], e.y + y - pos[1], e.z - x * S + z * C - pos[2]], l = Math.hypot(...d); return [d.map(t => t / l), l]; }), devantTank = (o, m) => o.B.some(b => vues.some(([d, l]) => coupe(b, pos, d, l, m)));
    // ou sera la camera dans la demi-seconde, en tournant autour du tank : l'effacement commence avant l'arrivee
    const R = pos.map((p, i) => p - but[i]), rot = Math.atan2(R[0], R[2]), rayon = Math.hypot(R[0], R[2]); let va = 0, vr = 0, vy = 0, vx = 0, vz = 0; if (avant && dt > 0) { va = Math.atan2(Math.sin(rot - avant[0]), Math.cos(rot - avant[0])) / dt; vr = (rayon - avant[1]) / dt; vy = (pos[1] - avant[2]) / dt; vx = (e.x - avant[3]) / dt; vz = (e.z - avant[4]) / dt; } avant = [rot, rayon, pos[1], e.x, e.z];
    const lieux = [pos]; if (Math.abs(va) * rayon + Math.abs(vr) + Math.hypot(vx, vz) > 1) for (const t of [.08, .16, .24, .32, .4, .5]) { const a = rot + borne(va * t, -1.2, 1.2), r = Math.max(1, rayon + vr * t); lieux.push([but[0] + vx * t + Math.sin(a) * r, pos[1] + borne(vy * t, -2, 2), but[2] + vz * t + Math.cos(a) * r]); }
    const pres = o => { let m = 99; for (const q of lieux) m = Math.min(m, loin(o, q)); return m; };
    const ici = (x, z, r) => { for (let i = Math.floor((x - r) / T); i <= Math.floor((x + r) / T); i++) for (let j = Math.floor((z - r) / T); j <= Math.floor((z + r) / T); j++) for (const o of G.get(i * 4096 + j) || []) if (o.vu !== tour) { o.vu = tour; const devant = o.B.some(b => [0, 1, 2].reduce((s, q) => s + Math.max((b[q] - pos[q]) * dir[q], (b[q + 3] - pos[q]) * dir[q]), 0) > 0); if (o.relief ? pres(o) < FROLE : pres(o) < (devant || Math.abs(va) > .5 ? PRES : 1) || devantTank(o, .02)) vus.add(o); } };
    for (let t = 0; t <= L + 1.9; t += 2) { const u = Math.min(t / L, 1); ici(pos[0] + (but[0] - pos[0]) * u, pos[2] + (but[2] - pos[2]) * u, t ? 1 + 4.5 * u : PRES); } for (const q of lieux) if (q !== pos) ici(q[0], q[2], PRES);
    for (const o of vus) actifs.add(o); for (const o of actifs) { if (vus.has(o)) o.tient = TIENT; else o.tient = o.tient > 0 && (o.relief ? pres(o) < FROLE + .5 : pres(o) < PRES + 1.4 || devantTank(o, .4)) ? Math.max(.4, o.tient - dt) : o.tient - dt; o.k = borne(o.k + (o.tient > 0 ? dt * (loin(o, pos) < .6 ? 3 : 1) : -dt) / DUREE, 0, 1); if (!o.k && !vus.has(o)) actifs.delete(o); }
    f.liste = [...actifs]; return f.liste; };
  f.remet = () => { for (const o of actifs) o.k = o.tient = 0; actifs.clear(); f.liste = []; avant = null; };
  return f;
}
