// Ce qui passe entre la camera et le tank, ou tout pres de l'objectif, s'efface en 0,2 s, puis revient. Sans image : la liste des boites a effacer et leur part effacee.
// Les vrais murs ne s'effacent jamais : on ne voit donc jamais l'interieur vide d'un immeuble. La camera les evite.
const DUR = /^([A-Z]\d+$|taxi|berline|petite|camionnette|gravats|eboulis|viaduc|rempart|tour du|immeuble|eglise|pile du pont|pont routier|fontaine|herisson|bloc|sacs|relief de facade)/, borne = (v, a, b) => v < a ? a : v > b ? b : v;
export const mou = s => s.mou ??= !DUR.test(s.nom);   // vrai : la camera le traverse et il s'efface
export const DUREE = .2, PRES = 3.6, TIENT = 3.5;   // s ; m ; s : un objet efface le reste au moins ce temps, sinon il clignote. Il ne revient qu'une fois nettement hors de la zone genante

// numeros des objets, pour le dessin : quel objet une piece du decor (boite b ; triangles q a partir de n) compose-t-elle ? 0 : aucun, elle reste toujours dessinee.
// Une grande piece (auvent, panneau) couvre plusieurs objets : elle recoit un numero a elle, note dans liens, et s'efface des que l'un d'eux s'efface.
export function creeNumeros(monde, { objets: O }) {
  const T = 2, G = new Map(), corps = new Map(), pose = (M, x0, z0, x1, z1, o) => { for (let i = Math.floor(x0 / T); i <= Math.floor(x1 / T); i++) for (let j = Math.floor(z0 / T); j <= Math.floor(z1 / T); j++) { const k = i * 4096 + j; if (!M.has(k)) M.set(k, []); M.get(k).push(o); } }, cle = (x, z) => Math.floor(x / T) * 4096 + Math.floor(z / T);
  for (const o of O) pose(G, o.b[0] - .2, o.b[2] - .2, o.b[3] + .2, o.b[5] + .2, o); for (const s of monde.solides) if (!mou(s) && s.type === 'boite' && s.h > 5) pose(corps, s.x - s.r, s.z - s.r, s.x + s.r, s.z + s.r, s);
  const liens = new Map(), connus = new Map();   // numero de la piece : objets couverts
  const dur = c => (corps.get(cle(c[0], c[2])) || []).some(s => { const x = c[0] - s.x, z = c[2] - s.z; return Math.abs(x * s.ux + z * s.uz) < s.a + .04 && Math.abs(z * s.ux - x * s.uz) < s.b + .04 && c[1] < s.h + .04; }), ecart = (o, c) => Math.max(o.b[0] - c[0], c[0] - o.b[3], o.b[1] - c[1], c[1] - o.b[4], o.b[2] - c[2], c[2] - o.b[5]);
  const lie = l => { const k = l.map(o => o.id).sort((x, y) => x - y).join(); let i = connus.get(k); if (!i) { connus.set(k, i = O.length + 1 + connus.size); liens.set(i, l); } return i; };
  const numero = (b, q, n) => { const c = [0, 1, 2].map(i => (b[i] + b[i + 3]) / 2); let id = 0, m = 1e9; for (const o of G.get(cle(c[0], c[2])) || []) { const e = ecart(o, c); if (e > .14) continue;   // le milieu de la piece est dans l'objet
      let d = 0; if (o.n !== 'pied') for (let i = 0; i < 3; i++) d = Math.max(d, o.b[i] - b[i], b[i + 3] - o.b[i + 3]); if (d < .8 && d + e < m) { m = d + e; id = o.id; } }   // et elle n'en depasse pas de plus de 80 cm
    if (id) return dur(c) ? 0 : id;   // le corps d'un immeuble ne s'efface jamais
    // sinon, points tous les 40 cm sur la piece : il en faut la moitie dans des objets, et moins de 30 % dans un mur
    let pres = false; for (let i = Math.floor(b[0] / T); i <= Math.floor(b[3] / T) && !pres; i++) for (let j = Math.floor(b[2] / T); j <= Math.floor(b[5] / T) && !pres; j++) pres = (G.get(i * 4096 + j) || []).some(o => [0, 1, 2].every(k => b[k] < o.b[k + 3] + .14 && b[k + 3] > o.b[k] - .14)); if (!pres) return 0;
    const vus = new Map(); let N = 0, dans = 0, murs = 0; for (let i = n; i < q.length; i += 9) { const u = [0, 1, 2].map(j => q[i + 3 + j] - q[i + j]), v = [0, 1, 2].map(j => q[i + 6 + j] - q[i + j]), k = Math.max(1, Math.min(30, Math.ceil(Math.max(Math.hypot(...u), Math.hypot(...v)) / .4))); for (let a = 0; a < k; a++) for (let e = 0; e < k - a; e++) { const p = [0, 1, 2].map(j => q[i + j] + u[j] * (a + 1 / 3) / k + v[j] * (e + 1 / 3) / k); N++; let bon = false; for (const o of G.get(cle(p[0], p[2])) || []) if (ecart(o, p) < .14) { vus.set(o, (vus.get(o) || 0) + 1); bon = true; } if (bon) dans++; if (bon && dur(p)) murs++; } }
    if (dans < N * .5 || murs > N * .3) return 0; const l = [...vus].sort((x, y) => y[1] - x[1]); return l.length > 1 ? lie(l.map(x => x[0])) : l[0][0].id; }; return { numero, liens };
}
// boites qui se touchent reunies en objets d'au plus 4 m : une enseigne s'efface d'un bloc
function objets(monde) {
  const B = []; for (const s of monde.pendus) if (mou(s)) B.push([s.x0, s.y0, s.z0, s.x1, s.y1, s.z1, /toile|enseigne|cable|fanions|linge/.test(s.nom) ? s.nom : 'x']);
  let groupe = 0; for (const s of monde.solides) if (mou(s)) { groupe++; const L = s.nom === 'arbre' ? .45 : s.nom === 'lampadaire' || s.nom === 'feu' ? .4 : s.nom === 'portique' ? .9 : 0, rx = s.type === 'disque' ? s.r + L : Math.abs(s.a * s.ux) + Math.abs(s.b * s.uz), rz = s.type === 'disque' ? s.r + L : Math.abs(s.a * s.uz) + Math.abs(s.b * s.ux); const nx = Math.ceil(rx / 2), nz = Math.ceil(rz / 2); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) B.push([s.x - rx + 2 * rx * i / nx, .15, s.z - rz + 2 * rz * j / nz, s.x - rx + 2 * rx * (i + 1) / nx, s.h + .1, s.z - rz + 2 * rz * (j + 1) / nz, 'pied', groupe]); }   // une longue cloture : reperee par morceaux de 4 m, mais elle s'efface entiere
  const T = 2, G = new Map(), O = [], cases = (b, f) => { for (let i = Math.floor((b[0] - .1) / T); i <= Math.floor((b[3] + .1) / T); i++) for (let j = Math.floor((b[2] - .1) / T); j <= Math.floor((b[5] + .1) / T); j++) f(i * 4096 + j); };
  B.sort((a, b) => a[0] - b[0] || a[2] - b[2] || a[1] - b[1]);
  for (const b of B) { let bon = null; if (b[6] !== 'pied') cases(b, k => { if (!bon) for (const o of G.get(k) || []) if (o.n === b[6] && [0, 1, 2].every(i => b[i] <= o.b[i + 3] + .06 && b[i + 3] >= o.b[i] - .06 && Math.max(b[i + 3], o.b[i + 3]) - Math.min(b[i], o.b[i]) < 4)) { bon = o; break; } });
    if (bon) for (let i = 0; i < 3; i++) { bon.b[i] = Math.min(bon.b[i], b[i]); bon.b[i + 3] = Math.max(bon.b[i + 3], b[i + 3]); } else O.push(bon = { n: b[6], b: b.slice(0, 6), g: b[7] || 0, k: 0, vu: 0, tient: 0 });
    cases(bon.b, k => { let l = G.get(k); if (!l) G.set(k, l = new Set()); l.add(bon); }); }
  O.forEach((o, i) => { o.id = i + 1; }); return { O, G, T };
}
export function creeFondu(monde) {
  const { O, G, T } = objets(monde), actifs = new Set(), f = { liste: [], objets: O }; let tour = 0, avant = null;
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
    for (const o of vus) actifs.add(o); for (const o of actifs) { if (vus.has(o)) o.tient = TIENT; else o.tient = o.tient > 0 && (pres(o.b) < PRES + 1.4 || coupe(o.b, pos, d, l, 2)) ? Math.max(.4, o.tient - dt) : o.tient - dt; o.k = borne(o.k + (o.tient > 0 ? dt : -dt) / DUREE, 0, 1); if (!vus.has(o)) o.m = loin(o.b, pos); if (!o.k && !vus.has(o)) actifs.delete(o); }
    f.liste = [...actifs]; return f.liste; };
  f.remet = () => { for (const o of actifs) o.k = o.tient = 0; actifs.clear(); f.liste = []; avant = null; };
  return f;
}
