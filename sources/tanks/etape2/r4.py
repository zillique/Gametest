"""R4, primeurs a toit creve : memes volumes, memes etages par travee (1, 1 et 2 niveaux) et memes couleurs que plan.json et la maquette. construit(forge, immeuble, zones des images, enseignes)
Une boutique basse et longue, jaune et turquoise : vitrine eclatee de cinq metres, stores rayes en lambeaux, etals de legumes, plafond tombe en pente au milieu du magasin ; un seul bout de premier etage."""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, norme
from outils_ruine import *
def construit(f, b, Z, enseignes, debris=None):
    s = Ruine(f, b, Z); c, F, G, B, q, r, u_, bo, yy, xb, zf, za, l, h, h0 = s.c, s.F, s.G, s.B, s.q, s.r, s.u, s.bo, s.yy, s.xb, s.zf, s.za, s.l, s.h, s.h0; w = s.w
    mur, tur, acc, toit = lin(c['mur']) * .98, lin(c['menuiserie']) * 1.05, lin(c['accent']), lin(c['toit']); cre, vert, faience = lin(CREME), lin('#2f8f7a'), lin('#dfe8dc'); lw, wh = .46 * l, .52 * h
    # ------------------------------------------------------------ facade : une seule vitrine de 5,5 m, un trumeau, une porte et une petite baie
    V0, V1, V2, V3 = -w / 2 + .44, 1.16, 2.04, w / 2 - .44; yv = h0 - .75
    s.pan(G, xb[0], 0, xb[2], yy(1), mur, trous=[(V0, .66, V1, yv)], g=0, h=1, ligne=s.crete(xb[0], xb[2], [4.56, 4.3, 4.4, 4.55, 4.65, 4.8, 4.8, 4.75, 4.5, 4.48, 4.45, 4.42, 4.45, 4.25]), dos=cre, us=2)
    s.pan(G, xb[2], 0, xb[3], yy(1), mur, trous=[(V2, .0, 3.02, yv), (3.4, .66, V3, yv)], d=0, dos=cre, us=2); t = ((xb[2] + xb[3]) / 2 - lw / 2, yy(1) + h * .28, (xb[2] + xb[3]) / 2 + lw / 2, yy(1) + h * .28 + wh)
    s.pan(G, xb[2], yy(1), xb[3], yy(2), mur, trous=[t], g=.42, d=.3, h=1, ligne=s.crete(xb[2], xb[3], [7.7, 7.55, 7.62, 7.62, 7.4, 7.6, 7.5]), dos=cre, us=3); s.fenetre(G, *t, tur, '#c98f55', acc, .2, casse=2)
    s.harpe(xb[3] - .01, 0, yy(1), [.42, .37, .5, .46])
    # soubassement de carreaux rouges, bandeau turquoise sous le haut du mur, montants fins de la vitrine
    for x0, x1 in ((V0 - .4, V1 + .4), (3.36, V3 + .4)): f.facette('carreaux', G, [(x0, .02), (x1, .02), (x1, .6), (x0, .6)], .012, acc * 1.05, k=1.3); bo('pierre', G, (x0 + x1) / 2, .65, -.05, x1 - x0, .07, .22, tur, .015)
    for x0, x1 in ((xb[0], -3.5), (1.05, xb[3])): bo('boispeint', G, (x0 + x1) / 2, h0 - .02, .06, x1 - x0, .2, .2, tur, .02); f.coulure(G, x0, x1, h0 - .14, .7, 1.2)
    bo('boispeint', G, -1.2, h0 - .1, .05, 4.6, .12, .16, tur, .02)
    for x, y1, se in ((V0 + .03, yv, (0, 1, 2)), (-2.62, yv, (0, 1, 2)), (-.86, 1.75, (0, 1)), (V1 - .03, yv, (0, 1, 2)), (3.43, yv, (0, 1)), (V3 - .03, yv, (0, 1))): f.poutre('boispeint', G, (x, .66, -.18), (x + (.05 if y1 < 2 else 0), y1, -.18), .07, -.04, .04, tur, .012, ferme=True, seul=se)
    for x0, x1, y, dy in ((V0, V1, yv - .04, 0), (V0, V1, .7, 0), (V0, -2.62, 2.42, 0), (-2.62, -1.1, 2.42, -.16), (3.4, V3, yv - .04, 0), (3.4, V3, .7, 0)): f.poutre('boispeint', G, (x0, y, -.18), (x1, y + dy, -.18), .07, -.04, .04, tur, .012, ferme=True, seul=(0, 1))
    for co in ([(V0 + .06, .73), (-3.2, .73), (-3.5, 1.15), (-3.9, 1.0), (-4.1, 1.75), (V0 + .06, 2.1)], [(-2.68, .73), (-2.68, 1.3), (-2.95, .95), (-3.1, .73)], [(-2.56, .73), (-1.5, .73), (-1.75, .98), (-2.2, .9), (-2.4, 1.6), (-2.56, 1.75)], [(-2.56, 2.36), (-2.56, 2.0), (-2.2, 2.3), (-1.6, 2.27)], [(V1 - .06, .73), (V1 - .06, 1.5), (.75, .9), (.35, .73)], [(V1 - .06, yv - .08), (.6, yv - .08), (.9, 2.6), (V1 - .06, 2.2)], [(3.47, .73), (4.3, .73), (4.0, 1.1), (3.7, 1.0), (3.47, 1.8)]): f.facette('verre', G, co, -.17, '#ffffff', 5)
    # porte turquoise : chassis haut et vantail ouvert, vitre en morceaux
    [f.poutre('boispeint', G, (*p, -.2), (*e, -.2), .08, -.05, .05, tur, .012, ferme=True, seul=(0, 1)) for p, e in (((V2 + .04, 0), (V2 + .04, yv)), ((2.98, yv), (2.98, 0)), ((V2, 2.3), (3.02, 2.3)), ((V2, yv - .04), (3.02, yv - .04)))]
    M = X(G, T(2.94, .1, -.24), RY(-1.25), T(-.42, 0, 0)); [bo('boispeint', M, *p, 0, *e, .045, tur * 1.1, .008, 'xXyYzZ', (0, 1)) for p, e in (((-.36, 1.08), (.11, 2.14)), ((.36, 1.08), (.11, 2.14)), ((0, .36), (.64, .7)), ((0, 2.1), (.64, .1)))]; f.facette('verre', M, [(-.3, .72), (.3, .72), (.3, 1.5), (.05, 1.0), (-.3, 1.2)], 0, '#ffffff', 5)
    # ------------------------------------------------------------ enseigne
    e = enseignes[0]; S = X(G, T(e['u'], e['y'], .13)); L_, H_ = e['l'], e['h']; bo('tole', S, 0, 0, 0, L_, H_, .05, vert, .012, 'xXyYZ'); [bo('laque', S, 0, v * (H_ / 2 - .03), .034, L_ - .02, .035, .02, cre, .006, 'yYZ', (0, 1)) for v in (-1, 1)]; s.lettres(S, 'PRIMEURS', -1.96, -.19, .38, .5, cre * 1.1, .085, .055, {3: (.0, .0, 0), 4: (.5, .03, -.09), 6: (-.08, 0, 0)}); f.coulure(S, -2., 2., .1, .4, .9)
    # ------------------------------------------------------------ stores rayes, chacun a sa facon : toile rouge et creme en bandes, dechirees de bas en haut, sur des bras de fer
    for i, xc, tete in ((0, -3.2, 3), (2, 3.2, 8)):
        n = 9; e_ = 2.2 / n
        for m in range(n):
            x0 = xc - 1.1 + m * e_; bas = m >= 7; mort = {0: (3, 6), 2: (2, 7)}[i]; co = (acc if m % 2 else cre) * u_(.9, 1.1); fin = [1, .78, 1, .45, .9, 1, .3, .95, 1][(m + i) % 9]
            y0, z0, y1, z1 = 2.95 if i == 0 else 3.1, .17 if i == 0 else .05, (2.6 if not bas else 2.36), (.98 if not bas else .8); P = []
            for v in (0, .35, .7, 1): v_ = v * fin; P.append([[x0 + a * e_ + .02 * math.sin(v * 5 + m), y0 + (y1 - y0) * v_ - .05 * math.sin(v_ * math.pi) * (1 + a * (m % 2)), z0 + (z1 - z0) * v_] for a in (0, .5, 1)])
            y_, z_ = P[-1][1][1], P[-1][1][2]; P.append([[x0 + a * e_ * .96 + .03 * (m % 3 - 1), y_ - (.06 + .08 * ((m * 7) % 5) / 4) * (1.2 if a == .5 else 1), z_ + .015] for a in (0, .5, 1)])
            f.nappe('toile', G, P, [[[0, .75, .65]] * 3] * 4 + [[[0, .1, 1]] * 3], [[[a * e_, v * .3] for a in (0, .5, 1)] for v in range(5)], co, 8, seul=(0, 1, 2), lod=(None, ([0, 3, 4], [0, 2], None), ([0, 3], [0, 2], None)), mini=(0, 0, 0))
        for x, y1, z1 in ((xc - 1.1, 2.57, .97), (xc + .55, 2.57, .97), (xc + 1.1, 2.33, .8)): f.tube('fer', G, [(x, 2.93 if i == 0 else 3.08, .02), (x, y1, z1)], .016, FER, 5, 5, seul=(0, 1)); f.tube('fer', G, [(x, 2.35, .02), (x, (y1 + 2.95) / 2, z1 * .5)], .012, FER, 4, 4, seul=(0,))
        f.tube('fer', G, [(xc - 1.12, 2.57, .97), (xc + .57, 2.57, .97)], .018, FER, 5, 5, seul=(0, 1)); i and bo('boispeint', G, xc, 3.16, .06, 2.3, .1, .12, tur * .9, .02, seul=(0, 1))
    # ------------------------------------------------------------ mur du fond et cotes : faience du magasin, puis l'etage au papier vert
    for i in range(3): s.pan(B, xb[i], .1, xb[i + 1], yy(1), cre * .95, E=.22, us=2, **(dict(h=1, ligne=s.crete(xb[i], xb[i + 1], [[4.1, 4.1, 4.5, 4.5, 4.3, 4.25, 4.15], [5.1, 5.35, 5.2, 5.1, 4.7, 4.5, 4.15]][i])) if i < 2 else {}), dos=mur * .85)
    s.pan(B, xb[2], yy(1), xb[3], yy(2), cre, E=.22, h=1, ligne=s.crete(xb[2], xb[3], [7.9, 8.4, 8.6, 8.35, 8.15, 7.85, 7.6]), g=0, d=0, dos=mur * .85); s.papier(B, xb[2] + .02, yy(1) + .24, xb[3] - .02, yy(2) - .25, .007, 4, haut=.4)
    for x0, x1 in ((xb[0] + .05, -1.45), (-.4, xb[3] - .05)): f.facette('carreaux', B, np.vstack([[x0, .1], [x1, .1], s.casse((x1, 1.75), (x0, 1.75), .3, (0, 1), .3)]), .012, faience, tol=TO)
    f.facette('carreaux', B, [(xb[0] + .05, 1.9), (-2.3, 1.9), (-2.3, 2.02), (xb[0] + .05, 2.02)], .013, tur * .9, seul=(0, 1)); s.porte(B, -.92, .1, '#3f6a60', ouv=.8)
    M = s.ME(xb[0]); s.pan(s.MO(xb[0] - .12), za, 0, za + 3.45, yy(1), mur * .95, E=.24, g=0, d=.35, h=.5, dos=cre, us=2); D = s.MO(xb[0] - .12); bo('boispeint', D, 1.5, 1.05, .035, 1.2, 2.1, .11, tur * .85, .015, 'xXYZ'); [bo('boispeint', D, 1.5 + v * .26, y_, .095, .4, .8, .015, tur * 1.15, .005, 'xXyYZ', (0,)) for v in (-1, 1) for y_ in (.6, 1.55)]; f.coulure(D, .9, 2.1, 2.3, -1.2, .8); f.facette('carreaux', s.ME(xb[0] + .12), [(-za - 3.0, .1), (-za, .1), (-za, 1.8), (-za - 2.7, 1.8), (-za - 2.85, 1.2)], .012, faience, tol=TO)
    # flanc ouest, vu entre les etais de R5 ; et le mur de l'etage qui donne sur le vide du magasin
    M = s.ME(xb[3] + .12); s.pan(M, -zf, 0, -za, yy(1), mur * .95, E=.24, g=0, d=0, dos=cre, us=3); s.refend(xb[3] + .12, 1, 1, za + 3.5, .5, mur * .95, E=.24, haut=.18, y1=yy(2) + .1, us=2); s.porte(M, -1.72, yy(1) + .1, '#3f7f74', ouv=-1.25)
    M, g, (a, e) = s.refend(xb[2] - .12, 1, -1, za + 3.5, .55, cre, E=.24, haut=.18, y1=yy(2) + .1, us=0); s.papier(M, a + .02, yy(1) + .3, e - .65, yy(2) - .3, .008, 6, d=.45, haut=.5, taches=2); s.porte(M, za + 1.0, yy(1) + .12, '#8a3f34'); s.tableau(M, za + 2.1, yy(1) + 1.75, .62, .5, 2, .15); s.radiateur(M, za + 1.75, yy(1) + .12, 8)
    bo('bois', M, (a + e) / 2 - .2, yy(1) - .02, .05, e - a - .5, .14, .12, BOIS, .01, seul=(0, 1)); [s.barre('bois', M, (a + .4 + t * .55, yy(1) - .03, .02), (a + .4 + t * .55, yy(1) - .05 - u_(0, .06), u_(.2, .7)), .11, lin(BOIS) * u_(.8, 1.2), (0, 1) if t % 2 else (0,), .15) for t in range(6)]
    # ------------------------------------------------------------ toits et planchers : au milieu, tout est descendu
    s.plancher(0, 1, 1.1, .75, True, sol='beton', col=BETON); s.plancher(2, 1, 0, 0, droit=True, z1=zf - .35); s.plancher(2, 2, .9, .45, True, sol='beton', col=BETON); s.plancher(1, 1, .7, 3.1, True, sol='beton', col=BETON)
    a0, z0, y0, z1, y1 = 0, za + 1.05, 3.5, zf - 1.25, .75; D_ = math.hypot(z1 - z0, y0 - y1); an = math.atan2(y0 - y1, z1 - z0); P = X(F, T(0, y0, z0), RX(an))   # z local le long de la pente
    lg = s.casse((xb[1] + .15, D_), (xb[1] + .1, .0), .3, (1, 0), .3); ld = s.casse((xb[2] - .15, 0), (xb[2] - .3, D_), .45, (-1, 0), .3); co = np.vstack([ld, s.casse((ld[-1, 0], D_), (lg[0, 0], D_), .5, (0, -1), .25)[1:-1], lg])   # (x, z)
    f.facette('platre', X(P, T(0, -.12, 0), DOWN), co, 0, cre * .85, tol=TO); f.facette('beton', X(P, T(0, .1, 0), UP), co * [1, -1], 0, lin(BETON) * .95, tol=TO); f.tranche('beton', X(P, UP), (co * [1, -1])[::-1], -.12, .1, lin(BETON) * .8, tol=TO, ferme=True)
    ha = s.casse((xb[1] + .5, D_ * .1), (xb[1] + .62, D_ * .72), .4, (1, 0), .25); hb = s.casse((ha[-1, 0], D_ * .74), (xb[2] - .75, D_ * .9), .35, (0, -1), .22); hc = s.casse((xb[2] - .7, D_ * .88), (xb[2] - .5, D_ * .1), .5, (-1, 0), .25); f.facette('carreaux', X(P, T(0, .1, 0), UP), np.vstack([ha, hb[1:-1], hc]) * [1, -1], .02, toit * 1.05, tol=TO, k=1.6)   # carrelage de la terrasse, reste accroche
    for m in range(9): x_, z_ = u_(xb[1] + .5, xb[2] - .6), D_ * u_(.5, .97); s.bo('brique', X(P, T(x_, .1 + .05, z_), RY(u_(0, 3))), 0, 0, 0, .22, .1, .11, lin(BRIQUE) * u_(.8, 1.2), .008, 'xXyYzZ', (0, 1) if m % 3 == 0 else (0,))
    for m in range(6): x = xb[1] + .5 + m * .42; s.barre('bois', P, (x, -.2, .1), (x + .05, -.2, D_ - .5 - .4 * r()), .1, lin(BOIS) * u_(.8, 1.3), (0, 1) if m % 2 else (0,), .15)
    for m in range(6): p = P @ [xb[1] + .4 + m * .45, .0, D_ - .35, 1]; s.fer(np.eye(4), p[:3], (P[:3, :3] @ [u_(-.4, .4), .3, 1]), .7, (0, 1) if m % 2 else (0,))
    for m in range(5): s.fer(F, (xb[1] + .5 + m * .5, yy(1), za + 1.2), (u_(-.3, .3), -.5, 1), .6)
    s.rampant(F, (-1.9, .15, zf - 1.0), (-1.2, 3.55, za + 1.6), .18, -.09, .09, lin(BOIS) * 1.2); s.rampant(F, (1.75, 3.6, za + 2.0), (1.05, .2, zf - .7), .18, -.09, .09, lin(BOIS) * 1.1)
    # ------------------------------------------------------------ bloc arriere
    s.arriere(0, mur * .9, .9, ((-1, 0),)); s.arriere(1, mur * .88, .7); s.arriere(2, mur * .9, .8, ((1, 0),)); BR = X(F, T(0, 0, -s.d / 2), RY(math.pi)); s.porte(BR, 3.0, .02, tur); bo('boispeint', BR, -.6, 1.9, .01, 1.2, 1.1, .06, tur * .8, .01); bo('boispeint', BR, -3.2, 1.9, .01, 1.2, 1.1, .06, tur * .8, .01)
    # ------------------------------------------------------------ etals : gradins de bois, cageots pleins, balance, comptoir
    tomate, orange_, salade, auber, citron, chou = (lin(k) for k in ('#d8301f', '#f08a1e', '#6fae3a', '#5a2f6a', '#f2cf3a', '#b8d48a'))
    def cageot(M, genre, plein=8, a=.56, b_=.38, hh=.2):
        ra = {0: .062, 1: .066, 2: .12, 3: .055, 4: .055, 5: .11}[genre]; col = (tomate, orange_, salade, auber, citron, chou)[genre]; bs = lin(SAPIN) * u_(.85, 1.2); bo('bois', M, 0, .02, 0, a, .03, b_, bs * .8, .004, 'xXyYzZ', (0,))
        for v in (-1, 1): bo('bois', M, 0, hh * .3, v * b_ / 2, a, hh * .36, .02, bs, .004, 'xXyYzZ', (0, 1)); bo('bois', M, 0, hh * .8, v * b_ / 2, a, hh * .34, .02, bs * 1.1, .004, 'xXyYzZ', (0,)); bo('bois', M, v * a / 2, hh * .5, 0, .025, hh, b_, bs * .95, .004, 'xXyYzZ', (0, 1))
        bo('plastique', M, 0, hh * .55, 0, a - .04, hh * .5, b_ - .04, col * .8, .03, 'YZz', (0, 1))
        nx = max(2, int(a / ra / 2.1)); nz = max(1, int(b_ / ra / 2.1)); k = 0
        for i in range(nx):
            for j in range(nz):
                k += 1
                if r() < .12 or k > plein: continue
                x, z = (i + .5) / nx * (a - .06) - a / 2 + .03, (j + .5) / nz * (b_ - .06) - b_ / 2 + .03; e = ra * u_(.9, 1.12); f.tour_('plastique' if genre not in (2, 5) else 'toile', X(M, T(x, hh * .78 + .02 * r(), z), RZ(u_(-.4, .4))), [(e, 0), (e * .8, e * .62), (0, e * (.9 if genre != 3 else 1.5))], col * u_(.8, 1.2), 6, 8, seul=(0,))
    for k, (z, y, p) in enumerate(((zf - .72, .78, .5), (zf - 1.22, 1.06, .5))):   # deux gradins le long de la vitrine
        for x0, x1 in ((-4.3, -1.75),) if k == 0 else ((-4.3, -2.1),): bo('bois', F, (x0 + x1) / 2, y, z, x1 - x0, .04, p, lin(SAPIN) * .95, .008); bo('boispeint', F, (x0 + x1) / 2, y - .1, z + p / 2, x1 - x0, .16, .03, vert, .006, seul=(0, 1)); [s.barre('bois', F, (x, .1, z), (x, y, z), .07, lin(BOIS), (0, 1)) for x in (x0 + .08, x1 - .08)]
        for m in range(4 if k == 0 else 3): cageot(X(F, T(-3.98 + m * .63, y + .025, z), RY(u_(-.06, .06)), RX(.16)), (m * 2 + k * 3 + (m > 1)) % 6, 24)
    for x, y, z, ry, rx, g in ((-1.35, .12, zf - .75, .5, 0, 1), (.55, .12, zf - .65, -.3, 0, 0), (.62, .34, zf - .68, -.1, .06, 4), (3.95, .75, zf - .62, .05, .1, 2), (3.9, .12, zf - 1.35, .4, 0, 5), (3.35, .12, zf - 1.9, .2, 0, 3)): cageot(X(F, T(x, y, z), RY(ry), RX(rx)), g, 20)
    bo('bois', F, 3.95, .72, zf - .62, .9, .04, .5, SAPIN, .008); [s.barre('bois', F, (3.95 + v * .38, .1, zf - .62), (3.95 + v * .38, .72, zf - .62), .07, BOIS, (0, 1)) for v in (-1, 1)]
    M = X(F, T(-1.0, .3, zf - .55), RY(.6), RZ(1.25)); cageot(M, 0, 0)   # vide, sur la tranche ; ses tomates ont roule
    for m in range(16): x, z = u_(-1.7, .3), zf - u_(.42, 1.3); e = u_(.05, .068); f.tour_('plastique', T(*(F @ [x, .1 + e * .2, z, 1])[:3]), [(e * .7, -e * .2), (e, e * .5), (e * .7, e * 1.2), (0, e * 1.55)], (tomate, orange_, citron)[m % 3 if m > 9 else 0] * u_(.85, 1.1), 6, 8, seul=(0,))
    M = X(F, T(3.2, .1, za + 1.0)); bo('boispeint', M, 0, .5, 0, 2.2, 1.0, .6, tur, .015); bo('pierre', M, 0, 1.03, .02, 2.35, .06, .7, cre, .02); [bo('boispeint', M, v * .72, .5, .31, .62, .72, .02, tur * 1.25, .006, 'xXyYZ', (0,)) for v in (-1, 0, 1)]; bo('fonte', M, -.55, 1.17, 0, .42, .2, .34, acc, .04); f.tour_('laiton', X(M, T(-.55, 1.28, 0)), [(.05, 0), (.05, .1), (.2, .14), (.23, .19), (0, .16)], '#c79a3a', 12, 8, seul=(0, 1)); bo('fonte', M, .5, 1.24, -.05, .45, .36, .34, lin('#3a4a50'), .03); bo('laque', M, .5, 1.46, .02, .4, .14, .2, cre, .01)
    for y, x0, x1 in ((2.15, xb[2] + .5, xb[3] - .35), (2.62, xb[2] + .5, xb[3] - .35), (2.3, -4.4, -2.6)):   # etageres du fond : bocaux et boites
        bo('bois', B, (x0 + x1) / 2, y, .16, x1 - x0, .04, .3, SAPIN, .006, 'xXyYZ', (0, 1))
        for m in range(int((x1 - x0) / .21)):
            if r() < .3: continue
            x = x0 + .12 + m * .21; co = (acc, vert, citron, cre, orange_)[int(r() * 5)] * .9; e = u_(.05, .075); f.tour_('laque', X(B, T(x, y + .02, .17)), [(e, 0), (e, .15 + .08 * (m % 2)), (e * .6, .19 + .08 * (m % 2)), (0, .2 + .08 * (m % 2))], co, 7, 8, seul=(0,))
        bo('laque', B, (x0 + x1) / 2, y + .11, .1, x1 - x0 - .3, .15, .06, vert * .7, .01, 'xXYZ', (1,))
    # regimes de bananes pendus au plafond de la travee est, lampe emaillee
    for x, z in ((-3.9, zf - 1.9), (-3.2, zf - 1.7)): f.tube('fer', F, [(x, yy(1) - .1, z), (x, 3.0, z)], .008, FER, 4, 3, seul=(0,)); [f.tube('plastique', F, [(x, 3.02 - .1 * (m // 6), z), (x + .1 * math.cos(m * 1.05), 2.93 - .1 * (m // 6), z + .1 * math.sin(m * 1.05)), (x + .13 * math.cos(m * 1.05), 2.8 - .1 * (m // 6), z + .13 * math.sin(m * 1.05))], [.022, .026, .01], citron, 5, 6, seul=(0, 1) if m % 3 == 0 else (0,)) for m in range(12)]
    f.tour_('laque', X(F, T(3.0, 2.72, zf - 1.6), RZ(.1)), [(.02, .3), (.05, .18), (.25, .06), (.22, 0), (0, .03)], vert, 12, 8); f.tube('fer', F, [(2.98, 3.0, zf - 1.6), (2.97, yy(1) - .1, zf - 1.6)], .008, FER, 4, 3, seul=(0,))
    # chambre de l'etage : lit de fer bleu, armoire ; un rideau sort par la fenetre
    y = yy(1) + .1; s.lit(X(F, T(2.4, y, za + 1.35)), '#3f7fae', '#d8d0b8'); s.armoire(X(F, T(4.0, y, za + .4)), '#c9803a'); s.chaise(X(F, T(3.2, y, za + 2.9), RY(2.5)), '#3f8f86')
    # diable de livraison appuye au trumeau, cagettes vides empilees
    M = X(F, T(1.6, .1, zf - .75), RY(math.pi)); [s.f.tube('fer', M, [(v * .2, .12, -.05), (v * .2, .9, .1), (v * .2, 1.25, .2)], .02, acc * .9, 5, 5, seul=(0, 1)) for v in (-1, 1)]; [bo('fer', M, 0, y_, z_, .4, .03, .03, acc * .9, .006, 'xXyYzZ', (0,)) for y_, z_ in ((.5, .02), (.85, .1), (1.2, .19))]; bo('fer', M, 0, .12, .1, .44, .025, .28, acc * .9, .005, 'xXyYzZ', (0, 1)); [f.tour_('plastique', X(M, T(v * .26, .12, -.08), RZ(math.pi / 2)), [(0, -.03), (.11, -.03), (.11, .03), (0, .03)], '#2a2628', 10, 6) for v in (-1, 1)]
    # sol : damier creme du magasin
    li = s.casse((xb[0], zf - .1), (xb[3], zf - .1), .22, (0, -1), .3); S_ = X(F, T(0, .1, 0), UP); f.facette('carreaux', S_, np.vstack([[xb[0], za], [xb[3], za], li[::-1]]) * [1, -1], 0, '#d9b98a', tol=TO); f.tranche('beton', S_, li * [1, -1], -.1, 0, lin(BETON) * .7, seul=(0, 1), tol=TO)
    s.gravats(debris, ['#b9b0a2', c['mur'], '#c4bbab', '#b0a798', c['mur'], '#3f8f86'])
