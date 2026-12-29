"""Assemble les pieces, les nomme, pose les reperes et ecrit brut.glb (images PNG). python exporte.py <dossier>"""
import sys, os, math, json; import bpy; from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from assemble import assemble
S = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f'{S}/tank_uv.blend'); R, r = assemble(S); ob = bpy.data.objects; col = bpy.context.scene.collection
for A in 'ABC':
    m = bpy.data.materials.new({'A': 'caisse', 'B': 'tourelle', 'C': 'train'}[A]); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def img(n, donnees): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{S}/images/{n}_{A}.png'); t.image.colorspace_settings.name = 'Non-Color' if donnees else 'sRGB'; return t
    nt.links.new(img('couleur', 0).outputs[0], b.inputs['Base Color']); o = img('orm', 1); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(img('normale', 1).outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    g = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    q = nt.nodes.new('ShaderNodeGroup'); q.node_tree = g; nt.links.new(s.outputs[0], q.inputs['Occlusion'])
    for o in ob:
        if o.type == 'MESH' and o.get('atlas') == A or o.type == 'MESH' and A == 'C' and o.name.split('_')[0] in ('roue', 'barbotin', 'poulie', 'rouleau', 'maillon'):
            me = o.data; me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', [0] * len(me.polygons))
import numpy as np
# les sacs du panier avaient perdu quelques faces que l'on voit de pres : on rebouche, l'image continue d'un bord a l'autre
import bmesh
bm = bmesh.new(); bm.from_mesh(ob['tourelle'].data); uvl = bm.loops.layers.uv.active; vus = set(); nf = 0
for e in [e for e in bm.edges if e.is_boundary]:
    if e in vus: continue
    L, pile = [e], [e]; vus.add(e)
    while pile:
        for v in pile.pop().verts:
            for y in v.link_edges:
                if y.is_boundary and y not in vus: vus.add(y); L.append(y); pile.append(y)
    c = sum((v.co for x in L for v in x.verts), Vector()) / len(L) / 2
    if len(L) > 8 or not (2.4 < c.y < 2.56 and abs(c.x) < 1.1 and c.z > .2 and max((v.co - c).length for x in L for v in x.verts) < .25): continue
    # l'image est reprise en miroir dans la face voisine la plus grande : ce qui manquait n'avait jamais ete peint
    e0 = max(L, key=lambda x: x.link_faces[0].calc_area()); A = e0.link_faces[0]; a, b = e0.verts; d = (b.co - a.co).normalized(); lo = {l.vert: l[uvl].uv.copy() for l in A.loops}
    w = max((v for v in A.verts if v not in (a, b)), key=lambda v: (v.co - a.co - d * (v.co - a.co).dot(d)).length); t = w.co - a.co; x0 = t.dot(d); h = (t - d * x0).length; long = (b.co - a.co).length; U = (lo[b] - lo[a]) / long; W = (lo[w] - lo[a] - U * x0) / h
    def place(p): r = p - a.co; x = r.dot(d); return lo[a] + U * min(max(x, 0), long) + W * min((r - d * x).length, h) * .95
    F = bmesh.ops.contextual_create(bm, geom=L)['faces']; print('  trou de', len(L), 'aretes', [round(q, 2) for q in c], len(F), 'faces')
    for f in F:
        nf += len(f.verts) - 2; f.smooth = True; f.material_index = A.material_index
        for l in f.loops: l[uvl].uv = place(l.vert.co)
bm.to_mesh(ob['tourelle'].data); bm.free(); print('sacs rebouches :', nf, 'triangles')
# numero du panneau de jupe (0 a 4 a gauche, 5 a 9 a droite) sur chaque point de la caisse, pour pouvoir le tordre ou l'arracher : (numero + 1) / 16, 0 ailleurs
JF = [(3.32, 1.86), (1.84, .70), (.68, -.46), (-.48, -1.62), (-1.64, -3.02)]; me = ob['caisse'].data; fo = np.array([x.value for x in me.attributes['forme'].data]); co = np.array([tuple(v.co) for v in me.vertices]); P = np.full(len(co), -1., np.float32); par = {}
for p, k in zip(me.polygons, fo): par.setdefault(int(k), set()).update(p.vertices)
for vs in par.values():
    vs = sorted(vs); q = co[vs]; l, f, z = q[:, 0], -q[:, 1], q[:, 2]
    if np.abs(l).min() < 1.655 or z.min() < .45 or z.max() > 1.29 or z.min() > 1.27: continue
    k = [i for i, (a, b) in enumerate(JF) if b - .03 < f.mean() < a + .03]
    if k: P[vs] = k[0] + (0 if l.mean() > 0 else 5)
me.attributes.new('_PIECE', 'FLOAT', 'POINT').data.foreach_set('value', (P + 1) / 16); print('points par panneau de jupe', [int((P == i).sum()) for i in range(10)])
for me in bpy.data.meshes:   # les copies reviennent dans l'image (elles etaient decalees d'un carreau pour la cuisson)
    if me.uv_layers: u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); u[u[:, 0] >= .9999, 0] -= 1; me.uv_layers[0].data.foreach_set('uv', u.ravel())
    for a in list(me.attributes):
        if a.name in ('mat', 'cle', 'inst', 'ordre', 'forme', 'tag'): me.attributes.remove(me.attributes[a.name])
def vide(n, p, par=None): e = ob.new(n, None); col.objects.link(e); e.location = (p[1], -p[0], p[2]); e.empty_display_size = .1; bpy.context.view_layer.update(); (attache(e, par) if par else None); return e
def attache(o, p): bpy.context.view_layer.update(); m = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = Matrix(); o.matrix_basis = p.matrix_world.inverted() @ m
tank = vide('tank', (0, 0, 0)); ob['trappe'].name = 'trappe_chargeur'; vide('bouche', R['bouche'], ob['tube']); vide('axe_tourelle', R['piv_t'], tank); vide('axe_canon', R['piv_c'], ob['tourelle'])
for i, c in enumerate('GD'): vide(f'echappement_{c}', R['echappement'][i], ob['caisse'])
for i in (0, 1): f, l = R['antennes'][i]; vide(f'antenne_{i + 1}', (f, l, 2.28), ob['tourelle'])
attache(ob['tube'], ob['masque']); attache(ob['masque'], ob['tourelle']); [attache(ob[n], ob['tourelle']) for n in ('trappe_chargeur', 'trappe_chef')]
tr = vide('train', (0, 0, 0), tank); ch = {c: vide(f'chenille_{c}', (0, 0, 0), tr) for c in 'GD'}
for o in list(ob):
    if o.type != 'MESH' or o.parent: continue
    attache(o, ch[o.name.split('_')[1][0]] if o.name.startswith('maillon_') else tr if o.name.split('_')[0] in ('roue', 'barbotin', 'poulie', 'rouleau') else tank)
bpy.ops.export_scene.gltf(filepath=f'{S}/brut.glb', export_format='GLB', export_yup=True, export_apply=False, export_animations=False, export_tangents=False, export_normals=True, export_texcoords=True, export_vertex_color='NONE', export_image_format='AUTO', export_extras=False, export_attributes=True)
print('brut.glb', round(os.path.getsize(f'{S}/brut.glb') / 1e6, 2), 'Mo')
