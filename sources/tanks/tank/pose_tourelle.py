"""Pose la tourelle arrachee sur la caisse : elle descend le plus bas possible sans rien traverser. python pose_tourelle.py <dossier>   (ecrit ruine dans reperes.json)
Choix de depart : decalage avant et gauche, lacet, angle du canon. Le reste (hauteur, roulis, tangage) est calcule."""
import sys, json, math; import numpy as np, bpy; from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree; from scipy.optimize import minimize
S = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f'{S}/tank.blend'); ob = bpy.data.objects; R = json.load(open(f'{S}/reperes.json')); rng = np.random.default_rng(3); TROU = 1.02
def geo(n): o = ob[n]; o.data.calc_loop_triangles(); return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]), np.array([t.vertices for t in o.data.loop_triangles])
Vc, Fc = geo('caisse'); A = BVHTree.FromPolygons([Vector(v) for v in Vc], [tuple(map(int, f)) for f in Fc]); PASG = .02; X0, Y0 = -3.2, -7.2; NX, NY = 320, 720; H = np.zeros((NX, NY), np.float32)
SOL = .10   # la caisse est affaissee de 10 cm : le sol est a +0,10 dans son repere
for i in range(NX):
    for j in range(NY):
        x, y = X0 + i * PASG, Y0 + j * PASG; h = A.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))[0]; H[i, j] = max(SOL, h.z if h else -9)
        if math.hypot(x, y) < TROU: H[i, j] = .75      # le rond de la tourelle est ouvert
import scipy.ndimage as nd; H = nd.maximum_filter(H, 3)
def el(e): p = Vector((R['piv_c'][1], -R['piv_c'][0], R['piv_c'][2])); return np.array(Matrix.Translation(p) @ Matrix.Rotation(-math.radians(e), 4, 'X') @ Matrix.Translation(-p))
def nuage(e):
    pts = []
    for n in ('tourelle', 'masque', 'tube'):
        V, F = geo(n)
        if n != 'tourelle': m = el(e); V = V @ m[:3, :3].T + m[:3, 3]
        a = V[F]; s = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); k = rng.choice(len(F), 30000, p=s / s.sum()); u, v = rng.random((2, 30000)); w = u + v > 1; u[w], v[w] = 1 - u[w], 1 - v[w]; pts += [V, a[k, 0] + (a[k, 1] - a[k, 0]) * u[:, None] + (a[k, 2] - a[k, 0]) * v[:, None]]
    return np.concatenate(pts)
COM = np.array([0, -.15, 1.86])   # f = .15 : le canon pese vers l'avant
res = []
for f, l, yaw, e in json.loads(sys.argv[2]) if len(sys.argv) > 2 else [(-.6, 1.95, 12, -6)]:
    P = nuage(e) - COM
    def pose(r): cx, sx, cy, sy, cz, sz = (g(math.radians(a)) for a in (r[0], r[1], yaw) for g in (math.cos, math.sin)); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    def haut(r):
        q = P @ pose(r).T; i = np.clip(((q[:, 0] + l - X0) / PASG + .5).astype(int), 0, NX - 1); j = np.clip(((q[:, 1] - f - Y0) / PASG + .5).astype(int), 0, NY - 1); return float((H[i, j] - q[:, 2]).max())
    best = min((minimize(haut, d, method='Nelder-Mead', options=dict(xatol=.05, fatol=2e-4, initial_simplex=[d, (d[0] + 5, d[1]), (d[0], d[1] + 5)])) for d in ((0, 0), (12, 8), (-12, -8), (12, -8), (-12, 8), (0, 35), (0, -35), (10, 45), (-10, 45))), key=lambda q: q.fun)
    M = np.eye(4); M[:3, :3] = pose(best.x); M[:3, 3] = [l, -f, best.fun + .012]; M = M @ np.array(Matrix.Translation(Vector(-COM))); res.append(dict(f=f, l=l, lacet=yaw, canon=e, tangage=round(float(best.x[0]), 1), roulis=round(float(best.x[1]), 1), haut=round(float(best.fun), 3), M=[[round(float(v), 5) for v in q] for q in M])); print({k: v for k, v in res[-1].items() if k != 'M'}, flush=True)
json.dump(res, open(f'{S}/poses.json', 'w'))
if len(res) == 1: R['ruine'] = res[0]; json.dump(R, open(f'{S}/reperes.json', 'w'), indent=1)
