"""Sol de la vieille ville : paves bombes, trottoirs, bordures. Memes places et memes hauteurs que la maquette."""
import numpy as np, math
from forge import lin, norme
I4 = np.eye(4)
FLAQUES = [(-1.5, 12.6, 1.5, .85), (2.1, 17.2, .75, 1.5), (-.9, 21.5, 1.15, 1.0), (3.2, 27.5, .6, 1.3)]   # centre x, z et rayons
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
