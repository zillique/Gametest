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
class Forge:
    def __init__(s, densite=12): s.m = {}; s.cartes = []; s.d = densite; s.coul = []; s.r = np.random.default_rng(7)
    def carte(s, P, N): c = Carte(P, N); s.cartes.append(c); return len(s.cartes) - 1
    def pousse(s, mat, P, N, U, I, col, L, carte):
        """P, N : sommets dans le monde ; U : place dans la matiere ; L : place dans la carte de lumiere, en points"""
        a = s.m.setdefault(mat, dict(p=[], n=[], u=[], c=[], l=[], k=[], i=[], nb=0)); n = len(P); I = np.asarray(I).reshape(-1, 3)
        g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); inv = (g * N[I].sum(1)).sum(1) < 0; I = I.copy(); I[inv] = I[inv][:, [0, 2, 1]]; I = I[np.linalg.norm(g, axis=1) > 1e-9]
        col = np.broadcast_to(lin(col), (n, 3)); a['p'].append(P); a['n'].append(N); a['u'].append(U); a['c'].append(col); a['l'].append(L); a['k'].append(np.full(n, carte)); a['i'].append(I + a['nb']); a['nb'] += n
    # surface en grille, le socle de tout le reste ; P : lignes x colonnes x 3 dans le repere M
    def nappe(s, mat, M, P, N, uv, col, dens=None, carte=None, L=None, retourne=False):
        P = np.asarray(P, float); N = norme(np.asarray(N, float)); h, w = P.shape[:2]; R = M[:3, :3]; Pw = P @ R.T + M[:3, 3]; Nw = norme(N @ R.T)
        if carte is None:
            d = dens or s.d; lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pw, axis=1), axis=2).mean(0))]; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pw, axis=0), axis=2).mean(1))]
            lu += np.arange(w) * 1e-7; lv += np.arange(h) * 1e-7; nw = max(2, math.ceil(lu[-1] * d) + 1); nh = max(2, math.ceil(lv[-1] * d) + 1)
            fu = np.interp(np.linspace(0, lu[-1], nw), lu, np.arange(w)); fv = np.interp(np.linspace(0, lv[-1], nh), lv, np.arange(h))
            def ech(A):
                i = np.minimum(fv.astype(int), h - 2); j = np.minimum(fu.astype(int), w - 2); a = (fv - i)[:, None, None]; b = (fu - j)[None, :, None]; A0 = A[i]; A1 = A[i + 1]; return (A0[:, j] * (1 - b) + A0[:, j + 1] * b) * (1 - a) + (A1[:, j] * (1 - b) + A1[:, j + 1] * b) * a
            carte = s.carte(ech(Pw), norme(ech(Nw))); L = np.stack(np.meshgrid(lu / lu[-1] * (nw - 1) + .5, lv / lv[-1] * (nh - 1) + .5), 2)
        a = np.arange(h * w).reshape(h, w); I = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[:-1, :-1], a[1:, 1:], a[1:, :-1]], 2)
        s.pousse(mat, Pw.reshape(-1, 3), Nw.reshape(-1, 3), np.asarray(uv, float).reshape(-1, 2), I, np.asarray(col).reshape(-1, 3) if not isinstance(col, str) and np.ndim(col) == 3 else col, np.asarray(L, float).reshape(-1, 2), carte); return carte
    def plan(s, mat, M, x0, y0, x1, y1, z, col, trous=(), pas=9, dens=None, duv=(0, 0), k=1.):
        """mur plat tourne vers +z, perce de rectangles"""
        d = dens or s.d; R = M[:3, :3]; nw = max(2, math.ceil((x1 - x0) * d) + 1); nh = max(2, math.ceil((y1 - y0) * d) + 1); g = np.stack(np.meshgrid(np.linspace(x0, x1, nw), np.linspace(y0, y1, nh)), 2); G = np.dstack([g, np.full((nh, nw), z)]); n = R @ [0, 0, 1.]
        c = s.carte(G @ R.T + M[:3, 3], np.broadcast_to(n, G.shape).copy())
        xs = sorted({x0, x1, *[v for t in trous for v in (t[0], t[2]) if x0 < v < x1]}); ys = sorted({y0, y1, *[v for t in trous for v in (t[1], t[3]) if y0 < v < y1]})
        dec = lambda q: [v for a, b in zip(q, q[1:]) for v in np.linspace(a, b, max(1, math.ceil((b - a) / pas)) + 1)[:-1]] + [q[-1]]; xs, ys = dec(xs), dec(ys)
        q = np.array([[x, y, z] for y in ys for x in xs]); I = []; W = len(xs)
        for j in range(len(ys) - 1):
            for i in range(W - 1):
                cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                if not any(t[0] < cx < t[2] and t[1] < cy < t[3] for t in trous): a = j * W + i; I += [[a, a + 1, a + W + 1], [a, a + W + 1, a + W]]
        L = np.stack([(q[:, 0] - x0) / (x1 - x0) * (nw - 1) + .5, (q[:, 1] - y0) / (y1 - y0) * (nh - 1) + .5], 1)
        s.pousse(mat, q @ R.T + M[:3, 3], np.broadcast_to(n, q.shape).copy(), q[:, :2] * k + duv, np.array(I), col, L, c); return c
    def creux(s, mat, M, x0, y0, x1, y1, z, prof, col, dens=None):
        """les quatre cotes d'une ouverture"""
        for a, b, n in (((x0, y0), (x0, y1), (1, 0)), ((x0, y1), (x1, y1), (0, -1)), ((x1, y1), (x1, y0), (-1, 0)), ((x1, y0), (x0, y0), (0, 1))):
            P = [[[*a, z], [*b, z]], [[*a, z - prof], [*b, z - prof]]]; l = math.dist(a, b); s.nappe(mat, M, P, np.full((2, 2, 3), (*n, 0.)), [[[0, 0], [l, 0]], [[0, prof], [l, prof]]], col, dens)
    def poutre(s, mat, M, a, b, larg, z0, z1, col, bis=.02, tordu=0., n=1, ferme=False, dens=None, bouts=(False, False), haut=(0, 0, 1)):
        """piece allongee de a a b ; largeur dans le plan, epaisseur de z0 a z1 suivant 'haut' ; aretes adoucies ; fil du bois en long"""
        a, b, up = np.array(a, float), np.array(b, float), np.array(haut, float); d = b - a; l = np.linalg.norm(d); d /= l; t = norme(np.cross(up, d)); up = np.cross(d, t); h = larg / 2; e = min(bis, h * .8, (z1 - z0) * .45)
        pr = [(-h, z0, -1, 0), (-h, z1 - e, -1, 0), (-h + e, z1, 0, 1), (h - e, z1, 0, 1), (h, z1 - e, 1, 0), (h, z0, 1, 0)]
        if ferme: pr = [(0, z0, 0, -1), (-h + e, z0, 0, -1), (-h, z0 + e, -1, 0)] + pr[1:5] + [(h, z0 + e, 1, 0), (h - e, z0, 0, -1), (0, z0, 0, -1)]
        q = np.linspace(0, 1, n + 1); dev = np.zeros((n + 1, 2))
        if tordu and n > 1: dev[1:-1] = s.r.normal(0, tordu, (n - 1, 2)) * [1, .5]
        ax = a + np.outer(q, d * l) + np.outer(dev[:, 0], t) + np.outer(dev[:, 1], up); P = np.array([ax + t * x + up * y for x, y, _, _ in pr]); N = np.array([np.broadcast_to(t * x + up * y, ax.shape) for _, _, x, y in pr])
        c = np.r_[0, np.cumsum([math.dist(p[:2], r[:2]) for p, r in zip(pr, pr[1:])])]; o = s.r.random(2) * 7; uv = np.stack(np.meshgrid(q * l + o[0], c + o[1]), 2); s.nappe(mat, M, P, N, uv, col, dens)
        for f, i, sg in ((bouts[0], 0, -1), (bouts[1], -1, 1)):
            if f: k = [np.array([ax[i] + t * x + up * y for x, y, _, _ in ((pr[1:9] if ferme else pr))])]; K = k[0]; m = K.mean(0); s.nappe(mat, M, np.array([K, np.broadcast_to(m, K.shape)]), np.broadcast_to(d * sg, (2, len(K), 3)), np.array([(K - m)[:, :2] * 1. + o, np.broadcast_to(o, (len(K), 2))]), lin(col) * .8, 4)
    def boite(s, mat, M, c, t, col, bis=.01, faces='xXyYZ', dens=None, k=1.):
        """boite aux aretes adoucies sur la face avant (Z) ; faces : lesquelles dessiner"""
        x, y, z = c; a, b, d = (v / 2 for v in t); e = min(bis, a * .6, b * .6, d * .8); o = s.r.random(2) * 7; de = dens
        xs = [-a, -a + e, a - e, a]; ys = [-b, -b + e, b - e, b]
        if 'Z' in faces:
            G = np.array([[[X_, Y_, d if (0 < i < 3 and 0 < j < 3) else d - e] for i, X_ in enumerate(xs)] for j, Y_ in enumerate(ys)]); N = np.array([[[(-1, 0, 0, 1)[i], (-1, 0, 0, 1)[j], .001 + (1 if (0 < i < 3 and 0 < j < 3) else .35)] for i in range(4)] for j in range(4)]); N[1:3, 1:3] = 0, 0, 1; s.nappe(mat, M, G + c, N, (G[..., :2] + c[:2]) * k + o, col, de)
        for f, u, v, n in (('x', (0, 0, -1), (0, 1, 0), (-1, 0, 0)), ('X', (0, 0, 1), (0, 1, 0), (1, 0, 0)), ('y', (1, 0, 0), (0, 0, 1), (0, -1, 0)), ('Y', (1, 0, 0), (0, 0, -1), (0, 1, 0)), ('z', (-1, 0, 0), (0, 1, 0), (0, 0, -1))):
            if f not in faces: continue
            u, v, n = map(np.array, (u, v, n)); hs = np.array([a, b, d]); P = np.array([[n * hs + u * hs * i + v * hs * j for i in (-1, 1)] for j in (-1, 1)]).astype(float)
            if f != 'z': P[..., 2] = np.minimum(P[..., 2], d - e)
            U = np.array([[[(p @ np.abs(u)), (p @ np.abs(v))] for p in r] for r in P]); s.nappe(mat, M, P + c, np.broadcast_to(n, P.shape), U * k + o, col, de)
    def tube(s, mat, M, pts, r, col, n=6, dens=4, tour=(0, 1), k=1.):
        """tuyau le long d'une ligne ; r : rayon ou liste"""
        p = np.array(pts, float); r = np.broadcast_to(r, len(p)); d = norme(np.gradient(p, axis=0)); ref = np.array([0, 1, 0.]) if abs(d[:, 1]).mean() < .8 else np.array([1., 0, 0]); u = norme(np.cross(d, ref)); v = np.cross(u, d); a = np.linspace(tour[0], tour[1], n + 1) * 2 * math.pi
        N = np.array([u * math.cos(t) + v * math.sin(t) for t in a]); P = p[None] + N * r[None, :, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s.nappe(mat, M, P, N, np.stack(np.meshgrid(l * k, a / 6.283 * 2 * math.pi * r.mean() * k), 2), col, dens)
    def tour_(s, mat, M, prof, col, n=10, dens=5, sx=1, sz=1, k=1.):
        """forme tournee autour de y : prof = [(rayon, hauteur)]"""
        pr = np.array(prof, float); a = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[r * math.sin(t) * sx, y, r * math.cos(t) * sz] for t in a] for r, y in pr]); g = np.gradient(pr, axis=0); N = np.array([[[math.sin(t) * dy, -dr, math.cos(t) * dy] for t in a] for dr, dy in g]) + 1e-9
        l = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; s.nappe(mat, M, P, N, np.stack(np.meshgrid(a * pr[:, 0].max() * k, l * k), 2), col, dens)
    def ancre(s, M, x0, y0, x1, y1, z, dens=5):
        """carte de lumiere sans dessin, pour les feuilles et petits objets groupes ; rend (numero, fonction place -> point)"""
        nw = max(2, math.ceil((x1 - x0) * dens) + 1); nh = max(2, math.ceil((y1 - y0) * dens) + 1); g = np.stack(np.meshgrid(np.linspace(x0, x1, nw), np.linspace(y0, y1, nh)), 2); G = np.dstack([g, np.full((nh, nw), z)]); R = M[:3, :3]
        c = s.carte(G @ R.T + M[:3, 3], np.broadcast_to(R @ norme(np.array([0, .35, 1.])), G.shape).copy()); f = lambda p: np.stack([np.clip((p[:, 0] - x0) / (x1 - x0), 0, 1) * (nw - 1) + .5, np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1) * (nh - 1) + .5], 1); return c, f
    def carton(s, mat, M, C, u, v, uv, col, anc, nor=None):
        """feuille plate : centre C, demi-axes u et v, zone uv de l'image"""
        P = np.array([C - u - v, C + u - v, C + u + v, C - u + v]); n = norme(np.cross(u, v)); n = n if n[2] > 0 else -n; n = norme(n * .5 + (nor if nor is not None else np.array([0, .3, .8]))); R = M[:3, :3]
        a, b, c, d = uv; s.pousse(mat, P @ R.T + M[:3, 3], np.broadcast_to(R @ n, (4, 3)).copy(), np.array([[a, b], [c, b], [c, d], [a, d]], float), [[0, 1, 2], [0, 2, 3]], col, anc[1](P), anc[0])
    def coulure(s, M, x0, x1, y, lon, force):
        """la pluie a coule sous cette ligne : trainee sombre sur ce qui est dessous"""
        s.coul.append(np.r_[(M @ [x0, y, 0, 1])[:3], (M @ [x1, y, 0, 1])[:3], M[:3, 2], lon, force])
    # rangement des petites cartes dans une seule image, 1 point de marge
    def range(s, W):
        o = sorted(range(len(s.cartes)), key=lambda i: (-s.cartes[i].h, -s.cartes[i].w)); x = y = rang = 0
        for i in o:
            c = s.cartes[i]; w, h = c.w + 2, c.h + 2
            if w > W: raise SystemExit(f'carte trop large {w}')
            if x + w > W: x = 0; y += rang; rang = 0
            c.x, c.y = x + 1, y + 1; x += w; rang = max(rang, h)
        s.W, s.H = W, (y + rang + 3) // 4 * 4; return s.H
    def tableaux(s):
        out = {}
        cx = np.array([c.x for c in s.cartes]); cy = np.array([c.y for c in s.cartes])
        for m, a in s.m.items():
            k = np.concatenate(a['k']); l = np.concatenate(a['l']); l = np.stack([(l[:, 0] + cx[k]) / s.W, (l[:, 1] + cy[k]) / s.H], 1); out[m] = dict(p=np.concatenate(a['p']), n=np.concatenate(a['n']), u=np.concatenate(a['u']), c=np.concatenate(a['c']), l=l, i=np.concatenate(a['i']))
        return out
