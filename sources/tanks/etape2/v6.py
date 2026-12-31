"""V6, potier : colombages droits et serres sur chaux blanche, pignon tres pointu en bardeaux, poulie de grenier, poteries et four. construit(forge, immeuble, zones des images, enseigne)"""
from maisons import *
def construit(f, b, Z, enseigne=None):
    declare(Z, 'bardeaux', 'jarre', 'cruche', 'vase', 'bol'); s = Maison(f, b, Z, enseigne, 1.25); w, d, h, y0, n, H, e, r = s.w, s.d, s.h, s.y0, s.n, s.H, s.e, s.r
    MU = s.mur * [.95, .92, .88]; RG = s.acc * [.95, .9, .8]; s.cr = lin('#f0dcb4') * .85; TE = ['#c8663a', '#b0482a', '#d8935a', '#e0c08a', '#4a7a86', '#8a3a24', '#e9d9b8', '#3f6a4a']; BA = lin('#b87a52') * 1.05; G0 = s.G[0]; B = w / 2; xs = [-B / 2, B / 2]; lw, wh, al = 1.0, 1.3, h * .3
    def serres(G, y, hh, x0, x1, trous, pas=.42, haut=None):   # poteaux serres, courts sous et sur les baies
        m = round((x1 - x0) / pas)
        for q in range(m + 1):
            x = x0 + (x1 - x0) * q / m; t = [v for v in trous if v[0] - .1 < x < v[2] + .1]
            if not t: s.P(G, (x, y + .2), (x, y + hh - .19 if haut is None else haut(x)), .15 if 0 < q < m else .2, .004, 2, seul=None if q % 2 == 0 else (0, 1))
            else: s.P(G, (x, y + .2), (x, t[0][1] - .08), .14, -.004, 1, seul=(0, 1)); (y + hh - .2 - t[0][3] > .3) and s.P(G, (x, t[0][3] + .1), (x, y + hh - .2 if haut is None else haut(x)), .14, -.004, 1, seul=(0, 1))
    for k in range(n):
        f.niv = s.n0; av = .16 * (k + 1); G = X(G0, T(0, 0, av)); y = y0 + k * h; tr = [(x - lw / 2, y + al, x + lw / 2, y + al + wh) for x in xs]; f.plan('enduit', G, -w / 2, y, w / 2, y + h, 0, MU, tr, duv=(k * 2.3, k)); f.coulure(G, -w / 2, w / 2, y + h - .2, .8, .6); s.solives(G0, y, av, 8)
        s.P(G, (-w / 2, y + .1), (w / 2, y + .1), .24, .035, 5, True); s.P(G, (-w / 2, y + h - .1), (w / 2, y + h - .1), .2, .025, 5, True); serres(G, y, h, -w / 2 + .1, w / 2 - .1, tr)
        for j, x in enumerate(xs):
            s.baie(G, x, y + al, lw, wh, 'enduit', MU * .9, carreaux=(1, 2), imposte=0, battants=2, rideau=['brise', 'voile', None][(j + k) % 3], allume=(k, j) == (1, 1)); s.P(G, (x - lw / 2 - .16, y + al - .05), (x + lw / 2 + .16, y + al - .05), .12, .05, 1); s.P(G, (x - lw / 2 - .16, y + al + wh + .05), (x + lw / 2 + .16, y + al + wh + .05), .12, .03, 1)
            s.volets(G, x, y + al + wh / 2, lw, wh, 'planches', RG, [(.08, .3), (.25, .06), (.05, .1), (.06, .34), (.1, .05), (.3, .1)][k * 2 + j], .42)
            if (k, j) not in ((0, 0), (2, 1)): s.bac(G, x, y + al - .02, .2, lw + .1, 4 + k * 3 + j, 'bois', None, 1.)
    s.flancs('enduit', MU * .96, True, fen=[(1, 2, 0), (3, 2, 1)], lw=.8, wh=1.2, cbas=lin('#d8c8a8') * .85)
    # ------------------------------------------------------------ rez-de-chaussee chaule, linteaux de bois
    G = G0; Bp = (w - .6) / 3; CH = lin('#efe4cc') * .88; tr = [(-Bp - .7, .8, -Bp + .7, 2.55), (-.56, 0, .56, 2.5), (Bp - .7, .8, Bp + .7, 2.55)]; s.mur_bas(G, tr, CH, 'enduit', .26, False, 0); f.niv = s.n0
    for a, c in ((-w / 2 - .04, -.56), (.56, w / 2 + .04)):
        m = 6
        for ry in range(2): [f.boite('pierre', G, (a + (q + .5 + (.0 if ry else 0)) * (c - a) / m, .17 + ry * .3, .0), ((c - a) / m - .02, .29, .08), lin('#b8a686') * s.alea.uniform(.75, 1.1), .025, 'xXYZ', 12, seul={'Z': (0, 1), 'Y': (0, 1), 'x': (0,), 'X': (0,)}) for q in range(m)]
    f.plan('pierre', G, -w / 2 - .02, 0, -.56, .6, .02, lin('#b8a686') * .6); f.plan('pierre', G, .56, 0, w / 2 + .02, .6, .02, lin('#b8a686') * .6)
    for t in tr: s.P(G, (t[0] - .22, t[3] + .1), (t[2] + .22, t[3] + .1), .24, .02, 2, True); [s.P(G, (x, t[1] + (.1 if t[1] < .1 else 0)), (x, t[3]), .15, .0, 2, seul=(0, 1)) for x in (t[0] - .06, t[2] + .06)]
    for g in (-1, 1): x = g * Bp; s.baie(G, x, .8, 1.4, 1.75, 'enduit', CH * .9, cadre='#8a2f22', prof=.24, battants=2, carreaux=(2, 3), rideau=None, piece=False, gros=.08, petit=.034); f.boite('bois', G, (x, .76, -.02), (1.66, .09, .2), s.bois * 1.1, .02, 'xXyYZ'); s.appentis(G, x, 1.72, y0 - .42, .84, .42, BA, 'bardeaux', .22)
    s.porte(G, 0, .12, 1.1, 2.36, RG * 1.05, -.24, .34, 1, (3, 2)); s.marche(G, 0, 1.7, '#b8a686')
    # atelier : rayons de pots, tour, four qui rougeoie
    s.salle(G, -w / 2 + .3, w / 2 - .3, .1, 2.9, -.34, -2.8, '#d8b88a', '#a88a6a', msol='pierre'); FO = ['jarre', 'cruche', 'vase', 'bol', 'jarre', 'vase']
    for g in (-1, 1):
        x = g * Bp
        for q, y in enumerate((.86, 1.5, 2.0)):
            z = -.5 if q == 0 else -.95; s.etagere(G, x, y, z, 1.5, .34, '#8a5a34'); m = 5 if q == 0 else 6
            for u in range(m): e_ = s.alea.uniform(.62, .9) if q else s.alea.uniform(.85, 1.15); f.pose(FO[(u * 2 + q + (g > 0) * 3) % 6], X(G, T(x + (u - (m - 1) / 2) * 1.36 / m, y, z + s.alea.normal(0, .02)), RY(u), ECH(e_, e_, e_)), s.var(TE[(u * 3 + q * 2 + (g > 0)) % 8], .1))
        s.lampe(G, x, 2.5, -.7, force=1.1)
    f.boite('brique', G, (.1, .85, -2.35), (1.5, 1.5, .8), lin('#b8583a'), .03, 'xXYZ', 6); f.cartes and None; a = arc(-.18, .38, .75, .28, 6); f.facette('lampe', G, np.r_[[[.38, .4], [-.18, .4]], a], -1.93, lin('#ff7a2a') * 1.3, 6, uv=lambda p: np.full((len(p), 2), (Z['blanc'][0] + .01, Z['blanc'][3] + .01)), seul=(0, 1)); s.claveaux(X(G, T(0, 0, -1.94)), 'brique', -.18, .38, .75, .28, .04, .14, 9, '#8a3a24', seul=(0,)); s.lampe(G, .1, 2.4, -1.4)
    # ------------------------------------------------------------ pignon : bois serres, porte de grenier, poulie
    f.niv = s.n0; G = G0; av = .16 * n; Q = X(G, T(0, 0, av)); yy = H + e * .2; tr = [(x - .34, yy, x + .34, yy + 1.0) for x in (-.88, .88)] + [(-.42, H + e * .46, .42, H + e * .46 + 1.15)]; s.pignon(Q, H, e, w, 'enduit', MU, tr, (1.3, .4)); li = lambda x: H + e * (1 - abs(x) / (w / 2)) - .16
    s.P(Q, (-w / 2 + .05, H + .1), (w / 2 - .05, H + .1), .24, .035, 4, True); yc = H + e * .43; l = w / 2 * (1 - .43) - .05; s.P(Q, (-l, yc), (l, yc), .18, .02, 3)
    for t in tr[:2]: x = (t[0] + t[2]) / 2; s.baie(Q, x, yy, .68, 1.0, 'enduit', MU * .9, carreaux=(1, 2), prof=.16, rideau='voile' if x < 0 else None); s.P(Q, (x - .5, yy - .05), (x + .5, yy - .05), .11, .05, 1)
    for x in np.linspace(-w / 2 + .55, w / 2 - .55, 13):
        y1 = min(li(x), yc - .08); (not any(t[0] - .08 < x < t[2] + .08 for t in tr[:2])) and y1 > H + .5 and s.P(Q, (x, H + .2), (x, y1), .14, .002, 1); abs(x) < l - .3 and abs(x) > .5 and s.P(Q, (x, yc + .08), (x, li(x)), .13, .002, 1, seul=(0, 1))
    for g in (-1, 1): s.P(Q, (g * (w / 2 - .1), H + .04), (g * .05, H + e - .1), .2, .02, 3)
    t = tr[2]; f.creux('enduit', Q, *t, 0, .12, MU * .9); M = X(Q, T(0, 0, -.1)); [f.poutre('boispeint', M, (-.42 + (q + .5) * .14, t[1], 0), (-.42 + (q + .5) * .14, t[3], 0), .134, 0, .03, RG * s.alea.uniform(.85, 1.12), .006) for q in range(6)]; [f.poutre('fer', M, (-.4, t[1] + v, 0), (.3, t[1] + v, 0), .05, .03, .042, FER, .004, seul=(0, 1)) for v in (.22, .9)]; [s.P(Q, (g * .5, t[1] - .02), (g * .5, t[3] + .05), .14, .012, 1) for g in (-1, 1)]; s.P(Q, (-.56, t[3] + .06), (.56, t[3] + .06), .13, .03, 1, True); s.P(Q, (-.56, t[1] - .05), (.56, t[1] - .05), .12, .05, 1, True)
    yp = t[3] + .42; zp = .28; f.poutre('bois', Q, (0, yp, -.1), (0, yp, zp + .04), .15, -.08, .08, s.bois, .015, haut=(0, 1, 0), ferme=True, bouts=(False, True)); f.tour_('fer', X(Q, T(-.03, yp - .2, zp - .08), RZ(-math.pi / 2)), [(0, 0), (.1, .0), (.085, .03), (.1, .06), (0, .06)], FER, 12, 8); [f.boite('fer', Q, (u, yp - .13, zp - .08), (.012, .22, .04), FER, .003, 'xXYZ', 6, seul=(0, 1)) for u in (-.045, .045)]
    f.tube('bois', Q, [(0, yp - .2, zp + .02), (0, t[1] + .3, zp + .02)], .011, '#d8c49a', 5, 4, seul=(0, 1)); f.tube('fer', Q, [(0, t[1] + .3, zp + .02), (.05, t[1] + .22, zp + .02), (0, t[1] + .15, zp + .02), (-.05, t[1] + .2, zp + .02)], .012, FER, 5, 4, seul=(0,))
    G = s.face(2); f.facette('enduit', G, [(-w / 2, H), (w / 2, H), (0, H + e)], 0, MU * .95); s.P(G, (-w / 2, H + .1), (w / 2, H + .1), .22, .02, 1); f.niv = s.n0
    # ------------------------------------------------------------ toit de bardeaux, tres pentu
    a = math.atan2(e, w / 2); L = math.hypot(e, w / 2) + .33; za, zb = -d / 2 - .3, d / 2 + av + .36
    for g in (1, -1): M = X(s.F, T(0, H + e + .06, 0), RY(0 if g > 0 else math.pi), RZ(-a)); p, q = (za, zb) if g > 0 else (-zb, -za); ca, lu, _ = s.pan(M, L, p, q, BA, 'bardeaux', rel=.24); zd = [[(u, z) for z in sorted((g * za, -g * d / 2))] for u in (0, L)]; f.nappe('bois', M, [[[u, -.005, z] for u, z in l] for l in zd], np.full((2, 2, 3), (0, -1., 0)), [[[z, u] for u, z in l] for l in zd], s.bois * .3, carte=ca, L=[[lu(u, z) for u, z in l] for l in zd], mini=(0, 0, 0)); s.dessous(M, L, p, q, .5, 10); zc = zb if g > 0 else -zb; f.poutre('bois', M, (0, 0, zc - g * .03), (L, 0, zc - g * .03), .06, -.17, .1, RG * .95, .012, .0, 1, haut=(0, 1, 0), ferme=True, bouts=(False, True)); f.nappe('bois', M, [[[0, -.005, (d / 2 + av) * g], [L, -.005, (d / 2 + av) * g]], [[0, -.005, zc], [L, -.005, zc]]], np.full((2, 2, 3), (0, -1., 0)), [[[0, 0], [L, 0]], [[0, .4], [L, .4]]], s.bois * .8)
    for g in (-1, 1): f.nappe('bois', s.F, [[[g * .14, H + e - .2, za + .01], [g * .14, H + e - .2, zb - .01]], [[g * .14, H + e + .1, za + .01], [g * .14, H + e + .1, zb - .01]]], np.full((2, 2, 3), (g * 1., 0, 0)), [[[0, 0], [zb - za, 0]], [[0, .3], [zb - za, .3]]], BA * .35, carte=ca, L=[[lu(.02, za + .1)] * 2] * 2, seul=(0, 1), mini=(0, 0, 0))   # cale sous chaque planche de faite : ferme le jour entre elle et les bardeaux
    M = s.F; f.poutre('bois', M, (-.09, H + e + .13, za), (-.09, H + e + .13, zb), .24, -.02, .02, BA * .8, .01, haut=(-.6, 1, 0)); f.poutre('bois', M, (.09, H + e + .13, za), (.09, H + e + .13, zb), .24, -.02, .02, BA * .85, .01, haut=(.6, 1, 0))
    s.cheminee('brique', '#c07050', 'pierre', 1, '#d8c49a'); s.enseigne('potence', '#4a2a1c')
