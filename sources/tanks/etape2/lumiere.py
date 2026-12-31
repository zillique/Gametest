"""Calcule la lumiere d'avance avec Blender (Cycles).
python lumiere.py <dossier> <passes> [GPU] [lots=N1,...] [proc=8] [soleil]      Ecrit lum_<lot>.npz : indirect (lumiere qui rebondit et ciel), soleil (part de soleil visible, 0 a 1), neon (lumiere des neons seuls, rangee a part).
Chaque point des cartes de lumiere a sa place sur l'objet : on lui donne un petit carreau, que Cycles eclaire. Les points caches dans un mur sont reperes puis remplis par leurs voisins : pas de ligne noire.
proc : processus pour les points caches et la part du soleil ; chacun reprend la meme suite de tirages au bon endroit, le resultat est le meme qu'avec un seul.
soleil : ne refait que la part du soleil dans les lum_<lot>.npz deja la (sans carte graphique, une demi-minute par lot)."""
import bpy, sys, os, time, json, math, multiprocessing, numpy as np
from mathutils.bvhtree import BVHTree; from mathutils import Vector
S, PASSES = sys.argv[1], int(sys.argv[2]); GPU = 'GPU' in sys.argv; CHOIX = next((a[5:].split(',') for a in sys.argv if a.startswith('lots=')), None); PROC = next((int(a[5:]) for a in sys.argv if a.startswith('proc=')), 1); t0 = time.time(); D = np.load(f'{S}/scene.npz', allow_pickle=True)
z2b = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1)      # y vers le haut -> z vers le haut
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles
def maille(nom, V, I, C=None, mat=None):
    me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(I.size); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); k = I.shape[1]; me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(0, I.size, k, dtype=np.int32)); me.update(calc_edges=True)
    if C is not None: a = me.color_attributes.new('teinte', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def matiere(nom, em=0.):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); c = N.new('ShaderNodeVertexColor'); c.layer_name = 'teinte'
    if em: s = N.new('ShaderNodeEmission'); s.inputs['Strength'].default_value = em
    else: s = N.new('ShaderNodeBsdfDiffuse')
    L.new(c.outputs['Color'], s.inputs['Color']); L.new(s.outputs[0], o.inputs['Surface']); return m
mats = {(0., False): matiere('mat')}   # (force, neon ou non)
for i in range(int(D['nb_formes'])):
    em = float(D[f'e{i}']); cl = (em, bool(D[f'n{i}'])); m = mats.setdefault(cl, None) or mats.__setitem__(cl, matiere(f'eclat{cl}', em)) or mats[cl]; maille(f'forme{i}', z2b(D[f'p{i}']), D[f'i{i}'], np.clip(D[f'c{i}'], 0, 1 if em else .85), m)
