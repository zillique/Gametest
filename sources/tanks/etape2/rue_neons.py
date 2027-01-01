"""Sol de la rue des neons (x 10 a 45, z -5,5 a 5,5) : bitume violet craquele et mouille, trottoirs de dalles bleues, bordures de pierre, bande jaune, passage rose, tirets turquoise, plaques et grilles. Memes places et memes hauteurs que la maquette, a 2,5 cm pres ; un seul niveau, comme sol_sud."""
import numpy as np, math
from forge import lin, norme, X, T, RY
I4 = np.eye(4); X0, X1, Z0, Z1 = 10., 45., -3.7, 3.7; HAUT = .02
FLAQUES = [(20., .6, 3.7, 1.35), (29., -1.2, 4.3, 1.2), (38., 1.1, 3.5, 1.45), (13., -2.3, 2.1, .8), (25., 2.6, 1.9, .65)]   # celles du plan, un cinquieme plus petites car leur bord deborde : centre et rayons, angles de 5 degres au plus laisses de cote
SONDES = [(19., .4), (29., -.9), (39., .8)]   # photos de reflet des flaques
def axe(x): return np.full_like(np.asarray(x, float), 1.2)
def construit(f, p):
    f.regle = lambda P, N, dn, seul: max(12, dn); q = np.random.default_rng(977); tr = [t for t in p['trottoirs'] if t['quartier'] == 'neons' and not t.get('ceinture')]; haut = lambda x, z: HAUT + .006 * math.sin(x * 1.1 + z * .8) * math.sin(z * 1.3)
    xs = np.linspace(X0, X1, 36); zs = np.linspace(Z0, Z1, 9)[::-1]; P = np.array([[[x, haut(x, z), z] for x in xs] for z in zs]); N = norme(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); col = np.array([[lin('#40346e') * (1. + .2 * math.sin(x * .8 + z * .5) * math.sin(z * .9 - x * .3)) for x in xs] for z in zs]); f.nappe('boue', I4, P, N, P[..., [0, 2]] * [1, -1], col, 12)
    def ruban(pts, l, mat, c, y=.009, dens=6):
        pts = np.array(pts, float); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; l = np.broadcast_to(np.asarray(l, float), len(pts)); A = [[(*(a + s * m * w / 2), 0) for a, m, w in zip(pts, n, l)] for s in (1, -1)]; P = np.array([[[x, haut(x, z) + y, z] for x, z, _ in r] for r in A]); sens = np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0])[1]; P = P if sens > 0 else P[::-1]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; f.nappe(mat, I4, P, np.full(P.shape, (0, 1., 0)), np.array([np.c_[u, np.full(len(u), v)] for v in (0, .1)]), c, dens, mini=(0, 0, 0))
    for i in range(34):   # fissures : lignes brisees de 1 a 3 cm
        x, z, a = X0 + 1 + q.random() * 33, -3.2 + q.random() * 6.4, q.random() * 6.28; pts = [(x, z)]
        for _ in range(7):
            a += q.normal(0, .5); x, z = x + .38 * math.cos(a), z + .38 * math.sin(a)
            if not (X0 + .2 < x < X1 - .2 and abs(z) < 3.55): break
            pts.append((x, z))
        len(pts) > 2 and ruban(pts, np.r_[.008, np.full(len(pts) - 2, .012 + .018 * q.random()), .006], 'enduit', lin('#17102e'), .005 + .0004 * i, 5)
    for k in range(7): z = -3.15 + k * .95; ruban([(10.6, z), (11.5, z), (12.4, z)], .5, 'enduit', lin('#ff7ab8') * q.uniform(.7, .95), .007, 7)   # passage rose du cote de la place
    for k in range(9): x = 11 + 4. * k; ruban([(x, 0), (x + .9, 0), (min(x + 1.8, 44.9), 0)], .14, 'enduit', lin('#37dccb') * q.uniform(.7, .95), .0075, 7)   # tirets turquoise dans l'axe
    for x, z in ((17.4, -1.1), (31.5, 1.9), (41.2, -.6)):   # plaques de fonte
        M = X(T(x, haut(x, z) - .004, z)); f.tour_('fer', M, [(.37, 0), (.37, .012), (.33, .014), (.325, .009), (.0, .009)], lin('#4a4658'), 18, 9, seul=(0, 1, 2)); [f.boite('fer', X(M, RY(a * math.pi / 3)), (0, .012, 0), (.56, .008, .04), lin('#5a566a'), .002, 'Y', 7) for a in range(3)]
    for x, sg in ((16., 1), (27.6, -1), (36.4, 1)): f.boite('fer', I4, (x, HAUT + .003, sg * 3.3), (.6, .012, .3), lin('#3a3648'), .003, 'xXYzZ', 8); [f.boite('plastique', I4, (x - .24 + k * .08, HAUT + .011, sg * 3.3), (.03, .006, .24), lin('#0c0a14'), .001, 'Y', 7) for k in range(7)]   # avaloirs
    for i, t in enumerate(tr):
        x0, x1, z0, z1, h = t['x0'], t['x1'], t['z0'], t['z1'], t['h'] + .006; nx = round((x1 - x0) / 2); g = np.array([[[x, h, z] for x in np.linspace(x0, x1, nx + 1)] for z in np.linspace(z1, z0, 3)]); f.nappe('dalles', I4, g, np.full(g.shape, (0, 1., 0)), g[..., [0, 2]] * [1, -1] + [i * .7, 0], lin('#5f76a0' if i == 0 else '#8d5a84') * 1.1, 12); zj = -4.25 if i == 0 else 4.35; [f.nappe('enduit', I4, np.array([[[a, h + .004, z] for a in (x, min(x + 2.9, x1))] for z in (zj + .15, zj - .15)]), np.full((2, 2, 3), (0, 1., 0)), [[[0, 0], [2.9, 0]], [[0, .3], [2.9, .3]]], lin('#e8bf35') * q.uniform(.75, 1.), 7, mini=(0, 0, 0)) for x in np.arange(x0, x1 - .2, 3.)]   # bande jaune
        zb, s = (z1, 1) if i == 0 else (z0, -1); n = round(x1 - x0)
        for k in range(n): a, b = x0 + (x1 - x0) * (k + .006) / n, x0 + (x1 - x0) * (k + .994) / n; f.poutre('pierre', I4, *(((b, 0, zb), (a, 0, zb)) if s > 0 else ((a, 0, zb), (b, 0, zb))), .17, -.02, h + .012 + q.normal(0, .003), lin('#8f8ac0') * q.uniform(.85, 1.), .025, haut=(0, 1, 0), dens=10)
        for k in range(3): x = x0 + 4. + k * 11 + 2 * i; f.boite('fer', I4, (x, h + .002, zb - s * .5), (.5, .012, .35), lin('#5a5870'), .003, 'xXYzZ', 8)   # trappes des reseaux
        for z in ([x0, x1]): f.poutre('pierre', I4, *(((z, 0, z1), (z, 0, z0)) if z == x0 else ((z, 0, z0), (z, 0, z1))), .17, -.02, h + .012, lin('#8f8ac0') * .9, .025, haut=(0, 1, 0), dens=10) if z == x0 else None
    f.regle = None
