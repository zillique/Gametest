"""Debris de la zone detruite : quelques morceaux communs (brique, pan de mur, dalle), poses exactement aux places, tailles et inclinaisons des debris de la maquette, ceux que la conduite rend solides ou ecrasables."""
import math, os, json, numpy as np
from forge import T, RX, RY, RZ, X, lin, norme, modele, aire, lisse
I4 = np.eye(4); TAILLES = {'S': (.22, .095, .16), 'M': (.42, .18, .30), 'L': (.78, .33, .56)}
def coupe(F_, n, d):   # polyedre coupe par le plan n.x = d ; F_ : liste de faces (points)
    out = []; bord = []
    for p in F_:
        s = p @ n - d; q = []
        for i in range(len(p)):
            j = (i + 1) % len(p)
            if s[i] <= 0: q.append(p[i])
            if s[i] * s[j] < 0: k = s[i] / (s[i] - s[j]); m = p[i] + (p[j] - p[i]) * k; q.append(m); bord.append(m)
        if len(q) > 2: out.append(np.array(q))
    if len(bord) > 2:
        b = np.array(bord); c = b.mean(0); u = norme(np.cross(n, [.3, .5, .81])); v = np.cross(n, u); a = np.arctan2((b - c) @ v, (b - c) @ u); b = b[np.argsort(a)]; b = b[np.r_[True, np.linalg.norm(np.diff(b, axis=0), axis=1) > 1e-6]]; len(b) > 2 and out.append(b)
    return out
def cube(): return [np.array([[(-.5, .5)[i], (-.5, .5)[j], (-.5, .5)[k]] for i, j, k in f], float) for f in ([(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)])]
def morceau(taille, mat, graine, coupes, dens, garde, sec=None):
    """garde : niveaux ou le morceau est dessine ; sec : matiere du dessus (enduit reste colle sur la brique)"""
    E = np.array(TAILLES[taille])
    def fab(f):
        q = np.random.default_rng(graine); F_ = cube(); L = []
        for i in range(coupes): n = norme(q.normal(0, 1, 3) * [1, .8, 1]); n = norme(np.sign(n) * np.maximum(abs(n), .25)); L.append((n, abs(n).sum() * .5 * q.uniform(.60, .82)))
        for n, d in L: F_ = coupe(F_, n, d)
        simple = cube()
        for n, d in L[:1 if taille == 'L' and f.niv < 2 else 0]: simple = coupe(simple, n, d)
        def plan_(p):
            p = np.asarray(p); c = p.mean(0); n = norme(np.cross(p[1] - p[0], p[2] - p[0]) + 1e-12); n = n if n @ c > 0 else -n; u = norme(p[1] - p[0]); return c, n, u, np.cross(n, u)
        def habit(n):   # pan de mur : l'enduit garde la couleur de la piece ou de la facade, la brique cassee dessous reste rouge
            if sec: return (sec + '*', np.ones(3)) if abs(n[1]) > .8 else (mat, lin('#a8563c'))
            return mat + '*', np.ones(3) * (.82 if n[1] < -.5 else 1)
        def photo(P, n): ax = int(abs(n).argmax()); return (P * E)[:, {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]] + [graine * .37, graine * .71]
        faces = []
        for p in F_:
            c, n, u, v = plan_(p); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, v, n, c; co = np.stack([(p - c) @ u, (p - c) @ v], 1); m, k = habit(n); ca = f.facette(m, M, co, 0, k, dens, uv=lambda t: photo(c + np.outer(t[:, 0], u) + np.outer(t[:, 1], v), n), seul=(0,), tol=(0, 0, 0)); faces.append((n, c, u, v, co.min(0), co.max(0), ca))
        if f.niv and f.niv in garde:   # de loin : la meme pierre moins taillee ; elle lit la lumiere des faces voisines
            for p in simple:
                c, n, u, v = plan_(p)
                if n[1] < -.8: continue
                g = max(faces, key=lambda q: q[0] @ n); ca = f.cartes[g[6]]; L = np.clip(np.stack([(p - g[1]) @ g[2], (p - g[1]) @ g[3]], 1), g[4], g[5]); L = (L - g[4]) / np.maximum(g[5] - g[4], 1e-6) * [ca.w - 1, ca.h - 1] + .5; m, k = habit(n); f.pousse(m, p, np.broadcast_to(n, p.shape).copy(), photo(p, n), [[0, i, i + 1] for i in range(1, len(p) - 1)], k, L, g[6])
    return fab
