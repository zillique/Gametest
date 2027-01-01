"""N10, Billard et Glaces : beton bleu, coursives filantes d'un bord a l'autre coupees de cloisons, glacier a baie arrondie sous un store raye, paraboles, toit plat. Pieces : outils_neons.py"""
from outils_neons import *
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, ciel, rose = s.mur * 1.4, s.cad, s.acc; yh = 2.56; t = w / 3; xs = [-t, 0, t]; lw, lh = 1.18, 2.1; jau = lin('#ffd86a'); CO = [rose, jau, ciel, lin('#6fd8a8'), lin('#ff8a5a')]
    s.cotes('beton', s.mur); f.plan('beton', G, -w / 2, y0, w / 2, H, 0, mur, [(x - lw / 2, y0 + k * h + .14, x + lw / 2, y0 + k * h + .14 + lh) for x in xs for k in range(n)], dens=14)
    GEN = ['piece', 'rideau', 'noir', 'store', 'piece', 'lames', 'noir', 'piece', 'rideau', 'store', 'noir']; VIE = ['', 'palme', '', 'parabole', 'plantes', 'frigo', 'velo', '', 'plantes', 'palme', 'parabole', '', 'plantes', 'frigo', 'palme', '', 'plantes', 'parabole']
    for k in range(n):
        y = y0 + k * h; l = w - .12; zr = .92; s.b('beton', G, 0, y + .055, .475, l, .13, .95, ciel * .45, .014, 'xXyYZ', 7); f.coulure(X(G, T(0, 0, .95)), -l / 2, l / 2, y + .1, .1, .9); [f.poutre('beton', G, (x, y - .22, .02), (x, y - .01, .5), .12, -.06, .06, mur * .8, .01, haut=(1, 0, 0), dens=4, seul=(0, 1)) for x in (-w / 2 + .15, -t / 2, t / 2, w / 2 - .15)]
        for j, x in enumerate(xs):   # garde-corps de beton fendu, panneau de couleur au milieu de chaque logement
            i = k * 3 + j; c = CO[(i * 3 + k) % 5]; s.fenetre(G, x, y + .14, lw, lh, GEN[i % 11], al=(ciel * .6, lin('#e9e4da') * .8)[i % 2], appui=False); xa, xb = x - t / 2 + .04, x + t / 2 - .04
            s.b('beton', G, x, y + .3, zr, xb - xa, .34, .07, mur, .012, 'xXyYZ', 8); s.b('beton', G, x, y + .99, zr, xb - xa, .14, .09, mur * 1.05, .014, 'xXyYZ', 8); pa = .44
            s.b('tole', G, x + (.3 if i % 2 else -.3), y + .7, zr, pa * 2, .44, .045, c * .8, .01, 'xXyYZ', 8); s.face('tole', X(G, T(x + (.3 if i % 2 else -.3), y + .7, zr - .04), RY(math.pi)), -pa, -.24, pa, .24, 0, None, c * .6, 3, (0, 1)); [s.b('fer', G, xa + (xb - xa) * q / 9, y + .7, zr, .03, .46, .03, ciel * .7, .003, 'xXZ', 5, (0, 1)) for q in range(1, 9) if abs(xa + (xb - xa) * q / 9 - x - (.3 if i % 2 else -.3)) > pa]
            v = VIE[i]; yb = y + .12
            if v == 'palme': s.palme(G, x - .45, yb, .5, .95, '#ffd86a', 7)
            if v == 'plantes': s.plantes(G, x + .1, yb, .66, 2, i % 2, '#e9e4da', 1.25)
            if v == 'parabole': s.parabole(G, x + .35, y + .88, .55, .34, .6 if j else -.5)
            if v == 'velo': s.velo(G, x, yb, .45, rose, -.06)
            if v == 'frigo': s.b('laque', G, x - .45, y + .62, .3, .5, 1., .5, '#f0ece0', .04, dens=6); s.b('zinc', G, x - .27, y + .8, .565, .02, .3, .03, ZINC, .004, dens=5, seul=(0,))
        for x in (-t / 2, t / 2): s.b('enduit', G, x, y + .7, .46, .07, 1.16, .9, lin('#dfe6f2') * .8, .012, 'xXYZ', 7); s.face('tole', G, x - .035, y + .2, x + .035, y + 1.2, .958, None, rose * .7, 7)
        for sg in (-1, 1): s.b('beton', G, sg * (w / 2 - .09), y + .6, .46, .06, .94, .9, mur * .9, .01, 'xXYZ', 6)
    s.cartons(); s.linge(); s.descente(G, w / 2 - .03 if 0 else -t / 2 + .09, 4.7, H + .1, ciel * .4, .03, .05) if 0 else None; s.fils(G, t / 2 + .05, 3.6, H - .2)
    # ------------------------------------------------------------ rez-de-chaussee : glacier a baie arrondie, porte du billard
    xa, xb, ya = -w / 2 + .35, 1.1, .72; xc, xd = 1.5, w / 2 - .35; f.plan('carreaux', G, -w / 2, 0, w / 2, y0, 0, lin('#f6c8dc') * .85, [(xa, ya, xb, yh), (xc, .02, xd, yh - .1)], dens=13); m, la = (xa + xb) / 2, xb - xa; ra = .5
    for sx in (-1, 1):   # ecoincons qui arrondissent la baie
        for sy in (-1, 1): cx, cy = m + sx * (la / 2 - ra), (ya + yh) / 2 + sy * ((yh - ya) / 2 - ra); a = np.linspace(0, math.pi / 2, 7); arc = [(cx + sx * ra * math.cos(v), cy + sy * ra * math.sin(v)) for v in a]; co = arc + [(m + sx * la / 2, (ya + yh) / 2 + sy * (yh - ya) / 2)]; co = co if sx * sy > 0 else co[::-1]; coin = np.array([co[-1] if sx * sy > 0 else co[0]] * 7); ar = np.array(arc); f.nappe('carreaux', G, np.array([np.c_[q, np.full(7, -.004)] for q in (coin * .999 + ar * .001, ar)]), np.full((2, 7, 3), (0, 0, 1.)), np.array([coin * .999 + ar * .001, ar]), lin('#f6c8dc') * .85, 10, mini=(0, 0, 0))
    bo = contour_rond(la - .02, yh - ya - .02, ra, 6); bo = np.r_[bo, bo[:1]]; f.tube('laque', X(G, T(m, (ya + yh) / 2, .0)), [(*q, .0) for q in bo], .055, '#fff6ea', 7, 8, seul=None); f.tube('neon', X(G, T(m, (ya + yh) / 2, .0)), [(*(q * .94), -.06) for q in bo], .012, rose, 5, 2)
    s.salle(xa, xb, yh, 1.9, lin('#f2e2d2'), lin('#a8e4e0') * .85, '#fff4ea', lampes=2, te='#fff0e0', zsol=ya); s.vitre(G, xa + .2, xb - .2, ya + .12, yh - .12, -.08)
    s.b('laque', G, m, .9, -.75, la - .2, .5, .7, '#fff6ea', .03, 'xXYZ', 8); BACS = ['#ff8ab0', '#fff0c0', '#8a5a3a', '#9ae0b0', '#ffb45a', '#c8a0f0', '#ff5a5a', '#e8f4ff']
    for q in range(8): x = xa + .32 + q * (la - .64) / 7; f.nappe('divers' if 0 else 'enduit', G, [[(x - .13, 1.17, -.44), (x + .13, 1.17, -.44)], [(x - .1, 1.26, -.62), (x + .1, 1.26, -.62)], [(x - .13, 1.18, -.98), (x + .13, 1.18, -.98)]], [[(0, .7, .7)] * 2, [(0, 1, 0)] * 2, [(0, .8, -.5)] * 2], [[[0, v], [.3, v]] for v in (0, .2, .5)], lin(BACS[q]), 9, mini=(0, 0, 0)); f.tour_('tole', X(G, T(x, 1.3 - .03, -.62), RX(-.4)), [(.0, 0), (.07, .03), (.075, .07), (.04, .12), (0, .13)], lin(BACS[q]) * 1.05, 8, 7, seul=(0,))
    for q in range(2): x = m + (q - .5) * 1.7; f.tour_('bois', X(G, T(x, 1.62, -.35), RX(math.pi)), [(.12, 0), (.0, .36)], '#d98a3a', 9, 8); [f.tour_('enduit', X(G, T(x + a, 1.66 + e, -.35)), [(0, -.13), (.11, -.07), (.13, .0), (.1, .08), (0, .13)], lin(BACS[(q * 3 + i) % 8]), 9, 8) for i, (a, e) in enumerate(((-.07, .02), (.07, .03), (0, .16)))]; s.cable(G, [(x, yh, -.35), (x, 1.92, -.35)])
    [s.face('vignette', G, m + v * .85 - .2, 1.5, m + v * .85 + .2, 2.1, -1.88, Z['carte_glace'], '#ffffff', 9) for v in (-1, 0, 1)]
    for sg in (-1, 1): f.tour_('bois', X(G, T(m + sg * 1.5, 0, 0)), [(0, 0)] * 2, rose, 4, 4) if 0 else None
    f.creux('tole', G, xc, .02, xd, yh - .1, 0, .16, mur * .6, 7); vert = lin('#1f7a4a'); s.face('laque', G, xc + .05, .05, xd - .05, yh - .14, -.14, None, vert * .7, 12); s.montants(G, xc, xd, .02, yh - .1, -.14, lin('#7a4a24'), 'bois', .09, .06, (1.0,)); xm = (xc + xd) / 2
    for i, (a, e) in enumerate(((0, .0), (-.09, .155), (.09, .155), (-.18, .31), (0, .31), (.18, .31))): C = X(G, T(xm + a, 1.38 + e, -.13)); s.disque('laque', C, .082, (jau, rose, lin('#3a6ae0'), lin('#e03a2a'), lin('#1a1a22'), lin('#ff8a3c'))[i], 14, 11, seul=None); s.disque('laque', X(C, T(0, 0, .004)), .034, '#fff6ea', 9, 10, seul=(0, 1))
    f.tube('laiton', G, [(xd - .16, .9, -.1), (xd - .16, .9, -.02), (xd - .16, 1.3, -.02), (xd - .16, 1.3, -.1)], .014, '#ffc24a', 5, 5, seul=(0,)); s.face('vignette', G, 1.17, 1.3, 1.43, 1.68, .008, Z['carte_club'], '#ffffff', 11); s.b('pierre', G, xm, .03, -.05, xd - xc, .06, .13, '#9aa4b8', .01, 'YZ', 8)
    s.store(G, w, [rose, lin('#fff6ea'), ciel * .9, lin('#fff6ea')], 16, True)
    s.bandeau(s.E['GLACES'], z=.985, ep=.115, h=.76); s.drapeau(s.E['BILLARD'], 1.82, bras=(2.0, -1.85), tirant=False)
    s.toit('beton', mur); s.machines(); s.antennes(); s.parabole(F, -.3, H + 1.0, 2.9, .5, .4) if 0 else None; s.fin()
