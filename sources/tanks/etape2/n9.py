"""N9, Modulo et video club : modules carres a coins ronds de trois tailles, en quinconce, allumes et eteints en damier, tole orange nervuree, grande horloge, video club tapisse d'affiches, televiseur geant sur le toit a la place de la citerne. Pieces : outils_neons.py"""
from outils_neons import *
def televiseur(s, Z, bleu, brun):   # enseigne de toit du video club : un vieux televiseur de 2 m sur ses quatre pieds, dans l'emprise de la citerne de la maquette
    f, F, H = s.f, s.F, s.H; z, y = s.d / 2 - 2, H + .06; y1 = H + .9; cr = lin('#f2e4c8') * .95; l, ha, p = 1.96, 1.8, .98
    for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1)): f.poutre('bois', F, (a * .9, y, z + e * .9), (a * .7, y1, z + e * .7), .13, -.06, .06, '#8a5230', .01, haut=(a, 0, e), dens=5)
    Q = X(F, T(0, y1 + ha / 2, z - p)); s.coque(Q, l, ha, 2 * p, .2, lin('#d8402c') * .9, mat='laque', bord=.06); s.face('laque', X(Q, RY(math.pi)), -l / 2 + .1, -ha / 2 + .1, l / 2 - .1, ha / 2 - .1, 0, None, brun * .6, 3)
    M = X(Q, T(0, 0, 2 * p)); s.b('laque', M, -.24, .0, .02, 1.3, 1.34, .05, cr, .02, 'xXyYZ', 9, None); s.face('caissonb', M, -.8, -.5, .32, .5, .05, Z['jeu2'], '#ffffff', 12)
    for q, v in enumerate((.5, .14)): s.disque('zinc', X(M, T(.68, v, .03)), .13, lin(ZINC), 14, 9, rond=True); s.anneau('plastique', X(M, T(.68, v, .03)), [(.1, 0), (.09, .07), (0, .07)], NOIR, 10, 8, (0, 1)); s.b('zinc', X(M, T(.68, v, .1), RZ(.6 - q * 1.4)), 0, .03, .005, .025, .11, .015, '#fff2dc', .003, 'xXyYZ', 6, (0,))
    for v in range(5): s.b('plastique', M, .68, -.2 - v * .1, .012, .34, .035, .03, NOIR, .004, 'yYZ', 7, (0, 1))
    f.tour_('plastique', X(F, T(0, y1 + ha, z)), [(.42, 0), (.38, .12), (.2, .3), (0, .36)], NOIR, 12, 6, seul=None)
    for sg in (-1, 1): f.tube('zinc', F, [(sg * .08, y1 + ha + .28, z), (sg * .55, y1 + ha + .64, z)], .022, ZINC, 5, 4, seul=None)
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, sable, bleu = s.mur * 1.1, s.cad, s.acc; brun = s.toi * 1.5; yh = 2.56
    s.cotes('tole', s.mur); m = 2 * round(w / .2); xs = np.linspace(-w / 2, w / 2, m + 1); P = np.array([[[x, y, .0 + .014 * (1 if i % 2 else -1)] for i, x in enumerate(xs)] for y in np.linspace(y0, H, n + 1)]); f.nappe('tole', G, P, np.array([[[(.5 if i % 2 else -.5) * 0, 0, 1.] for i in range(m + 1)]] * (n + 1)), P[..., :2], np.array([[mur * (1.1 if i % 2 else .6) for i in range(m + 1)]] * (n + 1)), 8, lod=(None, ([0, n], [0, m], None), ([0, n], [0, m], None)))
    s.bandeaux('tole', brun)
    # l'enseigne verticale passe devant x = 2,0 a 2,4 aux rangs 2 et 3 : les fenetres y sont poussees a gauche, le bout du module reste plein
    # modules prefabriques de tailles differentes, decales d'un rang a l'autre : (x, rang, largeur, avance, teinte, fenetres) ; fenetre : (dx, dy, largeur, hauteur, genre, lueur). Un module double tient toute la facade
    TE = (mur, sable * .85, mur * .62, lin('#e8a24a') * .8); L_, N_, D_ = 3.27, 1.52, 4.93; xl = (D_ - L_) / 2; xn = (D_ - N_) / 2
    MODS = [(1.3, 0, 2.33, .73, 1, [(0, 0, 1.75, .98, 'piece', 0)]), (0, 1, D_, .8, 0, [(-.55, 0, 3.0, 1.3, 'rideau', 3), (1.78, 0, .72, .72, 'noir', 0)]),
            (-xl, 2, L_, .7, 2, [(-.55, 0, 1.56, 1.56, 'salon', 1), (.98, .32, .7, .7, 'piece', 2)]), (xn, 2, N_, .83, 1, [(-.28, 0, .7, 1.66, 'noir', 0)]),
            (-xn, 3, N_, .7, 0, [(0, .47, .8, .7, 'piece', 2), (0, -.47, .8, .7, 'noir', 0)]), (xl, 3, L_, .83, 3, [(-.38, 0, 2.15, 1.16, 'rideau', 1)]),
            (0, 4, D_, .7, 2, [(-1.45, 0, 1.5, 1.5, 'noir', 0), (.15, 0, .7, 1.5, 'store', 4), (1.5, 0, 1.3, 1.3, 'fete', 1)]),
            (-xl, 5, L_, .83, 1, [(.1, 0, 2.3, 1.1, 'bureau', 2)]), (xn, 5, N_, .7, 0, [(0, .47, .8, .7, 'noir', 0), (0, -.47, .8, .7, 'rideau', 1)]),
            (-xn, 6, N_, .83, 2, [(0, 0, .98, 1.66, 'rideau', 0)]), (xl, 6, L_, .7, 0, [(.6, 0, 1.56, 1.56, 'piece', 3), (-.95, -.3, .7, .7, 'noir', 0)])]
    Q = X(G, T(-1.3, y0 + 1.6, 0)); s.coque(Q, 2.33, 2.13, .73, .5, mur, bord=.07)   # la grande horloge de la rue prend la place d'une fenetre
    s.anneau('laque', X(Q, T(0, 0, .73)), [(.94, -.01), (.94, .08), (.88, .11), (.84, .1), (.82, .05)], brun * 1.2, 24, 9, None); s.disque('caissonb', X(Q, T(0, 0, .775)), .84, '#ffffff', 24, 11, Z['horloge'])
    for a, l_, e in ((-.9, .42, .05), (.62, .62, .035)): f.poutre('laque', X(Q, T(0, 0, .79), RZ(-a)), (0, -.1, 0), (0, l_, 0), e, 0, .02, NOIR, .004, dens=8, seul=(0, 1))
    f.tour_('laque', X(Q, T(0, 0, .79), RX(math.pi / 2)), [(.06, 0), (.05, .035), (0, .04)], '#e03a2a', 10, 8, seul=(0, 1)); nf = 0
    def boucle(a, b_, ra): c = contour_rond(a, b_, ra, 4); return np.r_[c, c[:1]]
    for x, k, l, av, tt, fe in MODS:
        av = (.84 if av > .78 else .76) if k < 4 else (.94 if av > .78 else .74)
        bas = k == 0; ha = 2.33 - .2 * bas; yc = y0 + k * h + 1.5 + .1 * bas; Q = X(G, T(x, yc, 0)); col = TE[tt] * s.q.uniform(.94, 1.06); s.coque(Q, l, ha, av, .42, col, bord=.07); co = boucle(l + .03, ha + .03, .435)
        for z in (.12, .42): f.nappe('tole', Q, [np.c_[co, np.full(len(co), z + e)] for e in (-.02, .02)], [np.c_[co / 1.2, np.zeros(len(co))]] * 2, np.array([np.c_[np.arange(len(co)) * .3, np.full(len(co), e)] for e in (0, .04)]), brun, 5, seul=(0, 1), lod=(None, ([0, 1], [0, 4, 5, 9, 10, 14, 15, 19, 20], None), None))
        for dx, dy, a, b_, g, ti in fe:
            nf += 1; pt = a * b_ < .7; ra = min(.42, .3 * min(a, b_)); M = X(Q, T(dx, dy, av)); te, code = TEINTES[ti]; al = g != 'noir'; c_ = (sable * .95, brun * 1.1, lin('#f2efe6') * .9)[(tt + 2) % 3 if tt != 1 else 1]; lo, hi = a / 2 - .09, b_ / 2 - .09
            for cc, e0, e1, z0, z1, mt in ((c_, .1, 0, 0, .1, 'laque'), (lin(NOIR), 0, -.06, .05, .04, 'plastique')):   # cadre a coins ronds, joint noir
                A_, B_ = boucle(a + 2 * e0, b_ + 2 * e0, ra + e0), boucle(a + 2 * e1, b_ + 2 * e1, ra + e1 * .6); nn = np.c_[A_ / np.linalg.norm(A_, axis=1)[:, None], np.zeros(len(A_))]; f.nappe(mt, M, np.array([np.c_[A_, np.full(len(A_), z0 - .01)], np.c_[A_ * .985, np.full(len(A_), z1)], np.c_[B_, np.full(len(A_), z1)], np.c_[B_ * .985, np.full(len(A_), z1 - .07)]]), np.array([nn + [0, 0, .1], nn * .5 + [0, 0, 1], -nn * .5 + [0, 0, 1], -nn + [0, 0, .1]]), np.array([np.c_[np.arange(len(A_)) * .35, np.full(len(A_), v)] for v in (0, .1, .2, .27)]), cc, 8, lod=(None, ([0, 1, 2], [0, 2, 4, 5, 7, 9, 10, 12, 14, 15, 17, 19, 20], None), ([1, 2], [0, 4, 5, 9, 10, 14, 15, 19, 20], None)), seul=(None if not pt else (0, 1)) if mt == 'laque' else (0,))
            cz = boucle(a - .07, b_ - .07, ra); M = X(M, T(0, 0, .055)); co_ = np.array([(.9 + .4 * r()) if al else 0., r(), code if al else (0. if r() < .5 else 1.)]); f.nappe('piece', M, np.array([np.c_[cz * q, np.full(len(cz), .004)] for q in (.02, 1)]), np.full((2, len(cz), 3), (0, 0, 1.)), np.array([cz * q + [0, b_ / 2] for q in (.02, 1)]), co_, 4, lod=(None, (None, [0, 2, 4, 5, 7, 9, 10, 12, 14, 15, 17, 19, 20], None), (None, [0, 5, 10, 15, 20] if pt else [0, 4, 5, 9, 10, 14, 15, 19, 20], None)), mini=(0, 0, 0)); s.vitre(M, -lo, lo, -hi, hi, .03)
            if g == 'store': yb = -.1; s.face('rideau_allume', M, -lo, yb, lo, hi, .012, s.bl, lin(te) * .75, 5)
            if g == 'rideau': p_ = .3 + .16 * (nf % 3); [s.face('rideau_allume', M, -lo if q < 0 else lo - e, -hi, -lo + e if q < 0 else lo, hi, .012, Z['rideau'], lin(te) * .85, 5) for q, e in ((-1, 2 * lo * p_ * .7), (1, 2 * lo * (.62 - p_)))]
            if g in ('salon', 'bureau'): s.plantes(M, 0 if g == 'salon' else -lo * .35, -hi, .03, 2, nf, '#f2efe6', .62)   # modules habites : jardiniere, et ce que l'on voit derriere
            if g == 'salon': f.pose('lampionnet', X(M, T(-.36, .36, .03), ECH(.5, .5, .25)), '#ffb45a')
            if g in ('salon', 'bureau'): s.face('caissonb', M, lo - .6, -hi + .1, lo - .12, -hi + .44, .014, Z['jeu1' if g == 'salon' else 'jeu0'], '#ffffff', 6, (0, 1))
            if g == 'fete': [s.face('caissonb', M, a_, .2 + e, a_ + .1, .3 + e, .02, s.un, cc, 6, (0, 1)) for a_, e, cc in ((-.48, .12, '#ff4f9a'), (-.24, .05, '#8ff2ea'), (0, .03, '#ffe14a'), (.2, .05, '#ff4f9a'), (.4, .12, '#8ff2ea'))]
            if a > 1.2: [f.poutre('laque', M, (v, -b_ / 2, .03), (v, b_ / 2, .03), .04, 0, .025, c_, .004, dens=5, seul=(0, 1)) for v in ((0,) if a < 1.8 else (-a / 6, a / 6))]
        s.boulons(Q, [(a * (l / 2 - .2), e * (ha / 2 - .17), av) for a in (-1, 1) for e in (-1, 1)], ZINC, 2.); f.coulure(X(Q, T(0, 0, av)), -.6, .6, -.8, .7, .9)
        for a in (-1, 1): f.poutre('fer', G, (x + a * (l / 2 - .4), yc - ha / 2 - .22, .02), (x + a * (l / 2 - .4), yc - ha / 2 + .03, .5), .07, -.03, .03, '#4a3430', .006, haut=(1, 0, 0), dens=4) if not bas else None
    # ------------------------------------------------------------ rez-de-chaussee : video club
    xa, xb, xc = -w / 2 + .28, w / 2 - 1.45, w / 2 - .32; f.plan('tole', G, -w / 2, 0, w / 2, y0, 0, brun, [(xa, .5, xb, yh), (xb + .18, .02, xc, yh)], dens=12); la = xb - xa; me = (xa + xb) / 2
    s.salle(xa, xb, yh, 1.5, lin('#3a5a7a'), lin('#2a6a8a') * .8, '#e6f0f4', lampes=3, te='#e8f6ff', zsol=.5, force=1.25); [s.face('vignette', G, xa + la * i / 2, .55, xa + la * (i + 1) / 2, 2.35, -1.3, Z['cassettes'], '#ffffff', 9) for i in range(2)]
    for i, x in enumerate((xa + .4, me + .42)): s.face('vignette', G, x - .3, .66, x + .3, 1.5, -.2, Z[f'film{i * 2 + 1}'], '#ffffff', 13); s.b('laque', G, x, 1.08, -.22, .66, .9, .02, NOIR, .004, 'xXyYZ', 8, (0, 1))
    K = X(G, T(me - .36, .0, -.3))   # une cassette geante dans la vitrine, et le comptoir des retours
    s.b('laque', K, 0, .62, -.1, .95, .22, .4, lin('#f2efe6') * .9, .01, 'xXYZ', 8); K = X(K, T(0, 1.02, 0), RX(-.12)); s.b('plastique', K, 0, 0, 0, .92, .54, .12, '#2a2630', .02, 'xXyYZ', 9, (0, 1, 2)); s.face('laque', K, -.4, .1, .4, .22, .064, None, '#ff5a3c', 9); s.face('laque', K, -.3, -.17, .3, .06, .064, None, '#d8f0ff', 9); [s.disque('laque', X(K, T(sg * .17, -.055, .068)), .085, '#ffffff', 12, 9, None, (0, 1)) for sg in (-1, 1)]
    s.b('laque', G, xb - .42, .75, -.75, .7, .5, .5, bleu * .7, .02, 'xXYZ', 8); s.b('plastique', G, xb - .5, 1.13, -.75, .34, .26, .3, CREME, .03, 'xXyYZ', 7, (0, 1)); s.face('caissonb', G, xb - .64, 1.03, xb - .36, 1.23, -.595, Z['jeu0'], '#ffffff', 9, (0, 1))
    for q in range(2): x = me + (q - .5) * 1.1; f.boite('plastique', G, (x, 2.14, -.5), (.56, .46, .4), NOIR, .03, 'xXyYZ', 7); s.face('caissonb', G, x - .22, 1.97, x + .22, 2.31, -.297, Z[f'jeu{q + 2}'], '#ffffff', 10); f.tube('zinc', G, [(x, 2.36, -.5), (x, yh, -.5)], .02, ZINC, 5, 4, seul=(0, 1))
    s.montants(G, xa, xb, .5, yh, -.1, bleu * .5, 'laque', .07, .09); f.poutre('laque', G, (me, .5, -.1), (me, yh, -.1), .05, 0, .08, bleu * .5, .008, dens=6); s.vitre(G, xa + .06, xb - .06, .56, yh - .06, -.05)
    x0 = xb + .18; f.creux('tole', G, x0, .02, xc, yh, 0, .14, brun * .8, 7); s.salle(x0, xc, yh, 1.4, lin('#3a5a7a'), lin('#2a6a8a') * .8, '#e6f0f4', lampes=1, te='#d8f0ff'); s.porte(G, x0, xc, yh, -.13, bleu * .5); s.face('vignette', G, x0 + .05, .5, xc - .05, 1.9, -1.5, Z['cassettes'], '#ffffff', 7)
    s.b('laque', G, -w / 2 + .14, 1.5, .0, .2, .3, .05, bleu * .4, .01, dens=7, seul=(0, 1)); s.store(G, w, [lin('#1c2c52')], 4, False)   # auvent uni, bord en pellicule de film : perforations claires, ampoules dessous
    on = lambda x: .035 * math.sin(x * 2.9 + s.w) + .02 * math.sin(x * 7.1); yv = y0 - .98
    for q in range(17): x = -w / 2 + .18 + q * (w - .36) / 16; s.face('laque', G, x - .065, yv - .175, x + .065, yv - .085, 1.13 + on(x) * .5, None, '#fff2dc', 7)
    s.bandeau(s.E['VIDÉO CLUB'], dy=-.14, h=.66, z=.05, col_cadre=bleu * .6); s.drapeau(s.E['MODULO'], 1.4, 1.15, bras=(2.8, -.2, -3.2), tirant=False)
    s.descente(G, -w / 2 + .07, 4.2, H + .1, brun * .7, .045)
    s.toit('tole', mur * .9); s.machines(lambda x, z: z > 1.); s.b('tole', s.F, 1.63, H + .46, 1.9, 1.1, .8, .8, s.var('#c9c2b4', .1), .02, 'xXYZz', 3, (0, 1)); s.antennes(); televiseur(s, Z, bleu, brun); s.fin()
