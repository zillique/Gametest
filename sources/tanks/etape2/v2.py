"""V2, auberge « Au Coq Vert » : pignon de brique a marches, arcs de brique, petits carreaux, ancres de fer, deux portes. construit(forge, immeuble, zones des images, enseigne)"""
import math, numpy as np
from maisons import *
def construit(f, b, Z, enseigne=None):
    declare(Z, 'flacon', 'chope', 'tonneau', 'pot_fleur'); s = Maison(f, b, Z, enseigne, 1.); w, d, h, y0, n, H, e, r = s.w, s.d, s.h, s.y0, s.n, s.H, s.e, s.r
    BR, BF, PC = lin('#b05a42') * [.95, 1.06, 1.08], lin('#a2503c') * .72, lin('#e2cba0') * .95; CH = lin('#7a4a2a')
    def etage(G, k, xs, l, cote, lw, wh):   # un etage de brique : trous, arcs, fenetres
        y = y0 + k * h; ya = y + h * .3; y1 = ya + wh; front = cote == 0; fl = .15
        f.plan('brique', G, -l / 2, y, l / 2, y + h, 0, BR, [(x - lw / 2, ya, x + lw / 2, y1) for x in xs], duv=(cote * 1.7, 0))
        for j, x in enumerate(xs):
            s.baie(G, x, ya, lw, wh, 'brique', BR * .9, cadre='#f1dcae', prof=.2 if front else .14, carreaux=(2, 4) if front else (1, 3), rideau=['voile', 'brise', None, 'voile'][(j + k * 2 + cote) % 4], allume=(cote, k, j) in ((0, 1, 2), (3, 2, 0)), petit=.024)
            s.cintre(G, 'brique', x - lw / 2, x + lw / 2, y1 - fl, y1, .2, BR, duv=(cote * 1.7, 0))
            if front: s.claveaux(G, 'brique', x - lw / 2, x + lw / 2, y1 - fl, fl, .03, .25, 9 if front else 7, BR * .62, PC * 1.05, alt=PC, seul=(0, 1) if front else (0,), ouv=.004)
            f.boite('pierre', G, (x, ya - .055, .045), (lw + .24, .11, .2), PC, .02, 'xXyYZ', seul=None if front else (0, 1))
    B = w / 3; lw, wh = B * .36, h * .5; xs = [-w / 2 + (j + .5) * B for j in range(3)]
    G = s.face(0)
    for k in range(n):
        etage(G, k, xs, w, 0, lw, wh); y = y0 + k * h
        f.poutre('pierre', G, (-w / 2 - .05, y + .06, 0), (w / 2 + .05, y + .06, 0), .16, -.02, .07, PC * .98, .03, bouts=(True, True)); f.coulure(G, -w / 2, w / 2, y - .02, .8, .5)
        for j in range(18): f.boite('brique', G, (-w / 2 + (j + .5) * w / 18, y - .075, .02), (w / 36, .1, .07), BR * s.alea.uniform(.85, 1.2), 0, 'yZ', 6, seul=(0,))   # dents de scie sous le bandeau
        f.boite('brique', G, (0, y - .16, .012), (w + .04, .07, .05), BF * 1.3, .008, 'yZ', seul=(0,))
        if k:   # ancres de fer entre les fenetres, au bout des poutres
            for u in (-1, 1):
                x = u * B / 2; yy = y + h * .02 + .42; q = .24 * (1 if k == 1 else .9)
                for a in ((-q * .75, -q, q * .75, q), (q * .75, -q, -q * .75, q)) if k == 1 else ((0, -q * 1.3, 0, q * 1.3),): f.poutre('fer', G, (x + a[0], yy + a[1], 0), (x + a[2], yy + a[3], 0), .06, .0, .035, FER, .01, seul=(0, 1), dens=12)
                f.tour_('fer', X(G, T(x, yy, .02), RX(math.pi / 2)), [(.06, 0), (.05, .03), (0, .045)], FER, 8, 8, seul=(0,))
                if k == 2: f.tube('fer', G, [(x - .15, yy + q * 1.05, .03), (x - .17, yy + q * 1.32, .03), (x, yy + q * 1.3, .03), (x + .0, yy, .03), (x, yy - q * 1.3, .03), (x + .17, yy - q * 1.32, .03), (x + .15, yy - q * 1.05, .03)], .02, FER, 5, 6, seul=(0,))
        for j, x in enumerate(xs):
            if (k, j) not in ((1, 0), (2, 2)): s.bac(G, x, y + h * .3 - .03, .19, lw + .22, (0, 7, 5)[k] if j != 1 else 5 - k, 'fer')
    # ------------------------------------------------------------ cotes et cour
    Bc = d / 3; xc = [-d / 2 + (j + .5) * Bc for j in range(3)]
    for i in (1, 3):
        G = s.face(i); f.plan('brique', G, -d / 2, 0, d / 2, y0, 0, BF, duv=(i, 0), pas=99); [f.plan('brique', G, -d / 2, y0 + k * h, d / 2, y0 + (k + 1) * h, 0, BR, pas=99, duv=(i * 1.7, 0)) for k in range(n - 1)]; etage(G, n - 1, xc, d, i, .8, 1.35)
        f.poutre('pierre', G, (-d / 2, y0 + (n - 1) * h + .06, 0), (d / 2, y0 + (n - 1) * h + .06, 0), .16, -.02, .06, PC * .95, .03); f.boite('brique', G, (0, H - .1, .04), (d, .16, .1), BR * 1.1, .01, 'yYZ'); f.coulure(G, -d / 2, d / 2, H - .2, 1., .5)
    G = s.face(2); f.plan('brique', G, -w / 2, 0, w / 2, y0, 0, BF, [(-.55, .1, .55, 2.3)], pas=99); f.plan('boispeint', G, -.55, .1, .55, 2.3, -.12, lin('#3c5a44')); f.creux('brique', G, -.55, .1, .55, 2.3, 0, .14, BF)
    for k in range(n): etage(G, k, xs, w, 2, lw, wh)
    # ------------------------------------------------------------ rez-de-chaussee : deux portes, une grande fenetre
    G = s.face(0); f.niv = s.n0; Bp = (w - .6) / 3; xp = [-Bp, 0., Bp]; la, lb, lf = 1.3, 1.02, 1.56; yh = 2.55
    tr = [(xp[0] - la / 2, .0, xp[0] + la / 2, yh), (-lb / 2, .0, lb / 2, 2.72), (xp[2] - lf / 2, .82, xp[2] + lf / 2, yh)]; f.plan('brique', G, -w / 2, 0, w / 2, y0, 0, BF * 1.25, tr, duv=(.4, .1))
    for (x0, a, x1, y1), fl, m in zip(tr, (.3, .34, .16), (11, 11, 15)):
        f.creux('pierre', G, x0, a, x1, y1, 0, .3, PC * .85); s.cintre(G, 'brique', x0, x1, y1 - fl, y1, .3, BF * 1.25, duv=(.4, .1), col2=PC * .85); s.claveaux(G, 'pierre', x0, x1, y1 - fl, fl, .055, .24, m, PC, PC * 1.12, joint=.4, ouv=.006)
        for g, u in ((-1, x0), (1, x1)):   # piedroits de pierre, une assise large sur deux
            z_ = a if a else .1; c = max(2, round((y1 - fl - z_) / .36)); p = (y1 - fl - z_) / c
            for q in range(c): t = .24 if q % 2 else .15; f.boite('pierre', G, (u + g * t / 2, z_ + (q + .5) * p, .02), (t, p - .012, .07), PC * s.alea.uniform(.86, 1.1), .012, 'xXyYZ', 12, seul={'Z': (0, 1), **{q_: (0,) for q_ in 'xXyY'}})
    for a, e_ in ((-w / 2 - .04, tr[0][0]), (tr[0][2], tr[1][0]), (tr[1][2], w / 2 + .04)): f.poutre('pierre', G, (a, .3, 0), (e_, .3, 0), .6, -.02, .04, lin(PI) * .8, .025, bouts=(True, True))
    s.socle(.6)
    f.coulure(G, -w / 2, w / 2, y0 - .1, .9, .6); f.poutre('pierre', G, (-w / 2 - .05, y0 - .23, 0), (w / 2 + .05, y0 - .23, 0), .1, -.02, .045, PC, .02, seul=(0, 1))
    # porte de la cour : deux vantaux de planches, pentures
    x = xp[0]; Q = X(G, T(0, 0, -.27)); vert = s.acc * [.9, 1.05, .8]
    for g in (-1, 1):
        for q in range(4): u = x + g * (q + .5) * la / 8; f.poutre('boispeint', Q, (u, .1, 0), (u, 2.55, 0), la / 8 - .006, 0, .035, vert * s.alea.uniform(.8, 1.15), .007, seul=(0, 1))
        for y in (.55, 1.95): f.poutre('fer', Q, (x + g * la / 2, y, 0), (x + g * .1, y, 0), .055, .035, .05, FER, .005, seul=(0, 1)); f.tour_('fer', X(Q, T(x + g * .1, y, .04), RX(math.pi / 2)), [(.05, 0), (.04, .015), (0, .02)], FER, 7, 8, seul=(0,))
        f.tube('fer', Q, [(x + g * .06, 1.2, .04), (x + g * .06, 1.17, .09), (x + g * .06, 1.05, .09), (x + g * .06, 1.02, .04)], .012, FER, 5, 4, seul=(0,))
    f.nappe('boispeint', Q, [[[x - la / 2, .1, .001], [x + la / 2, .1, .001]], [[x - la / 2, 2.55, .001], [x + la / 2, 2.55, .001]]], np.full((2, 2, 3), (0, 0, 1.)), [[[0, 0], [0, la]], [[2.4, 0], [2.4, la]]], vert * .5)
    # porte de la salle, chene, petits carreaux, imposte ; marche
    s.porte(G, 0, .12, lb - .1, 2.0, CH * 1.2, -.24, .52, 1, (3, 3), 1, 'bois'); f.poutre('bois', X(G, T(0, 0, -.24)), (-lb / 2, 2.17, 0), (lb / 2, 2.17, 0), .1, -.02, .07, CH, .015)
    for g in (-1, 1): f.poutre('bois', X(G, T(0, 0, -.24)), (g * (lb / 2 - .025), .1, 0), (g * (lb / 2 - .025), 2.7, 0), .06, -.02, .06, CH, .01, seul=(0, 1))
    for u in (-.17, .17): f.poutre('bois', X(G, T(0, 0, -.24)), (u, 2.2, 0), (u * 1.6, 2.7, 0), .03, 0, .04, CH, .006)
    s.vitre(G, -lb / 2 + .05, 2.2, lb / 2 - .05, 2.72, -.23); f.boite('pierre', G, (0, .055, .16), (lb + .55, .13, .66), PC * .9, .03, 'xXYZ'); f.boite('pierre', G, (x, .04, .06), (la + .1, .1, .3), PC * .8, .02, 'xXYZ')
    # grande fenetre a petits carreaux
    x = xp[2]; x0, x1 = x - lf / 2, x + lf / 2; z = -.24; cr = lin('#f1dcae') * .95; f.boite('pierre', G, (x, .8, -.03), (lf + .3, .1, .2), PC, .02, 'xXyYZ'); P = lambda a, b_, l, e_=.07, **k: f.poutre('boispeint', G, (*a, z), (*b_, z), l, 0, e_, cr, .012, **k)
    P((x0 + .04, .85), (x0 + .04, yh), .09); P((x1 - .04, yh), (x1 - .04, .85), .09); P((x0, .9), (x1, .9), .11); P((x0, yh - .06), (x1, yh - .06), .12); P((x0, 1.95), (x1, 1.95), .07); [P((x0 + lf * k / 3, .9), (x0 + lf * k / 3, yh), .065) for k in (1, 2)]
    for k in range(3):
        a, e_ = x0 + lf * k / 3 + .04, x0 + lf * (k + 1) / 3 - .04; P(((a + e_) / 2, .95), ((a + e_) / 2, yh - .1), .024, .045, dens=6); [P((a, v), (e_, v), .024, .043, dens=6) for v in (1.2, 1.45, 1.7, 2.2)]
        s.vitre(G, a, .95, e_, yh - .1, z + .02)
    # la salle : lambris, comptoir, bouteilles, tonneaux, table servie
    s.salle(G, -.75, 3.3, .1, 2.95, -.32, -3.1, '#c98a4c', '#8a5a34'); f.boite('bois', G, (1.27, .65, -3.05), (4.05, 1.1, .06), lin('#7a4626'), .01, 'YZ', 6); f.boite('bois', G, (1.6, .62, -2.35), (2.6, 1.0, .5), lin('#8a4f2a'), .02, 'xXYZ', 7); f.boite('bois', G, (1.6, 1.14, -2.33), (2.75, .06, .62), lin('#a8683a'), .012, 'xXyYZ', 7)
    vin = ['#2f6a34', '#5a2a1a', '#8a2430', '#c98a2e', '#3f7a6a', '#e8d8b0']
    for y in (1.45, 1.85, 2.25):
        s.etagere(G, 1.6, y, -2.95, 2.7, .22)
        for q in range(9): f.pose('flacon', X(G, T(.42 + q * .29 + s.alea.normal(0, .012), y, -2.95 + s.alea.normal(0, .02)), ECH(1.05, s.alea.uniform(.8, 1.15), 1.05)), lin(vin[s.alea.integers(6)]) * s.alea.uniform(.8, 1.2))
    for u, v in ((-.35, -2.6), (3.0, -1.7)): f.pose('tonneau', X(G, T(u, .1, v)), lin('#9a6436') * s.alea.uniform(.9, 1.1)); [f.tube('fer', G, [(u + .305 * math.sin(t), .1 + y, v + .305 * math.cos(t)) for t in np.linspace(0, 6.283, 13)], .012, FER, 4, 3, seul=(0,)) for y in (.27, .53)]
    f.boite('bois', G, (x, .76, -.82), (1.5, .05, .62), lin('#a06a3a'), .012, 'xXyYZ', 8); [f.boite('bois', G, (x + g * .66, .42, -.82), (.08, .64, .5), lin('#7a4a28'), .012, 'xXZ', 6, seul=(0, 1)) for g in (-1, 1)]
    for u, v, c in ((-.5, -.7, '#e6c890'), (.1, -.68, '#e6c890')): f.pose('chope', X(G, T(x + u, .785, v), RY(u * 5), ECH(1.25, 1.25, 1.25)), lin(c))
    for u, c in ((-.1, vin[0]), (.34, vin[2])): f.pose('flacon', X(G, T(x + u, .785, -.95)), lin(c))
    s.lampe(G, x, 2.38, -.95); s.lampe(G, 1.1, 2.4, -1.9); s.lampe(G, -.1, 2.4, -1.5)
    for q in range(5): f.boite('bois', G, (-.4 + q * .85, 2.86, -1.7), (.16, .18, 2.7), CH, .02, 'xXy', 5, seul=(0, 1))   # poutres du plafond
    # appentis de tuiles, lanterne
    for x in (xp[0], xp[2]): s.appentis(G, x, 1.78, y0 - .42, .84, .4, s.toit * 1.05, col=CH)
    x = -.92; f.tube('fer', G, [(x, 2.35, 0), (x, 2.42, .1), (x, 2.33, .13)], .012, FER, 5, 4, seul=(0, 1)); f.boite('lampe', G, (x, 2.14, .12), (.1, .2, .1), lin('#ffc27a') * .35, .01, 'xXZ', 6, seul=(0, 1)); s.unie(); f.boite('fer', G, (x, 2.27, .12), (.16, .05, .14), FER, .02, 'xXyYZ', 6, seul=(0, 1)); f.boite('fer', G, (x, 2.02, .12), (.13, .03, .13), FER, .01, 'xXyYZ', 6, seul=(0, 1)); [f.boite('fer', G, (x + a * .055, 2.14, .12 + c * .055), (.014, .24, .014), FER, .002, 'xXZ', 6, seul=(0,)) for a in (-1, 1) for c in (-1, 1)]
    # ------------------------------------------------------------ pignons a marches et toit
    yy = H + e * .2; trou = [(-.4, yy, .4, yy + 1.1)]
    for i in (0, 2):
        G = s.face(i); p = s.gradins(G, 'brique', BR, PC, trou if i == 0 else [], av=.17 if i == 0 else .05, duv=(i, 0))
        if i: continue
        f.poutre('pierre', G, (-w / 2 - .06, H + .06, .0), (w / 2 + .06, H + .06, .0), .18, -.02, .23, PC, .03, bouts=(True, True)); Q = X(G, T(0, 0, .17)); f.niv = s.n0; [f.boite('pierre', G, (-w / 2 + .3 + q * (w - .6) / 10, H - .12, .07), (.17, .2, .2), PC * .92, .03, 'xXyZ', seul=(0, 1)) for q in range(11)]
        s.baie(Q, 0, yy, .8, 1.1, 'brique', BR * .9, cadre='#f1dcae', prof=.1, carreaux=(2, 3), rideau=None); s.cintre(Q, 'brique', -.4, .4, yy + .95, yy + 1.1, .2, BR); s.claveaux(Q, 'brique', -.4, .4, yy + .95, .15, .03, .25, 9, BR * .62, PC, alt=PC, ouv=.004); f.boite('pierre', Q, (0, yy - .05, .045), (1.05, .11, .2), PC, .02, 'xXyYZ')
        for u, v in ((-1.35, H + .75), (1.35, H + .75), (0, H + e * .62)):   # ancres et rond de brique claire
            if u: [f.poutre('fer', Q, (u - g * .17, v - .23, 0), (u + g * .17, v + .23, 0), .06, 0, .035, FER, .01, seul=(0, 1)) for g in (-1, 1)]; f.tour_('fer', X(Q, T(u, v, .02), RX(math.pi / 2)), [(.06, 0), (.05, .03), (0, .045)], FER, 8, 8, seul=(0,))
            else: t = np.linspace(0, 6.2832, 25); f.nappe('pierre', Q, [[[R_ * math.cos(a), v + R_ * math.sin(a), z_] for a in t] for R_, z_ in ((.2, -.02), (.21, .04), (.34, .04), (.36, -.01))], [[[k * math.cos(a), k * math.sin(a), m_] for a in t] for k, m_ in ((-1, .2), (0, 1), (0, 1), (1, .1))], [[[a * .3, R_] for a in t] for R_ in (0, .05, .2, .25)], PC, seul=(0, 1)); f.facette('fer', Q, [(.21 * math.cos(a), v + .21 * math.sin(a)) for a in t[:-1]], .002, '#241c1a', tol=(0, .03, .1))
        for k in range(1, 5): f.boite('brique', Q, (0, H + k * p - .04, .012), (w - k * w / 6 - .04, .07, .05), BF * 1.35, .008, 'yZ', seul=(0,))
    f.niv = s.n0; a = math.atan2(e, w / 2); L = math.hypot(e, w / 2) + .16; za, zb = -d / 2 + .2, d / 2 - .22
    for g in (1, -1): M = X(s.F, T(0, H + e + .04, 0), RY(0 if g > 0 else math.pi), RZ(-a)); s.pan(M, L, za, zb, s.toit, rel=.36); q = L + .06; s.gouttiere(X(s.F, RY(0 if g > 0 else math.pi)), math.cos(a) * q, H + e + .04 - math.sin(a) * q + .02, za, zb)
    s.faitage(s.F, (0, H + e + .06, za), (0, H + e + .06, zb), s.toit); s.cheminee('brique', BR * 1.1, col_c='#ecd3a0')
    s.enseigne('coq')
