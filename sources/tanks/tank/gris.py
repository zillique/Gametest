"""Vues grises de la forme. python gris.py <dossier> <vues separees par des virgules|tout> [echantillons] [largeur]"""
import sys, os, json, math, subprocess; import bpy; from mathutils import Vector, Matrix
S, vues = sys.argv[1], sys.argv[2]; ech = int(sys.argv[3]) if len(sys.argv) > 3 else 12; larg = int(sys.argv[4]) if len(sys.argv) > 4 else 1280
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from assemble import assemble
bpy.ops.wm.open_mainfile(filepath=f'{S}/tank.blend'); assemble(S)
sc = bpy.context.scene; COUL = {0: (.33, .34, .28), 1: (.45, .45, .45), 2: (.05, .05, .05), 3: (.35, .30, .2), 4: (.05, .12, .2), 5: (.35, .2, .1), 6: (.01, .01, .01), 7: (.8, .8, .8), 8: (.6, .03, .02), 9: (.22, .25, .16), 10: (.25, .25, .25), 11: (.15, .2, .08), 12: (.18, .17, .16), 13: (.3, .28, .26)}
ms = []
for k in range(14): m = bpy.data.materials.new(f'm{k}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*COUL[k], 1); b.inputs['Roughness'].default_value = .15 if k in (4, 7) else .6; ms.append(m)
for me in bpy.data.meshes:
    a = me.attributes.get('mat')
    if a: me.materials.clear(); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index', [x.value for x in a.data])
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.data.materials.new('sol'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .35, .35, 1); bpy.context.object.data.materials.append(g)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.5; l.angle = .02; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(50), 0, math.radians(35))
VUES = {'avant': ((7.6, 5.2, 2.7), (.7, 0, 1.15), 42), 'arriere': ((-7.4, -4.8, 3.0), (-.3, 0, 1.15), 42), 'profil': ((1.3, 13, 1.7), (1.3, 0, 1.2), 42), 'dessus': ((1.2, .01, 13), (1.2, 0, 0), 44), 'canon': ((3.4, 2.6, 2.75), (1.4, 0, 1.9), 40), 'roues': ((3.7, 3.35, .78), (1.55, 1.45, .62), 40), 'face': ((11, 0, 1.8), (0, 0, 1.2), 26), 'toit': ((-3.2, 2.6, 4.2), (-.6, -.1, 2.0), 40), 'pont': ((-4.4, 2.2, 3.3), (-2.4, 0, 1.4), 42), 'avantbas': ((5.0, 2.0, 1.7), (2.6, .7, 1.0), 42), 'derriere': ((-6.2, 1.2, 1.7), (-3, .3, 1.2), 36), 'train2': ((-3.6, 4.2, .8), (-2.5, 1.5, .7), 36)}
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = ech; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.render.resolution_x = larg; sc.render.resolution_y = larg * 9 // 16; sc.view_settings.view_transform = 'AgX'; sc.cycles.max_bounces = 3
for v in (VUES if vues == 'tout' else vues.split(',')):
    p, t, ch = VUES[v]; V = lambda q: Vector((q[1], -q[0], q[2])); co.location = V(p); co.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(ch); sc.render.filepath = f'{S}/gris/{v}.png'; bpy.ops.render.render(write_still=True)
