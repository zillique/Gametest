"""N3, Karaoke et bar Ouki : quinze balcons tous differents charges de linge, de plantes, de cageots et d'un velo, bar ouvert sur la rue, porte capitonnee du karaoke, cabane de bois sur le toit. Pieces : outils_neons.py"""
from outils_neons import *
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, rose, cy = s.mur * 1.35, s.cad, s.acc; yh = 2.56; t = w / 3; xs = [-t, 0, t]; lw, lh = 1.3, 2.1
    s.cotes('enduit', s.mur); f.plan('enduit', G, -w / 2, y0, w / 2, H, 0, mur, [(x - lw / 2, y0 + k * h + .14, x + lw / 2, y0 + k * h + .14 + lh) for x in xs for k in range(n)], dens=14)
    for x in (-w / 2 + .06, w / 2 - .06): f.poutre('enduit', G, (x, y0, 0), (x, H, 0), .12, -.01, .05, mur * .7, .012, 0, 4, dens=7)
    # ------------------------------------------------------------ balcons
    GEN = ['plein', 'plein', 'plein', 'barres', 'bandes', 'croix', 'lisses', 'barres', 'ondule', 'grille', 'croix', 'plein', 'barres', 'lisses', 'bandes']; VIE = ['palme', '', 'cageots', 'linge', 'plantes', 'velo', 'linge', 'palme', 'plantes', 'parabole', 'linge', 'linge', 'plantes', 'palme', 'linge']; T_ = [rose, rose, cy * .8, lin('#ffd060'), rose * .7, lin('#8f5ad0')]; FEN = ['rideau', 'piece', 'store', 'noir', 'piece', 'rideau', 'piece', 'lames', 'rideau', 'store', 'piece', 'noir', 'piece', 'rideau', 'piece']; l = t - .15
    for k in range(n):
        for j, x in enumerate(xs):
            i = k * 3 + j; y = y0 + k * h; col = rose if i % 4 != 2 else cy * .7; s.fenetre(G, x, y + .14, lw, lh, FEN[i], al=rose * .8 if i % 3 else cy * .6, appui=False, vantaux=2); s.balcon(G, x, y, l, GEN[i], col, s.toi * 1.5, acc=T_[(i * 5 + 1) % 6] * (.8 if GEN[i] != 'lisses' else .6))
            v = VIE[i]; yb = y + .12
            if v == 'palme': s.palme(G, x + .55, yb, .55, .95 if i else .8, '#2f8f8a' if i % 2 else '#d86a5a')
            if v == 'plantes': s.plantes(G, x - .1, y + 1.0 if GEN[i] in ('plein', 'bandes', 'ondule') and 0 else yb, .68, 2, i % 2, '#a8502f' if i % 2 else '#3a7a9a', 1.25)
            if v == 'velo': s.velo(G, x - .1, yb, .5, lin('#ffd060'), .08)
            if v == 'parabole': s.parabole(G, x + .4, y + .86, .5, .36, .5); s.b('bois', G, x - .5, yb + .2, .5, .5, .4, .4, '#b88a52', .01, dens=6, seul=(0, 1))
            if v == 'cageots': [s.b('bois', G, x - .4 + q * .5, yb + .17 + .34 * (q == 2), .5, .46, .32, .36, ('#c98d52', '#d86a5a', '#d9a86a')[q], .008, dens=6) for q in range(2)]
            if i % 5 == 3: s.b('tole', G, x, y + 2.5, .08, lw + .3, .05, .16, cy * .6, .01, 'xXyYZ', 6, (0, 1))
            if i % 3 == 1: s.b('laiton', G, x + .86, y + 1.9, .07, .1, .2, .12, '#c9962e', .01, dens=5, seul=(0,)); s.face('caissonb', G, x + .82, y + 1.83, x + .9, y + 1.95, .135, s.un, '#ffd890', 8, (0, 1))
    s.cartons(); s.linge(); s.accroche(1.7, 8.4, 1.3, 2.83); s.accroche(2.3, 7.6, 1.3, 2.83)   # cable et guirlande de la rue
    s.descente(G, t / 2, 3.5, H + .1, cy * .5, .05, .08); s.descente(G, w / 2 - .035, 1.68, H + .1, mur * .5, .045, .07); s.fils(G, -t / 2, 3.6, H - .2, 10.9)
    # ------------------------------------------------------------ rez-de-chaussee : bar ouvert, porte capitonnee
    xa, xb, xc, xd = -w / 2 + .3, .95, 1.35, w / 2 - .35; f.plan('carreaux', G, -w / 2, 0, w / 2, y0, 0, cy * .22 + .02, [(xa, .02, xb, yh), (xc, .02, xd, yh - .05)], dens=13); s.salle(xa, xb, yh, 2., lin('#6a3048'), lin('#8a3a6a') * .9, '#4a2050', lampes=3, te='#ffb0a0', zf=0.)
    Zb = Z['bar']; [s.face('caissonb', G, xa + (xb - xa) * i / 2, 1.1, xa + (xb - xa) * (i + 1) / 2, yh - .1, -1.985, Zb, '#ffffff', 8) for i in range(2)]; m = (xa + xb) / 2
    s.b('bois', G, m - .25, .52, -1.05, xb - xa - .9, 1.0, .3, '#5a2a1c', .02, 'xXZ', 8); s.b('bois', G, m - .25, 1.05, -1.02, xb - xa - .8, .07, .5, '#d98a4a', .02, 'xXyYZ', 9); [s.face('tole', G, m - .25 + (q - 1.5) * .68 - .3, .12, m - .25 + (q - 1.5) * .68 + .3, .94, -.895, None, rose * .55 if q % 2 else cy * .35, 7) for q in range(4)]
    for q in range(4): f.pose('tabouret', X(G, T(m - .25 + (q - 1.5) * .68, .03, -.55)), (rose, cy)[q % 2] * .9)
    s.rangee(G, m - 1.5, m + 1.0, 1.085, -1.15, 1.1, .55, ('bouteille', 'bouteille', 'canette')); [f.tour_('caissonb', X(G, T(m - .9 + q * .9, 1.98, -.95)), [(.16, 0), (.15, .1), (.03, .16)], '#ffffff', 9, 7, seul=None) for q in ()]
    for q in range(3): x = m - .95 + q * .95; f.pose('lampionnet', X(G, T(x, 2.18, -.6), ECH(.55, .55, .55)), lin('#ffb45a')); s.cable(G, [(x, yh, -.6), (x, 2.3, -.6)])
    for a, e in (((xa + .05, 0, 0), (xa + .05, yh, 0)), ((xb - .05, yh, 0), (xb - .05, 0, 0)), ((xa, yh - .05, 0), (xb, yh - .05, 0))): f.poutre('bois', G, a, e, .11, -.1, .03, '#7a3a24', .012, dens=9)
    # porte du karaoke : capitons roses et boutons dores
    nx, ny = 4, 7; U, V = np.linspace(0, 1, nx * 2 + 1), np.linspace(0, 1, ny * 2 + 1)
    for q in range(2):
        xa_, xb_ = (xc + .06, (xc + xd) / 2 - .015) if q == 0 else ((xc + xd) / 2 + .015, xd - .06); nxx = 2; U = np.linspace(0, 1, nxx * 4 + 1); V = np.linspace(0, 1, ny * 2 + 1); ht = yh - .17; P = np.array([[[xa_ + (xb_ - xa_) * u, .06 + ht * v, -.1 + .035 * abs(math.sin(math.pi * (u * nxx + v * ny)) * math.sin(math.pi * (u * nxx - v * ny)))] for u in U] for v in V]); g = np.gradient(P[..., 2]); N = np.dstack([-g[1] * 14, -g[0] * 8, np.ones(g[0].shape)]); f.nappe('toile', G, P, N, P[..., :2], lin('#ff4f9a') * .8, 12, lod=(None, ([0, 7, 14], [0, 8], None), ([0, 14], [0, 8], None)))
        [f.pose('boulon', X(G, T(xa_ + (xb_ - xa_) * (i + .5 * (j % 2)) / nxx, .06 + ht * j / (2 * ny), -.1), ECH(1.1, 1.1, 1.1)), '#ffc24a') for j in range(1, 2 * ny, 1) for i in range(1 if j % 2 == 0 else 0, nxx)]
    f.creux('tole', G, xc, .02, xd, yh - .05, 0, .13, rose * .5, 8); s.montants(G, xc, xd, .02, yh - .05, -.12, lin('#ffc24a') * .6, 'laiton', .07, .08); f.tube('laiton', G, [((xc + xd) / 2 + .1, .9, -.08), ((xc + xd) / 2 + .1, .9, .0), ((xc + xd) / 2 + .1, 1.45, .0), ((xc + xd) / 2 + .1, 1.45, -.08)], .018, '#ffc24a', 6, 6, seul=(0, 1))
    s.b('laiton', G, xb + .2, 1.5, .012, .3, .44, .024, '#c9962e', .005, dens=8, seul=(0, 1)); z_ = Z['affiche_micro']; s.face('vignette', G, xb + .07, 1.3, xb + .33, 1.7, .027, z_, '#ffffff', 12); s.b('pierre', G, (xc + xd) / 2, .03, .0, xd - xc, .05, .24, '#8a7a94', .01, 'xXYZ', 8)
    s.store(G, w, [lin('#e23a7a'), lin('#e23a7a'), lin('#3a1848')], 12, True)
    # ------------------------------------------------------------ enseignes et toit
    s.bandeau(s.E['BAR OUKI'], z=.965, ep=.13, h=.78); s.drapeau(s.E['KARAOKÉ'], 1.9, bras=(3.3, .35, -2.65), tirant=False)
    s.toit('enduit', mur); s.machines(lambda x, z: z > 1.9 and x > -1.6); s.antennes(); s.cabane(lin('#c98a5a'), cy * .5, 'bois', 'rideau', '#e23a7a'); s.fin()