# ciel : photo sans soleil, deja preparee ; soleil a part
sol = z2b(D['soleil']); w = bpy.data.worlds.new('ciel'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; fond = N.get('Background') or N.new('ShaderNodeBackground'); im = bpy.data.images.load(f'{S}/ciel_lumiere.hdr'); te = N.new('ShaderNodeTexEnvironment'); te.image = im; L.new(te.outputs[0], fond.inputs[0]); L.new(fond.outputs[0], (N.get('World Output') or N.new('ShaderNodeOutputWorld')).inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
la = bpy.data.lights.new('soleil', 'SUN'); la.energy = float(D['force']); la.color = D['couleur']; la.angle = math.radians(1.1); so = bpy.data.objects.new('soleil', la); so.rotation_euler = Vector(sol).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so)
cy.max_bounces = 6; cy.diffuse_bounces = 6; cy.samples = PASSES; cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.sample_clamp_indirect = 8; sc.render.bake.margin = 0; sc.render.bake.use_clear = True
# arbre pour les essais de rayons (sans les feuilles)
V = []; I = []; nb = 0
for i in range(int(D['nb_formes'])):
    if D[f'f{i}']: continue
    p = z2b(D[f'p{i}']); V.append(p); I.append(D[f'i{i}'] + nb); nb += len(p)
V = np.concatenate(V); I = np.concatenate(I); arbre = BVHTree.FromPolygons(V.tolist(), I.tolist()); print('scene', len(I), 'triangles', round(time.time() - t0), 's', flush=True)
cib = bpy.data.materials.new('cible'); cib.use_nodes = True; nt = cib.node_tree; [nt.nodes.remove(q) for q in list(nt.nodes)]; o_ = nt.nodes.new('ShaderNodeOutputMaterial'); b_ = nt.nodes.new('ShaderNodeBsdfDiffuse'); b_.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(b_.outputs[0], o_.inputs[0]); ti = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = ti
sv = Vector(sol); ax = sv.orthogonal().normalized(); ay = sv.cross(ax)
def allume(neon):   # eteint soit les neons, soit tout le reste
    fond.inputs['Strength'].default_value = 0. if neon else 1.
    for (em, ne), m in mats.items():
        for q in m.node_tree.nodes:
            if q.type == 'EMISSION': q.inputs['Strength'].default_value = em if ne == neon else 0.
def points(lot):   # place, direction et petit carreau de chaque point de la carte de lumiere
    P, NN = z2b(D[f'{lot}_P']), z2b(D[f'{lot}_N']); ref = np.where(abs(NN[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); U = np.cross(ref, NN); U /= np.linalg.norm(U, axis=1, keepdims=True); return NN, U, np.cross(NN, U), D[f'{lot}_r'][:, None] * .5, P + NN * .006
def ombre(tache):   # points a..b d'un lot : caches dans la matiere (un rayon qui sort touche le dos d'une surface), part du soleil. saut : tirages deja faits avant eux
    a0, b0, saut = tache; NN, U, Vv, r, Q = PTS; hasard = np.random.PCG64(3); hasard.advance(saut); rng = np.random.Generator(hasard)
    cache = np.zeros(b0 - a0, bool); ens = np.zeros(b0 - a0, np.float32); dirs = [(0, 0, 1), (.5, 0, .8), (-.5, 0, .8), (0, .5, .8), (0, -.5, .8)]
    for i in range(a0, b0):
        q = Vector(Q[i]); m = Vector(NN[i]); u = Vector(U[i]); v = Vector(Vv[i]); mal = 0
        for a, b, c in dirs:
            d = (u * a + v * b + m * c).normalized(); h = arbre.ray_cast(q, d, 1.2)
            if h[0] is not None and h[1].dot(d) > .02: mal += 1
        cache[i - a0] = mal >= 2
        if m.dot(sv) > .001:
            s = 0
            for j in range(12):   # 4 tirages par rayon, 48 par point
                a = rng.random() * 6.283; e = math.sqrt(rng.random()) * .0096; g = (rng.random(2) - .5) * 2 * float(r[i, 0]); s += arbre.ray_cast(q + u * float(g[0]) + v * float(g[1]) + m * .004, (sv + ax * (math.cos(a) * e) + ay * (math.sin(a) * e)).normalized(), 260)[0] is None
            ens[i - a0] = s / 12
    return cache, ens
LOTS = CHOIX or [str(q) for q in D['lots']]; OMBRE = {}; faits = 0   # tout le soleil d'abord : les processus se separent avant que Cycles et la carte graphique ne demarrent
for lot in LOTS:
    t1 = time.time(); PTS = points(lot); n = len(PTS[0]); lu = np.r_[0, np.cumsum([Vector(m).dot(sv) > .001 for m in PTS[0]])]; co = np.linspace(0, n, PROC * 6 + 1 if PROC > 1 else 2).astype(int); T_ = [(int(a), int(b), int(faits + lu[a]) * 48) for a, b in zip(co, co[1:])]; faits += int(lu[-1])
    if PROC > 1:
        with multiprocessing.get_context('fork').Pool(PROC) as eq: R_ = eq.map(ombre, T_, chunksize=1)
    else: R_ = [ombre(q) for q in T_]
    OMBRE[lot] = tuple(np.concatenate(q) for q in zip(*R_)); print(lot, n, 'points, caches et soleil', round(time.time() - t1), 's, sur', PROC, 'processus', flush=True)
if 'soleil' in sys.argv:   # rien que la part du soleil : quand un petit objet qui fait de l'ombre a bouge (guirlande, store) et que la forme du lot n'a pas change
    for lot in LOTS:
        z = dict(np.load(f'{S}/lum_{lot}.npz')); X0, Y0 = D[f'{lot}_x'], D[f'{lot}_y']; av = z['soleil'][Y0, X0].copy(); assert z['valide'].shape == tuple(D[f'{lot}_t'])[::-1] and np.array_equal(z['bloc'][Y0, X0], D[f'{lot}_k']), f'{lot} : la forme a change, refaire toute la lumiere'
        z['soleil'][Y0, X0] = OMBRE[lot][1]; np.savez_compressed(f'{S}/lum_{lot}.npz', **z); d = abs(av - OMBRE[lot][1]); print(lot, 'soleil refait ; points changes de plus de la moitie', int((d > .5).sum()), 'sur', len(d), flush=True)
    sys.exit()
if GPU:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; cy.device = 'GPU'; print('carte :', [d.name for d in p.devices if d.use], flush=True)
else: cy.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
for lot in LOTS:
    t1 = time.time(); NN, U, Vv, r, Q = points(lot); X0, Y0, k = D[f'{lot}_x'], D[f'{lot}_y'], D[f'{lot}_k']; W, H = map(int, D[f'{lot}_t']); n = len(Q)
    cache, ens = OMBRE.pop(lot)
    print(lot, W, H, n, 'points,', int(cache.sum()), 'caches', flush=True); t1 = time.time()
    C = np.stack([Q - U * r - Vv * r, Q + U * r - Vv * r, Q + U * r + Vv * r, Q - U * r + Vv * r], 1).reshape(-1, 3); ob = maille('cible_' + lot, C, np.arange(4 * n).reshape(-1, 4), None, cib); uv = ob.data.uv_layers.new(name='uv'); e = np.array([[0, 0], [1, 0], [1, 1], [0, 1]]); T = (np.stack([X0, Y0], 1)[:, None] + e).reshape(-1, 2) / [W, H]; uv.data.foreach_set('uv', T.astype(np.float32).ravel())
    for a in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'): setattr(ob, 'visible_' + a, False)
    im = bpy.data.images.new('b_' + lot, W, H, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; ti.image = im; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; tot = [0, 0]
    for passe, soleil, neon in (({'INDIRECT'}, True, 0), ({'DIRECT'}, False, 0), ({'DIRECT', 'INDIRECT'}, False, 1)):
        allume(bool(neon)); cy.samples = max(16, PASSES // (2 if neon else 1)); so.hide_render = not soleil; bpy.ops.object.bake(type='DIFFUSE', pass_filter=passe, use_clear=True, margin=0); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); tot[neon] = tot[neon] + a.reshape(H, W, 4)[..., :3]; print(lot, passe, 'neons' if neon else '', round(time.time() - t1), 's', flush=True)
    ig, ne = tot[0] * math.pi, tot[1] * math.pi; val = np.zeros((H, W), bool); val[Y0, X0] = ~cache; plein = np.zeros((H, W), bool); plein[Y0, X0] = True; so_ = np.zeros((H, W), np.float32); so_[Y0, X0] = ens; bl = np.full((H, W), -1, np.int32); bl[Y0, X0] = k
    np.savez_compressed(f'{S}/lum_{lot}.npz', ig=ig.astype(np.float32), neon=ne.astype(np.float32), soleil=so_, valide=val, bloc=bl); bpy.data.objects.remove(ob); print(lot, 'fini', round(time.time() - t1), 's', flush=True)
print('total', round(time.time() - t0), 's')
