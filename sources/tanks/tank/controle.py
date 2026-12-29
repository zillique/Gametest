"""Controle les seuils de FICHE-TANK.md qui se calculent sur la forme. python controle.py <dossier>   (ecrit aussi elev_min dans reperes.json)"""
import sys, os, json, math, subprocess; import numpy as np, bpy; from mathutils import Matrix, Vector; from mathutils.bvhtree import BVHTree
S = sys.argv[1]; ICI = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=f'{S}/tank.blend'); R = json.load(open(f'{S}/reperes.json')); ob = bpy.data.objects; mal = 0
def dit(ok, *a): global mal; mal += not ok; print('OK ' if ok else 'NON', *a, flush=True)
def pts(n): o = ob[n]; return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
def lay(n, k): return np.array([x.value for x in ob[n].data.attributes[k].data])
C, Tt = pts('caisse'), pts('tourelle')
L, l_, = C[:, 1].max() - C[:, 1].min(), C[:, 0].max() - C[:, 0].min()
cl = json.load(open(f'{S}/cles.json'))['tourelle']
# hauteur : sans antennes ni mitrailleuse. La mitrailleuse et les antennes sont des formes connues, reperees par leur place
me = ob['tourelle'].data; forme = lay('tourelle', 'forme'); hmax = {}
for p, f in zip(me.polygons, forme): hmax.setdefault(f, []).extend(p.vertices)
h = 0
for f, vs in hmax.items():
    q = Tt[vs]; antenne = abs(abs(q[:, 0].mean()) - .62) < .08 and q[:, 1].mean() > 1.9 and q[:, 2].min() > 2.19; mit = q[:, 2].min() > 2.2 and .30 < q[:, 0].mean() < .75 and -1.1 < q[:, 1].mean() < .45 and q[:, 2].max() > 2.32
    if not antenne and not mit: h = max(h, q[:, 2].max())
for n, v, c in (('longueur de caisse', L, 7.0), ('largeur', l_, 3.6), ('hauteur au toit', h, 2.4)): dit(abs(v / c - 1) <= .02, f'{n} : {v:.3f} m pour {c} (ecart {100 * (v / c - 1):+.1f} %)')
print('    bouche du canon a', R['bouche'][0], 'm ; garde au sol', round(min(z for z in C[(np.abs(C[:, 0]) < 1.07)][:, 2]), 3), 'm')
def arbre(noms, m=Matrix(), garde=None):
    V, F = [], []
    for n in noms:
        o = ob[n]; b = len(V); V += [m @ (o.matrix_world @ v.co) for v in o.data.vertices]; fo = lay(n, 'forme') if garde else None; F += [[b + i for i in p.vertices] for k, p in enumerate(o.data.polygons) if not garde or garde(n, fo[k], p)]
    return BVHTree.FromPolygons(V, F), V, F
piv = Vector((R['piv_c'][1], -R['piv_c'][0], R['piv_c'][2])); az = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z'); el = lambda e: Matrix.Translation(piv) @ Matrix.Rotation(-math.radians(e), 4, 'X') @ Matrix.Translation(-piv)
AC = arbre(['caisse'])[0]
def gonfle(e): # canon epaissi de 2 cm, pour garder une marge
    V, F = [], []
    for n in ('masque', 'tube'):
        o = ob[n]; b = len(V); V += [o.matrix_world @ (v.co + v.normal * e) for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons]
    return V, F
VG, FG = gonfle(.02); V0, F0 = gonfle(0); lo = []
for a in range(0, 360, 5):
    e = -8.
    while e < 20:
        m = az(a) @ el(e)
        if not BVHTree.FromPolygons([m @ v for v in VG], FG).overlap(AC): break
        e += .5
    lo.append(e)
R['elev_min'] = lo; json.dump(R, open(f'{S}/reperes.json', 'w'), indent=1); print('    angle le plus bas du canon, tous les 5 degres :', lo)
TB, TV, TF = arbre(['tourelle'])
for a in (0, 45, 90, 135, 180, 225, 270, 315): t = BVHTree.FromPolygons([az(a) @ v for v in TV], TF).overlap(AC); dit(not t, f'tourelle a {a} degres : {len(t)} triangles qui traversent la caisse')
for a in (0, 45, 90, 180): dit(lo[a // 5] < 20, f'canon a {a} degres : libre de {lo[a // 5]} a 20 degres, marge de 2 cm')
for e in (-8, 0, 10, 20):
    m = el(e); V, F = [], []
    for n in ('masque', 'tube'): o = ob[n]; b = len(V); V += [m @ (o.matrix_world @ v.co) for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(V, F).overlap(TB); dit(not t, f'canon a {e} degres dans la tourelle : {len(t)} triangles qui se touchent', [tuple(round(x, 2) for x in np.mean([TV[i] for i in TF[k]], 0)) for k in sorted({b for a, b in t})[:4]])
m = el(-25); t = BVHTree.FromPolygons([m @ v for v in V0], F0).overlap(AC); dit(bool(t), 'verification du controle : a -25 degres il voit bien le canon toucher la caisse')
# chenille
r = json.loads(subprocess.check_output(['node', f'{ICI}/controle-train.mjs', S])); 
for ok, msg in r['lignes']: dit(ok, msg)
for nom, dz in (('a plat', [0] * 7), ('sur bosses', r['dz'])):
    V, F = [], []; mv = [(v.co.copy()) for v in ob['maillon'].data.vertices]; mf = [list(p.vertices) for p in ob['maillon'].data.polygons]; coude = 0
    for f, z, a in r[nom]:
        m = Matrix.Translation((R['l'], -f, z)) @ Matrix.Rotation(-a, 4, 'X'); b = len(V); V += [m @ v for v in mv]; F += [[b + i for i in q] for q in mf]
    CH = BVHTree.FromPolygons(V, F); t = CH.overlap(AC); q = sorted({b for a, b in t}); me = ob['caisse'].data; dit(not t, f'chenille {nom} contre la caisse : {len(t)} triangles', [tuple(round(x, 2) for x in me.polygons[k].center) for k in q[:5]])
    for n, pos in (('roue', [(f, z + d) for (f, z), d in zip(R['roues'], dz)]), ('rouleau', R['rouleaux'])):
        W, G = [], []; wv = [v.co.copy() for v in ob[n].data.vertices]; wf = [list(p.vertices) for p in ob[n].data.polygons]
        for f, z in pos: b = len(W); W += [Vector((R['l'], -f, z)) + v for v in wv]; G += [[b + i for i in q] for q in wf]
        t = BVHTree.FromPolygons(W, G).overlap(AC); q = {b for a, b in t}; dit(not t or all(abs(me.polygons[k].center.x) < 1.24 for k in q), f'{n}s {nom} contre la caisse : {len(t)} triangles (l axe est cache derriere)')
t = R['triangles']; n = r['N']; tot = t['caisse'] + t['tourelle'] + t['masque'] + t['tube'] + 2 * t['trappe'] + 14 * t['roue'] + 2 * t['poulie'] + 2 * t['barbotin'] + 8 * t['rouleau'] + 2 * n * t['maillon']; dit(tot <= 60000, f'triangles : {tot} pour 60000')
print('ECHECS :', mal)
