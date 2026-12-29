"""Retire les petites faces que nul ne peut voir : cachees par les jupes, les chenilles ou la tourelle, quel que soit l'angle de la tourelle.
Une camera est toujours au-dessus du sol : on lance des rayons vers toutes les places de camera possibles, a 1 m et plus loin. Les grandes faces restent (ombres, reflets)."""
import bpy, bmesh, json, math, os, random, subprocess; from mathutils import Matrix, Vector; from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__))
def jamais_vu(S, R, grand=.03, nd=220):
    bpy.context.view_layer.update(); ob = bpy.data.objects; r = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', f"import {{chenille}} from '{ICI}/train.mjs'; import fs from 'fs'; console.log(JSON.stringify(chenille(JSON.parse(fs.readFileSync('{S}/reperes.json')))))"]))
    def geo(poses):
        V, F = [], []
        for n, m in poses:
            b = len(V); me = ob[n].data; V += [m @ v.co for v in me.vertices]; F += [[b + i for i in p.vertices] for p in me.polygons]
        return BVHTree.FromPolygons(V, F)
    tr = []
    for s in (1, -1):
        D = Matrix() if s > 0 else Matrix.Rotation(math.pi, 4, 'Z'); p = lambda n, f, z, a=0: tr.append((n, Matrix.Translation((s * R['l'], -f, z)) @ Matrix.Rotation(-a, 4, 'X') @ D))
        for n, l in (('roue', R['roues']), ('rouleau', R['rouleaux']), ('poulie', [R['poulie']]), ('barbotin', [R['barbotin']])): [p(n, *q) for q in l]
        [p('maillon', *q) for q in r['maillons']]
    CA = geo([('caisse', ob['caisse'].matrix_world)] + tr); TB = [(n, ob[n].matrix_world) for n in ('tourelle', 'trappe')]; T0 = geo(TB); rnd = random.Random(5)
    dirs = [Vector((math.cos(i * 2.399963) * math.sqrt(1 - z * z), math.sin(i * 2.399963) * math.sqrt(1 - z * z), z)) for i in range(nd) for z in [-.42 + 1.40 * (i + .5) / nd]]; tourne = [Matrix.Rotation(math.radians(a), 3, 'Z') for a in range(0, 360, 45)]
    def vu(p, n, tour):
        q = p + n * 4e-4
        for d in dirs:
            if n.dot(d) < .02 or d.z < 0 and p.z + d.z * 1.0 < .15: continue
            if tour:
                if T0.ray_cast(q, d)[0] is None and any(CA.ray_cast(m @ q, m @ d)[0] is None for m in tourne[::2]): return True
            elif CA.ray_cast(q, d)[0] is None:
                for m in tourne:      # la tourelle peut cacher la caisse, mais seulement a certains angles
                    if T0.ray_cast(m @ q, m @ d)[0] is None: return True
        return False
    for nom in ('caisse', 'tourelle'):
        o = ob[nom]; bm = bmesh.new(); bm.from_mesh(o.data); L = {k: bm.faces.layers.int[k] for k in ('cle', 'inst')}; ote = []; prem = {}; n0 = 0
        for f in bm.faces:
            n0 += len(f.verts) - 2
            if f.calc_area() > grand: continue
            n = f.normal; c = [o.matrix_world @ v.co for v in f.verts]; m = sum(c, Vector()) / len(c)
            if not any(vu(m.lerp(q, k), n, nom == 'tourelle') for q, k in [(m, 0)] + [(q, .9) for q in c] + [((c[i] + c[i - 1]) / 2, .85) for i in range(len(c))]): ote.append(f)
        for f in bm.faces:
            if f[L['cle']] and f[L['inst']]: prem.setdefault(f[L['cle']], 0); prem[f[L['cle']]] += 1
        ote = [f for f in ote if not (f[L['cle']] and f[L['inst']] == 0 and prem.get(f[L['cle']]))]   # le premier exemplaire porte le depliage des autres
        k = sum(len(f.verts) - 2 for f in ote); bmesh.ops.delete(bm, geom=ote, context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.calc_loop_triangles(); R['triangles'][nom] = len(o.data.loop_triangles); print(nom, ':', k, 'triangles jamais vus retires sur', n0, flush=True)
