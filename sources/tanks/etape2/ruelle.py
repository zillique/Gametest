"""Sol de la rue des ruines : terre et goudron creve, crateres, trottoirs casses, rails, debris eparpilles. Memes hauteurs que relief() et memes debris que la maquette, donc que la conduite."""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, norme, hasard
import gravats
I4 = np.eye(4); X0, X1, Z0, Z1 = -45., -10., -10., 9.
def relief(p):
    C = p['crateres']
    def h(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); y = .015 + .03 * np.sin(x * 1.7 + z) * np.sin(z * 2.1 - x * .6)
        for c in C: d = np.hypot(x - c['x'], z - c['z']) / c['r']; y = y + np.where(d < 1, -c['h'] * (1 - d * d) + .16 * d * d, .16 * np.maximum(0, 1 - (d - 1) * 1.6)) * (d < 2)
        return y * np.clip(np.minimum(np.minimum(-10 - x, x + 45), np.minimum(z + 10, 9 - z)) / 1.2, 0, 1)
    return h
EAUX = [(0, .17), (1, .16), (2, .15)]   # crateres ou l'eau est restee, et sa profondeur
def niveaux(p): return [(p['crateres'][i]['x'], p['crateres'][i]['z'], p['crateres'][i]['r'], -p['crateres'][i]['h'] + e) for i, e in EAUX]
def eau(p, x, z):   # hauteur de l'eau moins hauteur du sol, en metres ; negatif : au sec
    y = relief(p)(x, z); r = np.full(np.shape(y), -9.)
    for cx, cz, R, n in niveaux(p): r = np.where(np.hypot(x - cx, z - cz) < R * .95, np.maximum(r, n - y), r)
    return r
def boite(p, x, z): return [round(x - 30, 2), round(x + 30, 2), -7., 7.], 11.   # la rue : facades au nord et au sud
def rails(p):
    R = p['rail']; ch = [[R['courbe']['cx'] + R['courbe']['r'] * math.cos(i / 14 * math.pi / 2), R['courbe']['cz'] + R['courbe']['r'] * math.sin(i / 14 * math.pi / 2)] for i in range(10, 15)] + [R['suite'][1]]; out = []
    for s in (-1, 1):
        q = []
        for i, a in enumerate(ch): b, e = ch[min(i + 1, len(ch) - 1)], ch[max(i - 1, 0)]; l = math.dist(b, e); q.append([a[0] - (b[1] - e[1]) / l * s * R['ecart'] / 2, a[1] + (b[0] - e[0]) / l * s * R['ecart'] / 2])
        out.append((s, q[1:]))
    return out
# ce qui est solide et que plan.json ne connait pas : la conduite peut lire obstacles_rue.json, ecrit par scene.py. Place au sol du centre, tailles en metres, cap en degres autour de y
OBSTACLES = [dict(nom='rails tordus', x=-30.5, z=-5.87, y=0., lx=2.5, ly=1.35, lz=1.1, cap=0, solide=True)]
COUPES = [-45., -36.25, -27.5, -18.75, -10.]   # la rue en quatre morceaux de 8,75 m pour les debris : chacun change de niveau a sa propre distance
NX, NZ = 84, 46; XS = np.linspace(X0, X1, NX + 1); ZS = np.linspace(Z1, Z0, NZ + 1); ZS[20], ZS[24] = .75, -.75   # deux rangees du sol suivent les rails : gardees a tous les niveaux
SAILLIE = .03   # le rail depasse du sol de 3 cm, partout : jamais recouvert par la terre, jamais plus de 5 cm sur le passage du tank
def grille(p):
    h = relief(p); return h(*np.meshgrid(XS, ZS))
def maille(H, pas=1):   # hauteur du sol dessine (triangles de la nappe) ; pas : 1, 2 ou 4 selon le niveau
    c = np.arange(0, NX + 1, pas); l = np.array([*range(0, NZ, pas), NZ]); xs, zs, G = XS[c], ZS[l], H[np.ix_(l, c)]
    def y(x, z):
        j = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); i = np.clip(np.searchsorted(-zs, -np.asarray(z)) - 1, 0, len(zs) - 2); a = (x - xs[j]) / (xs[j + 1] - xs[j]); b = (z - zs[i]) / (zs[i + 1] - zs[i]); A, B, C, D = G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]; return np.where(a > b, A + (B - A) * a + (C - B) * b, A + (C - D) * a + (D - A) * b)
    return y
