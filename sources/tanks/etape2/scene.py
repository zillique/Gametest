"""Assemble tout : immeubles finis, sol, maquette autour. python scene.py <dossier> <immeubles finis, ex. V1>   Ecrit scene.npz (pour lumiere.py), morceaux et contexte en .glb"""
import sys, os, json, math, struct, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from forge import *; import rue, rue_neons, ruelle, gravats, importlib, communs, limites
from PIL import Image
S, FINIS = sys.argv[1], sys.argv[2].split(','); DEMI = 'fin' not in sys.argv[3:]   # lumiere reduite des que demi.py a ecrit choix_<lot>.npz ; option 'fin' : lumiere entiere
ici = os.path.dirname(os.path.abspath(__file__)); p = json.load(open(ici + '/../maquette/plan.json')); Z = {**json.load(open(f'{S}/mat/divers.json')), **json.load(open(f'{S}/mat/affiches.json')), **json.load(open(f'{S}/mat/ruines.json')), **json.load(open(f'{S}/mat/boutiques.json')), **json.load(open(f'{S}/mat/neons.json'))}; D = {}; formes = []; lots = []
FEUILLES = ('divers',); ECLAT = {'rideau_allume': 1.2, 'lampe': 20., 'caisson': 8., 'caissonb': 8., 'neon': 30.}; NEONS = ('caisson', 'caissonb', 'neon')
# familles : numero range dans la couleur (0 a 63, + 64 si la teinte vient de l'exemplaire) ; trois matieres de rendu pour toute la ville
FAM = ['enduit', 'bois', 'boispeint', 'tuiles', 'terre', 'pierre', 'brique', 'paves', 'dalles', 'fer', 'fonte', 'zinc', 'laiton', 'toile', 'divers', 'rideau', 'acier', 'enseigne', 'lampe', 'rideau_allume', 'piece', 'verre', 'beton', 'tole', 'carreaux', 'affiche', 'article', 'caisson', 'neon', 'plastique', 'laque', 'vitrage', 'platre', 'papier', 'image', 'boue', 'boutique', 'caissonb', 'vignette']; MEME = {'pain': 'rideau', 'decal': 'image'}   # 64 familles au plus ; le pain partage les reglages du rideau
GROUPE = {'toile': 'feuilles', 'divers': 'feuilles', 'affiche': 'feuilles', 'image': 'feuilles', 'decal': 'feuilles', 'boutique': 'feuilles', 'vignette': 'feuilles', 'verre': 'verre'}; PAGE = 1024; communs.prepare(Z); RUINES = [n for n in FINIS if n[0] == 'R']; RUINES and gravats.prepare(f'{S}/mat/brique_c.png'); DEB = json.load(open(f'{S}/contexte/morceaux.json')); TAS = [g for g in DEB['gravats'] if g['immeuble'] == 'R1']; 'R1' in FINIS and gravats.decolle(TAS, DEB['epars'], sol=ruelle.sol(p, TAS)); TAS2 = [g for g in DEB['gravats'] if g['immeuble'] in RUINES and g['immeuble'] != 'R1']; [gravats.decolle([t], [], sol=ruelle.sol(p, [t])) for t in TAS2]; [q.__setitem__(1, -9.) for t in TAS2 for q in t['morceaux'] if math.hypot(q[0] - t['x'], q[2] - t['z']) + math.hypot(q[3], q[5]) / 2 > t['r'] + (.55 if t['immeuble'] == 'R2' else .47) and max(q[3:6]) > (.25 if t['immeuble'] == 'R2' else .12)]; json.dump([[round(float(v), 3) for v in q] for l in [*(t['morceaux'] for t in TAS + TAS2), DEB['epars']] for q in l if q[1] > -5], open(f'{S}/morceaux_rue.json', 'w')); PLACES = {}; pages = []; DOS = [n for n in FINIS if n[0] == 'V' or n in RUINES and n != 'R1' or n[0] == 'N' and n != 'N1']; AFF, RUI, BOU, NEO = (np.asarray(Image.open(f'{S}/mat/{n}_c.png').convert('RGB'), float) / 255 for n in ('affiches', 'ruines', 'boutiques', 'neons')); PAP = [(RUI[i // 4 * 256:i // 4 * 256 + 256, i % 4 * 256:i % 4 * 256 + 256] ** 2.2).mean((0, 1)) * .8 for i in range(9)]
def teinte_vue(a, AFF=AFF):   # couleur moyenne de l'image sous chaque triangle, pour que la lumiere renvoyee ait la bonne couleur
    I = a['i']; q = (a['u'][I] * 1024).clip(0, 1023).astype(int); mn, mx = q.min(1), q.max(1) + 1; m = np.array([(AFF[y0:y1:3, x0:x1:3] ** 2.2).mean((0, 1)) for (x0, y0), (x1, y1) in zip(mn, mx)]); return a['p'][I].reshape(-1, 3), np.arange(I.size).reshape(-1, 3), a['c'][I].reshape(-1, 3) * np.repeat(m, 3, 0)
def groupes(t):
    g = {}; out = {}
    for m, a in t.items(): n = m.rstrip('*'); g.setdefault(GROUPE.get(n, 'ville'), []).append(dict(a, f=np.full(len(a['p']), (FAM.index(MEME.get(n, n)) + 64 * m.endswith('*')) / 255.)))
    for n, l in g.items(): nb = np.cumsum([0] + [len(a['p']) for a in l]); out[n] = {k: np.concatenate([a[k] for a in l]) for k in ('p', 'n', 'c', 'u', 'l', 'f', 'tr') if k in l[0]}; out[n]['i'] = np.concatenate([a['i'] + b for a, b in zip(l, nb)])
    return out
def tranches(g, n):   # un maillage par page de lumiere : 'ville', puis 'ville@1' pour la deuxieme tranche (ville.js lit ce nom)
    if n == 1: return g
    out = {}
    for m, a in g.items():
        for j in range(n):
            I = a['i'][a['tr'][a['i'][:, 0]] == j]
            if len(I): u, i = np.unique(I, return_inverse=True); out[f'{m}@{j}' if j else m] = {**{k: a[k][u] for k in a if k != 'i'}, 'i': i.reshape(-1, 3)}
    return out
nt = lambda t: sum(len(a['i']) for a in t.values())
def lot(nom, fab, niveaux=(0, 1, 2)):
    F3 = [fab(k) for k in niveaux]; f = F3[0]; vit = None; [(q.ecarte(), q.ecarte_poses()) for q in F3 if nom in DOS]; f.range(PAGE, PAGE); U = f.unites(); np.savez(f'{S}/unites_{nom}.npz', r=np.array([[u[k] for k in ('x', 'y', 'w', 'h', 'bloc')] for u in U]), P=np.array([u['cartes'][0].P.reshape(-1, 3).mean(0) for u in U]), N=np.array([norme(u['cartes'][0].N.reshape(-1, 3).mean(0)) for u in U]), bas=np.array([min(c.P[..., 1].min() for c in u['cartes']) for u in U]), nc=np.array([len(u['cartes']) for u in U]))
    ch = np.load(f'{S}/choix_{nom}.npz') if DEMI and os.path.exists(f'{S}/choix_{nom}.npz') else None; r_ = np.load(f'{S}/unites_{nom}.npz')['r']
    if ch is not None and not ('r' in ch and np.array_equal(ch['r'], r_)): print(nom, 'choix de lumiere reduite perime (forme changee) : lumiere entiere, refaire demi.py'); ch = None
    if ch is not None: ch = ch['wh']
    HT = f.H if ch is None else f.reduit(PAGE, ch, PAGE)
    if ch is not None: np.savez(f'{S}/reduit_{nom}.npz', r=np.array([[u[k] for k in ('x', 'y', 'w', 'h', 'bloc', 'x2', 'y2', 'w2', 'h2')] for u in f.red]), H=HT)
    elif os.path.exists(f'{S}/reduit_{nom}.npz'): os.remove(f'{S}/reduit_{nom}.npz')
    pgs, dys, hs = [], [], [min(PAGE, HT - j * PAGE) for j in range(-(-HT // PAGE))]   # un gros immeuble est coupe en tranches d'une page ; la derniere partage sa page avec d'autres
    for h_ in hs:
        pr = limites.PAGES_PREVUES.get(nom); pr is not None and pages.extend([0] * (pr + 1 - len(pages))); pg = pr if pr is not None and pages[pr] + h_ <= PAGE else next((i for i, h in enumerate(pages) if h + h_ <= PAGE), len(pages)); pages.extend([0] * (pg == len(pages))); pgs.append(pg); dys.append(pages[pg]); pages[pg] += h_
    pg, dy = pgs[0], dys[0]
    for k, q in zip(niveaux, F3):
        assert len(q.cartes) == len(f.cartes) and all(a.P.shape == b.P.shape for a, b in zip(q.cartes, f.cartes)), 'niveaux differents'
        q.range(PAGE, PAGE); ch is None or q is f or q.reduit(PAGE, ch, PAGE); t = q.tableaux(); t0 = dict(t) if k == 0 else t0
        for a in t.values(): l_ = a['l'] * [q.W, q.H if ch is None else q.H2]; a['tr'] = np.minimum(l_[:, 1] // PAGE, len(pgs) - 1).astype(int); l_[:, 1] -= a['tr'] * PAGE; a['l'] = (l_ + np.stack([0 * a['tr'], np.array(dys)[a['tr']]], 1)) / PAGE
        v = t.pop('verre', None); g = tranches(groupes(t), len(pgs))
        if v and k == 0: vit = tranches(groupes({'verre': v}), len(pgs))
        if vit and k == niveaux[-1]: g.update(vit)   # les vitres ne changent pas de niveau
        ecrit_glb(f'{S}/{nom}_{k}.glb', g, nom); no = {}
        for b in q.poses: no[b['nom']] = no.get(b['nom'], 0) + 1
        det = {n: c * nt(MODELES[n]['niveaux'][k]) for n, c in no.items()}; to_ = nt(g) + sum(det.values()) + (nt(vit) if vit and k != niveaux[-1] else 0); PLACES.setdefault(nom, dict(triangles=[], page=pg, **({'dos': True} if nom in DOS else {})))['triangles'].append(to_); print(nom, 'niveau', k, ':', to_, 'triangles ; propres', {m: len(a['i']) for m, a in t.items()}, '; exemplaires', det)
    rel = f.releve(dys, PAGE, pgs); off = 0; mo = {}; open(f'{S}/{nom}.bin', 'wb').write(b''.join(a.tobytes() for a in rel.values()))
    for n, a in rel.items(): mo[n] = [off, len(a)]; off += len(a)
    P = np.concatenate([c.P.reshape(-1, 3) for c in f.cartes]); N = np.concatenate([c.N.reshape(-1, 3) for c in f.cartes]); xy = np.concatenate([np.stack(np.meshgrid(np.arange(c.w) + c.x, np.arange(c.h) + c.y), 2).reshape(-1, 2) for c in f.cartes]); k = np.concatenate([np.full(c.w * c.h, i) for i, c in enumerate(f.cartes)])
    PLACES[nom].update(modeles=mo, y=dy, h=hs[0], **(dict(pages=pgs, ys=dys, hs=hs) if len(pgs) > 1 else {}), centre=((P.min(0) + P.max(0)) / 2).round(2).tolist(), rayon=round(float(np.linalg.norm(P.max(0) - P.min(0)) / 2), 2), **({'bord': BORDS[nom]} if nom in BORDS else {'bord': bord_de(nom, P)} if nom[0] != 's' and nom not in limites.AU_CENTRE else {}), **({'haut': [round(float(P[:, 1].min()), 2), round(float(P[:, 1].max()), 2)]} if np.ptp(P[:, 1]) > 25 else {}))   # une tour se juge a la distance de son pied, pas de son milieu
    r = np.concatenate([np.full(c.w * c.h, min(.08, .5 * (np.linalg.norm(c.P[0, 1] - c.P[0, 0]) + np.linalg.norm(c.P[1, 0] - c.P[0, 0])))) for c in f.cartes])
    D.update({f'{nom}_P': P, f'{nom}_N': norme(N), f'{nom}_x': xy[:, 0], f'{nom}_y': xy[:, 1], f'{nom}_k': k, f'{nom}_r': r, f'{nom}_t': np.array([f.W, f.H]), f'{nom}_c': np.array(f.coul).reshape(-1, 11), f'{nom}_u': np.array(getattr(f, 'usure', [])).reshape(-1, 5)}); lots.append(nom)
    for m, p_, i, c in [(m, a['p'], a['i'], a['c']) for m, a in ((m, dict(a, **dict(zip('pic', teinte_vue(a)))) if m in ('affiche', 'article', 'caisson') else dict(a, **dict(zip('pic', teinte_vue(a, RUI)))) if m == 'image' else dict(a, **dict(zip('pic', teinte_vue(a, BOU)))) if m == 'boutique' else dict(a, **dict(zip('pic', teinte_vue(a, NEO)))) if m in ('caissonb', 'vignette') else dict(a, c=np.array(PAP)[(a['c'][:, 0] * 15 + .5).astype(int)] * a['c'][:, 2:]) if m == 'papier' else a) for m, a in t0.items())] + list(f.deplie()):
        if m == 'vitrage': c = np.full(np.shape(c), (.10, .26, .27))   # verre teinte : ce qu'il renvoie vers la rue
        if m not in ('verre', 'piece', 'decal'):   # une affiche dechiree ou un eclat plat ne fait pas d'ombre au mur qui le porte
            formes.append((p_, i, c * (.55 if m == 'divers' else 1), ECLAT.get(m, 0.), m in FEUILLES or m in ('article', 'image', 'boutique', 'vignette'), m in NEONS))
    print(nom, 'lumiere', f.W, 'x', f.H, len(P), 'points')
def immeuble(n):
    b = next(q for q in p['immeubles'] if q['id'] == n)
    def fab(k): f = Forge(16, k); importlib.import_module(n.lower()).construit(f, b, Z, [q for q in p['enseignes'] if q['immeuble'] == n], **({'debris': [g for g in DEB['gravats'] if g['immeuble'] == n]} if b['quartier'] == 'detruite' else {})); return f
    return fab
def sol(k): f = Forge(12, k); rue.construit(f, p); return f
def sol3(k): f = Forge(12, k); rue_neons.construit(f, p); return f
def sol2(k): f = Forge(12, k); ruelle.construit(f, p); return f
def deb(i): return lambda k: (lambda f: (ruelle.debris(f, p, DEB['epars'], i), f)[1])(Forge(12, k))
def bord_de(n, P): return limites.bord(n, next(q for q in p['immeubles'] if q['id'] == n)['quartier'], P[:, 0].min(), P[:, 2].min(), P[:, 0].max(), P[:, 2].max())   # tous les immeubles, avec la marge de leur quartier (limites.py)
BORDS = {'sol_est': [10., -5.5, 45., 5.5], 'sol_ouest': [ruelle.X0, ruelle.Z0, ruelle.X1, ruelle.Z1], **{f'debris_{i}': [a, ruelle.Z0, b, ruelle.Z1] for i, (a, b) in enumerate(zip(ruelle.COUPES, ruelle.COUPES[1:]))}}   # la rue se juge a la distance de son bord le plus proche, pas de son milieu : rien n'apparait a moins de 29 m
for n in FINIS: lot(n, immeuble(n))
lot('sol_sud', sol, (0,)); 'N2' in FINIS and lot('sol_est', sol3, (0,)); 'R1' in FINIS and (lot('sol_ouest', sol2), [lot(f'debris_{i}', deb(i)) for i in range(4)], json.dump(dict(note='Obstacles solides de la rue des ruines que plan.json ne connait pas : centre au sol, tailles en metres (x, y, z), cap en degres', obstacles=ruelle.OBSTACLES), open(f'{ici}/obstacles_rue.json', 'w'), indent=1)); json.dump(dict(page=PAGE, pages=len(pages), familles=FAM, lots=PLACES, sondes=[dict(nom='rue', x=0, y=3.2, z=18), dict(nom='place', x=4.5, y=3, z=9), dict(nom='est', x=19., y=3., z=-.8, boite=[-10.5, 60., -5.5, 5.5]), dict(nom='nord', x=0, y=9., z=-16., boite=[-10.9, 11., -52., 12.])] + [dict(nom=f'flaque{i}', x=x, y=round(rue.hauteur(p)(x, z) + .06, 3), z=z, **dict(zip(('boite', 'haut'), rue.boite(p, x, z)))) for i, (x, z, _, _) in enumerate(rue.FLAQUES)] + [dict(nom=f'flaque{i + len(rue.FLAQUES)}', x=x, y=round(n + .06, 3), z=z, **dict(zip(('boite', 'haut'), ruelle.boite(p, x, z)))) for i, (x, z, _, n) in enumerate(ruelle.niveaux(p) if 'R1' in FINIS else [])] + [dict(nom=f'flaque{i + len(rue.FLAQUES) + (len(ruelle.niveaux(p)) if "R1" in FINIS else 0)}', x=x, y=.08, z=z, boite=[10., 45., -5.5, 5.5], haut=20.) for i, (x, z) in enumerate(rue_neons.SONDES if 'N2' in FINIS else [])]), open(f'{S}/lots.json', 'w'))
ecrit_glb(f'{S}/communs.glb', {f'{n}.{k}.{g}': a for n, m in MODELES.items() for k in range(3) for g, a in groupes(m['niveaux'][k]).items()}, 'communs')
def garde(z, restes):   # memes fichiers, moins les triangles refaits
    b = open(f'{S}/contexte/{z}.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D_ = bytearray(b[28 + n:]); k = 0
    for me in J['meshes']:
        for q in me['primitives']: a = J['accessors'][q['indices']]; o = J['bufferViews'][a['bufferView']]['byteOffset']; t = restes[k].astype('<u4').tobytes(); D_[o:o + len(t)] = t; a['count'] = restes[k].size; k += 1
    j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4); open(f'{S}/contexte/{z}_net.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(D_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(D_), 0x004E4942) + bytes(D_))
CASS = json.load(open(f'{ici}/cassables_rue.json'))['objets'] if TAS2 else []; vus = {}   # camionnette et lampadaires bientot cassables : toujours dessines, mais sans ombre fixe
def cassable(m, q):   # triangles d'un objet cassable de la rue des ruines ; le sol dessous reste
    k = np.zeros(len(q), bool)
    for o in CASS if m.startswith(('mur_', 'metal_', 'verre_')) else (): b = np.array(o['boite']); j = ((q >= b[:3]) & (q <= b[3:])).all((1, 2)) & (q[..., 1].max(1) > .14); vus[o['num']] = vus.get(o['num'], 0) + int(j.sum()); k |= j
    return k
EPS = 1e-3; td = [t for t in p['trottoirs'] if t['quartier'] == 'detruite' and not t.get('ceinture')]
def ruines_refaites(m, q):   # rue des ruines : sol, trottoirs, bordures et rails redessines par ruelle.py
    x, y, z = q[..., 0], q[..., 1], q[..., 2]; zone = ((x > ruelle.X0 - EPS) & (x < ruelle.X1 + EPS) & (z > ruelle.Z0 - EPS) & (z < ruelle.Z1 + EPS)).all(1)
    if m.startswith('sol'): return zone & (y.max(1) < .3)
    if m == 'mur_detruite': bas, ht = np.abs(y + .0075) < EPS, np.abs(y - .1275) < EPS; return (bas | ht).all(1) & np.any([((x > t['x0'] - .09) & (x < t['x1'] + .09) & (z > t['z0'] - .09) & (z < t['z1'] + .09)).all(1) for t in td], 0)
    if m in ('metal_tours', 'mur_tours'): c = p['rail']['courbe']; an = np.degrees(np.arctan2(z - c['cz'], x - c['cx'])); return ((x < c['cx'] + .3) | (an > 11 / 14 * 90 - .6)).all(1) & (x < -9.6).all(1) & (np.abs(z) < 3).all(1) & (x > -29.6).all(1) & ((y.max(1) < .12) | (x.max(1) < -26.3))
    return np.zeros(len(q), bool)
te = [t for t in p['trottoirs'] if t['quartier'] == 'neons' and not t.get('ceinture')]
def neons_refaits(m, q):   # rue des neons : chaussee, trottoirs et bordures redessines par rue_neons.py
    x, y, z = q[..., 0], q[..., 1], q[..., 2]; zone = ((x > 10 - EPS) & (x < 45 + EPS) & (z > -5.5 - EPS) & (z < 5.5 + EPS)).all(1)
    if m.startswith('sol'): return zone & (y.max(1) < .2)
    if m == 'mur_neons': return ((x > 9.8) & (x < 45.1) & (z > -5.6) & (z < 5.6)).all(1) & (y.max(1) < .15)
    return np.zeros(len(q), bool)
# maquette autour : on retire les paves et les trottoirs refaits
tr = [t for t in p['trottoirs'] if t['quartier'] == 'vieille-ville' and not t.get('ceinture')]; tot = 0; sol = {n: np.asarray(Image.open(f'{S}/contexte/{n}.png').convert('RGB').resize((1024, 1024)), float) / 255 for n in ('sol', 'ceinture')}
for z in ('place', 'nord', 'est', 'sud', 'ouest', 'coin-ne', 'coin-se', 'coin-so', 'coin-no', 'fond'):
    restes = []
    for m, a, ex in lit_glb(f'{S}/contexte/{z}.glb'):
        P, I = a['p'], a['i']; q = P[I]; mx, mn = q.max(1), q.min(1); g = (mx[:, 1] < .22) & (mn[:, 0] > -15.3) & (mx[:, 0] < 12.5) & (mn[:, 2] > 6.3) & (mx[:, 2] < 45.3)
        if m == 'mur_vieille-ville': I = I[~g]
        elif m.startswith('sol_'): c = q.mean(1); I = I[~(g & np.array([any(t['x0'] <= x <= t['x1'] and t['z0'] <= z_ <= t['z1'] and y > .05 for t in tr) for x, y, z_ in c]))]
        if 'N2' in FINIS: I = I[~neons_refaits(m, P[I])]
        if 'R1' in FINIS: I = I[~ruines_refaites(m, P[I])]
        restes.append(I); tot += len(I); col = a['c'] * 1.
        if 'u' in a and m.startswith('sol'): t = sol['ceinture' if m.startswith('solc') else 'sol']; u = a['u']; col = lin_ = t[np.clip((u[:, 1] * 1023).astype(int), 0, 1023), np.clip((u[:, 0] * 1023).astype(int), 0, 1023)] ** 2.2
        if m.startswith('rayon'): continue
        em = m.startswith(('lumiere', 'enseigne_')); formes.append((P, I[~cassable(m, P[I])], col * .9, ex * (.9 if em else 0), m.startswith('feuille'), em and m.endswith('_neons')))
    garde(z, restes)
print('maquette autour', tot, 'triangles', '; cassables hors des ombres', vus); assert len(vus) == len(CASS) and all(v > 30 for v in vus.values()), 'un objet cassable a bouge : refaire cassables_rue.json'
a, h = math.radians(p['soleil']['azimut_ouest_du_sud']), math.radians(p['soleil']['hauteur']); D.update(soleil=np.array([-math.sin(a) * math.cos(h), math.sin(h), math.cos(a) * math.cos(h)]), force=p['soleil']['force'], couleur=lin(p['soleil']['couleur']), nb_formes=len(formes), lots=np.array(lots))
for i, (P, I, C, e, fe, ne) in enumerate(formes): D.update({f'p{i}': P.astype(np.float32), f'i{i}': I.astype(np.int32), f'c{i}': C.astype(np.float32), f'e{i}': e, f'f{i}': fe, f'n{i}': ne})
np.savez(f'{S}/scene.npz', **D)
