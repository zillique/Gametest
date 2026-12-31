"""Formes solides : l'immeuble fini compare a la vraie geometrie de la maquette (formes.mjs), jamais a saillies.json, qui est arrondi a 25 cm.
node formes.mjs <dossier> V2,V3   puis   python formes.py <dossier> V2,V3 [image]      Sort en erreur si une forme depasse. image : ecrit <dossier>/formes/<id>_<vue>.png (rouge : depasse, bleu : manque)
Chaque immeuble est regarde des 4 cotes et du dessus, par cases de 5 cm : dans chaque case, jusqu'ou la matiere avance.
Seuils de FICHE-VILLE.md : murs au sol 2 cm ; relief 8 cm entre 0,40 et 1,60 m, 20 cm ailleurs ; 30 cm sur les toits et au-dessus de 15 m ; balcon, auvent, enseigne de la maquette manquant ou deplace : 10 cm.
Aussi : aucune paire de faces paralleles a moins de 3 mm qui se recouvrent et se voient d'une chaussee (demande bpy) ; aucun store traverse par une autre piece ; verre des lampes pris dans une zone unie. Les jours dans les toits : toits.py. Les avances se comptent depuis le mur de la maquette, etage en avancee compris."""
import sys, os, json, math, numpy as np; from scipy.ndimage import maximum_filter, minimum_filter, label; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from forge import lit_glb, voisines; import limites
PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../maquette/plan.json'))); CASE = .05; VIDE = -99.
# exceptions ecrites : {immeuble: [(nom, [x0, y0, z0, x1, y1, z1] dans le repere du monde)]}. Seulement apres avoir refait conduite/saillies.json et relance conduite/controles.mjs (poulie de V6, de M4)
EXCEPTIONS = {}
def fini(S, n):   # triangles du niveau 0 et de ses exemplaires, dans le monde
    out = [a['p'][a['i'].reshape(-1, 3)] for _, a, *_ in lit_glb(f'{S}/{n}_0.glb')]; G = json.load(open(f'{S}/lots.json'))['lots'][n]; D = np.fromfile(f'{S}/{n}.bin', '<f4').reshape(-1, 24); C = {}
    for m, a, *_ in lit_glb(f'{S}/communs.glb'):
        q, k, _ = m.split('.'); C.setdefault(q, []).append(a['p'][a['i'].reshape(-1, 3)]) if k == '0' else 0
    for m, (a, nb) in G['modeles'].items():
        for d in D[a:a + nb]:
            for t in C.get(m, []): t = t.copy(); t[..., 1] += d[19] * np.sin(np.clip(t[..., 0], 0, 1) * math.pi); out.append(t @ d[:12].reshape(4, 3)[:3] + d[9:12])
    return np.concatenate(out).astype(float)
def tout(S, n, k=0):
    """tous les triangles d'un niveau dans le monde, avec leur sens et leur famille (numero de FAM dans scene.py) : ceux que le jeu dessine, vitres comprises (elles sont dans le fichier du niveau 2)"""
    P, F = [], []; aj = lambda a, M=None, pli=0: (lambda t: (P.append(t if M is None else (t + np.stack([0 * t[..., 0], pli * np.sin(np.clip(t[..., 0], 0, 1) * math.pi), 0 * t[..., 0]], -1)) @ M[:3] + M[3]), F.append((a['f'][a['i'][:, 0], 0] * 255 + .5).astype(int) % 64 if a['f'].size else np.full(len(t), -1))))(a['p'][a['i'].reshape(-1, 3)].astype(float))
    for m, a, *_ in lit_glb(f'{S}/{n}_{k}.glb'): aj(a)
    for m, a, *_ in lit_glb(f'{S}/{n}_2.glb') if k < 2 else (): m.split('@')[0] == 'verre' and aj(a)
    G = json.load(open(f'{S}/lots.json'))['lots'][n]; D = np.fromfile(f'{S}/{n}.bin', '<f4').reshape(-1, 24).astype(float); C = {}
    for m, a, *_ in lit_glb(f'{S}/communs.glb'): q, j, _ = m.split('.'); C.setdefault(q, []).append(a) if int(j) == k else 0
    for m, (a, nb) in G['modeles'].items(): [aj(c, d[:12].reshape(4, 3), d[19]) for d in D[a:a + nb] for c in C.get(m, [])]
    return np.concatenate(P), np.concatenate(F)
