# Relit les morceaux exportes dans Blender : python verifie_glb.py <dossier>. Compte les triangles, les matieres et les limites.
import bpy, sys, glob, os
tot = 0; noms = set(); faux = 0
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.glb'))):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    o = [q for q in bpy.context.scene.objects if q.type == 'MESH']; n = sum(len(q.data.polygons) for q in o); tot += n
    m = {s.material.name for q in o for s in q.material_slots}; noms |= m; c = all(q.data.color_attributes for q in o); im = [i for i in bpy.data.images if i.source == 'FILE' and i.size[0] == 0]
    b = [(min((q.matrix_world @ v.co)[k] for q in o for v in q.data.vertices), max((q.matrix_world @ v.co)[k] for q in o for v in q.data.vertices)) for k in range(3)]; ok = n > 0 and c and not im; faux += not ok
    print(('OK   ' if ok else 'FAUX ') + os.path.basename(f), n, 'triangles', len(m), 'matieres, couleurs par sommet', c, 'limites x y z', [tuple(round(v, 1) for v in q) for q in b])
print('total', tot, 'triangles,', len(noms), 'matieres :', ' '.join(sorted(noms))); sys.exit(faux > 0)
