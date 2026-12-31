"""Fabrique les formes : triangles par matiere, et pour chaque surface une petite carte de lumiere dont chaque point a sa place exacte sur l'objet.
Reperes comme dans la maquette : metres, y vers le haut."""
import numpy as np, json, struct, math
def T(x, y, z): m = np.eye(4); m[:3, 3] = x, y, z; return m
def _r(a, i, j): m = np.eye(4); c, s = math.cos(a), math.sin(a); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
RX = lambda a: _r(a, 1, 2); RY = lambda a: _r(a, 2, 0); RZ = lambda a: _r(a, 0, 1)
def X(*m): r = m[0]; [r := r @ q for q in m[1:]]; return r
def lin(c):
    if not isinstance(c, str): return np.array(c, float)
    v = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def norme(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def hasard(g):
    a = (g * 2654435761) & 0xffffffff
    def r():
        nonlocal a; im = lambda x, y: (x * y) & 0xffffffff
        a = (a + 0x6D2B79F5) & 0xffffffff; t = a; t = im(t ^ t >> 15, t | 1); t ^= (t + im(t ^ t >> 7, t | 61)) & 0xffffffff; return ((t ^ t >> 14) & 0xffffffff) / 4294967296
    return r
class Carte:
    """w x h points ; P et N : place et direction de chaque point dans le monde"""
    def __init__(s, P, N): s.P, s.N = P, N; s.h, s.w = P.shape[:2]; s.x = s.y = 0
# Niveaux de detail : 0 de pres, 1 des 35 m, 2 des 80 m. Le meme programme est rejoue a chaque niveau : memes cartes de lumiere, moins de triangles.
TOL = (.0025, .022, .075); FIN = (.0025, .0085, .03); MINI = (0., .036, .1)   # ecart de forme tolere, et largeur sous laquelle une surface disparait (metres)
def utiles(P, axe, tol):
    """lignes a garder dans une grille pour que la forme ne bouge pas de plus de tol"""
    A = np.moveaxis(P, axe, 0); n = len(A); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).max(1) + 1e-7)]; g = {0, n - 1}; pile = [(0, n - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        k = ((t[a + 1:b] - t[a]) / (t[b] - t[a]))[:, None, None]; e = np.linalg.norm(A[a + 1:b] - A[a] * (1 - k) - A[b] * k, axis=2).max(1); i = int(e.argmax())
        if e[i] > tol: i += a + 1; g.add(i); pile += [(a, i), (i, b)]
    return sorted(g)
MODELES = {}   # exemplaires communs a toute la ville : nom -> niveaux de triangles et petites cartes de lumiere
def modele(nom, fabrique, dens=16):
    """fabrique(forge) dessine l'objet une fois, dans son propre repere"""
    if nom in MODELES: return MODELES[nom]
    niv = []
    for k in range(3): g = Forge(dens, k); fabrique(g); g.ecarte(.005); niv.append(g)
    g = niv[0]; W = max([8] + [c.w + 2 for c in g.cartes]); W = max(W, math.ceil(math.sqrt(sum((c.w + 2) * (c.h + 2) for c in g.cartes)) * 1.05)) if g.cartes else 1
    for q in niv:
        q.range(W) if q.cartes else setattr(q, 'W', 1) or setattr(q, 'H', 1)
    MODELES[nom] = dict(cartes=[(c, c.x, c.y) for c in g.cartes], w=g.W, h=g.H, niveaux=[q.tableaux() for q in niv]); return MODELES[nom]
saute = lambda y, h, page: y if y // page == (y + h - 1) // page else (y // page + 1) * page   # rangee qui deborderait de la page : elle commence la suivante
def aire(c): c = np.asarray(c); d = np.roll(c, -1, 0); return (c[:, 0] * d[:, 1] - d[:, 0] * c[:, 1]).sum() / 2
def lisse(li, tol):   # points utiles d'une ligne brisee
    g = {0, len(li) - 1}; pile = [(0, len(li) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        d = li[b] - li[a]; q = li[a + 1:b] - li[a]; n = np.linalg.norm(d); e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / n if n > 1e-6 else np.linalg.norm(q, axis=1); i = int(e.argmax())
        if e[i] > tol: i += a + 1; g.add(i); pile += [(a, i), (i, b)]
    return sorted(g)
def contour(c, tol):   # la meme chose pour un contour ferme : coupe en deux aux points les plus eloignes
    a = int(((c - c.mean(0)) ** 2).sum(1).argmax()); b = int(((c - c[a]) ** 2).sum(1).argmax()); a, b = sorted((a, b)); r = np.arange(len(c)); u, v = r[a:b + 1], np.r_[r[b:], r[:a + 1]]; return sorted({int(u[i]) for i in lisse(c[u], tol)} | {int(v[i]) for i in lisse(c[v], tol)})
def taille(c):   # triangles d'un contour simple, dans le sens inverse des aiguilles
    r = list(range(len(c))); I = []; X_ = lambda o, a, b: (a[..., 0] - o[..., 0]) * (b[..., 1] - o[..., 1]) - (a[..., 1] - o[..., 1]) * (b[..., 0] - o[..., 0])
    while len(r) > 3:
        mieux = None
        for i in range(len(r)):
            a, b, d = r[i - 1], r[i], r[(i + 1) % len(r)]; A, B, D = c[a], c[b], c[d]; s = X_(A, B, D)
            if s < 1e-10: 
                if s > -1e-10: mieux = (9, i); break   # point aligne : inutile
                continue
            q = c[[k for k in r if k not in (a, b, d)]]
            if ((X_(A, B, q) > -1e-9) & (X_(B, D, q) > -1e-9) & (X_(D, A, q) > -1e-9) & (np.abs(q - A).sum(1) > 1e-7) & (np.abs(q - B).sum(1) > 1e-7) & (np.abs(q - D).sum(1) > 1e-7)).any(): continue
            f = s / (((A - B) ** 2).sum() + ((B - D) ** 2).sum() + ((D - A) ** 2).sum())
            if mieux is None or f > mieux[0]: mieux = (f, i)
            if len(r) > 40 and f > .12: break
        if mieux is None: break
        i = mieux[1]; I += [[r[i - 1], r[i], r[(i + 1) % len(r)]]] * int(mieux[0] < 9); r.pop(i)
    return np.array(I + ([r] if len(r) == 3 else []))
def coupe(A, B):   # partie commune de deux triangles du plan : son contour, ou None
    s = lambda t: (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0]); P = list(A if s(A) > 0 else A[::-1]); B = B if s(B) > 0 else B[::-1]
    for k in range(3):
        a, e = B[k], B[(k + 1) % 3] - B[k]; v = [e[0] * (p[1] - a[1]) - e[1] * (p[0] - a[0]) for p in P]; Q = []
        for i in range(len(P)):
            j = (i + 1) % len(P)
            if v[i] >= 0: Q.append(P[i])
            if (v[i] > 0) != (v[j] > 0) and v[i] != v[j]: Q.append(P[i] + (P[j] - P[i]) * v[i] / (v[i] - v[j]))
        P = Q
        if len(P) < 3: return None
    return np.array(P)
def voisines(P, ecart, mini):
    """paires de triangles (n, 3, 3) paralleles, tournes du meme cote, a moins de ecart metres l'un de l'autre et qui se recouvrent de plus de mini m2 : (i, j, surface commune, avance de j sur i, place)"""
    from scipy.spatial import cKDTree
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); s = np.linalg.norm(n, axis=1); G = np.where(s > 2 * mini)[0]; P, n = P[G], n[G] / s[G][:, None]; h = (P.mean(1) * n).sum(1); mn, mx = P.min(1) - ecart, P.max(1) + ecart; k = ecart / .01; Q = np.c_[n * k, h]; out = []
    for i, V in enumerate(cKDTree(Q).query_ball_point(Q, ecart * 2.5)):
        V = np.array([v for v in V if v > i])
        if not len(V): continue
        V = V[(mn[V] < mx[i]).all(1) & (mx[V] > mn[i]).all(1) & (n[V] @ n[i] > .99995)]
        if not len(V): continue
        u = P[i, 1] - P[i, 0]; u = u / np.linalg.norm(u); v = np.cross(n[i], u); A = np.stack([P[i] @ u, P[i] @ v], 1)
        for j in V:
            C = coupe(A, np.stack([P[j] @ u, P[j] @ v], 1))
            if C is None: continue
            m = C.mean(0); q = u * m[0] + v * m[1]; d = [((P[k_, 0] - q) * n[k_]).sum() / (n[k_] @ n[i]) for k_ in (i, j)]; x, y = C.T; a = abs((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()) / 2
            if abs(d[0] - d[1]) < ecart and a > mini: out.append((G[i], G[j], a, d[1] - d[0], q + n[i] * max(d)))
    return out
class Forge:
    def __init__(s, densite=12, niveau=0): s.m = {}; s.cartes = []; s.d = densite; s.coul = []; s.r = np.random.default_rng(7); s.niv = niveau; s.poses = []; s.nc = 0; s.regle = None   # regle(places, directions, densite, niveaux) : points de lumiere par metre selon la place, propre a l'immeuble
    def carte(s, P, N): c = Carte(P, N); c.bloc = None; s.cartes.append(c); return len(s.cartes) - 1
    def pose(s, nom, M, teinte='#ffffff', uv=(0, 0, 1), pli=0., carte=None, lm=None):
        """un exemplaire du modele. carte + lm = (x, y, largeur, hauteur) en points : place dans une carte deja faite, sinon l'exemplaire a la sienne"""
        m = MODELES[nom]; b = dict(nom=nom, M=np.array(M, float), teinte=lin(teinte), uv=uv, pli=pli, carte=carte, lm=lm, bloc=None)
        if carte is None:
            R = M[:3, :3]; Rn = np.linalg.inv(R).T; b['bloc'] = q = dict(w=m['w'], h=m['h'], x=0, y=0)
            for c, dx, dy in m['cartes']: i = s.carte(c.P @ R.T + M[:3, 3], norme(c.N @ Rn.T)); s.cartes[i].bloc = (q, dx, dy)
        s.poses.append(b)
    def pousse(s, mat, P, N, U, I, col, L, carte, sens=None):
        """P, N : sommets dans le monde ; U : place dans la matiere ; L : place dans la carte de lumiere, en points"""
        a = s.m.setdefault(mat, dict(p=[], n=[], u=[], c=[], l=[], k=[], i=[], o=[], nb=0)); n = len(P); s.no = getattr(s, 'no', 0) + 1; a['o'].append(s.no); I = np.asarray(I).reshape(-1, 3)
        g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); inv = (g * (N if sens is None else sens)[I].sum(1)).sum(1) < 0; I = I.copy(); I[inv] = I[inv][:, [0, 2, 1]]; I = I[np.linalg.norm(g, axis=1) > 1e-9]
        col = np.broadcast_to(lin(col), (n, 3)); a['p'].append(P); a['n'].append(N); a['u'].append(U); a['c'].append(col); a['l'].append(L); a['k'].append(np.full(n, carte)); a['i'].append(I + a['nb']); a['nb'] += n
    def ecarte(s, e=.0035):
        """deux faces au meme endroit clignotent en dents de scie : la derniere dessinee avance de 3,5 mm, et toujours la poutre plutot que le mur. Seuls des sommets bougent : memes triangles, memes cartes de lumiere"""
        M = []; T = []; U = []; I_ = []; rang_ = {'enduit': 0, 'platre': 0, 'brique': 0, 'pierre': 1}   # un mur ne passe jamais devant ce qui est pose dessus : poutre, volet, descente d'eau
        for m, a in s.m.items():
            deb = 0
            for q, (p, i) in enumerate(zip(a['p'], a['i'])): a['p'][q] = p = np.array(p, float); i = i - deb; deb += len(p); M.append(((rang_.get(m, 2), a['o'][q]), p)); T.append(p[i]); U.append(np.full(len(i), len(M) - 1)); I_.append(i)
        if not T: return
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        T, U, I_ = np.concatenate(T), np.concatenate(U), np.concatenate(I_); O = T.reshape(-1, 3).mean(0); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; L = {}; tourne = set()
        s_ = (U[:, None] * 100000 + I_).ravel(); t = np.repeat(np.arange(len(T)), 3); o = np.argsort(s_, kind='stable'); s_, t = s_[o], t[o]; pr = [(t[:-k], t[k:], s_[:-k] == s_[k:]) for k in range(1, 9) if len(t) > k]; a, b = (np.concatenate([q[v][q[2]] for q in pr]) for v in (0, 1)); g = (n[a] * n[b]).sum(1) > .995; ng, de = connected_components(coo_matrix((np.ones(g.sum()), (a[g], b[g])), (len(T),) * 2), False)   # une face : triangles d'une meme piece qui se touchent dans le meme plan
        for i, j, a, d, _ in sorted(voisines(T - O, .02, 2e-5), key=lambda q: (max(q[:2]), min(q[:2]))):
            if U[i] != U[j]: L.setdefault(de[i], []).append((de[j], d)); L.setdefault(de[j], []).append((de[i], -d))
            elif abs(d) < 5e-4 and min(i, j) not in tourne: tourne.add(max(i, j))   # tuyau aplati au niveau moyen : ses deux moities regardaient du meme cote, l'une se tourne vers l'arriere
        if tourne:
            deb = 0
            for a in s.m.values():
                for q, i in enumerate(a['i']): k = [t - deb for t in range(deb, deb + len(i)) if t in tourne]; deb += len(i); a['i'][q] = i = i.copy(); i[k] = i[k][:, [0, 2, 1]]
        no = {x: M[u][0] for x, u in zip(de, U)}; av = {}
        for x in sorted(L, key=lambda x: (no[x], x)):   # av : avance de chaque face ; d : de combien l'autre est devant
            bloc = sorted(d + av[y] for y, d in L[x] if y in av); v = 0.
            for b in bloc:
                if abs(b - v) < e - 5e-5: v = b + e
            av[x] = v
        for x, v in av.items():
            if v: t = np.where(de == x)[0]; k = np.unique(I_[t]); M[U[t[0]]][1][k] += n[t].mean(0) * v
        s.avances = {x: v for x, v in av.items() if v}
    def ecarte_poses(s, e=.0035):
        """la meme chose entre exemplaires communs voisins (tuiles faitieres, geraniums) : le dernier pose avance"""
        for _ in range(6):
            fini = True
            for k in (0, 1):
                T = []; U = []
                for q, b in enumerate(s.poses):
                    if b['nom'].startswith(('faitiere', 'geranium')):
                        for a in MODELES[b['nom']]['niveaux'][k].values(): p = a['p'][a['i'].reshape(-1, 3)] @ b['M'][:3, :3].T + b['M'][:3, 3]; T.append(p); U.append(np.full(len(p), q))
                if not T: return
                T, U = np.concatenate(T), np.concatenate(U); O = T.reshape(-1, 3).mean(0); vus = set()
                for i, j, a, d, _ in voisines(T - O, .0032, 3e-5):
                    i, j, d = (i, j, d) if U[i] < U[j] else (j, i, -d)
                    if U[i] != U[j] and U[j] not in vus: vus.add(U[j]); n = np.cross(T[j, 1] - T[j, 0], T[j, 2] - T[j, 0]); s.poses[U[j]]['M'][:3, 3] += n / np.linalg.norm(n) * (e - d); fini = False
            if fini: break
    # surface en grille, le socle de tout le reste ; P : lignes x colonnes x 3 dans le repere M
    def nappe(s, mat, M, P, N, uv, col, dens=None, carte=None, L=None, lod=None, mini=None, seul=None, leve=None):
        """leve : decalage de chaque ligne des le niveau 1 ; lod : (lignes, colonnes, direction) a garder par niveau, sinon choisies toutes seules ; seul : niveaux ou la surface existe"""
        P = np.asarray(P, float); N = norme(np.asarray(N, float)); h, w = P.shape[:2]; R = M[:3, :3]; Pw = P @ R.T + M[:3, 3]; Nw = norme(N @ R.T)
        if carte is None:
            d = s.regle(Pw, Nw, dens or s.d, seul) if s.regle else dens or s.d; lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pw, axis=1), axis=2).mean(0))]; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pw, axis=0), axis=2).mean(1))]
            lu += np.arange(w) * 1e-7; lv += np.arange(h) * 1e-7; nw = max(2, math.ceil(lu[-1] * d) + 1); nh = max(2, math.ceil(lv[-1] * d) + 1)
            fu = np.interp(np.linspace(0, lu[-1], nw), lu, np.arange(w)); fv = np.interp(np.linspace(0, lv[-1], nh), lv, np.arange(h))
            def ech(A):
                i = np.minimum(fv.astype(int), h - 2); j = np.minimum(fu.astype(int), w - 2); a = (fv - i)[:, None, None]; b = (fu - j)[None, :, None]; A0 = A[i]; A1 = A[i + 1]; return (A0[:, j] * (1 - b) + A0[:, j + 1] * b) * (1 - a) + (A1[:, j] * (1 - b) + A1[:, j + 1] * b) * a
            carte = s.carte(ech(Pw), norme(ech(Nw))); L = np.stack(np.meshgrid(lu / lu[-1] * (nw - 1) + .5, lv / lv[-1] * (nh - 1) + .5), 2)
        uv = np.broadcast_to(np.asarray(uv, float), (h, w, 2)); L = np.broadcast_to(np.asarray(L, float), (h, w, 2)); C = lin(col); C = np.broadcast_to(C if C.ndim == 3 else C.reshape(-1, 3)[0], (h, w, 3)); k = s.niv
        if seul is not None and k not in seul: return carte
        if leve is not None and k: Pw = Pw + (np.asarray(leve) @ R.T)[:, None]
        ta = sorted((np.linalg.norm(np.diff(Pw, axis=1), axis=2).sum(1).max(), np.linalg.norm(np.diff(Pw, axis=0), axis=2).sum(0).max()))[0]
        if ta < (MINI[k] if mini is None else mini[k]): return carte
        tol = (FIN if mat in ('bois', 'boispeint') else TOL)[k]; li, co, nn = (lod[k] if lod and lod[k] else (None, None, None)); li = utiles(Pw, 0, tol) if li is None else li; co = utiles(Pw, 1, tol) if co is None else co; q = np.ix_(li, co); Pw, uv, L, C = Pw[q], uv[q], L[q], C[q]; No = Nw[q]; Nw = No if nn is None else np.broadcast_to(norme(R @ np.array(nn, float)), Pw.shape); h, w = Pw.shape[:2]
        a = np.arange(h * w).reshape(h, w); I = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[:-1, :-1], a[1:, 1:], a[1:, :-1]], 2)
        s.pousse(mat, Pw.reshape(-1, 3), Nw.reshape(-1, 3), uv.reshape(-1, 2), I, C.reshape(-1, 3), L.reshape(-1, 2), carte, No.reshape(-1, 3)); return carte   # le cote visible suit la vraie forme, meme quand l'eclairage est simplifie
    def plan(s, mat, M, x0, y0, x1, y1, z, col, trous=(), pas=9, dens=None, duv=(0, 0), k=1.):
        """mur plat tourne vers +z, perce de rectangles"""
        R = M[:3, :3]; co = np.array([[[x, y, z] for x in (x0, x1)] for y in (y0, y1)]) @ R.T + M[:3, 3]; d = s.regle(co, np.broadcast_to(R @ [0, 0, 1.], co.shape), dens or s.d, None) if s.regle else dens or s.d; nw = max(2, math.ceil((x1 - x0) * d) + 1); nh = max(2, math.ceil((y1 - y0) * d) + 1); g = np.stack(np.meshgrid(np.linspace(x0, x1, nw), np.linspace(y0, y1, nh)), 2); G = np.dstack([g, np.full((nh, nw), z)]); n = R @ [0, 0, 1.]
        c = s.carte(G @ R.T + M[:3, 3], np.broadcast_to(n, G.shape).copy())
        xs = sorted({x0, x1, *[v for t in trous for v in (t[0], t[2]) if x0 < v < x1]}); ys = sorted({y0, y1, *[v for t in trous for v in (t[1], t[3]) if y0 < v < y1]})
        dec = lambda q: [v for a, b in zip(q, q[1:]) for v in np.linspace(a, b, max(1, math.ceil((b - a) / pas)) + 1)[:-1]] + [q[-1]]; xs, ys = dec(xs), dec(ys)
        q = np.array([[x, y, z] for y in ys for x in xs]); I = []; W = len(xs)
        for j in range(len(ys) - 1):
            for i in range(W - 1):
                cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                if not any(t[0] < cx < t[2] and t[1] < cy < t[3] for t in trous): a = j * W + i; I += [[a, a + 1, a + W + 1], [a, a + W + 1, a + W]]
        if s.niv:   # de loin, les carreaux voisins d'une meme rangee n'en font qu'un, puis les rangees pareilles
            ra = []
            for j in range(len(ys) - 1):
                l_ = []
                for i in range(W - 1):
                    if any(t[0] < (xs[i] + xs[i + 1]) / 2 < t[2] and t[1] < (ys[j] + ys[j + 1]) / 2 < t[3] for t in trous): continue
                    if l_ and l_[-1][1] == i: l_[-1][1] = i + 1
                    else: l_.append([i, i + 1])
                if ra and ra[-1][2] == l_: ra[-1][1] = j + 1
                else: ra.append([j, j + 1, l_])
            I = [t for a, b, l_ in ra for u, v in l_ for t in ([a * W + u, a * W + v, b * W + v], [a * W + u, b * W + v, b * W + u])]
        L = np.stack([(q[:, 0] - x0) / (x1 - x0) * (nw - 1) + .5, (q[:, 1] - y0) / (y1 - y0) * (nh - 1) + .5], 1)
        s.pousse(mat, q @ R.T + M[:3, 3], np.broadcast_to(n, q.shape).copy(), q[:, :2] * k + duv, np.array(I), col(q) if callable(col) else col, L, c); return c
    def facette(s, mat, M, co, z, col, dens=None, k=1., duv=(0, 0), seul=None, tol=(0, .09, .25), dos=False, uv=None):
        """surface plate au bord quelconque, tournee vers +z (dos : vers -z). co : contour (x, y) ; le bord est simplifie de loin ; la carte de lumiere couvre le rectangle qui l'entoure"""
        co = np.asarray(co, float); co = co[::-1] if aire(co) < 0 else co; x0, y0 = co.min(0); x1, y1 = co.max(0); R = M[:3, :3]; n = R @ [0, 0, -1. if dos else 1.]; c4 = np.array([[[x, y, z] for x in (x0, x1)] for y in (y0, y1)]) @ R.T + M[:3, 3]; d = s.regle(c4, np.broadcast_to(n, c4.shape), dens or s.d, seul) if s.regle else dens or s.d
        nw = max(2, math.ceil((x1 - x0) * d) + 1); nh = max(2, math.ceil((y1 - y0) * d) + 1); g = np.stack(np.meshgrid(np.linspace(x0, x1, nw), np.linspace(y0, y1, nh)), 2); G = np.dstack([g, np.full((nh, nw), z)]); ca = s.carte(G @ R.T + M[:3, 3], np.broadcast_to(n, G.shape).copy())
        if seul is not None and s.niv not in seul: return ca
        q = co[contour(co, tol[s.niv])] if tol[s.niv] else co
        if len(q) < 3 or (s.niv and min(x1 - x0, y1 - y0) < MINI[s.niv]): return ca
        I = taille(q); L = np.stack([(q[:, 0] - x0) / max(x1 - x0, 1e-6) * (nw - 1) + .5, (q[:, 1] - y0) / max(y1 - y0, 1e-6) * (nh - 1) + .5], 1); P = np.c_[q, np.full(len(q), z)]
        s.pousse(mat, P @ R.T + M[:3, 3], np.broadcast_to(n, P.shape).copy(), (uv(q) if uv else q * k + duv), I, col(q) if callable(col) else col, L, ca); return ca
    def tranche(s, mat, M, li, z0, z1, col, dens=None, k=1., seul=None, tol=(0, .09, .25), ferme=False, sens=1):
        """epaisseur d'un bord : bande le long de la ligne li (x, y), de z0 a z1 ; la matiere est a gauche de la ligne quand on avance (sens = -1 : a droite)"""
        li = np.asarray(li, float); li = np.r_[li, li[:1]] if ferme else li; e = np.diff(li, axis=0); l = np.linalg.norm(e, axis=1); ok = l > 1e-5; li = np.r_[li[:-1][ok], li[-1:]]; e, l = e[ok], l[ok]; n = np.stack([e[:, 1], -e[:, 0]], 1) / l[:, None] * sens; m = len(e); cu = np.r_[0, np.cumsum(l)]
        p = np.stack([li[:-1], li[1:]], 1).reshape(-1, 2); no = np.repeat(n, 2, 0); u = np.stack([cu[:-1], cu[1:]], 1).ravel(); P = np.array([np.c_[p, np.full(2 * m, z)] for z in (z0, z1)]); N = np.broadcast_to(np.c_[no, np.zeros(2 * m)], P.shape); U = np.array([np.c_[u, np.full(2 * m, z)] for z in (z0, z1)]) * k + s.r.random(2) * 5
        def cols(t): g = lisse(li, t); return sorted({2 * a for a in g[:-1]} | {2 * b - 1 for b in g[1:]})
        return s.nappe(mat, M, P, N, U, col, dens, lod=(([0, 1], list(range(2 * m)), None), ([0, 1], cols(tol[1]), None), ([0, 1], cols(tol[2]), None)), seul=seul, mini=(0, .03, .1))
    def creux(s, mat, M, x0, y0, x1, y1, z, prof, col, dens=None):
        """les quatre cotes d'une ouverture"""
        for a, b, n in (((x0, y0), (x0, y1), (1, 0)), ((x0, y1), (x1, y1), (0, -1)), ((x1, y1), (x1, y0), (-1, 0)), ((x1, y0), (x0, y0), (0, 1))):
            P = [[[*a, z], [*b, z]], [[*a, z - prof], [*b, z - prof]]]; l = math.dist(a, b); s.nappe(mat, M, P, np.full((2, 2, 3), (*n, 0.)), [[[0, 0], [l, 0]], [[0, prof], [l, prof]]], col, dens, seul=(0, 1) if n == (0, 1) else None)
    def poutre(s, mat, M, a, b, larg, z0, z1, col, bis=.02, tordu=0., n=1, ferme=False, dens=None, bouts=(False, False), haut=(0, 0, 1), seul=None, face=False):
        """piece allongee de a a b ; face : au niveau moyen, seulement le devant ; largeur dans le plan, epaisseur de z0 a z1 suivant 'haut' ; aretes adoucies ; fil du bois en long"""
        a, b, up = np.array(a, float), np.array(b, float), np.array(haut, float); d = b - a; l = np.linalg.norm(d); d /= l; t = norme(np.cross(up, d)); up = np.cross(d, t); h = larg / 2; e = min(bis, h * .8, (z1 - z0) * .45)
        pr = [(-h, z0, -1, 0), (-h, z1 - e, -1, 0), (-h + e, z1, 0, 1), (h - e, z1, 0, 1), (h, z1 - e, 1, 0), (h, z0, 1, 0)]
        if ferme: pr = [(0, z0, 0, -1), (-h + e, z0, 0, -1), (-h, z0 + e, -1, 0)] + pr[1:5] + [(h, z0 + e, 1, 0), (h - e, z0, 0, -1), (0, z0, 0, -1)]
        q = np.linspace(0, 1, n + 1); dev = np.zeros((n + 1, 2))
        if tordu and n > 1: dev[1:-1] = s.r.normal(0, tordu, (n - 1, 2)) * [1, .5]
        ax = a + np.outer(q, d * l) + np.outer(dev[:, 0], t) + np.outer(dev[:, 1], up); P = np.array([ax + t * x + up * y for x, y, _, _ in pr]); N = np.array([np.broadcast_to(t * x + up * y, ax.shape) for _, _, x, y in pr])
        c = np.r_[0, np.cumsum([math.dist(p[:2], r[:2]) for p, r in zip(pr, pr[1:])])]; o = s.r.random(2) * 7; uv = np.stack(np.meshgrid(q * l + o[0], c + o[1]), 2); d0 = 1 if ferme else 0; fin = larg < .1 and not (mat == 'tole' and z1 - z0 > .027) and mat != 'laque'; metal = (mat in ('tole', 'laque', 'beton') and larg < .2 or mat == 'acier') and not ferme and z1 - z0 > .0285; mont = mat == 'boispeint' and fin and not ferme and z1 - z0 > .055 and abs(d[1]) > .7   # cadre de fer profond : garde ses cotes au niveau 1
        av = [2 + d0, 3 + d0] if not ferme else [4, 5]
        s.nappe(mat, M, P, N, uv, col, dens, lod=(([0, 2, 3, 5], None, None) if (larg < .05 or metal) and not ferme else None, ([0, 2, 3, 5], None, None) if (metal or mont) and not face else ([1, 4], None, up) if (fin or face) and not ferme else ([0, 3, 4, 5, 6, 9] if ferme else [0, 2, 3, 5], None, None), ([0, 2, 3, 5], None, None) if mat == 'acier' and seul == (2,) else ([1, 4], None, up) if not ferme else ([1, 3, 6, 8], None, None)), mini=(0, .015, .04), seul=seul if larg >= .07 or seul else (0, 1), leve=[up * e * (i in ((3, 6) if ferme else (1, 4))) * (s.niv == 2 or (fin and not mont or face) and not ferme) for i in range(len(pr))])
        for f, i, sg in ((bouts[0], 0, -1), (bouts[1], -1, 1)):
            if f:   # bout de la piece : un eventail, ferme aussi du cote du mur ; la photo suit la coupe, sans etirement
                co = np.array([p[:2] for p in (pr[1:9] if ferme else pr)]); K = np.array([ax[i] + t * x + up * y for x, y in co]); m = K.mean(0); u_ = co - co.mean(0) + o; ca = s.nappe(mat, M, np.array([K, np.broadcast_to(m, K.shape)]), np.broadcast_to(d * sg, (2, len(K), 3)), np.array([u_, np.broadcast_to(o, u_.shape)]), lin(col) * .8, 4, seul=(0,))
                if s.niv == 0: R = M[:3, :3]; V = np.array([K[-1], K[0], m]); q_ = s.cartes[ca]; s.pousse(mat, V @ R.T + M[:3, 3], np.broadcast_to(R @ (d * sg), (3, 3)).copy(), np.array([u_[-1], u_[0], o]), [[0, 1, 2]], lin(col) * .8, np.array([[q_.w - .5, .5], [.5, .5], [q_.w / 2, q_.h - .5]]), ca)
    def boite(s, mat, M, c, t, col, bis=.01, faces='xXyYZ', dens=None, k=1., seul=None, mini=None):
        """boite aux aretes adoucies sur la face avant (Z) ; faces : lesquelles dessiner ; seul : niveaux, les memes pour toutes les faces ou {face: niveaux}"""
        par = seul if isinstance(seul, dict) else {}; seul = None if par else seul
        x, y, z = c; a, b, d = (v / 2 for v in t); e = min(bis, a * .6, b * .6, d * .8); o = s.r.random(2) * 7; de = dens
        xs = [-a, -a + e, a - e, a]; ys = [-b, -b + e, b - e, b]
        if 'Z' in faces:
            G = np.array([[[X_, Y_, d if (0 < i < 3 and 0 < j < 3) else d - e] for i, X_ in enumerate(xs)] for j, Y_ in enumerate(ys)]); N = np.array([[[(-1, 0, 0, 1)[i], (-1, 0, 0, 1)[j], .001 + (1 if (0 < i < 3 and 0 < j < 3) else .35)] for i in range(4)] for j in range(4)]); N[1:3, 1:3] = 0, 0, 1; s.nappe(mat, M, G + c, N, (G[..., :2] + c[:2]) * k + o, col, de, lod=(([0, 3], [0, 3], (0, 0, 1)) if bis <= .006 else ([0, 1, 2, 3], [0, 1, 2, 3], None),) + (([0, 3], [0, 3], (0, 0, 1)),) * 2, mini=mini, seul=par.get('Z', seul))
        for f, u, v, n in (('x', (0, 0, -1), (0, 1, 0), (-1, 0, 0)), ('X', (0, 0, 1), (0, 1, 0), (1, 0, 0)), ('y', (1, 0, 0), (0, 0, 1), (0, -1, 0)), ('Y', (1, 0, 0), (0, 0, -1), (0, 1, 0)), ('z', (-1, 0, 0), (0, 1, 0), (0, 0, -1))):
            if f not in faces: continue
            u, v, n = map(np.array, (u, v, n)); hs = np.array([a, b, d]); P = np.array([[n * hs + u * hs * i + v * hs * j for i in (-1, 1)] for j in (-1, 1)]).astype(float)
            if f != 'z': P[..., 2] = np.minimum(P[..., 2], d - e)
            U = np.array([[[(p @ np.abs(u)), (p @ np.abs(v))] for p in r] for r in P]); s.nappe(mat, M, P + c, np.broadcast_to(n, P.shape), U * k + o, col, de, mini=mini, seul=par.get(f) or seul or ((0,) if f in 'xXz' and max(t) > 3 * min(t) and min(t) < .1 else (0, 1) if min(t) < .25 else None))
    def tube(s, mat, M, pts, r, col, n=6, dens=4, tour=(0, 1), k=1., seul=None):
        """tuyau le long d'une ligne ; r : rayon ou liste"""
        p = np.array(pts, float); r = np.broadcast_to(r, len(p)); d = norme(np.gradient(p, axis=0)); ref = np.array([0, 1, 0.]) if abs(d[:, 1]).mean() < .8 else np.array([1., 0, 0]); ref = ref if np.linalg.norm(np.cross(d, ref), axis=1).min() > .05 else max(np.eye(3), key=lambda e: np.linalg.norm(np.cross(d, e), axis=1).min()); u = norme(np.cross(d, ref)); v = np.cross(u, d); a = np.linspace(tour[0], tour[1], n + 1) * 2 * math.pi
        N = np.array([u * math.cos(t) + v * math.sin(t) for t in a]); P = p[None] + N * r[None, :, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s.nappe(mat, M, P, N, np.stack(np.meshgrid(l * k, a / 6.283 * 2 * math.pi * r.mean() * k), 2), col, dens, lod=(None, (([0, n // 2, n] if r.max() < .012 else sorted({0, n // 3, 2 * n // 3, n})) if r.max() < .03 else list(range(0, n, max(1, n // 3))) + [n], None, None), (list(range(0, n, max(1, n // 3))) + [n], None, None)), mini=(0, 0 if seul and 1 in seul else .05, .2), seul=seul)   # seul=(0, 1) : cable fin garde expres au niveau moyen
    def tour_(s, mat, M, prof, col, n=10, dens=5, sx=1, sz=1, k=1., seul=(0, 1)):
        """forme tournee autour de y : prof = [(rayon, hauteur)]"""
        pr = np.array(prof, float); a = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[r * math.sin(t) * sx, y, r * math.cos(t) * sz] for t in a] for r, y in pr]); g = np.gradient(pr, axis=0); N = np.array([[[math.sin(t) * dy, -dr, math.cos(t) * dy] for t in a] for dr, dy in g]) + 1e-9
        l = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; s.nappe(mat, M, P, N, np.stack(np.meshgrid(a * pr[:, 0].max() * k, l * k), 2), col, dens, lod=((None, list(range(n + 1)), None), (None, list(range(0, n, 2)) + [n], None), (None, list(range(0, n, max(1, n // 4))) + [n], None)), mini=(0, .05, .2), seul=seul)
    def ancre(s, M, x0, y0, x1, y1, z, dens=5):
        """carte de lumiere sans dessin, pour les feuilles et petits objets groupes ; rend (numero, fonction place -> point)"""
        nw = max(2, math.ceil((x1 - x0) * dens) + 1); nh = max(2, math.ceil((y1 - y0) * dens) + 1); g = np.stack(np.meshgrid(np.linspace(x0, x1, nw), np.linspace(y0, y1, nh)), 2); G = np.dstack([g, np.full((nh, nw), z)]); R = M[:3, :3]
        c = s.carte(G @ R.T + M[:3, 3], np.broadcast_to(R @ norme(np.array([0, .35, 1.])), G.shape).copy()); f = lambda p: np.stack([np.clip((p[:, 0] - x0) / (x1 - x0), 0, 1) * (nw - 1) + .5, np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1) * (nh - 1) + .5], 1); return c, f
    def carton(s, mat, M, C, u, v, uv, col, anc, nor=None, moyen=(7, 2.35)):
        """feuille plate : centre C, demi-axes u et v, zone uv de l'image"""
        s.nc += 1; pas = (1, moyen[0], 16)[s.niv]
        if s.nc % pas: return
        u, v = u * (1, moyen[1], 3.3)[s.niv], v * (1, moyen[1], 3.3)[s.niv]; P = np.array([C - u - v, C + u - v, C + u + v, C - u + v]); n = norme(np.cross(u, v)); n = n if n[2] > 0 else -n; n = norme(n * .5 + (nor if nor is not None else np.array([0, .3, .8]))); R = M[:3, :3]
        a, b, c, d = uv; s.pousse(mat, P @ R.T + M[:3, 3], np.broadcast_to(R @ n, (4, 3)).copy(), np.array([[a, b], [c, b], [c, d], [a, d]], float), [[0, 1, 2], [0, 2, 3]], col, anc[1](P), anc[0])
    def coulure(s, M, x0, x1, y, lon, force):
        """la pluie a coule sous cette ligne : trainee sombre sur ce qui est dessous"""
        s.coul.append(np.r_[(M @ [x0, y, 0, 1])[:3], (M @ [x1, y, 0, 1])[:3], M[:3, 2], lon, force])
    # rangement des petites cartes dans une seule image, 1 point de marge
    def range(s, W, page=None):   # page : hauteur d'une page de lumiere. Une rangee ne passe jamais d'une page a l'autre : un gros immeuble tient sur plusieurs pages
        blocs = {id(c.bloc[0]): c.bloc[0] for c in s.cartes if c.bloc}; o = sorted([c for c in s.cartes if not c.bloc] + list(blocs.values()), key=lambda c: (-(c['h'] if isinstance(c, dict) else c.h + 2), -(c['w'] if isinstance(c, dict) else c.w + 2))); x = y = rang = 0
        for c in o:
            di = isinstance(c, dict); w, h = (c['w'], c['h']) if di else (c.w + 2, c.h + 2)
            if w > W: raise SystemExit(f'carte trop large {w}')
            if x + w > W: x = 0; y += rang; rang = 0
            if page and x == 0: assert h <= page, 'carte plus haute qu une page'; y = saute(y, h, page)
            if di: c['x'], c['y'] = x, y
            else: c.x, c.y = x + 1, y + 1
            x += w; rang = max(rang, h)
        for c in s.cartes:
            if c.bloc: q, dx, dy = c.bloc; c.x, c.y = q['x'] + dx, q['y'] + dy
        s.W, s.H = W, (y + rang + 3) // 4 * 4; return s.H
    # lumiere reduite apres calcul : chaque morceau (carte seule ou exemplaire) garde sa forme et recoit une place plus petite. Voir demi.py
    def unites(s):
        vus = {}; out = []
        for c in s.cartes:
            if c.bloc is None: out.append(dict(x=c.x, y=c.y, w=c.w, h=c.h, bloc=0, cartes=[c])); c.un = out[-1]
            elif id(c.bloc[0]) in vus: vus[id(c.bloc[0])]['cartes'].append(c)
            else: q = c.bloc[0]; out.append(dict(x=q['x'], y=q['y'], w=q['w'], h=q['h'], bloc=1, cartes=[c])); vus[id(q)] = q['un'] = out[-1]
        return out
    def reduit(s, W, choix, page=None):   # choix : (largeur, hauteur) de chaque morceau, dans l'ordre de unites()
        U = s.unites(); x = y = rang = 0
        for u, (w, h) in zip(U, choix): u['w2'], u['h2'] = int(w), int(h)
        for u in sorted(U, key=lambda u: (-(u['h2'] + 2 * (not u['bloc'])), -(u['w2'] + 2 * (not u['bloc'])))):
            m = 0 if u['bloc'] else 1; w, h = u['w2'] + 2 * m, u['h2'] + 2 * m
            if x + w > W: x = 0; y += rang; rang = 0
            if page and x == 0: y = saute(y, h, page)
            u['x2'], u['y2'] = x + m, y + m; x += w; rang = max(rang, h)
        s.H2 = (y + rang + 3) // 4 * 4
        for u in U:   # ancienne place -> nouvelle : a * x + b, bords exacts
            for k, n in (('x', 'w'), ('y', 'h')): a = u[n + '2'] / u[n] if u['bloc'] else (u[n + '2'] - 1) / (u[n] - 1); u['a' + k] = a; u['b' + k] = u[k + '2'] if u['bloc'] else u[k + '2'] + .5 - .5 * a
        s.red = U; return s.H2
    def releve(s, dy, page, num=0):   # dy et num : une valeur, ou une par tranche de page quand l'immeuble en prend plusieurs
        """les exemplaires : 24 nombres chacun : matrice 3x4 par colonnes, place de lumiere (x, y, l, h), decalage de matiere (x, y, etirement), pli, teinte, 0. num : page de lumiere, ajoutee par 2 a x"""
        out = {}; dys, nums = ([v] if np.isscalar(v) else v for v in (dy, num))
        for b in s.poses:
            m = MODELES[b['nom']]
            if hasattr(s, 'red'):
                if b['bloc']: u = b['bloc']['un']; x, y, w, h = u['x2'], u['y2'], u['w2'], u['h2']
                else: u = s.cartes[b['carte']].un; x, y, w, h = b['lm']; x, y, w, h = u['ax'] * x + u['bx'], u['ay'] * y + u['by'], u['ax'] * w, u['ay'] * h
            elif b['bloc']: x, y, w, h = b['bloc']['x'], b['bloc']['y'], m['w'], m['h']
            else: c = s.cartes[b['carte']]; x, y, w, h = b['lm']; x += c.x; y += c.y
            t = min(int(y // page), len(dys) - 1); y -= t * page; out.setdefault(b['nom'], []).append(np.r_[b['M'][:3, :4].T.ravel(), x / page + 2 * nums[t], (y + dys[t]) / page, w / page, h / page, b['uv'], b['pli'], b['teinte'], 0.])
        return {k: np.array(v, '<f4') for k, v in out.items()}
    def deplie(s):
        """les memes exemplaires en triangles dans le monde, pour le calcul de la lumiere"""
        for b in s.poses:
            for m, a in MODELES[b['nom']]['niveaux'][0].items(): p = a['p'].copy(); p[:, 1] += b['pli'] * np.sin(np.clip(p[:, 0], 0, 1) * math.pi); yield m.split('*')[0], p @ b['M'][:3, :3].T + b['M'][:3, 3], a['i'], a['c'] * (b['teinte'] if m.endswith('*') else 1)
    def tableaux(s):
        out = {}
        cx = np.array([c.x for c in s.cartes]); cy = np.array([c.y for c in s.cartes]); red = hasattr(s, 'red')
        if red: V = [(c.un['ax'], c.un['ay'], c.un['bx'], c.un['by']) if c.bloc is None else (1, 1, 0, 0) for c in s.cartes]; V = np.array(V)
        for m, a in s.m.items():
            k = np.concatenate(a['k']); l = np.concatenate(a['l']); l = (l * V[k, :2] + V[k, 2:]) / [s.W, s.H2] if red else np.stack([(l[:, 0] + cx[k]) / s.W, (l[:, 1] + cy[k]) / s.H], 1) if len(cx) else l; out[m] = dict(p=np.concatenate(a['p']), n=np.concatenate(a['n']), u=np.concatenate(a['u']), c=np.concatenate(a['c']), l=l, i=np.concatenate(a['i']))
        return out
def ecrit_glb(f, morceaux, nom='ville'):
    """morceaux : {matiere: tableaux}. TEXCOORD_1 = lumiere (0,0 en haut a gauche de l'image)"""
    B = []; bv = []; ac = []; pr = []; ta = 0
    def aj(a, typ, ct, cible, **x):
        nonlocal ta; b = a.tobytes(); b += bytes(-len(b) % 4); bv.append(dict(buffer=0, byteOffset=ta, byteLength=len(b), target=cible)); B.append(b); ta += len(b); ac.append(dict(bufferView=len(bv) - 1, componentType=ct, count=len(a) if typ != 'SCALAR' else a.size, type=typ, **x)); return len(ac) - 1
    mats = []; mesh = []; nd = []
    for m, a in morceaux.items():
        p = a['p'].astype('<f4'); at = dict(POSITION=aj(p, 'VEC3', 5126, 34962, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=aj(a['n'].astype('<f4'), 'VEC3', 5126, 34962), COLOR_0=aj((np.c_[np.clip(a['c'], 0, 1), a.get('f', np.ones(len(p)))] * 65535 + .5).astype('<u2'), 'VEC4', 5123, 34962, normalized=True))
        if 'u' in a: at['TEXCOORD_0'] = aj(a['u'].astype('<f4'), 'VEC2', 5126, 34962)
        if 'l' in a: at['TEXCOORD_1'] = aj(a['l'].astype('<f4'), 'VEC2', 5126, 34962)
        i = aj(a['i'].astype('<u4').ravel(), 'SCALAR', 5125, 34963); mats.append(dict(name=m, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.8))); mesh.append(dict(name=m, primitives=[dict(attributes=at, indices=i, material=len(mats) - 1)])); nd.append(dict(name=m, mesh=len(mesh) - 1))
    J = json.dumps(dict(asset=dict(version='2.0', generator='gametest tanks etape2'), scene=0, scenes=[dict(name=nom, nodes=list(range(len(nd))))], nodes=nd, meshes=mesh, materials=mats, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=ta)])).encode(); J += b' ' * (-len(J) % 4); D = b''.join(B)
    open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(J) + 8 + len(D)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(D), 0x004E4942) + D)
def lit_glb(f):
    """relit un GLB simple (celui de la maquette) : liste (matiere, tableaux, extras)"""
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]; ty = {5126: '<f4', 5123: '<u2', 5125: '<u4'}; nc = dict(VEC2=2, VEC3=3, VEC4=4, SCALAR=1)
    def ac(i): a = J['accessors'][i]; o = J['bufferViews'][a['bufferView']].get('byteOffset', 0); q = np.frombuffer(D, ty[a['componentType']], a['count'] * nc[a['type']], o).reshape(a['count'], -1); return q / 65535. if a.get('normalized') else q
    out = []
    for me in J['meshes']:
        for p in me['primitives']: a = p['attributes']; m = J['materials'][p['material']]; ex = m.get('extras', {}).get('intensite', 1); q = dict(p=ac(a['POSITION']).astype(float), n=ac(a['NORMAL']).astype(float), c=ac(a['COLOR_0'])[:, :3], f=ac(a['COLOR_0'])[:, 3:], i=ac(p['indices']).reshape(-1, 3).astype(int)); q.update({'u': ac(a['TEXCOORD_0'])} if 'TEXCOORD_0' in a else {}); out.append((m['name'], q, ex))
    return out