def points(T, pas=CASE * .8):   # semis regulier sur chaque triangle, plus serre qu'une case
    m = np.ceil(np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1) / pas).clip(1).astype(int); out = []
    for k in np.unique(m):
        Q = T[m == k]
        if k > 60 and len(Q):   # grand triangle : coupe en 4
            a, b, c = Q[:, 0], Q[:, 1], Q[:, 2]; d, e, f = (a + b) / 2, (b + c) / 2, (c + a) / 2; out.append(points(np.concatenate([np.stack(t, 1) for t in ((a, d, f), (d, b, e), (f, e, c), (d, e, f))]), pas)); continue
        u, v = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); u, v = u[u + v <= k] / k, v[u + v <= k] / k; out.append((Q[:, None, 0] * (1 - u - v)[None, :, None] + Q[:, None, 1] * u[None, :, None] + Q[:, None, 2] * v[None, :, None]).reshape(-1, 3))
    return np.concatenate(out)
def carte(P, vue, W, H):   # vue 0 a 3 : devant (+z), droite (+x), derriere, gauche ; 4 : dessus. Rend l'avancee par case
    x, y, z = P.T; u, v, h = ((x, y, z), (-z, y, x), (-x, y, -z), (z, y, -x), (x, z, y))[vue]; i, j = np.floor(u / CASE).astype(int) + W // 2, np.floor(v / CASE).astype(int) + (W // 2 if vue == 4 else 0); ok = (i >= 0) & (i < W) & (j >= 0) & (j < (W if vue == 4 else H)); M = np.full((W if vue == 4 else H, W), VIDE); np.maximum.at(M, (j[ok], i[ok]), h[ok]); return M
def avance(v, plan, n):
    h, e = np.histogram(v, np.arange(plan - .3, plan + .305, .005)); g = np.convolve(h, np.ones(4), 'valid'); k = np.where(g > .1 * n)[0]; return e[k[-1] + 3] if len(k) else plan   # 4 pas : 2 cm d'epaisseur
