"""N2, Orbito et Capsule 24h : douze capsules rondes a hublot, mur de plaques turquoise boulonnees, casiers automatiques au rez-de-chaussee, citerne rose. Pieces : outils_neons.py"""
from outils_neons import *
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, cad, rose = s.mur * 1.25, s.cad, s.acc; yh = 2.56
    s.cotes('tole', s.mur)
    # ------------------------------------------------------------ mur de plaques, joints et boulons
    for k in range(n):
        y = y0 + k * h; f.plan('tole', G, -w / 2, y, w / 2, y + h, 0, mur * s.q.uniform(.92, 1.06), duv=(k * 1.3, k * .7), dens=8)
        for x in (-w / 2 + .05, 0, w / 2 - .05): f.poutre('tole', G, (x, y + .03, 0), (x, y + h - .03, 0), .1, -.01, .022, cad * .55, .006, dens=6)
        f.poutre('tole', G, (-w / 2, y + .02, 0), (w / 2, y + .02, 0), .1, -.01, .024, cad * .55, .006, dens=6); s.boulons(G, [(x, y + .02, .024) for x in np.linspace(-w / 2 + .3, w / 2 - .3, 9)] + [(sg * (w / 2 - .05), y + v, .022) for sg in (-1, 1) for v in (.6, 1.5, 2.4)], ZINC, 1.3)
    s.bandeaux('tole', cad * .8)
    # ------------------------------------------------------------ capsules : coque a coins ronds, ceinture boulonnee, hublot, joint noir, vie derriere la vitre
    GENRES = ['store', 'piece', 'rideau', 'noir', 'noir', 'piece', 'noir', 'store', 'piece', 'rideau', 'store', 'piece']
    for i, (x, yc, al) in enumerate(s.M['capsules']):
        bas = i < 2; l = ha = 2.43; yc = yc + (.1 if bas else 0); ha = ha - (.2 if bas else 0); Q = X(G, T(x, yc, 0)); col = mur * s.q.uniform(.88, 1.12) * ([1, 1, 1] if i % 5 else [1.15, .95, .9]); g = GENRES[i] if al else 'noir'; R_ = .86
        s.coque(Q, l, ha, .73, .42, col, bord=.13); co = contour_rond(l + .03, ha + .03, .435, 4); co = np.r_[co, co[:1]]
        for z in (.2, .5): f.nappe('tole', Q, [np.c_[co, np.full(len(co), z + e)] for e in (-.035, .035)], [np.c_[co / 1.2, np.zeros(len(co))]] * 2, np.array([np.c_[np.arange(len(co)) * .3, np.full(len(co), e)] for e in (0, .07)]), cad * .62, 5, seul=(0, 1), lod=(None, ([0, 1], [0, 4, 5, 9, 10, 14, 15, 19, 20], None), None))
        s.anneau('tole', X(Q, T(0, 0, .73)), [(R_, -.01), (R_, .07), (R_ - .03, .1), (R_ - .13, .1), (R_ - .17, .05), (R_ - .18, .0)], cad * .95, 20, 8, None); s.anneau('plastique', X(Q, T(0, 0, .74)), [(R_ - .17, .0), (R_ - .17, .035), (R_ - .2, .035), (R_ - .2, .0)], NOIR, 18, 5, (0,))
        s.boulons(Q, [(math.sin(a) * (R_ - .08), math.cos(a) * (R_ - .08), .83) for a in np.linspace(0, 6.283, 13)[:-1]], ZINC, 1.35)
        te, code = TEINTES[int(r() * 5)]; M = X(Q, T(0, 0, .785)); s.disque('verre', M, R_ - .18, '#ffffff', 16, 4, z=.03); s.disque('piece', M, R_ - .18, np.array([(.9 + .4 * r()) if g != 'noir' else 0., r(), code if g != 'noir' else (0. if r() < .5 else 1.)]), 18, 4, z=.004)
        if g == 'store': s.disque('rideau_allume', M, R_ - .18, lin(te) * .75, zone=[s.bl[0], s.bl[1], s.bl[2], s.bl[3]], dens=5, y0=-.15 + .3 * r(), z=.012); 
        if g == 'rideau': s.disque('rideau_allume', X(M, RZ(math.pi / 2)), R_ - .18, lin(te) * .8, zone=Z['rideau'], dens=5, y0=.1 + .3 * r(), z=.012); s.disque('rideau_allume', X(M, RZ(-math.pi / 2)), R_ - .18, lin(te) * .8, zone=Z['rideau'], dens=5, y0=.35 + .3 * r(), z=.012)
        if g in ('piece', 'rideau') and not bas: [f.pose(('bouteille', 'paquet', 'canette')[j % 3], X(M, T(-.3 + j * .17, -.6, .016), ECH(1.1, 1.1, .2)), '#ffffff', s.emb(int(r() * 12))) for j in range(3)]
        # grille d'air, voyant, numero, evacuation d'eau
        sg = 1 if x > 0 else -1; s.b('plastique', Q, sg * -.93, -ha / 2 + .2, .735, .3, .13, .03, NOIR, .005, dens=6, seul=(0, 1)); [s.b('zinc', Q, sg * -.93, -ha / 2 + .16 + v * .04, .755, .26, .012, .014, ZINC, .003, 'yYZ', 5, (0,)) for v in range(3)]; s.face('caissonb', Q, .78, ha / 2 - .25, .9, ha / 2 - .19, .735, s.un, lin('#ff4f6a' if g == 'noir' else '#5cff8a'), 8, (0, 1))
        f.tube('plastique', Q, [(sg * -1.13, -ha / 2 + .25, .6), (sg * -1.25, -ha / 2 + .1, .45), (sg * -1.27, -ha / 2 - .15, .12), (sg * -1.27, -ha / 2 - .45, .05)], .028, '#d8dce0', 5, 4, seul=(0, 1)) if not bas else None
        f.coulure(X(Q, T(0, 0, .73)), -.6, .6, -R_ + .05, .9, .9); f.coulure(X(Q, T(0, 0, .73)), -1., 1., ha / 2 - .15, .5, .5)
        for sg in (-1, 1): f.poutre('fer', G, (x + sg * .8, yc - ha / 2 - .22, .02), (x + sg * .8, yc - ha / 2 + .03, .5), .07, -.03, .03, '#3c4650', .006, haut=(1, 0, 0), dens=4) if not bas else None
    # ------------------------------------------------------------ rez-de-chaussee : casiers automatiques dans une niche claire, borne, porte du hall
    xa, xm, xb = -w / 2 + .32, 1.02, w / 2 - .3; f.plan('tole', G, -w / 2, 0, w / 2, y0, 0, mur * .9, [(xa, .22, xm - .1, yh), (xm + .1, .02, xb, yh)], duv=(.4, .2), dens=12); f.creux('tole', G, xa, .22, xm - .1, yh, 0, .3, lin('#e9f4f2') * .8, 10); f.creux('tole', G, xm + .1, .02, xb, yh, 0, .2, cad * .5, 8)
    lc = xm - .1 - xa; z_ = Z['casiers']; nx, ny = 8, 5; cw, ch = lc / nx, (yh - .22 - .18) / ny
    for k in range(2): u = (z_[2] - z_[0]) * .8; s.face('caissonb', G, xa + lc * k / 2, .22 + .06, xa + lc * (k + 1) / 2, .28 + ch * 4, -.24, [z_[0] + (k % 2) * (z_[2] - z_[0]) * .2, z_[1], z_[0] + (k % 2) * (z_[2] - z_[0]) * .2 + u, z_[3]], '#ffffff', 10)
    for i in range(nx + 1): s.b('zinc', G, xa + .012 + (lc - .024) * i / nx, .28 + ch * 2, -.225, .024, ch * 4, .03, '#c8d4d6', .004, 'xXZ', 7, (0,))
    for j in range(5): s.b('zinc', G, (xa + xm - .1) / 2, .28 + ch * j, -.222, lc, .024, .034, '#c8d4d6', .004, 'yYZ', 7, (0, 1))
    for i in range(nx):   # poignees ; deux portes ouvertes
        for j in range(4):
            x, y = xa + (i + .5) * cw, .28 + (j + .5) * ch
            if (i, j) in ((2, 1), (6, 2)): s.b('tole', X(G, T(x - cw / 2 + .02, y, -.2), RY(-.7)), cw / 2 - .02, 0, 0, cw - .05, ch - .05, .02, rose if i == 2 else cad * .8, .005, 'xXyYZz', 8, (0, 1)); s.face('plastique', G, x - cw / 2 + .02, y - ch / 2 + .02, x + cw / 2 - .02, y + ch / 2 - .02, -.232, None, '#141a20', 5, (0, 1))
            else: s.b('zinc', G, x + cw * .27, y, -.215, .02, .09, .03, ZINC, .004, 'xXyYZ', 5, (0,))
    yb = .28 + ch * 4; s.face('caissonb', G, xa, yb + .02, xm - .1, yh - .02, -.2, s.un, lin('#eafff8') * .85, 8); s.b('tole', G, (xa + xm - .1) / 2, .25, -.15, lc, .06, .3, cad * .7, .01, 'YZ', 8, (0, 1)); s.face('caissonb', G, xa + .05, 1.28, xa + .05 + cw * 1.62, 1.28 + cw * 1.5, -.19, Z['borne'], '#ffffff', 10); s.b('laque', G, xa + .05 + cw * .81, 1.28 + cw * .75, -.2, cw * 1.74, cw * 1.62, .016, NOIR, .004, 'xXyYZ', 8, (0, 1))
    # hall de l'hotel a capsules
    x0, x1 = xm + .1, xb; s.salle(x0, x1, yh, 1.6, lin('#d8f0ec') * .8, lin('#f4c8de') * .8, '#f6f0ea', lampes=1, te='#ffc0e0'); s.porte(G, x0, x1, yh, -.16, cad * .7); s.b('laque', G, (x0 + x1) / 2, .55, -1.35, x1 - x0 - .2, 1.05, .35, rose, .03, dens=6); s.disque('caissonb', X(G, T((x0 + x1) / 2, 1.85, -1.69)), .26, '#ffffff', 16, 8, Z['horloge'], (0, 1))
    for sg, x in ((1, -w / 2 + .15), (1, w / 2 - .15), (1, xm)): s.b('tole', G, x, yh / 2, -.032, .2 if x == xm else .24, yh, .1, cad * .6, .02, 'xXZ', 8); s.boulons(G, [(x, v, .018) for v in (.3, 1., 1.7, 2.4)], ZINC, 1.4)
    f.poutre('carreaux', G, (-w / 2, .1, 0), (xm + .1, .1, 0), .2, -.02, .018, s.toi * 1.6, .01, dens=12, seul=(0, 1)); s.b('tole', G, w / 2 - .15, 1.35, .04, .17, .26, .05, '#d8dce0', .01, dens=8, seul=(0, 1)); s.face('caissonb', G, w / 2 - .21, 1.36, w / 2 - .09, 1.45, .067, s.un, '#22e6d4', 10, (0, 1))
    s.store(G, w, [cad * .55, lin(CREME)], 11, False)
    # ------------------------------------------------------------ enseignes, tuyaux, toit
    s.bandeau(s.E['CAPSULE 24H'], dy=-.14, h=.66, z=.05, col_cadre=cad * .7); s.drapeau(s.E['ORBITO'], 1.36, 1.1, bras=(2.78, -.22, -3.0), tirant=False, du=.0)
    s.descente(G, -.06, 4.2, H + .1, cad * .5, .05); s.descente(G, .07, 4.2, H + .1, mur * .6, .04, .07)
    s.toit('tole', mur * .95); s.machines(lambda x, z: z > 0); s.antennes(); s.citerne('cuve', rose * [1, .95, 1], rose * .55, rose * .5); s.fin()
