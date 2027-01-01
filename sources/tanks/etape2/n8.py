"""N8, Soupe soupe et Nuit 7 : carrelage rose, escalier de fer creme dans sa cage de grillage, fenetres rondes, deux comptoirs a soupe sous leurs rideaux de toile, cabane de bois. Pieces : outils_neons.py"""
from outils_neons import *
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, creme, turq = s.mur * 1.35, s.cad, s.acc; yh = 2.72; t = w / 3; xs = [-t, 0, t]; R_ = .66
    s.cotes('enduit', s.mur); f.plan('carreaux', G, -w / 2, y0, w / 2, H, 0, mur, dens=12)
    for k in range(n): y = y0 + k * h; f.poutre('carreaux', G, (-w / 2, y + .2, 0), (w / 2, y + .2, 0), .3, -.01, .014, (creme * .9 if k else mur * .55), .004, 0, 3, dens=8); k % 2 and f.poutre('enduit', G, (-w / 2 - .02, y - .06, 0), (w / 2 + .02, y - .06, 0), .16, -.01, .07, creme * .9, .012, 0, 4, dens=7, bouts=(True, True))
    GEN = ['piece', 'store', 'noir', 'rideau', 'piece', 'noir', 'store', 'piece', 'rideau', 'noir', 'piece', 'store', 'noir', 'rideau', 'piece']
    for k in range(n):   # fenetres rondes : cadre epais, croisillon, vie derriere la vitre
        for j, x in enumerate(xs):
            if k == 0 and j == 1: continue   # au-dessus du store : la place de la volee d'escalier
            M = X(G, T(x, y0 + k * h + 1.66, 0)); g = GEN[k * 3 + j]; te, code = TEINTES[int(r() * 5)]; al = (creme, turq * .7, creme)[(k + j) % 3] * .95; s.anneau('laque', M, [(R_ + .1, -.01), (R_ + .1, .06), (R_ + .05, .085), (R_, .08), (R_ - .03, .02)], al, 20, 9, None)
            s.disque('piece', M, R_, np.array([(.9 + .4 * r()) if g != 'noir' else 0., r(), code if g != 'noir' else (0. if r() < .5 else 1.)]), 18, 4, z=.008); s.disque('verre', M, R_, '#ffffff', 16, 4, z=.045)
            if g == 'store': s.disque('rideau_allume', M, R_, lin(te) * .75, zone=s.bl, dens=5, y0=-.2 + .4 * r(), z=.016)
            if g == 'rideau': [s.disque('rideau_allume', X(M, RZ(q * math.pi / 2)), R_, lin(te) * .8, zone=Z['rideau'], dens=5, y0=.15 + .35 * r(), z=.016) for q in (-1, 1)]
            f.poutre('laque', M, (0, -R_, .03), (0, R_, .03), .045, 0, .03, al, .005, dens=5); f.poutre('laque', M, (-R_, .1, .03), (R_, .1, .03), .045, 0, .028, al, .005, dens=5, seul=(0, 1)); f.coulure(G, x - .4, x + .4, y0 + k * h + .95, .8, .8)
            if j == 2 and k in (1, 3): s.plantes(G, x, y0 + k * h + .52, .16, 2, k // 2, '#7a3a2a', .8) if 0 else None
    loin = lambda q: q[0] < 1.5; dx = lambda q: -.12 if q[0] > 1.5 and 6.3 < q[1] < 11.7 else 0.
    s.escalier(turq * .42, 'grille', lin('#16505a') * .8, creme * 1.1); s.clims(loin, dx); s.marquises([turq * .7, creme, lin('#ff6fa0')], .12, dx, lambda q: .74 if dx(q) else 1.); s.fils(G, 1.62, 4.6, H - .3, 7.9); s.descente(G, w / 2 - .06, 1.68, H + .1, mur * .5, .035, .05)
    # ------------------------------------------------------------ rez-de-chaussee : deux comptoirs a soupe
    NO = [(-w / 2 + .3, -.18, 0), (.18, w / 2 - .3, 1)]; f.plan('carreaux', G, -w / 2, 0, w / 2, y0, 0, creme * .8, [(a, .02, e, yh) for a, e, _ in NO], dens=13)
    for a, e, q in NO:
        m, la = (a + e) / 2, e - a; co = (lin('#c8321e'), lin('#24509a'))[q]; s.salle(a, e, yh, 2., lin('#7a4a34'), (lin('#f0c890'), lin('#a8d0d8'))[q] * .8, '#f2e4c8', lampes=2, te=('#ffd898', '#fff0d0')[q], zf=0.)
        s.b('bois', G, m, .5, -.72, la, .96, .12, co * .6, .012, 'YZ', 9); [f.poutre('bois', G, (a + la * v / 7, .05, -.66), (a + la * v / 7, .96, -.66), .03, 0, .015, co * .35, .004, dens=5, seul=(0,)) for v in range(1, 7)]; s.b('bois', G, m, 1.02, -.68, la, .07, .46, '#e2a25a', .018, 'yYZ', 11)
        for v in range(3): x = a + .5 + v * (la - 1.) / 2; f.pose('tabouret', X(G, T(x, .03, -.26 if 0 else -.3), ECH(.9, .95, .9)), (turq * .7, lin('#ffb43c'))[q]); f.tour_('tole', X(G, T(x, 1.055, -.62)), [(.06, 0), (.12, .08), (.113, .08), (.1, .05), (0, .05)], co if v % 2 else lin('#f4efe4'), 10, 8, seul=(0, 1)); [f.tube('bois', G, [(x - .1, 1.15 - .005, -.66 + o), (x + .13, 1.155, -.6 + o)], .006, '#8a3a1c', 4, 3, seul=(0,)) for o in (0, .025)]
        s.b('zinc', G, m, .5, -1.7, la - .2, .96, .5, ZINC, .01, 'YZ', 6); [(f.tour_('zinc', X(G, T(m + v * .48, .98, -1.7)), [(.2, 0), (.21, .36), (.19, .36), (.18, .31), (0, .31)], ZINC, 12, 8, seul=(0, 1)), f.tour_('divers' if 0 else 'caissonb', X(G, T(m + v * .48, 1.3, -1.7)), [(.17, 0), (0, .01)], '#ffb45a', 10, 6, seul=(0, 1))) for v in (-1, 1)]; s.b('zinc', G, m, 2.3, -1.65, la - .3, .36, .6, lin(ZINC) * .9, .02, 'xXyZ', 6)
        [s.face('vignette', G, m + v * .7 - .2, 1.42, m + v * .7 + .2, 2.02, -1.985, Z['carte_soupe'], '#ffffff', 9) for v in (-1, 1)]; s.rangee(G, m - .4, m + .4, 1.72, -1.9, 1.1, .9, ('bouteille', 'canette')); s.b('bois', G, m, 1.7, -1.9, .9, .035, .18, '#8a4a2c', dens=5)
        z_ = Z[f'noren{q}']; nb = 4   # rideau de toile en quatre bandes, sur sa barre
        for v in range(nb): x0, x1 = a + .05 + (la - .1) * v / nb + .012, a + .05 + (la - .1) * (v + 1) / nb - .012; U = np.linspace(0, 1, 5); P = np.array([[[x0 + (x1 - x0) * u, yy, -.05 + .03 * math.sin(u * 5 + v * 2) * (yh - yy) + .02 * (yh - yy)] for u in U] for yy in (1.95, 2.3, yh - .06)]); g = np.array([[[z_[0] + (z_[2] - z_[0]) * (v + u) / nb, z_[1] + (z_[3] - z_[1]) * c] for u in U] for c in (0, .5, 1)]); f.nappe('vignette', G, P, np.full(P.shape, (0, 0, 1.)), g, '#ffffff', 11, lod=(None, ([0, 2], [0, 2, 4], None), ([0, 2], [0, 4], None)))
        f.tube('bois', G, [(a, yh - .06, -.06), (e, yh - .06, -.06)], .022, '#7a3a20', 6, 5)
        for A_, E_ in (((a + .04, 0, 0), (a + .04, yh, 0)), ((e - .04, yh, 0), (e - .04, 0, 0)), ((a, yh - .0, 0), (e, yh - .0, 0))): f.poutre('bois', G, A_, E_, .1, -.1, .018, co * .7, .012, dens=9)
    f.pose('lampion', X(G, T(0, 2.05, .0), ECH(.42, .5, .42)), lin('#ff4a2c')) if 0 else None; s.store(G, w, [creme, lin('#f2f2ea'), turq * .7], 13, True)
    # ------------------------------------------------------------ enseignes et toit
    s.bandeau(dict(s.E['SOUPE SOUPE'], u=1.2), dy=.12, l=3.4, h=.58, z=.09); s.drapeau(s.E['NUIT 7'], 1.1, du=.1, tirant=False)
    s.toit('carreaux', mur); s.machines(lambda x, z: z > 1.9 and x > -1.6); s.antennes(); s.serre(lin('#f2efe6') * .9); s.fin()
