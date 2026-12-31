"""Guirlandes de fanions : aucun fanion a moins de 3 cm d'une facade, et un crochet a chaque bout, pose sur un mur ou un mat et qui tient le fil. Mesure sur ce qui est dessine : maisons finies (<immeuble>_0.glb) et maquette autour (contexte/).
python guirlandes.py <dossier avec contexte/> [dossier des maisons, # = nom de l'immeuble ; sinon le meme] [autre plan.json]      (bpy)   Sort en erreur s'il y a une faute."""
import sys, os, glob, json, numpy as np; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import bpy; from forge import lit_glb; from mathutils import Vector; from mathutils.bvhtree import BVHTree
S = sys.argv[1]; M = sys.argv[2] if len(sys.argv) > 2 else S; PLAN = json.load(open(sys.argv[3] if len(sys.argv) > 3 else f'{ICI}/../maquette/plan.json')); FER = .035   # couleur du fer dans le GLB : au plus
arbre = lambda t: BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t) * 3).reshape(-1, 3).tolist(), epsilon=0.)
murs, tissu, reste = [], [], []
for b in PLAN['immeubles']:
    f = f"{M.replace('#', b['id'])}/{b['id']}_0.glb"
    if b['quartier'] == 'vieille-ville' and os.path.exists(f): murs += [a['p'][a['i'].reshape(-1, 3)] for m, a, *_ in lit_glb(f)]
for f in glob.glob(f'{S}/contexte/*.glb'):
    if f.endswith('_net.glb') or f.endswith('tank.glb'): continue
    for m, a, *_ in lit_glb(f):
        t = a['p'][a['i'].reshape(-1, 3)]; c = a['c'][a['i'].reshape(-1, 3)].max((1, 2))
        if m == 'tissu': tissu.append(t)
        elif m.startswith('mur'): reste.append((t, c))
murs = np.concatenate(murs); tissu = np.concatenate(tissu); T = np.concatenate([q[0] for q in reste]); K = np.concatenate([q[1] for q in reste]); faux = 0
for k, g in enumerate(PLAN['fanions']):
    A, B, fl = np.array(g['de'], float), np.array(g['a'], float), g['fleche']; t = np.linspace(0, 1, 1200)[:, None]; fil = A + (B - A) * t - np.array([0, 4 * fl, 0]) * t * (1 - t)
    loin = lambda q: np.linalg.norm(q[:, None] - fil[None], axis=2).min(1)
    f = tissu[np.array([loin(q).max() < .75 for q in tissu]) & (np.linalg.norm(tissu.mean(1) - (A + B) / 2, axis=1) < 12)]
    z = (np.linalg.norm(T.mean(1) - A, axis=1) < 6) | (np.linalg.norm(T.mean(1) - B, axis=1) < 6); t_, c_ = T[z], K[z]; co = np.array([loin(q).max() for q in t_]) < .035 if len(t_) else np.zeros(0, bool)   # le fil lui-meme
    prs = [np.linalg.norm(t_ - e, axis=2).max(1) < .3 for e in (A, B)]; cr = (prs[0] | prs[1]) & (c_ < FER) & ~co; mur = arbre(np.concatenate([murs, t_[~co & ~cr]]))
    pts = np.concatenate([f, (f + np.roll(f, 1, 1)) / 2, f.mean(1, keepdims=True)], 1).reshape(-1, 3); d = min((mur.find_nearest(Vector(p))[3] for p in pts), default=0); perce = len(arbre(f).overlap(mur)) if len(f) else 0; bouts = []
    for e, p in zip((A, B), prs):
        h = t_[cr & p]
        if not len(h): bouts.append('pas de crochet'); continue
        tient = min((Vector(e) - arbre(h).find_nearest(Vector(e))[0]).length, 9); q = h.reshape(-1, 3); touche = min(mur.find_nearest(Vector(v))[3] for v in q); bouts.append('crochet' if tient < .02 and touche < .012 else f'crochet mal pose (fil a {tient * 100:.1f} cm, mur a {touche * 100:.1f} cm)')
    ok = len(f) >= 20 and d >= .03 and not perce and all(b == 'crochet' for b in bouts); faux += not ok
    print('guirlande', k + 1, ':', len(f), 'fanions ; au plus pres d\'une facade', round(d * 100, 1), 'cm ; fanions qui percent', perce, '; bouts', bouts, 'oui' if ok else 'NON', flush=True)
sys.exit(faux > 0)