def trace(p, niv=0):   # dessus des rails : une ligne par cote, un point par colonne du sol
    H = grille(p); m = maille(H, (1, 2, 4)[niv]); out = []
    for s, L in rails(p):
        L = np.array(L)[::-1]; js = [j for j in range(NX + 1) if L[0, 0] - 1e-6 <= XS[j] < L[-1, 0] - .15]; x = np.r_[XS[js], L[-1, 0]]; z = np.interp(x, L[:, 0], L[:, 1]); y = np.maximum.reduce([m(x, z + e) for e in (-.04, 0, .04)] + ([] if niv else [relief(p)(x, z)])) + SAILLIE; y[0] -= .09; y[1] = min(y[1], y[2]) - .012; y[-1] = .05; out.append((s, js, np.stack([x, y, z], 1)))   # le bout casse s'enfonce dans la terre
    return out
def plaques(p, epars):
    """plaques de goudron soulevees au bord des trous : posees a plat sur la pente du sol, le cote du trou un peu releve. Aucune ne depasse le sol de plus de 15 cm, ne touche une autre, un rail, un trottoir ou un debris"""
    h = relief(p); q = np.random.default_rng(17); L = []; pris = [(d[0], d[2], max(d[3], d[5]) * .6) for d in epars]
    for c in p['crateres']:
        for i in range(int(4 + c['r'] * 2.4)):
            r = q.uniform(.2, .52)
            for essai in range(60):
                a = q.uniform(0, 6.2832); d = c['r'] * q.uniform(.9, 1.35) + r * .3; x, z = c['x'] + math.cos(a) * d, c['z'] + math.sin(a) * d; R = r * 1.22
                if abs(z) + R > 4.45 or not X0 + 1.3 < x < X1 - 1.3 or (x > -27.5 and min(abs(z - .75), abs(z + .75)) < R + .1) or any(math.hypot(x - u, z - v) < R + w + .05 for u, v, w in pris) or eau(p, x, z) > -.05: continue
                n = 18; t = np.arange(n) / n * 6.2832; g = q.uniform(0, 6.28, 4); ra = r * np.clip(.86 + .16 * np.sin(2 * t + g[0]) + .1 * np.sin(3 * t + g[1]) + .07 * np.sin(5 * t + g[2]) + q.normal(0, .045, n), .5, 1.2); u, v = np.cos(t) * ra, np.sin(t) * ra
                A = np.stack([np.ones(3 * n), np.r_[u, u * .5, u * .8], np.r_[v, v * .5, v * .8]], 1); k = np.linalg.lstsq(A, h(x + A[:, 1], z + A[:, 2]), rcond=None)[0]; ti = q.uniform(.08, .24); mieux = None
                while ti > -.01 and mieux is None:
                    gx, gz = k[1] - math.cos(a) * ti, k[2] - math.sin(a) * ti; so = h(x + u, z + v); y0 = (so - gx * u - gz * v).max() + .04; ha = y0 + gx * u + gz * v - so   # le cote le plus bas ne montre que 4 cm de goudron, la terre du dessous est dans le sol
                    if ha.max() <= .148: mieux = (y0, gx, gz)
                    ti -= .02
                if mieux is None: continue
                L.append(dict(x=x, z=z, r=R, t=t, ra=ra, y=mieux[0], gx=mieux[1], gz=mieux[2], haut=float(ha.max()), g=int(q.integers(1 << 30)))); pris.append((x, z, R)); break
    return L
