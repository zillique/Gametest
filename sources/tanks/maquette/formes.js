// Formes simples accumulees par matiere, puis reunies en quelques maillages.
import * as THREE from 'three';
import { zoneDe } from './commun.js';
const { Matrix4, Vector3 } = THREE; const cache = {};
export const lin = c => { if (Array.isArray(c)) return c; if (!cache[c]) { const k = new THREE.Color(c); cache[c] = [k.r, k.g, k.b]; } return cache[c]; };
export const varier = (c, r, a = .1) => { const k = lin(c), m = 1 + (r() - .5) * 2 * a, t = (r() - .5) * a * .5; return [k[0] * m * (1 + t), k[1] * m, k[2] * m * (1 - t)]; };
export const fois = (c, m) => lin(c).map(v => v * m);
export const meler = (a, b, t) => { a = lin(a); b = lin(b); return a.map((v, i) => v + (b[i] - v) * t); };
export const T = (x, y, z) => new Matrix4().makeTranslation(x, y, z), RX = a => new Matrix4().makeRotationX(a), RY = a => new Matrix4().makeRotationY(a), RZ = a => new Matrix4().makeRotationZ(a);
export const X = (...m) => m.reduce((a, b) => a.clone().multiply(b));
const v = new Vector3();
const COINS = [[1, 1, 1], [1, 1, -1], [1, -1, -1], [1, -1, 1], [-1, 1, -1], [-1, 1, 1], [-1, -1, 1], [-1, -1, -1]];
const FACES = [[[3, 2, 1, 0], [1, 0, 0]], [[7, 6, 5, 4], [-1, 0, 0]], [[5, 0, 1, 4], [0, 1, 0]], [[7, 2, 3, 6], [0, -1, 0]], [[6, 3, 0, 5], [0, 0, 1]], [[2, 7, 4, 1], [0, 0, -1]]];
export class Lot {
  constructor() { this.m = new Map(); this.zone = null; }
  // zone : morceau du decor des formes qui suivent (null = decide triangle par triangle)
  ici(x, z) { this.zone = zoneDe(x, z); } libre() { this.zone = null; }
  g(k) { let a = this.m.get(k); if (!a) this.m.set(k, a = { p: [], n: [], c: [], u: [], z: [] }); if (!a.z.length || a.z.at(-1)[1] !== this.zone) a.z.push([a.p.length / 9, this.zone]); return a; }
  tri(k, a, b, c, n, col, ua, ub, uc) { if (k === 'tissu') { const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]; if ((e[1] * f[2] - e[2] * f[1]) * n[0] + (e[2] * f[0] - e[0] * f[2]) * n[1] + (e[0] * f[1] - e[1] * f[0]) * n[2] < 0) [b, c, ub, uc] = [c, b, uc, ub]; } const g = this.g(k); for (const [q, u] of [[a, ua], [b, ub], [c, uc]]) { g.p.push(q[0], q[1], q[2]); g.n.push(n[0], n[1], n[2]); g.c.push(col[0], col[1], col[2]); g.u.push(u ? u[0] : 0, u ? u[1] : 0); } }
  // quadrilatere en repere F, sens inverse des aiguilles vu de face ; uv = [u0,v0,u1,v1]
  quad(k, F, a, b, c, d, col, uv) {
    col = lin(col); const q = [a, b, c, d].map(p => v.set(...p).applyMatrix4(F).toArray());
    const e = new Vector3(q[1][0] - q[0][0], q[1][1] - q[0][1], q[1][2] - q[0][2]), f = new Vector3(q[3][0] - q[0][0], q[3][1] - q[0][1], q[3][2] - q[0][2]), n = e.cross(f).normalize().toArray();
    const U = uv ? [[uv[0], uv[1]], [uv[2], uv[1]], [uv[2], uv[3]], [uv[0], uv[3]]] : [];
    this.tri(k, q[0], q[1], q[2], n, col, U[0], U[1], U[2]); this.tri(k, q[0], q[2], q[3], n, col, U[0], U[2], U[3]);
  }
  boite(k, F, x, y, z, sx, sy, sz, col, R) {
    col = lin(col); const M = R ? X(F, T(x, y, z), R) : F, o = R ? [0, 0, 0] : [x, y, z];
    const P = COINS.map(c => v.set(o[0] + c[0] * sx / 2, o[1] + c[1] * sy / 2, o[2] + c[2] * sz / 2).applyMatrix4(M).toArray());
    for (const [i, n] of FACES) { const w = v.set(...n).transformDirection(M).toArray(); this.tri(k, P[i[0]], P[i[1]], P[i[2]], w, col); this.tri(k, P[i[0]], P[i[2]], P[i[3]], w, col); }
  }
  // morceau : brique ou debris libre. Dessine comme une boite, sauf si on a prepare une liste (la page de conduite les dessine a part pour pouvoir les ecraser)
  morceau(...a) { if (this.morceaux) this.morceaux.push(a); else this.boite(...a); }
  cyl(k, F, x, y, z, r0, r1, h, n, col, R, bouts = true) { // axe y, pose sur y
    col = lin(col); const M = R ? X(F, T(x, y, z), R) : X(F, T(x, y, z)), s = (r0 - r1) / h, A = [], B = [], N = [];
    for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, c = Math.sin(a), d = Math.cos(a); A.push(new Vector3(c * r0, 0, d * r0).applyMatrix4(M).toArray()); B.push(new Vector3(c * r1, h, d * r1).applyMatrix4(M).toArray()); N.push(new Vector3(c, s, d).normalize().transformDirection(M).toArray()); }
    const g = this.g(k), pt = (p, q) => { g.p.push(...p); g.n.push(...q); g.c.push(...col); g.u.push(0, 0); };
    for (let i = 0; i < n; i++) { pt(A[i], N[i]); pt(A[i + 1], N[i + 1]); pt(B[i + 1], N[i + 1]); if (r1 > 0) { pt(A[i], N[i]); pt(B[i + 1], N[i + 1]); pt(B[i], N[i]); } }
    if (bouts) for (const [C, yy, d] of [[A, 0, -1], [B, h, 1]]) { if ((d > 0 ? r1 : r0) <= 0) continue; const o = new Vector3(0, yy, 0).applyMatrix4(M).toArray(), w = new Vector3(0, d, 0).transformDirection(M).toArray(); for (let i = 0; i < n; i++) d > 0 ? this.tri(k, o, C[i], C[i + 1], w, col) : this.tri(k, o, C[i + 1], C[i], w, col); }
  }
  boule(k, F, x, y, z, r, col, n = 10, sy = 1) {
    for (let j = 0; j < n / 2; j++) { const a = j / (n / 2) * Math.PI, b = (j + 1) / (n / 2) * Math.PI; const r0 = Math.sin(b) * r, r1 = Math.sin(a) * r, y0 = Math.cos(b) * r * sy, y1 = Math.cos(a) * r * sy; if (r0 > 1e-6 || r1 > 1e-6) this.cyl(k, F, x, y + y0, z, Math.max(r0, 1e-6), r1 < 1e-6 ? 0 : r1, y1 - y0, n, col, null, false); }
  }
  // poutre entre deux points du repere F
  poutre(k, F, a, b, l, h, col) { const A = new Vector3(...a), B = new Vector3(...b), d = B.clone().sub(A), L = d.length(); if (L < 1e-4) return; const up = Math.abs(d.y / L) > .99 ? new Vector3(1, 0, 0) : new Vector3(0, 1, 0); const z = d.multiplyScalar(1 / L), x = up.cross(z).normalize(), y = z.clone().cross(x); const M = new Matrix4().makeBasis(x, y, z).setPosition(A.add(B).multiplyScalar(.5)); this.boite(k, X(F, M), 0, 0, 0, l, h, L, col); }
  // contour (x,y) sens inverse des aiguilles, epaisseur de z0 a z1
  extrude(k, F, pts, z0, z1, col) {
    const s = pts.map(p => new THREE.Vector2(...p)); if (THREE.ShapeUtils.isClockWise(s)) { s.reverse(); pts = [...pts].reverse(); }
    col = lin(col); const w = (p, z) => v.set(p[0], p[1], z).applyMatrix4(F).toArray(), n1 = v.set(0, 0, 1).transformDirection(F).toArray(), n0 = n1.map(a => -a);
    for (const t of THREE.ShapeUtils.triangulateShape(s, [])) { this.tri(k, w(pts[t[0]], z1), w(pts[t[1]], z1), w(pts[t[2]], z1), n1, col); this.tri(k, w(pts[t[0]], z0), w(pts[t[2]], z0), w(pts[t[1]], z0), n0, col); }
    pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; this.quad(k, F, [p[0], p[1], z0], [q[0], q[1], z0], [q[0], q[1], z1], [p[0], p[1], z1], col); });
  }
  cable(k, a, b, f, e, col, n = 10) { let p = a; for (let i = 1; i <= n; i++) { const t = i / n, q = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - f * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t]; this.poutre(k, ID, p, q, e, e, col); p = q; } }
  // un maillage par matiere et par morceau du decor ; seul = tout dans le meme morceau
  maillages(matiere, seul = null) {
    const G = new THREE.Group(); for (const [k, a] of this.m) { const n = a.p.length / 9, part = new Map(); let j = 0; for (let t = 0; t < n; t++) { while (j + 1 < a.z.length && a.z[j + 1][0] <= t) j++; const z = seul ?? a.z[j][1] ?? zoneDe((a.p[t * 9] + a.p[t * 9 + 3] + a.p[t * 9 + 6]) / 3, (a.p[t * 9 + 2] + a.p[t * 9 + 5] + a.p[t * 9 + 8]) / 3); let l = part.get(z); if (!l) part.set(z, l = []); l.push(t); }
      for (const [z, l] of part) { const g = new THREE.BufferGeometry(); for (const [nom, s, d] of [['position', a.p, 3], ['normal', a.n, 3], ['color', a.c, 3], ['uv', a.u, 2]]) { const q = new Float32Array(l.length * 3 * d); for (let i = 0; i < l.length; i++) for (let e = 0; e < 3 * d; e++) q[i * 3 * d + e] = s[l[i] * 3 * d + e]; g.setAttribute(nom, new THREE.BufferAttribute(q, d)); }
        const m = new THREE.Mesh(g, matiere(k)); m.name = k; m.userData.zone = z; m.castShadow = !/^(lumiere|rayon|sol)/.test(k); m.receiveShadow = !/^(lumiere|rayon|enseigne)/.test(k); G.add(m); } } return G;
  }
  triangles() { let n = 0; for (const a of this.m.values()) n += a.p.length / 9; return n; }
}
export const ID = new Matrix4();
