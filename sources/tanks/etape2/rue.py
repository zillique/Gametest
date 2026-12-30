"""Sol de la vieille ville : paves bombes, trottoirs, bordures. Memes places et memes hauteurs que la maquette."""
import numpy as np, math
from forge import lin, norme
I4 = np.eye(4)
FLAQUES = [(-1.5, 12.6, 1.55, .95), (1.58, 17.6, .36, 2.3), (-.9, 21.5, .8, .62), (-.7, 27.8, .42, 1.8)]   # centre x, z et rayons ; la deuxieme et la quatrieme suivent une orniere
def axe(p):
    ax = next(q for q in p['rues'] if q['id'] == 'sud')['axe']; return lambda z: np.interp(z, [a[1] for a in ax], [a[0] for a in ax])
def hauteur(p):
    c = axe(p); return lambda x, z: (lambda d: .12 * (1 - d * d) * min(1, (45.2 - z) / 2.5) + .025)(min(1, abs(x - c(z)) / 3.8))
def construit(f, p):
    ht = hauteur(p); tr = [t for t in p['trottoirs'] if t['quartier'] == 'vieille-ville' and not t.get('ceinture')]; xs = np.linspace(-9, 12, 43); zs = np.linspace(10, 45, 36)[::-1]
    P = np.array([[[x, ht(x, z) + .01 * math.sin(x * 1.3 + z * .7) * math.sin(z * 1.1), z] for x in xs] for z in zs]); N = norme(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); col = np.array([[lin('#8a7260') * (1.02 + .2 * math.sin(x * .9 + z * .31) * math.sin(z * .53 - x * .4)) * [1 + .06 * math.sin(z * .37 + x), 1, 1 - .06 * math.sin(z * .37 + x)] for x in xs] for z in zs])
    f.nappe('paves', I4, P, N, P[..., [0, 2]] * [1, -1], col, 12)
    murs = [(q['x'] - a, q['x'] + a, q['z'] - b_, q['z'] + b_) for q in p['immeubles'] if abs(q['orientation']) == 90 for a, b_ in ((q['profondeur'] / 2, q['largeur'] / 2),)]; dans = lambda x, z: any(a - .07 < x < b_ + .07 and c - .07 < z < d + .07 for a, b_, c, d in murs)
    for i, t in enumerate(tr):
        x0, x1, z0, z1, h = t['x0'], t['x1'], t['z0'], t['z1'], t['h'] + .006
        nx, nz = max(1, round((x1 - x0) / 2)), max(1, round((z1 - z0) / 2)); g = np.array([[[x, h, z] for x in np.linspace(x0, x1, nx + 1)] for z in np.linspace(z1, z0, nz + 1)]); f.nappe('dalles', I4, g, np.full(g.shape, (0, 1., 0)), g[..., [0, 2]] * [1, -1] + [i * .7, 0], lin('#a08a6c'), 12)
        for a, b, l in (((x0, z0), (x1, z0), x1 - x0), ((x1, z1), (x0, z1), x1 - x0), ((x0, z1), (x0, z0), z1 - z0), ((x1, z0), (x1, z1), z1 - z0)):
            n = max(1, round(l / 1.0)); a, b = np.array(a), np.array(b)
            for k in range(n):
                p0, p1 = a + (b - a) * (k + .006) / n, a + (b - a) * (k + 1 - .006) / n
                if dans(*((p0 + p1) / 2)): continue   # contre une maison : pas de bordure, elle serait prise dans le mur
                f.poutre('pierre', I4, (p0[0], 0, p0[1]), (p1[0], 0, p1[1]), .17, -.02, h + .012 + f.r.normal(0, .003), lin('#a8977a') * f.r.uniform(.8, .98), .025, haut=(0, 1, 0), dens=10)
def boite(p, x, z):
    """decor simplifie autour d'une flaque : deux facades, les deux bouts de la rue, hauteur des toits. Mesure sur le plan : distance du milieu des rayons lances de chaque cote"""
    B = [(q['x'], q['z'], q['largeur'] / 2, q['profondeur'] / 2, math.radians(q.get('orientation', 0)), q['h_rdc'] + (q['etages'] - 1) * q['h_etage'] + (q.get('toit') or {}).get('h', 0) * .5) for q in p['immeubles']]; r = []; hs = []
    for cap in (0, 180, 90, 270):   # +x, -x, +z, -z
        d = []
        for k in np.linspace(-32, 32, 33) if cap in (0, 180) else np.linspace(-6, 6, 13):
            a = math.radians(cap + k); dx, dz = math.cos(a), math.sin(a); m = (60., 9.)
            for bx, bz, w, e, o, h in B:
                c, s = math.cos(o), math.sin(o); ox, oz = x - bx, z - bz; ox, oz = c * ox - s * oz, s * ox + c * oz; ux, uz = c * dx - s * dz, s * dx + c * dz; t0, t1 = 0., 1e9
                for q, u, l in ((ox, ux, w), (oz, uz, e)):
                    if abs(u) < 1e-9: t1 = t1 if abs(q) <= l else -1; continue
                    g = sorted(((-l - q) / u, (l - q) / u)); t0, t1 = max(t0, g[0]), min(t1, g[1])
                if t1 > t0 > 0: m = min(m, (t0, h))
            d.append((m[0] * abs(math.cos(math.radians(k))), m[1]))
        l = float(np.percentile([q[0] for q in d], 25)); r.append(l); hs += [q[1] for q in d if cap in (0, 180)]
    return [round(x - r[1], 2), round(x + r[0], 2), round(z - r[3], 2), round(z + r[2], 2)], round(float(np.median(hs)), 2)
