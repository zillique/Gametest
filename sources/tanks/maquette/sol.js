// Peint le sol (couleur) et la carte de l'eau, d'apres plan.json. Dessin par programme, aucune photo.
import { hasard } from './commun.js';
export function peindreSol(p, T = 4096) {
  const cv = document.createElement('canvas'); cv.width = cv.height = T; const g = cv.getContext('2d'), k = T / 90;
  g.scale(k, k); g.translate(45, 45);
  const R = hasard(77), rect = (x0, z0, x1, z1, c) => { g.fillStyle = c; g.fillRect(x0, z0, x1 - x0, z1 - z0); };
  const ligne = (pts, c, l) => { g.strokeStyle = c; g.lineWidth = l; g.lineJoin = 'round'; g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.stroke(); };
  const grain = (x0, z0, x1, z1, n, cols, t0, t1, a = .5) => { g.globalAlpha = a; for (let i = 0; i < n; i++) { g.fillStyle = cols[R() * cols.length | 0]; const t = t0 + (t1 - t0) * R() ** 2; g.beginPath(); g.ellipse(x0 + R() * (x1 - x0), z0 + R() * (z1 - z0), t, t * (.4 + R() * .6), R() * 3, 0, 7); g.fill(); } g.globalAlpha = 1; };
  const fissure = (x, z, a, l, c, w) => { const q = [[x, z]]; for (let i = 0; i < l; i++) { a += (R() - .5) * 1.2; x += Math.cos(a) * .35; z += Math.sin(a) * .35; q.push([x, z]); if (R() < .09 && l > 6) fissure(x, z, a + (R() < .5 ? 1 : -1), l / 2 | 0, c, w * .7); } ligne(q, c, w); };
  rect(-45, -45, 45, 45, '#8d7a5c'); grain(-45, -45, 45, 45, 5000, ['#a08a62', '#77684c', '#6f7f4a', '#b39a6e'], .1, 1.2, .35);
  // avenue des tours : bitume lisse bleu nuit
  rect(-7, -45, 7, -8, '#2c4150'); grain(-7, -45, 7, -8, 2600, ['#36505f', '#243643', '#3d5a68'], .05, .9, .4);
  rect(-5.6, -45, -2.4, -9, '#1f6e70'); grain(-5.6, -45, -2.4, -9, 500, ['#2a8080', '#195a5e'], .1, .5, .4);
  for (let z = -45; z < -14; z += 3.2) rect(2.4, z, 2.58, z + 1.7, '#f3ead2'); rect(-2.2, -45, -2.08, -13, '#ffcf3a'); rect(-1.95, -45, -1.83, -13, '#ffcf3a'); rect(6.6, -45, 6.7, -13, '#f3ead2');
  for (let x = -6.6; x < 6.6; x += 1.05) rect(x, -12.6, x + .6, -9.9, '#f6efdc');
  for (const t of [[-11, -7], [7, 11]]) { rect(t[0], -45, t[1], -9.9, '#b9c9c8'); for (let z = -45; z < -10; z += 1) for (let x = t[0]; x < t[1]; x += 1) { g.globalAlpha = .55; rect(x + .02, z + .02, x + .98, z + .98, ['#c6d4d1', '#aebfc0', '#d5ddd4', '#a3bcc0'][R() * 4 | 0]); g.globalAlpha = 1; } }
  // rue des neons : bitume violet craquele
  rect(10, -3.7, 45, 3.7, '#30284a'); grain(10, -3.7, 45, 3.7, 1800, ['#3d3360', '#251f3b', '#46366a', '#2b3358'], .05, .8, .45);
  for (let i = 0; i < 5; i++) { const x = 13 + R() * 28, z = -3 + R() * 4; rect(x, z, x + 1.5 + R() * 2.4, z + .8 + R(), '#221c36'); }
  for (let i = 0; i < 60; i++) fissure(10 + R() * 35, -3.7 + R() * 7.4, R() * 6.3, 10 + R() * 14 | 0, '#17122a', .035);
  for (let x = 11; x < 45; x += 4) { g.globalAlpha = .75; rect(x, -.07, x + 1.8, .07, '#37dccb'); g.globalAlpha = 1; } for (let z = -3.4; z < 3.4; z += .95) { g.globalAlpha = .8; rect(10.6, z, 12.4, z + .5, '#ff7ab8'); g.globalAlpha = 1; }
  for (const [a, b, c] of [[-10, -3.7, ['#4a5f86', '#5a7296', '#3f5378']], [3.7, 5.6, ['#7a4a74', '#8d5a84', '#684064']]]) { rect(10, a, 45, b, c[0]); for (let x = 10; x < 45; x += .4) for (let z = a; z < b; z += .4) { rect(x + .015, z + .015, x + .385, z + .385, c[R() * 3 | 0]); } const y = a < 0 ? -4.4 : 4.2; rect(10, y, 45, y + .3, '#e8bf35'); }
  // vieille ville : terre chaude sous les paves, trottoirs de pierre blonde
  rect(-15, 10, 13, 45, '#8a6444'); grain(-14, 10, 13, 45, 1500, ['#a07650', '#6f5038'], .05, .5, .4);
  for (const t of p.trottoirs.filter(t => t.quartier === 'vieille-ville')) for (let x = t.x0; x < t.x1; x += .5) for (let z = t.z0; z < t.z1; z += .7) rect(x + .02, z + .02, Math.min(t.x1, x + .48), Math.min(t.z1, z + .68), ['#e6cb98', '#d9b985', '#efd8aa', '#cfa878'][R() * 4 | 0]);
  // zone detruite : poussiere doree sur bitume casse
  rect(-45, -10, -10, 10, '#b08d60'); grain(-45, -10, -10, 10, 4800, ['#c9a574', '#96764f', '#d8b888', '#7f6a55', '#a87f58'], .08, 1.1, .4);
  for (let i = 0; i < 26; i++) { const x = -44 + R() * 32, z = -4 + R() * 8, n = 6; g.fillStyle = ['#8a7262', '#96806a', '#7c6860'][i % 3]; g.beginPath(); for (let j = 0; j < n; j++) { const a = j / n * 6.28, r = .7 + R() * 1.5; g.lineTo(x + Math.cos(a) * r * 1.5, z + Math.sin(a) * r); } g.fill(); }
  for (let i = 0; i < 40; i++) fissure(-45 + R() * 34, -4.6 + R() * 9, R() * 6.3, 12, '#5a4632', .05);
  for (const c of p.crateres) { const d = g.createRadialGradient(c.x, c.z, .1, c.x, c.z, c.r * 1.7); d.addColorStop(0, 'rgba(60,44,40,.95)'); d.addColorStop(.55, 'rgba(92,64,46,.8)'); d.addColorStop(1, 'rgba(92,64,46,0)'); g.fillStyle = d; g.fillRect(c.x - 5, c.z - 5, 10, 10); }
  for (const t of p.trottoirs.filter(t => t.quartier === 'detruite')) for (let x = t.x0; x < t.x1; x += .8) for (let z = t.z0; z < t.z1; z += .8) rect(x + .03, z + .03, Math.min(t.x1, x + .77), Math.min(t.z1, z + .77), ['#d8b98c', '#c7a274', '#e2c79c', '#b8906a'][R() * 4 | 0]);
  // place : rosace de dalles autour de la statue
  const S = p.statue, C = p.place.couleurs; g.save(); g.beginPath(); g.rect(-10.2, -10, 20.4, 20); g.clip(); rect(-11, -11, 11, 11, C[0]);
  for (let r = 14, i = 0; r > 1; r -= .55, i++) { const n = Math.max(8, Math.round(r * 5.5)); for (let j = 0; j < n; j++) { const a0 = (j + (i % 2) / 2) / n * 6.2832, a1 = a0 + 6.2832 / n - .012; const et = Math.floor((a0 / 6.2832 * 16)) % 2, an = [2, 3, 8, 9, 14, 15].includes(i); g.fillStyle = an ? C[2] : et ? C[1] : (R() < .5 ? C[3] : C[0]); g.globalAlpha = .75 + R() * .25; g.beginPath(); g.arc(S.x, S.z, r, a0, a1); g.arc(S.x, S.z, r - .5, a1, a0, true); g.fill(); } } g.globalAlpha = 1; g.restore();
  // rail : bande de paves sombres
  const V = p.rail, q = [...V.axe.map(a => [...a])]; for (let i = 0; i <= 12; i++) { const a = i / 12 * Math.PI / 2; q.push([V.courbe.cx + V.courbe.r * Math.cos(a), V.courbe.cz + V.courbe.r * Math.sin(a)]); } q.push(...V.suite); g.globalAlpha = .55; ligne(q.slice(1), '#4a4a58', 2.5); g.globalAlpha = 1;
  // traces de chenilles et brulures
  const trace = pts => { for (const d of [-1.45, 1.45]) { g.setLineDash([.12, .1]); g.globalAlpha = .4; const o = pts.map((a, i) => { const b = pts[Math.min(i + 1, pts.length - 1)], c = pts[Math.max(i - 1, 0)], l = Math.hypot(b[0] - c[0], b[1] - c[1]); return [a[0] - (b[1] - c[1]) / l * d, a[1] + (b[0] - c[0]) / l * d]; }); ligne(o, '#2a1d14', .5); g.setLineDash([]); g.globalAlpha = 1; } };
  trace([[-42, 0], [-30, 1.6], [-18, -1.4], [-9, -.6], [-5, 1], [-1.5, 5], [0, 10], [.2, 20]]); trace([[2.6, -40], [2.6, -14], [3.4, -8], [7, -2], [12, .4], [30, .4]]);
  grain(-45, -9, 0, 6, 26, ['#2a1c14'], .4, 1.5, .28); grain(-10, -10, 10, 10, 260, ['#5a4030', '#f4e2be'], .03, .28, .35);
  // carte de l'eau : rouge = flaque, vert = bitume mouille
  const T2 = 2048, cw = document.createElement('canvas'); cw.width = cw.height = T2; const w = cw.getContext('2d'); w.scale(T2 / 90, T2 / 90); w.translate(45, 45); w.fillStyle = '#000'; w.fillRect(-45, -45, 90, 90);
  const m = (x0, z0, x1, z1, v) => { w.fillStyle = `rgb(0,${v},0)`; w.fillRect(x0, z0, x1 - x0, z1 - z0); }; m(-7, -45, 7, -8, 200); m(10, -3.7, 45, 3.7, 255); m(-10, -10, 10, 10, 60);
  w.globalCompositeOperation = 'lighter'; w.filter = 'blur(2.2px)'; const forme = (x, z, a, b, o, gr) => { const Q = hasard(gr * 13 + 5), n = 14, pt = []; for (let i = 0; i < n; i++) { const t = i / n * 6.2832, r = .72 + Q() * .42; pt.push([Math.cos(t) * a * r, Math.sin(t) * b * r]); } w.save(); w.translate(x, z); w.rotate(-o * Math.PI / 180); w.fillStyle = '#f00'; w.beginPath(); for (let i = 0; i < n; i++) { const A = pt[i], B = pt[(i + 1) % n], M = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2]; i ? w.quadraticCurveTo(...A, ...M) : w.moveTo(...M); } w.quadraticCurveTo(...pt[0], (pt[0][0] + pt[1][0]) / 2, (pt[0][1] + pt[1][1]) / 2); w.fill(); w.restore(); };
  for (const f of p.flaques) { forme(f.x, f.z, f.rx, f.rz, f.angle, f.graine); if (f.rx * f.rz > 3) for (let i = 0; i < 3; i++) forme(f.x + (hasard(f.graine * 7 + i)() - .5) * f.rx * 2.6, f.z + (hasard(f.graine * 9 + i)() - .5) * f.rz * 2.6, .5, .28, 0, i + f.graine); }
  return { couleur: cv, eau: cw };
}