ASSISES = [0, 66, 135, 202, 269, 337, 406, 475, 544, 616, 685, 754, 822, 889, 955, 1022]; PAS = 1.15 / 1024; JOINTS = []   # lignes de mortier de la photo de brique, puis joints debout de chaque assise
def lit_photo(fichier):
    from PIL import Image
    a = np.asarray(Image.open(fichier).convert('RGB'), float); a = a[..., 1] - a[..., 0]
    for h, b in zip(ASSISES, ASSISES[1:]): m = a[h + 16:b - 14].mean(0); s = np.percentile(m, 60) + 14; k = [i for i in range(1024) if m[i] > s and m[i] == m[np.arange(i - 40, i + 41) % 1024].max()]; JOINTS.append(np.array(k) * PAS)
def bloc(taille, graine, dens, garde, peint=False, couches=1, fin=False):
    """pan de mur tombe a plat : le bord suit les vraies assises de la photo, et s'arrete aux joints (brique entiere) ou au milieu d'une brique (brique coupee) ; peint : l'enduit de la piece reste colle dessus, ebreche"""
    E = np.array(TAILLES[taille]); lx, lz = E[0], E[2]; tl = (0, .3 if taille == 'M' else .17, .4)
    def fab(f):
        q = np.random.default_rng(graine); a0 = int(q.integers(0, 15)); U0 = q.uniform(0, .9); haut = [-ASSISES[a0] * PAS]; k = a0; mi = .03 if fin else .05
        while haut[0] - haut[-1] < lz - mi: haut.append(haut[-1] - (ASSISES[k % 15 + 1] - ASSISES[k % 15]) * PAS); k += 1
        haut = np.array(haut); V0 = haut[0]; h = (haut - V0) / (V0 - haut[-1]) + .5; n = len(h) - 1; ech = (V0 - haut[-1]) / lz
        def bord():   # bords gauche et droit de chaque assise, en metres
            L = []; i = 0; c = 0
            while i < n:   # une a trois assises tiennent ensemble, puis le bord saute
                g = 1 if fin else 2 if taille == 'M' else int(q.integers(1, 4)); c = np.array([[u * lx for u in (q.uniform(0, .26), q.uniform(.74, 1))]] * g)
                for j in range(min(g, n - i)):
                    jo = np.concatenate([JOINTS[(a0 + i + j) % 15] + d for d in (-1.15, 0, 1.15)]) - U0; ab = []
                    for v, s in zip(c[0], (1, -1)):
                        w = jo[np.abs(jo - v).argmin()] if fin or j == 0 else v; w = w if q.random() < .72 else w + s * .045   # la plupart des briques sont entieres, quelques-unes coupees
                        ab.append(min(lx, max(0, w)))
                    if not fin and j: ab = L[-1]
                    L.append(ab)
                i += g
            return np.array(L)
        # deux epaisseurs de briques cassees a des endroits differents, pour les blocs vus de pres
        for e in range(couches):
            B = bord() / lx - .5; y1 = .5 - e / couches - (.045 if peint and e == 0 else 0); y0 = .5 - (e + 1) / couches
            d = np.array([p for i in range(n) for p in ((B[i, 1], h[i]), (B[i, 1], h[i + 1]))]); g = np.array([p for i in range(n)[::-1] for p in ((B[i, 0], h[i + 1]), (B[i, 0], h[i]))]); co = np.vstack([d, g]); co = co[np.r_[True, np.abs(np.diff(co, axis=0)).sum(1) > 1e-6]]
            co = co[[not (np.allclose(co[i - 1, 0], co[i, 0]) and np.allclose(co[i, 0], co[(i + 1) % len(co), 0])) for i in range(len(co))]]; co = co if aire(co) > 0 else co[::-1]
            M = X(T(0, y1, 0), RX(-math.pi / 2)); br = np.ones(3) if not peint else lin('#b4603f'); mt = 'brique*' if not peint else 'brique'; ph = lambda t: np.stack([(t[:, 0] + .5) * lx + U0, V0 + (t[:, 1] - .5) * lz * ech], 1)
            f.facette(mt, M, co, 0, br, dens, uv=ph, seul=garde if not peint else garde[:2], tol=tl)
            li = np.vstack([co, co[:1]]); m = len(li) - 1; de = np.diff(li, axis=0); no = np.stack([de[:, 1], -de[:, 0]], 1) / np.linalg.norm(de, axis=1)[:, None]; p = np.stack([li[:-1], li[1:]], 1).reshape(-1, 2); P = np.array([np.c_[p, np.full(2 * m, z)] for z in (y0 - y1, 0)]); N = np.broadcast_to(np.c_[np.repeat(no, 2, 0), np.zeros(2 * m)], P.shape); qv = ph(p); U = np.zeros((2, 2 * m, 2))
            for i in range(m):   # bouts de briques : l'assise continue ; dessus et dessous : l'epaisseur du mur, assises a la meme echelle
                s = slice(2 * i, 2 * i + 2)
                for z, ep in ((0, (y1 - y0) * E[1]), (1, 0)): U[z, s] = np.stack([qv[s, 0] + (ep if abs(no[i, 0]) > .5 else 0), qv[s, 1] + (0 if abs(no[i, 0]) > .5 else ep)], 1)
            def cols(t): w = lisse(li, t); return sorted({2 * a for a in w[:-1]} | {2 * b - 1 for b in w[1:]})
            f.nappe(mt, M, P, N, U, br * .9, dens, lod=(([0, 1], list(range(2 * m)), None), ([0, 1], cols(tl[1]), None), ([0, 1], cols(tl[2]), None)), seul=garde, mini=(0, 0, 0))
            if peint and e == 0:   # enduit ebreche : il manque aux coins et le long des cassures
                a = np.linspace(0, 2 * math.pi, 15 if fin or taille == 'L' else 8)[:-1]; k = np.array([q.uniform(.74, .97) for _ in a]); c = np.stack([np.cos(a), np.sin(a)], 1); c /= np.abs(c).max(1)[:, None] ** .8; c *= k[:, None] * .5; bx = np.array([(B[min(n - 1, max(0, int((.5 - v) * n)))][0] + .01, B[min(n - 1, max(0, int((.5 - v) * n)))][1] - .01) for v in c[:, 1]]); c[:, 0] = np.clip(c[:, 0], bx[:, 0], bx[:, 1])
                Mp = X(T(0, .5, 0), RX(-math.pi / 2)); sal = q.uniform(.62, 1.05, len(c)); f.facette('enduit*', Mp, c, 0, lambda t: np.array([sal[np.abs(c - p).sum(1).argmin()] * np.array([1, .97, .92]) for p in t]), dens, uv=lambda t: t * [lx, lz] + graine, seul=garde, tol=tl)
                if fin or taille == 'L': f.tranche('enduit', Mp, c, -.045, 0, lin('#cbb594'), 2.5, seul=(0,), ferme=True, tol=(0, 0, 0))
    return fab
