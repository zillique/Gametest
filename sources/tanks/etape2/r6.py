"""R6, grand mur mitoyen : memes volumes, memes travees (1, 3 et 5 niveaux) et memes couleurs que plan.json et la maquette. construit(forge, immeuble, zones des images, enseignes)
Les travees montent vers l'ouest jusqu'a un grand mur vert olive ; dessus, la trace du voisin disparu : papiers de quatre etages, planchers arraches, cheminees, fumee, escalier fantome. Au quatrieme, une baignoire penche vers la rue, tenue par ses tuyaux."""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, norme
from outils_ruine import *
def construit(f, b, Z, enseignes, debris=None):
    s = Ruine(f, b, Z); c, F, G, B, q, r, u_, bo, yy, xb, zf, za, l, h, h0 = s.c, s.F, s.G, s.B, s.q, s.r, s.u, s.bo, s.yy, s.xb, s.zf, s.za, s.l, s.h, s.h0; w = s.w; zr = -s.d / 2
    mur, cre, acc, toit = lin(c['mur']) * .95, lin(c['menuiserie']) * .95, lin(c['accent']), lin(c['toit']); ivoire = lin('#efe4c8'); lw, wh = .46 * l, .52 * h; pb = [lin(v) for v in b['papiers']]
    P = {(0, 0): 3, (1, 0): 1, (2, 0): 5, (1, 1): 2, (2, 1): 6, (1, 2): 0, (2, 2): 7, (2, 4): 8}   # un papier par piece
    # ------------------------------------------------------------ mur du fond : une piece par travee et par etage
    CR = [[4.23, 3.85, 4.3, 4.8, 4.98, 4.98, 5.0], [11.13, 11.23, 11.23, 11.17, 11.18, 11.2, 11.2], [16.74, 16.83, 16.83, 16.88, 16.82, 16.8, 16.35]]
    for i, n in enumerate(s.N):
        s.pan(B, xb[i], .1, xb[i + 1], yy(n), ivoire, E=.22, us=0, h=1, ligne=s.crete(xb[i], xb[i + 1], CR[i]), g=0, d=0 if i == 2 else None, dos=mur * .85)
        for k in range(n):
            y = yy(k) + .1
            if (i, k) in P: s.papier(B, xb[i] + .14, y + .12, xb[i + 1] - .14, yy(k + 1) - .2, .007, P[i, k], haut=.4 if k == n - 1 else .15, taches=1); bo('boispeint', B, (xb[i] + xb[i + 1]) / 2, y + .06, .015, l - .28, .12, .03, cre * .9, .006, 'YZ', (0, 1))
    # ------------------------------------------------------------ murs de cote : interieurs, puis ceux que l'effondrement a mis a nu
    for x, k, p, p2 in ((xb[1], 0, 1, 3), (xb[2], 0, 5, 1), (xb[2], 1, 6, 2), (xb[2], 2, 7, 0)):
        M = s.ME(x + .1); s.pan(M, -(zf - .12), yy(k) + .1, -za, yy(k + 1) - .1, ivoire * .95, E=.2, g=.5, dos=ivoire * .95, us=1); s.papier(M, -(zf - 1.0), yy(k) + .25, -za, yy(k + 1) - .25, .008, p, g=.5, haut=.2)
        M = s.MO(x - .1); s.papier(M, za, yy(k) + .25, zf - 1.0, yy(k + 1) - .25, .008, p2, d=.5, haut=.2)
    for x, k, z1, m in ((xb[1], 1, zf - .02, 3), (xb[1], 2, za + 3.45, 4), (xb[2], 3, zf - .02, 5), (xb[2], 4, za + 3.45, 2)):   # faces vertes au-dessus des travees basses, avec les pieces du voisin
        der = k in (2, 4); M, g, (a, e) = s.refend(x - .12, k, -1, z1, .5, mur, E=.24, haut=.18 if der else None, y1=yy(k + 1) + .1 if der else None, us=2); s.papier(M, a + .04, yy(k) + .3, e - .75, yy(k + 1) - .3, .008, m, d=.5, haut=.45 if der else .2, taches=2)
        bo('pierre', M, za + 1.4, yy(k) + .7, .07, 1.1, 1.1, .12, ivoire, .02); f.facette('beton', M, [(za + 1.08, yy(k) + .16), (za + 1.72, yy(k) + .16), (za + 1.72, yy(k) + .95), (za + 1.08, yy(k) + .95)], .14, '#2a1d18'); bo('pierre', M, za + 1.4, yy(k) + 1.27, .1, 1.25, .08, .2, ivoire * 1.05, .02); f.coulure(M, za + .9, za + 1.9, yy(k) + 1.35, -1.2, 1.8)
        bo('brique', M, za + 1.4, yy(k) + (1.31 + yy(k + 1) - yy(k)) / 2, .05, .5, yy(k + 1) - yy(k) - 1.31, .1, toit * .9, .01, 'xXZ')
        if k in (1, 3): bo('bois', M, (a + e) / 2 - .3, yy(k + 1) - .02, .04, e - a - .8, .14, .1, BOIS, .01, seul=(0, 1)); [s.barre('bois', M, (a + .3 + t * .5, yy(k + 1) - .02, .02), (a + .3 + t * .5, yy(k + 1) - .05 - u_(0, .06), u_(.18, .6)), .11, lin(BOIS) * u_(.8, 1.2), (0, 1) if t % 2 else (0,), .15) for t in range(6)]
        s.papier(s.ME(x + .12), -(z1 - .8), yy(k) + .25, -za, yy(k + 1) - .25, .008, P.get((1 if x < 0 else 2, k), 8), g=.5, haut=.4 if der else .2)
    for x, k, z1 in ((xb[1], 1, zf - .14), (xb[1], 2, za + 3.3), (xb[2], 1, zf - .14), (xb[2], 2, zf - .14), (xb[2], 3, zf - .14), (xb[2], 4, za + 3.3)): bo('brique', F, x, yy(k), (za + z1) / 2, .18, .26, z1 - za, lin(BRIQUE) * .9, .01, 'xXZ', (0, 1, 2))   # le mur continue dans l'epaisseur des dalles
    M = s.MO(xb[0] - .12); s.pan(M, za, 0, za + 3.45, yy(1), mur * .95, E=.24, g=0, d=.45, h=.5, dos=ivoire, us=2); s.papier(s.ME(xb[0] + .12), -(za + 2.7), .3, -za, yy(1) - .3, .008, 3, g=.4)
    # ------------------------------------------------------------ le grand mur de l'ouest : quinze metres de vert olive et le fantome du voisin
    M = s.ME(xb[3] + .185); s.pan(M, -zf, 0, -za, yy(4), mur, E=.24, d=0, g=0, dos=ivoire, us=4); s.pan(M, -(za + 3.45), yy(4), -za, yy(5) + .1, mur, E=.24, g=.5, d=0, h=.18, dos=ivoire, us=2)
    for k, m, a, e in ((0, 5, -4.2, -.9), (1, 3, -4.35, -.55), (2, 2, -4.2, -.75), (3, 1, -4.4, -.6)):
        y = yy(k); s.papier(M, a, y + .3, e, yy(k + 1) - .24, .008, m, g=.5, d=.35, haut=.35, taches=2)
        li = s.casse((e + .3, yy(k + 1) + .12), (a - .2, yy(k + 1) + .12), .1, (0, 1), .3); f.facette('brique', M, np.vstack([[a - .2, yy(k + 1) - .12], [e + .3, yy(k + 1) - .12], li]), .012, lin(BRIQUE) * .9, tol=TO)   # plancher arrache
        [f.facette('beton', M, [(x, yy(k + 1) - .09), (x + .15, yy(k + 1) - .09), (x + .15, yy(k + 1) + .1), (x, yy(k + 1) + .1)], .016, '#2f241c', seul=(0, 1)) for x in np.arange(a, e + .1, .52)]
        x = -(za + 1.4) - .55; k and f.facette('beton', M, [(x - .3, y + .3), (x + .3, y + .3), (x + .3, y + .95), (x - .3, y + .95)], .018, '#2a1d18'); k and bo('pierre', M, x, y + 1.05, .04, .95, .1, .08, ivoire, .015)
        k and f.coulure(M, x - .35, x + .35, y + 1.1, -1.6, 2.2)
    f.facette('platre', M, [(-(za + 1.4) - .72, yy(1) + 1.6), (-(za + 1.4) - .38, yy(1) + 1.6), (-(za + 1.4) - .38, yy(5) - .3), (-(za + 1.4) - .72, yy(5) - .3)], .02, '#54443a', tol=TO)   # le conduit, noir de suie, d'un bout a l'autre
    s.tableau(M, -3.45, yy(1) + 1.75, .6, .48, 0, .12); s.tableau(M, -1.3, yy(3) + 1.7, .42, .55, 1, -.1)
    for a, y0, y1 in ((-.32, 1.75, 11.8), (-4.45, 3.6, 12.2)): f.tube('tole', M, [(a, y0, .05), (a, y1, .05)], .045, '#7a6a5a', 7, 6, seul=(0, 1))
    # ------------------------------------------------------------ facade : un seul carre debout, au deuxieme etage de la travee haute
    t = ((xb[2] + xb[3]) / 2 - lw / 2, yy(2) + h * .28, (xb[2] + xb[3]) / 2 + lw / 2, yy(2) + h * .28 + wh); s.pan(G, xb[2], yy(2), xb[3], yy(3), mur, trous=[t], g=.4, d=0, dos=ivoire, bas=True, us=3); s.fenetre(G, *t, cre, '#f0e2c0', acc, 0, casse=1)
    bo('pierre', G, (xb[2] + xb[3]) / 2, yy(2) + .02, .05, l - .08, .22, .16, cre, .02); f.coulure(G, xb[2], xb[3], yy(2) + .8, .8, 1.2)
    s.harpe(xb[1], yy(1), yy(2), [.43, .43, .43, .44, .44]); s.harpe(xb[2], yy(3), yy(4), [.46, .46, .46, .46, .45]); s.harpe(xb[3] + .01, 0, yy(4), [.42, .39, .39, .37, .53, .53, .46, .43, .43, .39, .54, .54, .42, .52, .52, .28, .5])
    s.zf = za + 3.45; s.harpe(xb[1], yy(2) + .1, yy(3), [.52, .5, .5, .45, .41]); s.harpe(xb[2], yy(4) + .1, yy(5), [.42, .39, .5, .5, .36]); s.harpe(xb[3] + .04, yy(4) + .1, yy(5), [.4, .6, .6, .42, .4]); s.zf = zf   # les murs du dernier etage s'arretent plus tot
    # ------------------------------------------------------------ planchers casses, chacun a sa longueur
    for i, k, am, re, ha, so in ((0, 1, 1.0, .5, True, 'bois'), (1, 1, .9, .15, False, 'bois'), (1, 2, 1.1, .3, False, 'bois'), (1, 3, .9, .5, True, 'beton'), (2, 1, .7, .1, False, 'bois'), (2, 2, 0, 0, False, 'bois'), (2, 3, 1.3, .75, False, 'carreaux'), (2, 4, 1.0, .5, False, 'bois'), (2, 5, .9, .5, True, 'beton')): s.plancher(i, k, am, re, ha, sol=so, col={'beton': BETON, 'carreaux': '#e8c8c0'}.get(so, SAPIN), **(dict(droit=True, z1=zf - .35) if (i, k) == (2, 2) else {}))
    for i, k in ((1, 1), (1, 2), (2, 1), (2, 4), (0, 1)):
        for _ in range(3): x = u_(xb[i] + .3, xb[i + 1] - .3); s.fer(F, (x, yy(k) - .06, s.fin(i, k, x) - .1), (u_(-.3, .3), -.3, 1), .5)
    # ------------------------------------------------------------ bloc arriere, et l'escalier fantome sur son flanc
    s.arriere(0, mur * .9, .8, ((-1, 0),)); s.arriere(1, mur * .88, .7, ((-1, yy(1) - .4),), fen='#8a5a3a'); s.arriere(2, mur * .92, .8, ((-1, yy(2)), (1, 0)), fen='#8a5a3a'); M = s.ME(xb[3])
    a, e = -za + .45, -zr - .35
    for k in range(4):
        y0, y1 = yy(k) + .15, min(yy(k + 1) + .1, yy(4) - .5); n = 11; g = 1 if k % 2 == 0 else -1; st = []
        for m in range(n): x0, x1 = (a + (e - a) * v / n for v in (m, m + 1)); y = y0 + (y1 - y0) * (m + 1) / n; st += [(x0, y), (x1, y)]
        st = np.array(st); ba = np.array([(e, y1 - .55), (a, y0 - .1)]); co = np.vstack([st, ba]); co[:, 0] = co[:, 0] if g > 0 else a + e - co[:, 0]; f.facette('platre', M, co, .01, ivoire * .95, tol=(0, .06, .2))
        ha = np.vstack([st + [0, .02], [[e, min(y1 + .95, yy(4) - .1)], [a, y0 + 1.15]]]); ha[:, 0] = ha[:, 0] if g > 0 else a + e - ha[:, 0]; f.facette('platre', M, ha, .006, pb[(k * 3 + 1) % 10] * .85, tol=(0, .06, .2))
        for m in range(1, n, 3): x = a + (e - a) * m / n; x = x if g > 0 else a + e - x; s.barre('fer', M, (x, y0 + (y1 - y0) * m / n + .1, .0), (x + .02, y0 + (y1 - y0) * m / n + .1 + u_(.25, .6), .07), .025, FER, (0,))
    # ------------------------------------------------------------ meubles, portes, restes de vie
    def ou(i, k, x, z, ry=0.): return X(F, T(xb[i] + x, yy(k) + .1, za + z), RY(ry))
    s.porte(B, xb[0] + 2.5, .1, '#4a5a4a', ouv=.7); s.tableau(B, xb[1] + 1.9, 2.1, .7, .5, 3, .08); s.porte(B, xb[2] + .75, .1, '#6a3a4a', ouv=.9); s.tableau(B, xb[2] + 1.95, 2.0, .6, .8, 4, -.05); s.armoire(ou(2, 0, 2.7, .5), '#7a4a2a'); s.table(ou(2, 0, 1.6, 2.0, .2), '#c9803a'); s.chaise(ou(2, 0, 2.5, 2.2, -1.9), '#3f8f86')
    s.porte(B, xb[1] + 2.45, yy(1) + .1, '#8a2f34'); s.table(ou(1, 1, 1.2, 1.1), '#c9782a'); s.chaise(ou(1, 1, 2.05, 1.3, -1.7), '#b8343a'); s.chaise(ou(1, 1, .5, 1.5, 1.8), '#b8343a'); f.tour_('laque', X(ou(1, 1, 1.2, 1.1), T(0, .77, 0)), [(.05, 0), (.09, .08), (.05, .18), (.07, .22), (0, .2)], '#3f7fae', 10, 8, seul=(0, 1)); s.tableau(B, xb[1] + 1.15, yy(1) + 1.85, .6, .45, 6, .1)
    s.lit(ou(2, 1, .95, 1.3), '#6cc0b4', '#d8d0b8'); s.armoire(ou(2, 1, 2.55, .4), '#e8a03a'); s.tableau(B, xb[2] + 1.75, yy(1) + 1.9, .42, .55, 7, -.07); bo('boispeint', ou(2, 1, 1.75, .5), 0, .28, 0, .4, .56, .38, cre, .01)
    # fauteuil vert et lampadaire de salon au deuxieme de la travee moyenne
    M = ou(1, 2, 1.25, 1.3, .25); v_ = lin('#2f7a5a'); bo('toile', M, 0, .3, 0, .9, .28, .8, v_, .06, 'xXyYzZ'); bo('toile', X(M, T(0, .72, -.34), RX(-.12)), 0, 0, 0, .9, .75, .2, v_ * 1.1, .07, 'xXyYzZ'); [bo('toile', M, v * .42, .5, .02, .18, .3, .78, v_ * .95, .06, 'xXyYzZ') for v in (-1, 1)]; [bo('bois', M, a_ * .36, .07, c_ * .3, .07, .16, .07, BOIS, .01, seul=(0,)) for a_ in (-1, 1) for c_ in (-1, 1)]
    M = ou(1, 2, 2.1, .8); f.tube('laiton', M, [(0, .02, 0), (0, 1.5, 0)], .018, '#a8823c', 6, 5, seul=(0, 1)); f.tour_('laiton', M, [(.16, 0), (.14, .03), (0, .05)], '#a8823c', 12, 8, seul=(0,)); f.tour_('toile', X(M, T(.02, 1.42, 0), RZ(-.15)), [(.26, 0), (.15, .32)], '#f0c060', 12, 8); s.porte(B, xb[1] + 2.75, yy(2) + .1, '#5a4030', l=.7); s.tableau(B, xb[1] + 1.9, yy(2) + 1.8, .62, .46, 5, -.12)
    s.table(ou(2, 2, 1.7, 2.6), '#a86a3a'); s.chaise(ou(2, 2, 1.0, 2.5, 1.5), '#e8a03a')
    # salle de bains au troisieme : carreaux roses, lavabo, et la baignoire en equilibre
    y = yy(3) + .1; f.facette('carreaux', B, np.vstack([[xb[2] + .14, y], [xb[3] - .14, y], s.casse((xb[3] - .14, y + 1.75), (xb[2] + .14, y + 1.75), .3, (0, 1), .3)]), .012, lin('#f0a8b0'), tol=TO); bo('laque', B, xb[2] + .75, y + .82, .24, .6, .18, .44, cre * 1.1, .04); bo('laque', B, xb[2] + .75, y + .38, .12, .16, .74, .16, cre * 1.05, .03); f.facette('verre', B, [(xb[2] + .5, y + 1.2), (xb[2] + 1.0, y + 1.2), (xb[2] + .9, y + 1.75), (xb[2] + .5, y + 1.85)], .03, '#ffffff', 5); f.tube('laiton', B, [(xb[2] + .75, y + .92, .1), (xb[2] + .75, y + 1.05, .14), (xb[2] + .75, y + 1.0, .24)], .015, '#c79a3a', 5, 6, seul=(0,)); s.porte(B, xb[2] + 2.5, y, '#4a7a8a')
    # baignoire posee penchee sur le haut du mur vert, bord a moins de 20 cm devant la facade ; trois tuyaux la retiennent : deux depuis le mur du fond, un le long du refend, et son ecoulement pend devant le mur
    xm = xb[2] + 1.85; h_ = yy(3); z = zf - .43; M = X(F, T(xm, h_ + .11, z), RY(.05), RZ(-.05), RX(.32)); s.baignoire(M); cu = '#c07a3a'
    for x0, x1, v in ((-.95, -.6, .5), (.95, .62, .52)): f.tube('laiton', F, [(xm + x0, y + .1, za + .1), (xm + x0, y + .5, za + .5), (xm + x0, h_ + .95, z - 1.1), (xm + x1, h_ + .98, z - .55), (xm + x1, h_ + .6, z - .36)], .035, cu, 7, 6, seul=(0, 1))
    f.tube('laiton', F, [(xb[3] - .2, h_ + 1.5, z - .9), (xb[3] - .22, h_ + 1.1, z - .1), (xm + 1.0, h_ + .62, z + .1), (xm + .84, h_ + .5, z + .05)], .035, cu, 7, 6, seul=(0, 1)); [f.boite('fer', F, (xb[3] - .16, h_ + v, z - w), (.12, .09, .09), '#5a4a44', .01, 'xXyYZ', 6, seul=(0, 1)) for v, w in ((1.45, .85), (1.15, .2))]
    f.tube('tole', F, [(xm - .5, h_ + .16, zf - .1), (xm - .52, h_ + .1, zf + .1), (xm - .5, h_ - .25, zf + .09), (xm - .46, h_ - .55, zf + .12)], .04, '#7a6a5a', 7, 7, seul=(0, 1))
    s.lit(ou(2, 4, 1.0, 1.2), '#e8788c', '#4f7fc0'); s.porte(B, xb[2] + 2.45, yy(4) + .1, '#3f7f74', ouv=.8); s.tableau(B, xb[2] + 1.6, yy(4) + 1.9, .5, .4, 2, .2)
    # poutres tombees sur le tas, comme dans la maquette
    s.rampant(F, (xb[0] + 1.35, 3.25, za + 2.4), (xb[0] + 2.0, .5, zf - .5), .2, -.1, .1, lin(BOIS) * 1.2, seul=(0, 1, 2)); s.rampant(F, (xb[1] - .3, 3.2, za + 2.6), (xb[1] - .45, .6, zf - .6), .2, -.1, .1, lin(BOIS) * 1.1); s.rampant(F, (xb[1] + 2.2, 3.2, za + 2.8), (xb[1] + .4, 1.0, zf - .5), .18, -.09, .09, lin(BOIS) * 1.15)
    for i, k in ((1, 3), (2, 5)): s.rampant(F, (xb[i] + .3 * l, yy(k) - .1, zf - 1.5), (xb[i] + .6 * l, yy(k) - 1.2, zf + .45), .18, -.09, .09, lin(BOIS), seul=(0, 1, 2))   # comme dans la maquette
    li = s.casse((xb[0], zf - .1), (xb[3], zf - .1), .2, (0, -1), .3); S_ = X(F, T(0, .1, 0), UP); f.facette('bois', S_, np.vstack([[xb[0], za], [xb[3], za], li[::-1]]) * [1, -1], 0, lin(SAPIN) * .85, tol=TO); f.tranche('beton', S_, li * [1, -1], -.1, 0, lin(BETON) * .7, seul=(0, 1), tol=TO)
    s.gravats(debris, [c['mur'], '#c9bfae', '#5fb0c8', '#b8aa96', '#f5c95a', '#e8788c', c['mur']], fers=7)
