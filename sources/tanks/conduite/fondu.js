// Ce qui passe entre la camera et le tank, ou tout pres de l'objectif, s'efface en 0,2 s, puis revient. Sans image : la liste des boites a effacer et leur part effacee.
// Les vrais murs ne s'effacent jamais : on ne voit donc jamais l'interieur vide d'un immeuble. La camera les evite.
const DUR = /^([A-Z]\d+$|taxi|berline|petite|camionnette|gravats|eboulis|viaduc|rempart|tour du|immeuble|eglise|pile du pont|pont routier|fontaine|herisson|bloc|sacs)/, borne = (v, a, b) => v < a ? a : v > b ? b : v;
export const mou = s => s.mou ??= !DUR.test(s.nom);   // vrai : la camera le traverse et il s'efface
export const DUREE = .2, PRES = 3.6, MAXI = 32;

// boites qui se touchent reunies en objets d'au plus 4 m : une enseigne s'efface d'un bloc
function objets(monde) {
  const B = []; for (const s of monde.pendus) if (mou(s)) B.push([s.x0, s.y0, s.z0, s.x1, s.y1, s.z1, /toile|enseigne|cable|fanions|linge/.test(s.nom) ? s.nom : 'x']);
  for (const s of monde.solides) if (mou(s)) { const L = s.nom === 'arbre' ? .45 : s.nom === 'lampadaire' || s.nom === 'feu' ? .4 : s.nom === 'portique' ? .9 : 0, rx = s.type === 'disque' ? s.r + L : Math.abs(s.a * s.ux) + Math.abs(s.b * s.uz), rz = s.type === 'disque' ? s.r + L : Math.abs(s.a * s.uz) + Math.abs(s.b * s.ux); const nx = Math.ceil(rx / 2), nz = Math.ceil(rz / 2); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) B.push([s.x - rx + 2 * rx * i / nx, .15, s.z - rz + 2 * rz * j / nz, s.x - rx + 2 * rx * (i + 1) / nx, s.h + .1, s.z - rz + 2 * rz * (j + 1) / nz, 'pied']); }   // une longue cloture : par morceaux de 4 m
  const T = 2, G = new Map(), O = [], cases = (b, f) => { for (let i = Math.floor((b[0] - .1) / T); i <= Math.floor((b[3] + .1) / T); i++) for (let j = Math.floor((b[2] - .1) / T); j <= Math.floor((b[5] + .1) / T); j++) f(i * 4096 + j); };
  B.sort((a, b) => a[0] - b[0] || a[2] - b[2] || a[1] - b[1]);
  for (const b of B) { let bon = null; if (b[6] !== 'pied') cases(b, k => { if (!bon) for (const o of G.get(k) || []) if (o.n === b[6] && [0, 1, 2].every(i => b[i] <= o.b[i + 3] + .06 && b[i + 3] >= o.b[i] - .06 && Math.max(b[i + 3], o.b[i + 3]) - Math.min(b[i], o.b[i]) < 4)) { bon = o; break; } });
    if (bon) for (let i = 0; i < 3; i++) { bon.b[i] = Math.min(bon.b[i], b[i]); bon.b[i + 3] = Math.max(bon.b[i + 3], b[i + 3]); } else O.push(bon = { n: b[6], b: b.slice(0, 6), k: 0, vu: 0 });
    cases(bon.b, k => { let l = G.get(k); if (!l) G.set(k, l = new Set()); l.add(bon); }); }
  return { O, G, T };
}
export function creeFondu(monde) {
  const { O, G, T } = objets(monde), actifs = new Set(), f = { liste: [], murs: [], objets: O }; let tour = 0, avant = null;
  const murs = monde.solides.filter(s => !mou(s) && s.type === 'boite' && s.h > 5);
  // distance d'un point a une boite
  const loin = (b, p) => Math.hypot(...[0, 1, 2].map(i => Math.max(b[i] - p[i], 0, p[i] - b[i + 3])));
  // la boite grossie de m coupe-t-elle le segment a, a + d * l ?
  const coupe = (b, a, d, l, m) => { let t0 = 0, t1 = l; for (let i = 0; i < 3; i++) { const v = 1 / (d[i] || 1e-9); let u = (b[i] - m - a[i]) * v, w = (b[i + 3] + m - a[i]) * v; if (u > w) [u, w] = [w, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, w); if (t0 > t1) return false; } return true; };
  // pos, dir : camera ; e : tank. Rend la liste des boites { b, k } ; k = 1 : tout a fait effacee
  f.maj = (dt, pos, dir, e) => {
    const but = [e.x, e.y + 1.5, e.z], v = but.map((t, i) => t - pos[i]), L = Math.hypot(...v), d = v.map(t => t / L), l = Math.max(0, L - 3.2), vus = new Set(); tour++;
    // ou sera la camera dans deux dixiemes de seconde, en tournant autour du tank : l'effacement commence avant l'arrivee
    const R = pos.map((p, i) => p - but[i]), rot = Math.atan2(R[0], R[2]), rayon = Math.hypot(R[0], R[2]); let va = 0, vr = 0, vy = 0, vx = 0, vz = 0; if (avant && dt > 0) { va = Math.atan2(Math.sin(rot - avant[0]), Math.cos(rot - avant[0])) / dt; vr = (rayon - avant[1]) / dt; vy = (pos[1] - avant[2]) / dt; vx = (e.x - avant[3]) / dt; vz = (e.z - avant[4]) / dt; } avant = [rot, rayon, pos[1], e.x, e.z];
    const lieux = [pos]; if (Math.abs(va) * rayon + Math.abs(vr) + Math.hypot(vx, vz) > 1) for (const t of [.08, .16, .24, .32, .4]) { const a = rot + borne(va * t, -1.2, 1.2), r = Math.max(1, rayon + vr * t); lieux.push([but[0] + vx * t + Math.sin(a) * r, pos[1] + borne(vy * t, -2, 2), but[2] + vz * t + Math.cos(a) * r]); }
    const pres = b => { let m = 99; for (const q of lieux) m = Math.min(m, loin(b, q)); return m; };
    const ici = (x, z, r) => { for (let i = Math.floor((x - r) / T); i <= Math.floor((x + r) / T); i++) for (let j = Math.floor((z - r) / T); j <= Math.floor((z + r) / T); j++) for (const o of G.get(i * 4096 + j) || []) if (o.vu !== tour) { o.vu = tour; const m = loin(o.b, pos), devant = [0, 1, 2].reduce((s, q) => s + Math.max((o.b[q] - pos[q]) * dir[q], (o.b[q + 3] - pos[q]) * dir[q]), 0) > 0; const mb = pres(o.b); if (devant && m < PRES || mb < (Math.abs(va) > .5 ? PRES : devant ? PRES : 1) || l > 0 && coupe(o.b, pos, d, l, .9)) { vus.add(o); o.m = Math.min(m, mb); } } };
    for (let t = 0; t <= l + 1.9; t += 2) ici(pos[0] + d[0] * Math.min(t, l), pos[2] + d[2] * Math.min(t, l), t ? 1.2 : PRES); for (const q of lieux) if (q !== pos) ici(q[0], q[2], PRES);
    for (const o of vus) actifs.add(o); for (const o of actifs) { o.k = borne(o.k + (vus.has(o) ? dt : -dt) / DUREE, 0, 1); if (!vus.has(o)) o.m = loin(o.b, pos); if (!o.k && !vus.has(o)) actifs.delete(o); }
    f.liste = [...actifs].sort((a, b) => a.m - b.m).slice(0, MAXI); f.murs = f.liste.length ? murs.map(s => [Math.hypot(s.x - pos[0], s.z - pos[2]) - s.r, s]).filter(a => a[0] < 6).sort((a, b) => a[0] - b[0]).slice(0, 6).map(a => a[1]) : []; return f.liste; };
  f.remet = () => { for (const o of actifs) o.k = 0; actifs.clear(); f.liste = []; avant = null; };
  return f;
}
