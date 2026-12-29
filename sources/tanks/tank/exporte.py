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
bpy.ops.export_scene.gltf(filepath=f'{S}/brut.glb', export_format='GLB', export_yup=True, export_apply=False, export_animations=False, export_tangents=False, export_normals=True, export_texcoords=True, export_vertex_color='NONE', export_image_format='AUTO', export_extras=False)
print('brut.glb', round(os.path.getsize(f'{S}/brut.glb') / 1e6, 2), 'Mo')
