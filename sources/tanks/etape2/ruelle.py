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
def construit(f, p, epars):
    h = relief(p); q = np.random.default_rng(17); nx, nz = 84, 46; xs = np.linspace(X0, X1, nx + 1); zs = np.linspace(Z1, Z0, nz + 1); G = np.array([[[x, 0, z] for x in xs] for z in zs]); y = h(G[..., 0], G[..., 2]); N = norme(np.stack([-np.gradient(y, xs, axis=1), np.ones_like(y), -np.gradient(y, zs, axis=0)], 2)); ea = eau(p, G[..., 0], G[..., 2]); G[..., 1] = np.where(ea > 0, y + ea, y); N[ea > 0] = 0, 1, 0
    x, z = G[..., 0], G[..., 2]; br = np.sin(x * .83 + z * .4) * np.sin(z * .71 - x * .27) + .5 * np.sin(x * 1.9 - z * 1.3) * np.sin(z * 1.6 + x * .5); go = np.clip((4.3 + .5 * br - np.abs(z)) / 1.3, 0, 1) * np.clip(.86 - .35 * np.maximum(0, br), 0, 1); cr = np.zeros_like(x)
    for c in p['crateres']: cr = np.maximum(cr, np.clip(1.35 - np.hypot(x - c['x'], z - c['z']) / c['r'], 0, .5) * 2)
    m3 = lambda a, b, t: a + (b - a) * t[..., None]; col = m3(m3(np.broadcast_to(lin('#c1915a'), G.shape), lin('#6b5a4e'), go), lin('#8a5f3c'), cr * .8) * (1 + .13 * br[..., None]) * (1 + q.uniform(-.05, .05, (*x.shape, 1))); tout = ([*range(nz + 1)], [*range(nx + 1)], None); f.nappe('boue', I4, G, N, G[..., [0, 2]] * [1, -1], col, 12, lod=(tout, (list(range(0, nz + 1, 2)), list(range(0, nx + 1, 2)), None), ([*range(0, nz, 4), nz], list(range(0, nx + 1, 4)), None)), mini=(0, 0, 0))
    # plaques de goudron soulevees au bord des trous
    for c in p['crateres']:
        for i in range(int(4 + c['r'] * 2.4)):
            a = q.uniform(0, 6.28); d = c['r'] * q.uniform(.92, 1.2); x, z = c['x'] + math.cos(a) * d, c['z'] + math.sin(a) * d; n = 7; t = np.sort(q.uniform(0, 6.28, n - 3)); t = np.sort(np.r_[t, .3, 2.4, 4.4]); r = q.uniform(.16, .5); ra = r * q.uniform(.6, 1.25, n); co = np.stack([np.cos(t) * ra, np.sin(t) * ra * q.uniform(.55, .95)], 1); M = X(T(x, float(h(x, z)) + .045, z), RY(-a + math.pi / 2), RX(q.uniform(.05, .32)), RX(-math.pi / 2), RZ(q.uniform(0, 6))); f.facette('beton', M, co, .035, lin('#6a6058') * q.uniform(.8, 1.15), 5, seul=(0, 1), tol=(0, 0, .2)); f.tranche('beton', M, co, -.05, .035, lin('#51473f') * q.uniform(.8, 1.1), 4, ferme=True, seul=(0,))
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
    # rails du tram, tordus au bout ; leurs traverses se voient la ou le sol s'est ouvert
    for s, L in rails(p):
        for a, b_ in zip(L, L[1:]): f.poutre('acier', I4, (a[0], 0, a[1]), (b_[0], 0, b_[1]), .075, .0, .085, lin('#b8aca0'), .012, haut=(0, 1, 0), dens=6, n=max(1, round(math.dist(a, b_) / 3)), seul=(0, 1, 2)); f.poutre('fer', I4, (a[0], 0, a[1]), (b_[0], 0, b_[1]), .16, -.05, .03, lin('#5a4232'), .01, haut=(0, 1, 0), dens=6, seul=(0, 1))
        e = L[-1]; pts = [(e[0] + .1, .045, e[1]), (e[0] - .5, .1 + .05 * s, e[1] + .05), (e[0] - 1.6, .5 + .3 * s, e[1] + .3), (e[0] - 2.2, .95 + .35 * s, e[1] + .3 + .5 * s), (e[0] - 2.6, 1.4 + .4 * s, e[1] + .9 * s)]
        for a, b_ in zip(pts, pts[1:]): f.poutre('fer', I4, a, b_, .1, -.05, .05, lin('#a8623a'), .012, haut=(0, 1, .01), ferme=True, bouts=(True, True), dens=6, seul=(0, 1, 2) if a[0] < e[0] else (0, 1))
    for x in np.arange(-26.3, -12.8, .7):
        if min(float(h(x, z)) for z in (-1, -.4, .4, 1)) < -.03: f.poutre('bois', I4, (x + q.uniform(-.06, .06), 0, -1.15), (x + q.uniform(-.06, .06), 0, 1.15), .22, -.14, -.01, lin('#6a4a34') * q.uniform(.8, 1.2), .012, haut=(0, 1, 0), dens=6, seul=(0, 1))
    gravats.pose(f, epars, hasard(21))