def plaque(f, p, o):
    """une plaque : dessus use et poussiereux, tranche de goudron avec ses gravillons, terre collee dessous, petit bourrelet de terre au pied"""
    h = relief(p); q = np.random.default_rng(o['g']); t = np.r_[o['t'], 6.2832]; ra = np.r_[o['ra'], o['ra'][0]]; n = len(t); du = lin('#b08e64'); go, co = lin('#57524d'), lin('#3f3b38')
    boucle = lambda v: np.concatenate([v[:, :-1], v[:, :1]], 1)
    def pts(k, y): u, v = np.cos(t) * ra * k, np.sin(t) * ra * k; return np.stack([o['x'] + u, o['y'] + o['gx'] * u + o['gz'] * v + y, o['z'] + v], -1)
    up = norme(np.array([-o['gx'], 1, -o['gz']])); K = [0, .5, .86, 1.]; P = boucle(np.array([pts(k, y + (0 if k in (0, 1) else 1) * q.normal(0, .004, n)) for k, y in zip(K, (.004, .003, .001, -.009))])); P[0] = P[0].mean(0); N = np.broadcast_to(up, P.shape).copy(); N[3] = norme(up + .7 * np.stack([np.cos(t), 0 * t, np.sin(t)], -1))
    m = np.clip(np.array([.18, .22, .38, .75])[:, None] + q.normal(0, .14, (4, n)), 0, 1); C = boucle(go * (1 - m[..., None]) + du * m[..., None]) * q.uniform(.85, 1.12); C[0] = C[0].mean(0); ec = 2.1; al = [*range(0, n, 2)]; al = al + [n - 1] * (al[-1] != n - 1); o2 = q.uniform(0, 3, 2)
    f.nappe('boue', I4, P, N, P[..., [0, 2]] * ec + o2, C, 12, lod=(None, ([0, 3], al, None), None), mini=(0, 0, 0), seul=(0, 1))
    ex = np.stack([np.cos(t), 0 * t, np.sin(t)], -1); j1 = boucle((1 + q.normal(0, .02, n))[None])[0]; j2 = boucle((.9 + q.normal(0, .045, n))[None])[0]; per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[3], axis=0), axis=1))]
    T_ = np.array([P[3], pts(j1, -.05)]); B_ = np.array([pts(j1 * .985, -.05), pts(j2, -.088)]); B_[1, :, 1] = np.minimum(B_[1, :, 1], h(B_[1, :, 0], B_[1, :, 2]) - .015); uv = lambda A, y0, y1: np.stack([np.stack([per * 2 * ec, np.full(n, y * 2 * ec)], -1) for y in (y0, y1)]) + o2   # gravillons deux fois plus fins dans la tranche
    f.nappe('boue', I4, T_, np.broadcast_to(ex, T_.shape), uv(T_, 0, .05), np.array([go * .5 + du * .5 + np.zeros((n, 3)), go * .8 + du * .2 + np.zeros((n, 3))]) * 1.25 * (1 + boucle(q.normal(0, .16, (2, n)))[..., None]), 12, lod=(None, ([0, 1], al, None), None), mini=(0, 0, 0), seul=(0, 1))
    f.nappe('boue', I4, B_, np.broadcast_to(norme(ex + [0, -.35, 0]), B_.shape), uv(B_, .3, .34), lin('#9a7046') * (1 + boucle(q.normal(0, .1, (2, n)))[..., None]), 12, mini=(0, 0, 0), seul=(0,))
    f0, f1 = pts(1.01, -.03), pts(1 + .05 / ra + .02, 0); f0[:, 1] = np.minimum(f0[:, 1], h(f0[:, 0], f0[:, 2]) + .03); f1[:, 1] = h(f1[:, 0], f1[:, 2]) - .012; Q = boucle(np.array([f0, f1])); f.nappe('boue', I4, Q, np.broadcast_to(norme(ex * .5 + [0, 1, 0]), Q.shape), Q[..., [0, 2]] * [1, -1], lin('#b88a56') * (1 + boucle(q.normal(0, .08, (2, n)))[..., None]), 12, mini=(0, 0, 0), seul=(0,))
