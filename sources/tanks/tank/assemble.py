"""Pose les roues, trappes et maillons a leur place (positions calculees par train.mjs)."""
import bpy, json, subprocess, os, math; from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
def assemble(S):
    R = json.load(open(f'{S}/reperes.json')); r = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', f"import {{chenille}} from '{ICI}/train.mjs'; import fs from 'fs'; console.log(JSON.stringify(chenille(JSON.parse(fs.readFileSync('{S}/reperes.json')))))"]))
    ob = bpy.data.objects; col = bpy.context.scene.collection
    def pose(src, nom, f, l, z, a=0, s=1):  # a : angle dans le plan (f, z) ; s = -1 : cote droit, demi-tour autour de z
        o = ob.new(nom, ob[src].data); col.objects.link(o); m = Matrix.Rotation(-a, 4, 'X')
        o.matrix_world = Matrix.Translation((l, -f, z)) @ (m if s > 0 else m @ Matrix.Rotation(math.pi, 4, 'Z')); return o
    for s, c in ((1, 'G'), (-1, 'D')):
        l = s * R['l']
        for i, (f, z) in enumerate(R['roues']): pose('roue', f'roue_{c}{i + 1}', f, l, z, r['roue'] + i * .9, s)
        pose('barbotin', f'barbotin_{c}', *[R['barbotin'][0], l, R['barbotin'][1]], r['barbotin'], s); pose('poulie', f'poulie_{c}', R['poulie'][0] + r['tension'], l, R['poulie'][1], .2, s)
        for i, (f, z) in enumerate(R['rouleaux']): pose('rouleau', f'rouleau_{c}{i + 1}', f, l, z, 0, s)
        for i, (f, z, a) in enumerate(r['maillons']): pose('maillon', f'maillon_{c}{i:03d}', f, l, z, a, 1)
    f, l, z = R['trappe2']; o = ob.new('trappe_chef', ob['trappe'].data); col.objects.link(o); o.location = (l, -f, z)
    for n in ('roue', 'barbotin', 'poulie', 'rouleau', 'maillon'): ob.remove(ob[n])
    print('maillons par cote', r['N'], 'tension', round(r['tension'], 4)); return R, r
