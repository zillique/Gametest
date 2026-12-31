"""R5, facade seule : memes volumes, memes travees (2, 4, 4 et 3 niveaux) et memes couleurs que plan.json et la maquette. construit(forge, immeuble, zones des images, enseignes)
Un grand mur corail tout seul, le ciel dans ses fenetres : encadrements moules a fronton, balcon qui pend, stores bleus ; derriere, plus de maison : etais de bois, amorces de planchers, traces de papier au dos du mur."""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, norme
from outils_ruine import *
def construit(f, b, Z, enseignes, debris=None):
    s = Ruine(f, b, Z); c, F, G, q, r, u_, bo, yy, xb, zf, l, h, h0 = s.c, s.F, s.G, s.q, s.r, s.u, s.bo, s.yy, s.xb, s.zf, s.l, s.h, s.h0; w = s.w
    mur, cre, acc, toit = lin(c['mur']) * .98, lin(c['menuiserie']) * .92, lin(c['accent']), lin(c['toit']); bois = lin('#c08a50') * .9; lw, wh = .46 * l, .52 * h; E = .5
    trou = lambda i, k: ((xb[i] + xb[i + 1]) / 2 - lw / 2, yy(k) + h * .28, (xb[i] + xb[i + 1]) / 2 + lw / 2, yy(k) + h * .28 + wh); D = X(G, T(0, 0, -E), RY(math.pi))   # D : dos du mur, vu de la cour (x retourne)
    # ------------------------------------------------------------ le mur : quatre arcades en bas, fenetres vides, haut dentele
    ba = [(xb[i] + .44, .62 if i != 1 else 0., xb[i + 1] - .44, h0 - .7) for i in range(4)]; dos = dict(E=E, dos='#d9b9a0', bri=BRIQUE)
    s.pan(G, xb[0], 0, xb[4], yy(1), mur, trous=ba, g=0, d=0, us=5, **dos)
    s.pan(G, xb[0], yy(1), xb[1], yy(2), mur, trous=[trou(0, 1)], g=0, d=0, h=1, ligne=s.crete(xb[0], xb[1], [7.78, 8.01, 7.71, 7.54, 7.25, 7.6, 7.5]), us=2, **dos)
    s.pan(G, xb[1], yy(1), xb[3], yy(3), mur, trous=[trou(i, k) for i in (1, 2) for k in (1, 2)], g=0, d=0, us=4, **dos); s.pan(G, xb[3], yy(1), xb[4], yy(3), mur, trous=[trou(3, 1), trou(3, 2)], g=0, d=0, h=1, ligne=s.crete(xb[3], xb[4], [10.65, 10.82, 10.95, 11.21, 10.9, 11.2, 10.84]), us=3, **dos)
    s.pan(G, xb[1], yy(3), xb[3], yy(4), mur, trous=[trou(1, 3), trou(2, 3)], g=0, d=0, h=1, ligne=s.crete(xb[1], xb[3], [13.81, 14.0, 13.64, 13.28, 13.15, 13.38, 13.4, 13.49, 13.75, 13.56, 13.97, 14.24, 14.26, 13.97]), us=3, **dos)
    for i, k, ca, vo, to in ((0, 1, 1, None, 0), (1, 1, 2, acc, 0), (2, 1, 0, None, 0), (3, 1, 3, None, 0), (1, 2, 3, None, 0), (2, 2, 1, acc, 0), (3, 2, 2, acc, .06), (1, 3, 0, acc, 0), (2, 3, 2, acc, .22)): s.fenetre(G, *trou(i, k), cre, '#f0e2c0', vo, to, moulure=1, E=E, casse=ca)
    # bandeaux creme, denticules sous le premier, clefs des arcades, chaines d'angle en bossage
    for a, e, y in ((xb[0], xb[4], h0), (xb[1], xb[4], yy(2)), (xb[1], xb[3], yy(3))):
        bo('pierre', G, (a + e) / 2, y, .055, e - a - .04, .24, .16, cre, .025); f.coulure(G, a, e, y - .13, 1.0, 1.1)
        if y == h0: [bo('pierre', G, a + .16 + m * .3, y - .18, .05, .13, .12, .1, cre, .01, 'xXyZ', (0,)) for m in range(int((e - a) / .3))]
    for x0, y0, x1, y1 in ba: bo('pierre', G, (x0 + x1) / 2, y1 + .17, .05, .3, .4, .14, cre, .03, 'xXyYZ', (0, 1)); [bo('pierre', G, x + v * .06, y1 - .1, .03, .3, .16, .1, cre, .015, 'xXyYZ', (0, 1)) for x, v in ((x0, -1), (x1, 1))]
    for x, v, y1 in ((xb[0], 1, 7.1), (xb[4], -1, 10.3)): [bo('pierre', G, x + v * (.2 if m % 2 else .27), y, .02, .38 if m % 2 else .52, .4, .06, cre * u_(.9, 1.05), .02, 'xXyYZ', (0, 1)) for m, y in enumerate(np.arange(1.95, y1, .47)) if abs(y - h0) > .35 and r() > .12]
    # allege bleue, chassis de vitrine et eclats de verre, sauf dans l'arcade 1 qui servait de passage
    for i in (0, 2, 3):
        x0, y0, x1, y1 = ba[i]; bo('boispeint', G, (x0 + x1) / 2, .32, .02, x1 - x0 - .02, .56, .05, acc, .012); [bo('boispeint', G, (x0 + x1) / 2 + t * (x1 - x0) / 3.1, .32, .05, .4, .34, .02, acc * 1.25, .006, 'xXyYZ', (0,)) for t in (-1, 0, 1)]; bo('pierre', G, (x0 + x1) / 2, .65, -.2, x1 - x0, .07, .5, cre, .015)
        for p, t in (((x0 + .04, y0 + .06), (x0 + .04, y1)), ((x1 - .04, y1), (x1 - .04, y0 + .06)), ((x0, y1 - .04), (x1, y1 - .04)), ((x0, 2.3), (x1 - (.3 if i == 2 else 0), 2.3 - (.25 if i == 2 else 0)))): f.poutre('boispeint', G, (*p, -.25), (*t, -.25), .08, -.04, .04, acc * .85, .012, ferme=True, seul=(0, 1))
        for co in ([(x0 + .08, .7), (x0 + .6, .7), (x0 + .3, 1.1), (x0 + .08, 1.6)], [(x1 - .08, .7), (x1 - .08, 1.2), (x1 - .5, .7)], [(x1 - .08, y1 - .08), (x1 - .7, y1 - .08), (x1 - .08, 2.35)]): f.facette('verre', G, co, -.24, '#ffffff', 5)
    # ------------------------------------------------------------ stores rayes bleu et blanc, plus courts et plus abimes que ceux de R4
    for i in (2, 3):
        xc = (xb[i] + xb[i + 1]) / 2; n = 7; L_ = l - 1.0; e_ = L_ / n
        for m in range(n):
            x0 = xc - L_ / 2 + m * e_; bas = m >= 5; fin = [1, .9, 1, .35, 1, .95, .7][(m + 3 * (i == 3)) % 7]; P = []
            for v in (0, .35, .7, 1): v_ = v * fin; P.append([[x0 + a * e_ + .015 * math.sin(v * 5 + m), 2.92 + (-.36 if not bas else -.6) * v_ - .04 * math.sin(v_ * math.pi), .1 + (.86 if not bas else .66) * v_] for a in (0, .5, 1)])
            y_, z_ = P[-1][1][1], P[-1][1][2]; P.append([[x0 + a * e_ * .96, y_ - (.05 + .06 * ((m * 5) % 4) / 3) * (1.3 if a == .5 else 1), z_ + .012] for a in (0, .5, 1)])
            f.nappe('toile', G, P, [[[0, .75, .65]] * 3] * 4 + [[[0, .1, 1]] * 3], [[[a * e_, v * .3] for a in (0, .5, 1)] for v in range(5)], (acc * 1.1 if m % 2 == 0 else cre * 1.05) * u_(.92, 1.08), 8, seul=(0, 1, 2), lod=(None, ([0, 3, 4], [0, 2], None), ([0, 3], [0, 2], None)), mini=(0, 0, 0))
        for x, y1, z1 in ((xc - L_ / 2, 2.53, .94), (xc + L_ / 2, 2.29, .74)): f.tube('fer', G, [(x, 2.9, .03), (x, y1, z1)], .015, FER, 5, 5, seul=(0, 1)); f.tube('fer', G, [(x, 2.35, .03), (x, (y1 + 2.9) / 2, z1 * .5)], .011, FER, 4, 4, seul=(0,))
    # ------------------------------------------------------------ balcons : celui de la travee 1 pend, tordu ; celui de la travee 3 tient encore
    for i, ro in ((1, -.075), (3, -.055)):
        x = (xb[i] + xb[i + 1]) / 2; M = X(G, T(x, yy(2) + .1, .5), RZ(ro)); L_ = l * .8; bo('pierre', M, 0, 0, 0, L_, .14, 1.0, cre, .025, 'xXyYZ', (0, 1, 2)); bo('pierre', M, 0, -.1, .44, L_ - .1, .08, .08, cre * .9, .015, 'xXyZ', (0, 1))
        for v in (-1, 1): f.poutre('pierre', M, (v * L_ * .34, -.12, -.44), (v * L_ * .34, -.12, .2), .16, -.16, .06, cre * .9, .03, ferme=True, haut=(0, 1, 0), bouts=(False, True), seul=(0, 1))
        n = 13
        for m in range(n):
            if i == 1 and m in (8, 9): continue
            x_ = -L_ / 2 + .06 + m * (L_ - .12) / (n - 1); pl = (.02 if i == 3 else .05 * m / n + (.1 if m > 9 else 0)); s.barre('fer', M, (x_, .06, .45), (x_ + pl, .86, .45 - pl * .3), .024, FER, (0, 1) if m % 2 == 0 else (0,))
        for y_ in (.16, .86): f.tube('fer', M, [(-L_ / 2 + .05, y_, .45), (0, y_ - (.02 if i == 3 else .05), .45), (L_ / 2 - (.05 if i == 3 else .42), y_ - (.0 if i == 3 else .16), .45 + (0 if i == 3 else .08))], .02, FER, 5, 6, seul=(0, 1))
        for v in (-1, 1): f.tube('fer', M, [(v * (L_ / 2 - .05), .86, .45), (v * (L_ / 2 - .05), .86, -.44)], .018, FER, 5, 3, seul=(0, 1)); [s.barre('fer', M, (v * (L_ / 2 - .05), .06, z_), (v * (L_ / 2 - .05), .86, z_), .022, FER, (0,)) for z_ in (.2, -.05, -.3)]
        for m in range(4): s.fer(M, (u_(-.8, .8), -.03, .48), (u_(-.3, .3), -.4, 1), .28)
    # pot de fleurs reste sur le balcon qui tient, drap accroche a l'autre
    x = (xb[3] + xb[4]) / 2; M = X(G, T(x - .5, yy(2) + .22, .42), RZ(-.055)); bo('laque', M, 0, .1, 0, .55, .18, .2, toit * 1.2, .015); [f.nappe('toile', M, [[[a - .09, .18, z_], [a + .09, .18, z_]], [[a - .05 + t, .42, z_ + .04], [a + .07 + t, .4, z_ + .05]]], np.full((2, 2, 3), (0, .2, 1.)), [[[0, 0], [.1, 0]], [[0, .1], [.1, .1]]], lin('#4f8f3a') * u_(.8, 1.3), 6, seul=(0,)) for a, z_, t in ((-.18, 0, -.04), (-.05, .05, .03), (.08, -.02, .05), (.2, .04, -.03))]
    # ------------------------------------------------------------ dos du mur : amorces de planchers, poutres coupees, cheminees noircies, bouts de papier
    for k, a, e in ((1, xb[0], xb[4]), (2, xb[1], xb[4]), (3, xb[1], xb[3])):
        x = a + .2; [s.barre('bois', D, (-(a + .22 + m * .46), yy(k) - .06, 0), (-(a + .22 + m * .46), yy(k) - .08 - u_(0, .05), u_(.15, .75)), .13, lin(BOIS) * u_(.8, 1.3), (0, 1) if m % 2 == 0 else (0,), .16) for m in range(int((e - a - .3) / .46) + 1)]
        li = s.casse((a + .04, -E - .1), (e - .04, -E - .1), .45, (0, -1), .3); S_ = X(G, T(0, yy(k) + .05, 0), UP); po = np.vstack([[a + .04, -E], [e - .04, -E], li[::-1]]) * [1, -1]; f.facette('bois', S_, po, 0, lin(SAPIN) * .8, tol=TO); f.facette('platre', X(G, T(0, yy(k) - .0, 0), DOWN), np.vstack([[a + .04, -E], [e - .04, -E], li[::-1]]), 0, cre * .8, tol=TO); f.tranche('bois', S_, li * [1, -1], -.05, 0, lin(BOIS), tol=TO, seul=(0, 1))
    for i, k, p in ((0, 1, 4), (1, 1, 0), (2, 1, 2), (3, 1, 3), (1, 2, 5), (2, 2, 8), (3, 2, 1), (1, 3, 6), (2, 3, 7)):   # sous et entre les fenetres
        s.papier(D, -xb[i + 1] + .04, yy(k) + .12, -xb[i] - .04, yy(k) + h * .27, .008, p, haut=.12, taches=1); f.facette('papier', D, np.vstack([[-xb[i + 1] + .04, yy(k) + .85], [-xb[i + 1] + l * .25, yy(k) + .85], s.casse((-xb[i + 1] + l * .24, yy(k) + 2.3), (-xb[i + 1] + .04, yy(k) + 2.5), .4, (0, -1), .25)]), .009, np.array([p / 15, .7, .95]), tol=TO)
    # ------------------------------------------------------------ etais : trois grandes contrefiches jumelees, semelles, moises ; les deux du plan restent a leur place
    for x, z0, y1 in ((-(w / 2 - .3), 4.5, 6.4), (w / 2 - .3, 4.5, 6.4), (xb[2], 4.3, 9.2)):
        s.rampant(F, (x, .1, zf - z0), (x, y1, zf - E - .02), .24, -.12, .12, bois, seul=(0, 1, 2)); s.rampant(F, (x + .16, .1, zf - z0 + .9), (x + .16, y1 * .55, zf - E - .02), .16, -.08, .08, bois * .9, seul=(0, 1, 2)); bo('bois', F, x, .08, zf - z0 + .3, .5, .14, 1.6, bois * .8, .015); s.barre('bois', D, (-x, y1 - 1.6, .05), (-x, y1 + .3, .05), .3, bois * .95, (0, 1, 2), .07)
        t = .42; za_, ya_ = zf - z0 + (z0 - E) * t, .1 + (y1 - .1) * t; [s.barre('bois', F, (x + v * .17, ya_, za_ - .15), (x + v * .17, ya_ - .1, zf - E - .02), .16, bois * u_(.85, 1.1), (0, 1), .05) for v in (-1, 1)]; [s.barre('fer', F, (x - .26, ya_ + (y1 - .1) * d / (z0 - E) - .02, za_ + d), (x + .26, ya_ + (y1 - .1) * d / (z0 - E) - .02, za_ + d), .03, FER, (0,)) for d in (0, .12)]
    for v in (-1, 1): x = v * (w / 2 - .3); s.barre('bois', F, (x, 3, zf - 2.4), (x, 3, zf - E), .2, bois, (0, 1, 2))
    # lierre de cables, tuyau de poele, radiateur pendu
    s.radiateur(D, -(xb[3] + .35), yy(1) + .12, 6); f.tube('tole', D, [(-(xb[1] + .25), yy(1) + 1.9, .1), (-(xb[1] + .25), yy(3) + .4, .1)], .07, '#5a5450', 8, 4, seul=(0, 1)); s.tableau(D, -(xb[2] + .22), yy(2) + 1.6, .38, .48, 4, .2)
    # ------------------------------------------------------------ cour : restes des murs du fond, sol de carreaux casses, herbe entre les dalles
    zr = -s.d / 2
    for i, (y1, z_, a_) in enumerate(((1.44, .55, 0), (1.69, .5, .05), (1.69, .5, -.04), (1.62, .8, .1), (1.19, .8, -.06))):
        x0, x1 = -w / 2 + .08 + 2 * i, -w / 2 + (1.95 if i < 4 else 1.72) + 2 * i; M = X(F, T(0, 0, zr + .62 + z_ * .3)); s.pan(M, x0, 0, x1, y1 + .4, mur * .9, E=.3, h=1, ligne=s.crete(x0, x1, [y1 * v for v in ((.7, .95, 1, .8), (.9, 1, .7, .6), (.6, .85, 1, .9), (1, .8, .75, .5), (.5, .9, 1, .6))[i]]), dos=('#6fb8c8', '#f3d070', '#9fd08a', '#ef7f6a', '#c9b8e0')[i], us=1)
    li = s.casse((xb[0], zf - .1), (xb[4], zf - .1), .15, (0, -1), .3); lj = s.casse((xb[4] - .2, zr + 1.2), (xb[0] + .2, zr + 1.2), .8, (0, 1), .35); S_ = X(F, T(0, .06, 0), UP); f.facette('carreaux', S_, np.vstack([li, lj]) * [1, -1], 0, lin('#b09678') * .55, tol=TO, k=.7)
    s.table(X(F, T(-1.3, .06, .4), RY(.4)), '#a86a3a'); s.chaise(X(F, T(-.3, .3, .2), RY(1.2), RX(1.5)), '#3f7fae'); s.baignoire(X(F, T(3.1, .07, -1.6), RY(.5)))
    s.gravats(debris, [c['mur'], '#c9bfae', c['mur'], '#b8aa96', '#ffe7bd', '#3f7fae'])