def rails_tordus(f, p):   # le bout arrache des rails, tombe hors de la chaussee entre deux tas : solide, voir OBSTACLES
    h = relief(p); pr = [(-.03, 0), (.03, 0), (.036, -.03), (.012, -.045), (.012, -.105), (.062, -.118), (.062, -.13), (-.062, -.13), (-.062, -.118), (-.012, -.105), (-.012, -.045), (-.036, -.03)]   # vrai profil : champignon, ame mince, patin large
    for i, pts in enumerate(([(-31.65, .13, -5.4), (-31.1, .13, -5.56), (-30.5, .2, -5.7), (-30.0, .44, -5.82), (-29.65, .82, -5.96), (-29.4, 1.18, -6.16)], [(-31.45, .13, -6.3), (-30.9, .14, -6.12), (-30.35, .16, -5.98), (-29.9, .13, -5.9), (-29.45, .13, -5.86)])):
        K = np.array(pts); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; from scipy.interpolate import CubicSpline; v = np.linspace(0, u[-1], 13); L = CubicSpline(u, K)(v); L[:, 1] += h(L[:, 0], L[:, 2]) - (.02 if i == 0 else 0); t = norme(np.gradient(L, axis=0)); tw = np.interp(v, [0, u[-1]], [0, (.9, -.5)[i]]); a_ = norme(np.cross([0, 1., 0], t)); c_ = np.cross(t, a_); A = a_ * np.cos(tw)[:, None] + c_ * np.sin(tw)[:, None]; B = np.cross(t, A); al = [0, 2, 4, 6, 8, 10, 12]
        for k in range(len(pr)):
            (x0, y0), (x1, y1) = pr[k], pr[(k + 1) % len(pr)]; P = np.array([L + A * x0 + B * y0, L + A * x1 + B * y1]); l = math.hypot(x1 - x0, y1 - y0); N = A * (y0 - y1) / l + B * (x1 - x0) / l; N = np.broadcast_to(N, P.shape); C = lin('#b9ada0' if k == 0 else '#96603f' if k % 3 else '#83502f') * (1 + .12 * np.sin(v * 9 + k))[:, None]; f.nappe('acier', I4, P, N, np.stack(np.meshgrid(v, [k * .15, k * .15 + l]), 2), np.array([C, C]), 12, lod=(None, ([0, 1], al, None), ([0, 1], [0, 4, 8, 12], None)), mini=(0, 0, 0))
def sol(p, tas):   # hauteur sur laquelle repose un debris : terre, trottoir casse ou tas de poussiere
    h = relief(p); T = [(t, gravats.poussiere(t)) for t in tas]; return lambda x, z: max(float(h(x, z)), .12 if any(q['x0'] < x < q['x1'] and q['z0'] < z < q['z1'] for q in p['trottoirs']) else -9, max((g(x, z) for t, g in T if math.hypot(x - t['x'], z - t['z']) < t['r']), default=-9))
def debris(f, p, epars, k):
    """un quart de la rue : plaques de goudron et debris eparpilles, entre COUPES[k] et COUPES[k + 1]"""
    f.regle = lambda P, n, dn, seul: 12; dedans = lambda x: COUPES[k] <= x < COUPES[k + 1]
    for o in plaques(p, epars): dedans(o['x']) and plaque(f, p, o)
    gravats.pose(f, epars, hasard(21), garde=lambda x, z: dedans(x))
def traverse(h, x):   # dans un trou seulement : bout de traverse cassee, couche sur la pente au-dela du rail, sans passer dessus. Rend z, y du dessus aux deux bouts, et la perpendiculaire au sol
    for z0, z1 in ((.87, 1.72), (-1.72, -.87)):
        z = np.linspace(z0, z1, 18); y = np.asarray(h(x, z))
        if y.min() > -.08: continue
        pe, y0 = np.polyfit(z, y, 1); y0 += (y - pe * z - y0).min() + .045; zm = (z0 + z1) / 2; gx = float(h(x + .12, zm) - h(x - .12, zm)) / .24; return z0, z1, y0 + pe * z0, y0 + pe * z1, norme(np.array([-gx, 1, -pe]))