def ecrit_glb(f, morceaux, nom='ville'):
    """morceaux : {matiere: tableaux}. TEXCOORD_1 = lumiere (0,0 en haut a gauche de l'image)"""
    B = []; bv = []; ac = []; pr = []; ta = 0
    def aj(a, typ, ct, cible, **x):
        nonlocal ta; b = a.tobytes(); b += bytes(-len(b) % 4); bv.append(dict(buffer=0, byteOffset=ta, byteLength=len(b), target=cible)); B.append(b); ta += len(b); ac.append(dict(bufferView=len(bv) - 1, componentType=ct, count=len(a) if typ != 'SCALAR' else a.size, type=typ, **x)); return len(ac) - 1
    mats = []; mesh = []; nd = []
    for m, a in morceaux.items():
        p = a['p'].astype('<f4'); at = dict(POSITION=aj(p, 'VEC3', 5126, 34962, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=aj(a['n'].astype('<f4'), 'VEC3', 5126, 34962), COLOR_0=aj((np.c_[np.clip(a['c'], 0, 1), np.ones(len(p))] * 65535 + .5).astype('<u2'), 'VEC4', 5123, 34962, normalized=True))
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
        for p in me['primitives']: a = p['attributes']; m = J['materials'][p['material']]; ex = m.get('extras', {}).get('intensite', 1); q = dict(p=ac(a['POSITION']).astype(float), n=ac(a['NORMAL']).astype(float), c=ac(a['COLOR_0'])[:, :3], i=ac(p['indices']).reshape(-1, 3).astype(int)); q.update({'u': ac(a['TEXCOORD_0'])} if 'TEXCOORD_0' in a else {}); out.append((m['name'], q, ex))
    return out