def rond(r): r = round(r / CASE); a = np.arange(-r, r + 1); return a[:, None] ** 2 + a[None] ** 2 <= r * r + .5
def compare(b, A, B, exc=(), T_=None):
    """A : points finis, B : points de la maquette, dans le repere de l'immeuble. T_ : points finis, gravats compris. Un mur debout derriere un tas compte pour « manque » (sans lui, le tas retire emporte aussi le pied du mur, et le controle le croit absent). Rend la liste des fautes"""
    d, w = b['profondeur'] / 2, b['largeur'] / 2; mur = limites.hauteur(b)[0]; W = 2 * int((max(w, d) + 6) / CASE); H = int((max(A[:, 1].max(), B[:, 1].max()) + 1) / CASE); F = []; K = {}
    for vue in range(5):
        a, m = carte(A, vue, W, H), carte(B, vue, W, H); y = (np.arange(len(a)) + .5)[:, None] * CASE * np.ones(W); plan = (d, w, d, w, 0)[vue]
        if vue < 4:   # murs au sol : le plan le plus en avant qui couvre un dixieme de la facade sous 2 m
            q = [c[(y > .1) & (y < 2) & (abs(c - plan) < .3)] for c in (a, m)]
            if min(len(v) for v in q) > 400: e = [avance(v, plan, (y[:, :1] * 0 + (y[:, :1] > .1) * (y[:, :1] < 2)).sum() * 2 * (w, d, w, d)[vue] / CASE) for v in q]; K[vue] = e[0] - e[1]; abs(K[vue]) > .0201 and F.append(('mur', vue, abs(K[vue]), 0, 0, 0))
        zone = (y > 15) | (y > mur - .3) if vue < 4 else np.ones_like(a, bool); dep = np.zeros_like(a, bool)
        for z, tol in ((zone, .3), (~zone & (y >= .4) & (y <= 1.6), .08), (~zone & ((y < .4) | (y > 1.6)), .2)):
            if z.any(): dep |= z & (a > maximum_filter(m, footprint=rond(max(tol, .1)), mode='constant', cval=VIDE) + tol + .005) & (a > (plan + tol if vue < 4 else mur - 1))
        M = minimum_filter(m, footprint=rond(.1), mode='constant', cval=VIDE); pres = maximum_filter(a if T_ is None else carte(T_, vue, W, H), footprint=rond(.25 if vue < 4 else .3), mode='constant', cval=VIDE); man = (M > plan + .25) & (pres < M - .1 - .2 * zone) if vue < 4 else (M > mur - 1) & (pres < M - .3)
        for nom, q in (('depasse', dep), ('manque', man)):
            L, n = label(q, np.ones((3, 3)))
            for k in range(1, n + 1):
                j, i = np.where(L == k)
                if len(j) < (4 if nom == 'depasse' else 16): continue
                r = m[j, i] if nom == 'depasse' else pres[j, i]; e = (a[j, i] - np.maximum(r, plan if vue < 4 else 0)).max() if nom == 'depasse' else (M[j, i] - np.maximum(r, plan if vue < 4 else 0)).max(); F.append((nom, vue, e, len(j) * CASE ** 2, (i.mean() - W // 2) * CASE, (j.mean() - (W // 2 if vue == 4 else 0)) * CASE))
        K[f'c{vue}'] = (a, dep, man)
    return F, K
def face_a_face(b, P, F, ecart=.003, mini=5e-5, plaque=None):
    """paires de faces paralleles, tournees du meme cote, a moins de 3 mm l'une de l'autre, qui se recouvrent de plus d'un demi centimetre carre et que l'on voit d'une chaussee : elles clignotent en dents de scie.
    plaque=(murs, bois), familles : a la place, mur plaque devant une poutre a moins de 4,8 mm (tache claire au coin ; le mortier de V1, voulu, deborde de 5 mm ou plus)"""
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from visible import Visible
    O = np.array([b['x'], 0, b['z']]); P = P - O; out = [q for q in voisines(P, ecart, mini) if abs(q[3]) < ecart - 2e-5] if plaque is None else [q for q in voisines(P, .0048, mini) if (F[q[0]] in plaque[0] and F[q[1]] in plaque[1] and q[3] < -2e-5) or (F[q[1]] in plaque[0] and F[q[0]] in plaque[1] and q[3] > 2e-5)]
    if not out: return []
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; H = limites.hauteur(b)[0]; r = .35; q = b['orientation'] % 180 != 0; w, p_ = (b['profondeur'], b['largeur']) if q else (b['largeur'], b['profondeur']); W = Visible(b['id']).corps([(b['x'] - w / 2 + r, 0, b['z'] - p_ / 2 + r, b['x'] + w / 2 - r, H - .3, b['z'] + p_ / 2 - r)]); B = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(len(P) * 3).reshape(-1, 3).tolist(), epsilon=0.); vus = []
    for i, j, a, e, c in out:
        D = W.libres(c + O); D = D[D @ n[i] > .05]
        for d in D[::max(1, len(D) // 16)]:
            if B.ray_cast(Vector(c + n[i] * .004 + d * .002), Vector(d), 60)[0] is None: vus.append((F[i], F[j], a, c + O, abs(e), n[i])); break
    return vus
def stores(b, P, F, FAM, jeu=.12):
    """un store fait partie des formes solides : sa toile ne traverse aucune autre piece au-dela de 12 cm devant la facade (la, elle est seulement accrochee). Rend les endroits ou elle est percee"""
    import bpy; from mathutils.bvhtree import BVHTree
    L = local(b, P.reshape(-1, 3)).reshape(-1, 3, 3); d = b['profondeur'] / 2; t = (F == FAM.index('toile')) & (L[..., 1].max(1) < b['h_rdc']) & (L[..., 2].max(1) > d); o = ~np.isin(F, [FAM.index(q) for q in ('toile', 'fer', 'verre', 'divers')]) & (L[..., 2].max(1) > d + jeu) & (L[..., 1].min(1) < b['h_rdc']); out = []
    if not t.any() or not o.any(): return out
    A, B, G = L[t], L[o], F[o]; mk = lambda q: BVHTree.FromPolygons(q.reshape(-1, 3).tolist(), np.arange(len(q) * 3).reshape(-1, 3).tolist(), epsilon=0.)
    for i, j in mk(A).overlap(mk(B)):
        for U, V in ((A[i], B[j]), (B[j], A[i])):   # chaque bord de l'un contre la face de l'autre
            n = np.cross(V[1] - V[0], V[2] - V[0]); h = (U - V[0]) @ n
            for k in range(3):
                a, c = h[k], h[(k + 1) % 3]
                if a * c < 0: q = U[k] + (U[(k + 1) % 3] - U[k]) * a / (a - c); s = [np.cross(V[(m + 1) % 3] - V[m], q - V[m]) @ n for m in range(3)]; min(s) >= 0 and q[2] > d + jeu and out.append((FAM[G[j]], q.round(2).tolist()))
    return out
def lampes(S, n):
    """le verre d'une lampe lit une zone unie de la planche d'images : sinon on y voit un morceau d'enseigne. Rend les triangles fautifs et leur ecart de couleur sur 255"""
    from PIL import Image
    FAM = json.load(open(f'{S}/lots.json'))['familles']; I = None; out = []
    for m, a, *_ in lit_glb(f'{S}/{n}_0.glb'):
        k = np.where((a['f'][a['i'].reshape(-1, 3)[:, 0], 0] * 255 + .5).astype(int) % 64 == FAM.index('lampe'))[0] if a['f'].size else []
        if len(k) and I is None: I = np.asarray(Image.open(f'{S}/mat/divers_c.png').convert('RGB')).astype(float)
        for t in k:
            u = a['u'][a['i'].reshape(-1, 3)[t]] % 1; H, W = I.shape[:2]; x0, y0 = np.floor(u.min(0) * [W, H]).astype(int); x1, y1 = np.ceil(u.max(0) * [W, H]).astype(int) + 1
            z = [np.ptp(Q[max(0, a_):b_, max(0, x0):x1], axis=(0, 1)).max() for Q, a_, b_ in ((I, y0, y1),)]; z[0] > 3 and out.append((round(float(z[0])), local(b_de(n), a['p'][a['i'].reshape(-1, 3)[t]].mean(0)[None])[0].round(2).tolist()))
    return out
def b_de(n): return next(q for q in PLAN['immeubles'] if q['id'] == n)
VUES = ('devant', 'droite', 'derriere', 'gauche', 'dessus')
def local(b, P): c, s = math.cos(math.radians(b['orientation'])), math.sin(math.radians(b['orientation'])); x, z = P[:, 0] - b['x'], P[:, 2] - b['z']; return np.stack([c * x - s * z, P[:, 1], s * x + c * z], 1)
def hors(P, n):   # retire les gravats du plan, dessines a part dans la maquette, et les exceptions ecrites
    for g in PLAN['gravats']:
        if g['immeuble'] == n: P = P[~((np.hypot(P[:, 0] - g['x'], P[:, 2] - g['z']) < g['r'] + .5) & (P[:, 1] < max(1.6, g['h'] * 1.5)))]
    for _, q in EXCEPTIONS.get(n, []): P = P[~((P >= q[:3]) & (P <= q[3:])).all(1)]
    return P
if __name__ == '__main__':
    S, L = sys.argv[1], sys.argv[2].split(','); p = PLAN; faux = 0; RES = f'{S}/formes/resultat.json'; J = json.load(open(RES)) if os.path.exists(RES) else {}; os.makedirs(f'{S}/formes', exist_ok=True)
    for n in L:
        b = next(q for q in p['immeubles'] if q['id'] == n); F, K = compare(b, local(b, hors(points(fini(S, n)), n)), local(b, points(np.fromfile(f'{S}/formes/{n}.bin', '<f4').reshape(-1, 3, 3).astype(float))), T_=local(b, points(fini(S, n)))); faux += len(F); bas = int(sum(f[0] == 'mur' or f[1] < 4 and f[5] < 4 for f in F)); J[n] = dict(fautes=len(F), sous_4m=bas, exceptions=[q[0] for q in EXCEPTIONS.get(n, [])]); json.dump(J, open(RES, 'w'))
        print(n, 'murs au sol :', ', '.join(f'{VUES[v]} {K[v] * 100:+.1f} cm' for v in range(4) if v in K), '; exceptions', [q[0] for q in EXCEPTIONS.get(n, [])], ';', len(F), 'fautes, dont', bas, 'sous 4 m', 'NON' if F else 'oui')
        FAM = json.load(open(f'{S}/lots.json'))['familles']; fa = [face_a_face(b, *tout(S, n, k)) for k in range(3)]; pq = [face_a_face(b, *tout(S, n, k), plaque=([FAM.index('enduit'), FAM.index('brique')], [FAM.index('bois')])) for k in range(3)]; st = stores(b, *tout(S, n, 0), FAM); la = lampes(S, n); J[n].update(faces=[len(q) for q in fa], plaques=[len(q) for q in pq], stores=len(st), lampes=len(la)); json.dump(J, open(RES, 'w')); faux += sum(J[n]['faces']) + sum(J[n]['plaques']) + len(st) + len(la)
        print('   faces confondues vues de la rue, par niveau :', J[n]['faces'], ', cm2 :', [round(sum(v[2] for v in q) * 1e4) for q in fa], '; store perce :', len(st), 'fois ; verre de lampe pas uni :', len(la), 'triangles', '; mur devant une poutre, par niveau :', J[n]['plaques'], 'cm2', [round(sum(v[2] for v in q) * 1e4) for q in pq], 'NON' if sum(J[n]['faces']) + sum(J[n]['plaques']) + len(st) + len(la) else 'oui')
        for q, k in [(v, k) for k in range(3) for v in sorted(fa[k], key=lambda v: -v[2])[:8]]: print('     niveau', k, ':', FAM[q[0]], 'contre', FAM[q[1]], round(q[2] * 1e4, 1), 'cm2, ecart', round(q[4] * 1000, 1), 'mm, a', local(b, q[3][None])[0].round(2).tolist())
        for q in sorted(pq[0], key=lambda v: -v[2])[:6]: print('     mur devant une poutre :', round(q[2] * 1e4, 1), 'cm2, ecart', round(q[4] * 1000, 1), 'mm, a', local(b, q[3][None])[0].round(2).tolist())
        for q in st[:4]: print('     store traverse par', *q)
        for q in la[:4]: print('     lampe : ecart de couleur', *q)
        for f in sorted(F, key=lambda f: -f[3])[:30]: print('  ', f[0], 'vu de', VUES[f[1]], ':', round(f[2] * 100), 'cm sur', round(f[3], 2), 'm2, a', round(f[4], 2), 'm du milieu,', 'z' if f[1] == 4 else 'hauteur', round(f[5], 2))
        if 'image' in sys.argv:
            from PIL import Image
            for v in range(5): a, d, m = K[f'c{v}']; o = a > VIDE; g = np.where(o, 60 + 150 * np.clip((a - np.percentile(a[o], 2)) / max(np.ptp(np.percentile(a[o], (2, 99))), .1), 0, 1), 0); I = np.stack([np.where(d, 255, np.where(m, 0, g)), np.where(d | m, 0, g), np.where(m, 255, np.where(d, 0, g))], 2).astype('u1'); Image.fromarray(I if v == 4 else I[::-1]).save(f'{S}/formes/{n}_{VUES[v]}.png')
    sys.exit(1 if faux else 0)
