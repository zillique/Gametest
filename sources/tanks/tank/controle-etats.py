"""Cherche les pieces qui se traversent dans un etat (fichier de controle-etats.cjs) et mesure le contact au sol. python controle-etats.py <fichier.json> [fichier de l'etat intact]
Avec l'etat intact, seuls les croisements nouveaux comptent : les pieces emboitees par construction (moyeu dans le bras, tube dans le masque) sont permises."""
import sys, json, itertools, numpy as np, bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
def lit(f):
    d = json.load(open(f)); o = {}
    for n, g in d.items(): p = np.array(g['p']).reshape(-1, 3); i = np.array(g['i']).reshape(-1, 3); o[n] = (p, i)
    return o
def croise(D):
    A = {n: (p.min(0), p.max(0), BVHTree.FromPolygons([Vector(v) for v in p], [tuple(map(int, t)) for t in i])) for n, (p, i) in D.items()}; r = {}
    for a, b in itertools.combinations(D, 2):
        A1, A2 = A[a], A[b]
        if (A1[0] > A2[1]).any() or (A2[0] > A1[1]).any(): continue
        t = A1[2].overlap(A2[2])
        if t:
            # profondeur : points d'une piece au-dela de la surface de l'autre, au plus pres
            prof = 0
            for (p, i), o in ((D[a], A2), (D[b], A1)):
                k = 0 if o is A2 else 1; v = np.unique(i[[q[k] for q in t]]); 
                for x in p[v]:
                    c, n, _, dist = o[2].find_nearest(Vector(x))
                    if (Vector(x) - c).dot(n) < 0 and dist < .3: prof = max(prof, dist)
            r[(a, b)] = (len(t), round(prof * 1000, 1))
    return r
D = lit(sys.argv[1]); C = croise(D); I = croise(lit(sys.argv[2])) if len(sys.argv) > 2 else {}; g = lambda n: n.rsplit('_', 1)[0] if n[-1].isdigit() else n
res = {}
for (a, b), (n, p) in C.items():
    if (a, b) in I and n <= I[(a, b)][0] * 1.3 + 4: continue
    k = (g(a), g(b)); q = res.setdefault(k, [0, 0, 0, '']); q[0] += 1; q[1] += n
    if p >= q[2]: q[2] = p; q[3] = f'{a}/{b}'
print('croisements nouveaux :', 'aucun' if not res else '')
for k, q in sorted(res.items(), key=lambda x: -x[1][2]): print('  ', *k, ':', q[0], 'paires,', q[1], 'triangles, profondeur', q[2], 'mm', q[3])
bas = {}
for n, (p, i) in D.items(): z = p[np.unique(i), 1].min(); k = g(n); bas.setdefault(k, []).append((round(z * 1000, 1), n))
print('point le plus bas (mm) :', {k: min(v) for k, v in bas.items()}); print('roues hors du sol de plus de 15 mm :', [(n, z) for z, n in bas['roue'] if z > 15]); print('triangles', sum(len(i) for p, i in D.values()))