def construit(f, p):
    f.regle = lambda P, n, dn, seul: 12   # tout se voit de la chaussee, tout est sous 15 m
    q = np.random.default_rng(17); nx, nz, xs, zs = NX, NZ, XS, ZS; G = np.array([[[x, 0, z] for x in xs] for z in zs]); y = grille(p); N = norme(np.stack([-np.gradient(y, xs, axis=1), np.ones_like(y), -np.gradient(y, zs, axis=0)], 2)); ea = eau(p, G[..., 0], G[..., 2]); G[..., 1] = np.where(ea > 0, y + ea, y); N[ea > 0] = 0, 1, 0
    x, z = G[..., 0], G[..., 2]; br = np.sin(x * .83 + z * .4) * np.sin(z * .71 - x * .27) + .5 * np.sin(x * 1.9 - z * 1.3) * np.sin(z * 1.6 + x * .5); go = np.clip((4.3 + .5 * br - np.abs(z)) / 1.3, 0, 1) * np.clip(.86 - .35 * np.maximum(0, br), 0, 1); cr = np.zeros_like(x)
    for c in p['crateres']: cr = np.maximum(cr, np.clip(1.35 - np.hypot(x - c['x'], z - c['z']) / c['r'], 0, .5) * 2)
    m3 = lambda a, b, t: a + (b - a) * t[..., None]; col = m3(m3(np.broadcast_to(lin('#c1915a'), G.shape), lin('#6b5a4e'), go), lin('#8a5f3c'), cr * .8) * (1 + .13 * br[..., None]) * (1 + q.uniform(-.05, .05, (*x.shape, 1))); tout = ([*range(nz + 1)], [*range(nx + 1)], None); f.nappe('boue', I4, G, N, G[..., [0, 2]] * [1, -1], col, 12, lod=(tout, (list(range(0, nz + 1, 2)), list(range(0, nx + 1, 2)), None), ([*range(0, nz, 4), nz], list(range(0, nx + 1, 4)), None)), mini=(0, 0, 0))
    # trottoirs casses : les bordures qui manquent sont celles de la maquette
    r = hasard(5); var = lambda: (lambda m, t: np.array([m * (1 + t), m, m * (1 - t)]))(1 + (r() - .5) * .24, (r() - .5) * .06); bat = [(b['x'] - b['largeur'] / 2, b['x'] + b['largeur'] / 2, b['z'] - b['profondeur'] / 2, b['z'] + b['profondeur'] / 2) for b in p['immeubles'] if b['id'][0] == 'R' and b['orientation'] % 180 == 0]; dans = lambda x, z: any(a + .05 < x < b_ - .05 and c - .05 < z < d + .05 for a, b_, c, d in bat)
    for i, t in enumerate(p['trottoirs']):
        x0, x1, z0, z1, e = t['x0'], t['x1'], t['z0'], t['z1'], t['h'] + .006; ici = t['quartier'] == 'detruite' and not t.get('ceinture')
        if ici:
            nx, nz = max(2, round((x1 - x0) / .8)), max(2, round((z1 - z0) / .8)); g = np.array([[[x, e, z] for x in np.linspace(x0, x1, nx + 1)] for z in np.linspace(z1, z0, nz + 1)]); g[1:-1, 1:-1, 1] += q.uniform(-.028, .006, (nz - 1, nx - 1)); N = norme(np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0))); N *= np.sign(N[..., 1:2]); w = q.uniform(.82, 1.08, (nz + 1, nx + 1, 1)); f.nappe('dalles', I4, g, N, g[..., [0, 2]] * [1, -1] + [i * .7, 0], lin('#c0a076') * w, 12, lod=(None, ([0, nz], [0, nx], (0, 1, 0)), ([0, nz], [0, nx], (0, 1, 0))))
        lx, lz = x1 - x0, z1 - z0
        for ax, x, z, l in (('x', x0, z0, lx), ('x', x0, z1, lx), ('z', x0, z0, lz), ('z', x1, z0, lz)):
            n = max(1, math.floor(l + .5))
            for k in range(n):
                manque = t['quartier'] == 'detruite' and r() < .22
                if manque and not ici: continue
                u0, u1 = k * l / n + .012, (k + 1) * l / n - .012; a, b_ = ((x + u0, z), (x + u1, z)) if ax == 'x' else ((x, z + u0), (x, z + u1)); mi = ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2)
                if manque:
                    s = norme(np.array([mi[0] - (x0 + x1) / 2, 0, 0]) if ax == 'z' else np.array([0, 0, mi[1] - (z0 + z1) / 2])); P = np.array([[[a[0], -.03, a[1]], [b_[0], -.03, b_[1]]], [[a[0], e, a[1]], [b_[0], e, b_[1]]]]); dans(*mi) or f.nappe('boue', I4, P, np.full((2, 2, 3), s), [[[u0, 0], [u1, 0]], [[u0, .15], [u1, .15]]], lin('#8a6a48'), 6, seul=(0, 1)); continue
                c = lin('#d8b98c') * var()
                if ici and not dans(*mi): f.poutre('pierre', I4, (a[0], 0, a[1]), (b_[0], 0, b_[1]), .17, -.03, e + .008 + q.normal(0, .006), c * .95, .025, haut=(0, 1, 0), dens=10)
    # fente entre le trottoir de R1 et le suivant : comblee de terre tassee
    re_, f.regle = f.regle, None; P = np.array([[[x, y_, z] for x in (-21.62, -20.95)] for z, y_ in ((-4.44, -.05), (-4.53, .06), *((z, .1 + .012 * math.sin(z * 5)) for z in np.linspace(-4.62, -7.05, 7)))]); f.nappe('boue', I4, P, np.full(P.shape, (0, 1., 0)), P[..., [0, 2]] * [1, -1], lin('#a87f52'), 36, lod=(None, ([0, 2, 8], [0, 1], None), ([0, 2, 8], [0, 1], None)), mini=(0, 0, 0)); f.regle = re_   # fente etroite entre deux bordures : 36 points par metre, sinon tous tombent sous la pierre
    # rails du tram : ils suivent le sol creuse, sans jamais passer dessous ; traverses visibles dans les trous
    pr = [(-.0375, -.13, -1, 0), (-.0375, -.012, -1, 0), (-.0255, 0, 0, 1), (.0255, 0, 0, 1), (.0375, -.012, 1, 0), (.0375, -.13, 1, 0)]
    def forme(L): t = norme(np.gradient(L, axis=0)); co = norme(np.cross([0, 1., 0], t)); return np.array([L + co * a + [0, b_, 0] for a, b_, _, _ in pr]), np.array([co * c + np.array([0, d, 0]) for _, _, c, d in pr])
    for (s, js, L0), (_, _, L) in zip(trace(p), trace(p, f.niv)):   # la carte de lumiere vient du niveau 0 ; la forme suit le sol dessine a chaque niveau
        n = len(L); (P0, N0), (P, No) = forme(L0), forme(L); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L0, axis=0), axis=1))]; v = np.array([0, .1, .115, .165, .18, .28]); C = np.array([np.broadcast_to(lin('#8a5a3c') if i in (0, 1, 4, 5) else lin('#b8aca0'), (n, 3)) for i in range(6)]); gar = lambda e: sorted({0, 1, n - 1} | {i for i, j in enumerate(js) if j % e == 0}); UV = np.stack(np.meshgrid(u, v), 2)
        ca = f.nappe('acier', I4, P0, N0, UV, C, 12, seul=()); c_ = f.cartes[ca]; f.nappe('acier', I4, P, No, UV, C, carte=ca, L=np.stack(np.meshgrid(u / u[-1] * (c_.w - 1) + .5, v / v[-1] * (c_.h - 1) + .5), 2), lod=(([0, 1, 2, 3, 4, 5], list(range(n)), None), ([0, 2, 3, 5], gar(2), None), ([0, 2, 3, 5], gar(4), None)), mini=(0, 0, 0))
    h = relief(p)
    for x in np.arange(-25.6, -13.4, .7):   # traverses : cachees sous la terre et sous les rails, sauf leurs bouts casses dans les trous, 4,5 cm de saillie
        dx, dx2 = q.uniform(-.06, .06), q.uniform(-.06, .06); te = q.uniform(.8, 1.2); y_ = traverse(h, x)
        if y_: f.poutre('bois', I4, (x + dx, y_[2], y_[0]), (x + dx2, y_[3], y_[1]), .22, -.13, 0, lin('#6a4a34') * te, .012, haut=tuple(y_[4]), dens=6, seul=(0, 1))
    rails_tordus(f, p)
