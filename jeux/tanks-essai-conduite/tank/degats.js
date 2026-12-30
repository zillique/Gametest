// Degats du tank : jupes tordues ou arrachees, chenille rompue, roues deposees, tourelle arrachee. Tout est calcule a partir de la forme intacte, avec un avancement de 0 a 1 : aucun saut.
import * as THREE from 'three';
const V = (f, l, z) => new THREE.Vector3(l, z, f), lisse = k => k * k * (3 - 2 * k), borne = k => Math.min(1, Math.max(0, k));
const JF = [[3.18, 1.86], [1.84, .70], [.68, -.46], [-.48, -1.62], [-1.64, -3.02]], HAUT = 1.285, BAS = .66;
// jupes touchees selon l'etat. tombe : couchee au sol (f, l, lacet, appui) ; pend : tenue par une seule charniere, celle de derriere ou celle de devant (angle, ecart, 1 = devant) ; ouvre : soulevee vers l'exterieur (angle, travers) ; plie : bas releve vers l'exterieur (courbure, bout le plus touche)
export const TOMBEES = { abime: [2], detruit: [4, 6] };   // celles qui finissent au sol
export const JUPES = {
  abime: { 2: ['tombe', .75, 2.72, .32, .03], 3: ['plie', 1.5, 1] },
  detruit: { 0: ['ouvre', .42, .10], 4: ['tombe', -4.0, 2.05, -.5, .05], 6: ['tombe', 1.75, -2.95, -.38, .04], 7: ['pend', -.34, .17, 1], 8: ['pend', .30, .12] },
};
const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _e = new THREE.Euler(), _c = new THREE.Vector3(), _d = new THREE.Vector3();
function bouge(p, i, r, k, sol) { // p : point dans le repere de la caisse, modifie sur place
  const s = i < 5 ? 1 : -1, [f0, f1] = JF[i % 5], [genre, a, b, c, d] = r;
  const elan = 1.45 * lisse(borne(k / .13)) * (1 - lisse(borne((k - .70) / .30)));   // l'explosion ouvre les jupes d'un coup : la roue passe dessous, puis elles retombent
  if (genre === 'tombe') { const g = Math.min(1, k * 1.25), y = g * g, m = lisse(borne(k)); _c.copy(V((f0 + f1) / 2, s * 1.77, (HAUT + BAS) / 2)); _q.setFromEuler(_e.set(0, c * m, s * (Math.PI / 2 - .04) * lisse(borne(k * 1.15)), 'YXZ')); p.sub(_c).applyQuaternion(_q).add(_d.set(_c.x + (b - _c.x) * m, _c.y + (sol + d + .03 - _c.y) * y, _c.z + (a - _c.z) * m)); }
  else if (genre === 'pend') { _c.copy(V(c ? f0 - .12 : f1 + .12, s * 1.755, HAUT)); _q.setFromEuler(_e.set(a * k, 0, s * (b * k + (c ? elan : 0)), 'ZXY')); p.sub(_c).applyQuaternion(_q).add(_c); }
  else if (genre === 'ouvre') { _c.copy(V((f0 + f1) / 2, s * 1.755, HAUT)); _q.setFromEuler(_e.set(b * k, 0, s * (a * k + elan), 'ZXY')); p.sub(_c).applyQuaternion(_q).add(_c); }
  else { const h = HAUT - .06 - p.y; if (h > 0) { let u = (p.z - f1) / (f0 - f1); if (b < 0) u = 1 - u; const K = a * k * (.12 + 1.0 * u * u) * (1 + .22 * Math.sin(u * 9 + i)), ph = K * h, e = (p.x * s - 1.77); if (Math.abs(ph) > 1e-4) { const sx = (1 - Math.cos(ph)) / K, sy = Math.sin(ph) / K; p.x = s * (1.77 + sx + e * Math.cos(ph)); p.y = HAUT - .06 - sy + e * Math.sin(ph); } } }
  return p;
}
// caisse que l'on peut deformer
export function caisseSouple({ geometry: g, piece }) {
  const A = { position: [], normal: [], uv: [], piece: [] }, v = new THREE.Vector3(), a = g.attributes, I = Array.from(g.index.array);
  for (let i = 0; i < a.position.count; i++) { v.fromBufferAttribute(a.position, i); A.position.push(v.x, v.y, v.z); v.fromBufferAttribute(a.normal, i).normalize(); A.normal.push(v.x, v.y, v.z); A.uv.push(a.uv.getX(i), a.uv.getY(i)); A.piece.push(Math.round(piece.getX(i) * 16) - 1); }
  const P0 = new Float32Array(A.position), N0 = new Float32Array(A.normal), n = P0.length / 3, geo = new THREE.BufferGeometry(); geo.setIndex(I); geo.setAttribute('position', new THREE.BufferAttribute(P0.slice(), 3)); geo.setAttribute('normal', new THREE.BufferAttribute(N0.slice(), 3)); geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(A.uv), 2)); geo.setAttribute('aRepos', new THREE.BufferAttribute(P0, 3)); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 6);
  const parJupe = Array.from({ length: 10 }, () => []); A.piece.forEach((k, i) => k >= 0 && parJupe[k].push(i)); const avant = new Array(10).fill(''), p = new THREE.Vector3(), t1 = new THREE.Vector3(), t2 = new THREE.Vector3(), N = new THREE.Vector3(), E = 2e-3;
  // une jupe tombee est dessinee a part, avec les memes points : la caisse perd ses triangles, l'autre objet ne prend que ceux-la. Aucun triangle en double.
  const tri = Array.from({ length: 11 }, () => []), listes = {}; for (let t = 0; t < I.length; t += 3) tri[A.piece[I[t]] + 1].push(I[t], I[t + 1], I[t + 2]);
  const indices = cle => listes[cle] ||= new THREE.BufferAttribute((n > 65535 ? Uint32Array : Uint16Array).from(tri.flatMap((l, i) => (cle[0] === '-') !== cle.slice(1).split(',').includes(String(i - 1)) ? l : [])), 1), parts = {}, entier = geo.index;
  return { geo, triangles: I.length / 3, detache(l) { const x = l.length ? indices('-' + l) : entier; if (geo.index !== x) geo.setIndex(x); }, part(l) { return parts[l] ||= (() => { const g = new THREE.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(indices('+' + l)); g.boundingSphere = geo.boundingSphere; return g; })(); }, maj(ordres, sol) { // ordres : { jupe: [[regle, avancement], ...] }
    let change = false; for (let j = 0; j < 10; j++) { const o = (ordres[j] || []).filter(q => q[1] > 0), c = JSON.stringify([o, sol]); if (c === avant[j]) continue; avant[j] = c; change = true;
      const F = q => { for (const [r, k] of o) bouge(q, j, r, k, sol); return q; };
      for (const i of parJupe[j]) { p.fromArray(P0, i * 3); N.fromArray(N0, i * 3); if (o.length) { t1.set(Math.abs(N.x) > .6 ? 0 : 1, Math.abs(N.x) > .6 ? 1 : 0, 0).cross(N).normalize(); t2.crossVectors(N, t1); t1.multiplyScalar(E).add(p); t2.multiplyScalar(E).add(p); F(t1); F(t2); F(p); N.crossVectors(t1.sub(p), t2.sub(p)).normalize(); } geo.attributes.position.setXYZ(i, p.x, p.y, p.z); geo.attributes.normal.setXYZ(i, N.x, N.y, N.z); } }
    if (change) geo.attributes.position.needsUpdate = geo.attributes.normal.needsUpdate = true; } };
}
// chenille rompue devant : le bas reste sous les roues et s'etale vers l'avant, le haut se detend sur les rouleaux. Rend [f, z, angle, ecart, lacet, roulis] par maillon, du bout avant au bout libre du haut.
export function rompue(R, N, baisse, roues, l0 = 0) {
  const e = R.ep_int, P = [], pt = (f, z) => P.push([f, z]), sol = R.ep_ext, rb = R.pas * R.dents / 2 / Math.PI, B = [R.barbotin[0], R.barbotin[1] - baisse];
  for (let f = 4.75 + l0; f > R.roues[6][0]; f -= .05) pt(f, sol + (f > 2.6 ? .012 + .012 * Math.sin(f * 7) : 0) + (f > 4.3 + l0 ? (f - 4.3 - l0) * .22 : 0));
  const c6 = R.roues[6], th = Math.atan2(B[1] - c6[1], c6[0] - B[0]) + Math.asin((R.rr + e - rb) / Math.hypot(B[0] - c6[0], B[1] - c6[1]));   // pente du brin entre la derniere roue et le barbotin
  { const c = c6, r = R.rr + e + .014; for (let a = -Math.PI / 2; a > -Math.PI / 2 - th; a -= .05) pt(c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)); }
  for (let a = -Math.PI / 2 - th; a > -Math.PI * 1.5 - .15; a -= .06) pt(B[0] + rb * Math.cos(a), B[1] + rb * Math.sin(a));
  // le haut : detendu, il pose sur les rouleaux et sur la poulie, avec un creux entre deux appuis, puis il pend devant la poulie
  const rp = Math.hypot(R.rp + e, R.pas / 2) + .004, I = [R.poulie[0], R.poulie[1] - baisse], ap = [...R.rouleaux.map(([f, z]) => [f, z - baisse + R.rt + e + .006]).sort((a, b) => a[0] - b[0]), [I[0], I[1] + rp]];
  { let a = P.at(-1); ap.forEach((b, k) => { const g = b[0] - a[0], creux = k ? (k === ap.length - 1 ? .035 : .045 + .02 * Math.sin(k * 2)) : .02; for (let f = .04; f <= g; f += .04) { const u = f / g; pt(a[0] + f, a[1] + (b[1] - a[1]) * lisse(u) - creux * Math.sin(Math.PI * u) ** 2); } a = b; }); for (let t = Math.PI / 2 - .06; t > -.2; t -= .06) pt(I[0] + rp * Math.cos(t), I[1] + rp * Math.sin(t)); }
  const out = []; let q = P[0], j = 0, posee = -1; const pins = [q]; while (pins.length <= N) { while (j < P.length - 1 && Math.hypot(P[j + 1][0] - q[0], P[j + 1][1] - q[1]) < R.pas) j++; if (j >= P.length - 1) { q = [q[0] + .05, q[1] - .16]; pins.push(q); continue; } const a = posee === j ? q : P[j], b = P[j + 1]; posee = j; let lo = 0, hi = 1; for (let k = 0; k < 18; k++) { const m = (lo + hi) / 2; Math.hypot(a[0] + (b[0] - a[0]) * m - q[0], a[1] + (b[1] - a[1]) * m - q[1]) < R.pas ? lo = m : hi = m; } q = [a[0] + (b[0] - a[0]) * lo, a[1] + (b[1] - a[1]) * lo]; pins.push(q); }
  for (let i = 0; i < N; i++) { const a = pins[i], b = pins[i + 1], f = (a[0] + b[0]) / 2, u = Math.max(0, f - 2.55), dev = .055 * u * u, bas = i < 40; out.push([f, (a[1] + b[1]) / 2, Math.atan2(a[1] - b[1], a[0] - b[0]), bas ? dev : 0, bas ? .11 * u : 0, 0]); }
  return out;
}