VARIANTES = 3
def prepare(photo):
    lit_photo(photo)
    for g in range(2): modele(f'brique{g}', morceau('S', 'brique', 3 + g * 5, 2 + g, 2, (0,)), 2)
    for g in range(2): modele(f'dalleM{g}', morceau('M', 'beton', 11 + g * 7, 4, 3.2, (0, 1) if g else (0,)), 3.2)
    modele('dalleL', morceau('L', 'beton', 29, 6, 6, (0, 1, 2)), 6)
    for nom, pe in (('pan', False), ('mur', True)):
        for g in range(2): modele(f'{nom}M{g}', bloc('M', 41 + g * 6 + 3 * pe, 5, (0, 1) if g else (0,), pe), 5)
        for g in range(2): modele(f'{nom}L{g}', bloc('L', 61 + g * 8 + 3 * pe, 8, (0, 1, 2), pe), 8)
        modele(f'{nom}X', bloc('L', 97 + 3 * pe, 9, (0, 1, 2), pe, 2, True), 9)
def pose(f, liste, r, tas=None, pres=None):
    """liste : morceaux de contexte/morceaux.json, dont la conduite connait la place et la taille ; tas(x, z) : hauteur de la poussiere, un morceau enfoui n'est pas dessine ; pres : z de la chaussee, les blocs les plus proches sont tailles brique par brique"""
    vus = []; pous = lin('#a98a68')
    for i, q in enumerate(liste):
        x, y, z, sx, sy, sz, *c = q[:9]; R = np.array(q[9:25], float).reshape(4, 4).T if len(q) > 9 else np.eye(4)
        if tas and y + abs(R[1, :3] * [sx, sy, sz]).sum() / 2 < tas(x, z) + .02: continue
        vus.append([i, x, y, z, sx, sy, sz, np.array(c), R if R[1, 1] > 0 else X(R, RX(math.pi))])
    gros = sorted([v for v in vus if v[6] > .46], key=lambda v: -v[3]); fins = {v[0] for v in gros[:6]} if pres is not None else set(); ng = 0
    for i, x, y, z, sx, sy, sz, c, R in vus:
        s = sz; k = int(s > .32) if s >= .2 else i % 2; ro = c[0] / max(c[1], 1e-3) > 1.75 and c[2] < c[1] * .95; gris = c.min() / c.max() > .85; te = r()
        if s < .2: c = c if ro or gris else c * .5 + lin('#b06a48') * .5; genre = 'brique'
        else: genre = 'pan' if ro else 'dalle' if gris else 'mur'
        if genre != 'pan' and s >= .2: c = c * (.86 - .2 * te) + pous * (.14 + .2 * te)   # poussiere de platre et de brique
        def met(nom, M, c): f.pose(nom, M, np.clip(c * 1.02, 0, 1), uv=((0, 0, 1) if 'pan' in nom or 'mur' in nom else (r() * 3, r() * 3, 1)))
        if s <= .46: met(f'brique{k}' if s < .2 else f'{genre}M{k}', X(T(x, y, z), R, np.diag([sx, sy, sz, 1.])), c); continue
        nom = f'{genre}X' if i in fins and genre != 'dalle' else 'dalleL' if genre == 'dalle' else f'{genre}L{i % 2}'; ng += 1
        if genre == 'pan' or i in fins or ng % 2: met(nom, X(T(x, y, z), R, np.diag([sx, sy, sz, 1.])), c); continue
        # un gros bloc sur deux s'est brise en tombant : un moyen et des petits, dans la meme place que le debris solide
        cote = 1 if te > .5 else -1; Q = X(T(x, y, z), R); met(f'{genre}M1', X(Q, T(-cote * sx * .2, 0, 0), RY(.12 * cote), np.diag([sx * .56, sy, sz * .94, 1.])), c)
        met(f'{genre}M0', X(Q, T(cote * sx * .27, -sy * .12, -sz * .2), RY(.5 * te), RZ(-cote * .22), np.diag([sx * .4, sy * .7, sz * .5, 1.])), c); met(f'brique{i // 2 % 2}', X(Q, T(cote * sx * .26, -sy * .2, sz * .27), RY(1.9 * te), np.diag([.23, .1, .12, 1.])), lin('#b0603e'))
