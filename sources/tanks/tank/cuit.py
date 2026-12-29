"""Deplie le tank et cuit les cartes de travail (position, normale, matiere, creux, aretes). python cuit.py <dossier> [taille]"""
import bpy, bmesh, sys, os, math, json, time; import numpy as np
S = sys.argv[1]; TA = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; os.makedirs(f'{S}/cartes', exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f'{S}/tank.blend'); sc = bpy.context.scene; rng = np.random.default_rng(5)
ATLAS = {'A': (['caisse'], TA), 'B': (['tourelle', 'masque', 'tube', 'trappe'], TA), 'C': (['roue', 'barbotin', 'poulie', 'rouleau', 'maillon'], TA // 2)}
def lit(me, n, t=np.int32): a = np.empty(len(me.polygons), t); me.attributes[n].data.foreach_get('value', a); return a
infos = {}
def reduit(me, noms):
    """les zones peu visibles (dessous, dos des jupes) prennent moins de place dans l'image"""
    from bpy_extras.mesh_utils import mesh_linked_uv_islands; from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(me); arbre = BVHTree.FromBMesh(bm); bm.free(); dirs = [(math.sqrt(1 - z * z) * math.cos(i * 2.4), math.sqrt(1 - z * z) * math.sin(i * 2.4), z) for i in range(48) for z in [-.22 + 1.2 * (i + .5) / 48]]; inst = lit(me, 'inst'); uv = me.uv_layers[0].data; nb = 0
    from mathutils import Vector
    for ile in mesh_linked_uv_islands(me):
        ile = [i for i in ile if inst[i] == 0]
        if not ile: continue
        tot = vu = 0
        for i in sorted(ile, key=lambda i: -me.polygons[i].area)[:10]:
            p = me.polygons[i]; dd = [Vector(d) for d in dirs if p.normal.dot(d) > .08]; co = [me.vertices[v].co for v in p.vertices]; lib = 0
            for q in [p.center] + ([p.center * (1 - t) + (co[j] + co[(j + 1) % len(co)]) * (t / 2) for j in range(len(co)) for t in (.5, .85)] + [p.center.lerp(c, .8) for c in co] if p.area > .02 else []):   # une grande face peut avoir le milieu cache et le bord visible
                lib = max(lib, sum(arbre.ray_cast(q + p.normal * 2e-3, d, 3)[0] is None for d in dd))
            vu += p.area * lib / 48; tot += p.area
        v = vu / max(tot, 1e-12); e = min(1, .30 + 3.0 * v)
        if e < .97:
            L = sorted({l for i in ile for l in me.polygons[i].loop_indices}); c = sum((uv[l].uv for l in L), Vector((0, 0))) / len(L); nb += 1
            for l in L: uv[l].uv = c + (uv[l].uv - c) * e
    print(me.name, nb, 'ilots reduits', flush=True)
for A, (noms, taille) in ATLAS.items():
    bpy.ops.object.select_all(action='DESELECT')
    for n in noms:
        o = bpy.data.objects[n]; o.select_set(True); bpy.context.view_layer.objects.active = o; me = o.data
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='UVMap'); me.polygons.foreach_set('select', (lit(me, 'inst') == 0)); me.vertices.foreach_set('select', np.zeros(len(me.vertices), bool)); me.edges.foreach_set('select', np.zeros(len(me.edges), bool))
        for p in me.polygons:
            if p.select:
                for v in p.vertices: me.vertices[v].select = True
    bpy.context.tool_settings.mesh_select_mode = (False, False, True); bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(56), island_margin=0, area_weight=.3, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for n in noms:
        if A != 'C': reduit(bpy.data.objects[n].data, noms)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', scale=True, margin_method='FRACTION', margin=1.6 / taille, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    aireu = 0; dens = []
    for n in noms:   # les copies prennent le depliage du premier exemplaire, decale d'un carreau pour ne pas etre cuites deux fois
        me = bpy.data.objects[n].data; cle, inst, ordre = (lit(me, k) for k in ('cle', 'inst', 'ordre')); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        dep = np.array([p.loop_start for p in me.polygons]); nb = np.array([p.loop_total for p in me.polygons]); modele = {}
        for i in np.nonzero((inst == 0) & (cle > 0))[0]: modele.setdefault((cle[i], ordre[i]), []).append(i)
        rang = {}
        for i in np.nonzero(inst > 0)[0]:
            k = (cle[i], ordre[i]); q = rang.get((k, inst[i]), 0); rang[(k, inst[i])] = q + 1; j = modele[k][min(q, len(modele[k]) - 1)]; assert nb[i] == nb[j], (n, k); uv[dep[i]:dep[i] + nb[i]] = uv[dep[j]:dep[j] + nb[j]] + (1, 0)
        me.uv_layers[0].data.foreach_set('uv', uv.ravel()); me.calc_loop_triangles()
        for t in me.loop_triangles:
            if inst[t.polygon_index] == 0: a, b, c = (uv[k] for k in t.loops); u = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2; aireu += u; dens.append((math.sqrt(u / max(t.area, 1e-12)), t.area))
        r = rng.random(int(lit(me, 'forme').max()) + 1); at = me.attributes.get('tag') or me.attributes.new('tag', 'FLOAT_COLOR', 'CORNER'); m, f = lit(me, 'mat'), lit(me, 'forme'); q = np.repeat(np.stack([m / 16, r[f], (f % 97) / 97, np.ones(len(m))], 1), nb, 0).astype(np.float32); at.data.foreach_set('color', q.ravel())
    dens.sort(); cum = np.cumsum([d[1] for d in dens]); ppm = taille * dens[int(np.searchsorted(cum, cum[-1] * .9))][0]   # densite des zones bien visibles
    infos[A] = dict(remplissage=round(float(aireu), 3), px_par_metre=round(float(ppm), 1), taille=taille, pieces=noms); print(A, infos[A], flush=True)
json.dump(infos, open(f'{S}/cartes/infos.json', 'w')); bpy.ops.wm.save_as_mainfile(filepath=f'{S}/tank_uv.blend')
if 'uvseul' in sys.argv: sys.exit()
# ---- cuisson ----
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.cycles.use_denoising = False; sc.render.bake.margin = 0; sc.render.bake.use_clear = False
mt = bpy.data.materials.new('cuit'); mt.use_nodes = True; nt = mt.node_tree; N = nt.nodes; Lk = nt.links; N.clear(); sortie = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); pb = N.new('ShaderNodeBsdfPrincipled'); img = N.new('ShaderNodeTexImage')
geo = N.new('ShaderNodeNewGeometry'); tag = N.new('ShaderNodeVertexColor'); tag.layer_name = 'tag'; bev = N.new('ShaderNodeBevel'); bev.samples = 8; bev.inputs['Radius'].default_value = .008
ao = N.new('ShaderNodeAmbientOcclusion'); ao.samples = 1; ao.inputs['Distance'].default_value = .45; ao.only_local = True; ar = N.new('ShaderNodeAmbientOcclusion'); ar.inside = True; ar.samples = 1; ar.only_local = True; ar.inputs['Distance'].default_value = .022; cr = N.new('ShaderNodeAmbientOcclusion'); cr.samples = 1; cr.only_local = True; cr.inputs['Distance'].default_value = .05
comb = N.new('ShaderNodeCombineColor'); [Lk.new(x.outputs['AO'], comb.inputs[i]) for i, x in enumerate((ao, ar, cr))]
aj = N.new('ShaderNodeVectorMath'); aj.operation = 'MULTIPLY_ADD'; aj.inputs[1].default_value = (.5, .5, .5); aj.inputs[2].default_value = (.5, .5, .5); Lk.new(bev.outputs[0], aj.inputs[0]); Lk.new(bev.outputs[0], pb.inputs['Normal'])
PASSES = {'pos': (geo.outputs['Position'], 1), 'tag': (tag.outputs['Color'], 1), 'nor': (aj.outputs[0], 16), 'creux': (comb.outputs[0], 96), 'tan': (None, 16)}
for o in bpy.data.objects: o.hide_render = True; o.location = o.location
for nom, (src, ech) in PASSES.items():
    for l in list(em.inputs['Color'].links) + list(sortie.inputs['Surface'].links): Lk.remove(l)
    if src: Lk.new(src, em.inputs['Color'])
    Lk.new((em if src else pb).outputs[0], sortie.inputs['Surface']); sc.cycles.samples = ech
    for A, (noms, taille) in ATLAS.items():
        t0 = time.time(); im = bpy.data.images.new(f'{nom}_{A}', taille, taille, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0); img.image = im; N.active = img; img.select = True
        for n in noms:
            o = bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(mt); o.data.polygons.foreach_set('material_index', np.zeros(len(o.data.polygons), np.int32)); o.hide_render = False; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.object.bake(type='EMIT' if src else 'NORMAL', use_clear=False, margin=0); o.hide_render = True
        a = np.empty(taille * taille * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{S}/cartes/{nom}_{A}.npy', a.reshape(taille, taille, 4).astype(np.float32 if nom == 'pos' else np.float16)); bpy.data.images.remove(im); print(nom, A, round(time.time() - t0, 1), 's', flush=True)
