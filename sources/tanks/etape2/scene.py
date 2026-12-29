"""Assemble tout : immeubles finis, sol, maquette autour. python scene.py <dossier> <immeubles finis, ex. V1>   Ecrit scene.npz (pour lumiere.py), morceaux et contexte en .glb"""
import sys, os, json, math, struct, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from forge import *; import rue, importlib
from PIL import Image
S, FINIS = sys.argv[1], sys.argv[2].split(','); ici = os.path.dirname(os.path.abspath(__file__)); p = json.load(open(ici + '/../maquette/plan.json')); Z = json.load(open(f'{S}/mat/divers.json')); D = {}; formes = []; lots = []
FEUILLES = ('divers',); ECLAT = {'rideau_allume': 1.2, 'lampe': 20.}
def lot(nom, f, W):
    f.range(W); t = f.tableaux(); print({m: len(a['i']) for m, a in t.items()}); ecrit_glb(f'{S}/{nom}.glb', t, nom); P = np.concatenate([c.P.reshape(-1, 3) for c in f.cartes]); N = np.concatenate([c.N.reshape(-1, 3) for c in f.cartes]); xy = [np.stack(np.meshgrid(np.arange(c.w) + c.x, np.arange(c.h) + c.y), 2).reshape(-1, 2) for c in f.cartes]; k = np.concatenate([np.full(c.w * c.h, i) for i, c in enumerate(f.cartes)]); xy = np.concatenate(xy)
    r = np.concatenate([np.full(c.w * c.h, min(.08, .5 * (np.linalg.norm(c.P[0, 1] - c.P[0, 0]) + np.linalg.norm(c.P[1, 0] - c.P[0, 0])))) for c in f.cartes])
    D.update({f'{nom}_P': P, f'{nom}_N': norme(N), f'{nom}_x': xy[:, 0], f'{nom}_y': xy[:, 1], f'{nom}_k': k, f'{nom}_r': r, f'{nom}_t': np.array([f.W, f.H]), f'{nom}_c': np.array(f.coul).reshape(-1, 11)}); lots.append(nom)
    for m, a in t.items(): 
        if m not in ('verre', 'piece'): formes.append((a['p'], a['i'], a['c'] * (.55 if m == 'divers' else 1), ECLAT.get(m, 0.), m in FEUILLES))
    print(nom, sum(len(a['i']) for a in t.values()), 'triangles', len(t), 'matieres, lumiere', f.W, 'x', f.H)
for n in FINIS:
    b = next(q for q in p['immeubles'] if q['id'] == n); f = Forge(16); importlib.import_module(n.lower()).construit(f, b, Z, next((q for q in p['enseignes'] if q['immeuble'] == n), None)); lot(n, f, 640)
f = Forge(12); rue.construit(f, p); lot('sol_sud', f, 512)
def garde(z, restes):   # memes fichiers, moins les triangles refaits
    b = open(f'{S}/contexte/{z}.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D_ = bytearray(b[28 + n:]); k = 0
    for me in J['meshes']:
        for q in me['primitives']: a = J['accessors'][q['indices']]; o = J['bufferViews'][a['bufferView']]['byteOffset']; t = restes[k].astype('<u4').tobytes(); D_[o:o + len(t)] = t; a['count'] = restes[k].size; k += 1
    j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4); open(f'{S}/contexte/{z}_net.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(D_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(D_), 0x004E4942) + bytes(D_))
# maquette autour : on retire les paves et les trottoirs refaits
tr = [t for t in p['trottoirs'] if t['quartier'] == 'vieille-ville' and not t.get('ceinture')]; tot = 0; sol = {n: np.asarray(Image.open(f'{S}/contexte/{n}.png').convert('RGB').resize((1024, 1024)), float) / 255 for n in ('sol', 'ceinture')}
for z in ('place', 'nord', 'est', 'sud', 'ouest', 'coin-ne', 'coin-se', 'coin-so', 'coin-no', 'fond'):
    restes = []
    for m, a, ex in lit_glb(f'{S}/contexte/{z}.glb'):
        P, I = a['p'], a['i']; q = P[I]; mx, mn = q.max(1), q.min(1); g = (mx[:, 1] < .22) & (mn[:, 0] > -15.3) & (mx[:, 0] < 12.5) & (mn[:, 2] > 6.3) & (mx[:, 2] < 45.3)
        if m == 'mur_vieille-ville': I = I[~g]
        elif m.startswith('sol_'): c = q.mean(1); I = I[~(g & np.array([any(t['x0'] <= x <= t['x1'] and t['z0'] <= z_ <= t['z1'] and y > .05 for t in tr) for x, y, z_ in c]))]
        restes.append(I); tot += len(I); col = a['c'] * 1.
        if 'u' in a and m.startswith('sol'): t = sol['ceinture' if m.startswith('solc') else 'sol']; u = a['u']; col = lin_ = t[np.clip((u[:, 1] * 1023).astype(int), 0, 1023), np.clip((u[:, 0] * 1023).astype(int), 0, 1023)] ** 2.2
        if m.startswith('rayon'): continue
        em = m.startswith(('lumiere', 'enseigne_')); formes.append((P, I, col * .9, ex * (.9 if em else 0), m.startswith('feuille')))
    garde(z, restes)
print('maquette autour', tot, 'triangles')
a, h = math.radians(p['soleil']['azimut_ouest_du_sud']), math.radians(p['soleil']['hauteur']); D.update(soleil=np.array([-math.sin(a) * math.cos(h), math.sin(h), math.cos(a) * math.cos(h)]), force=p['soleil']['force'], couleur=lin(p['soleil']['couleur']), nb_formes=len(formes), lots=np.array(lots))
for i, (P, I, C, e, fe) in enumerate(formes): D.update({f'p{i}': P.astype(np.float32), f'i{i}': I.astype(np.int32), f'c{i}': C.astype(np.float32), f'e{i}': e, f'f{i}': fe})
np.savez(f'{S}/scene.npz', **D)
