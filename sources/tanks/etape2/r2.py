"""R2, ossature de beton nue de la rue des ruines : memes volumes, memes etages par travee (6, 4 et 3 niveaux) et memes couleurs que plan.json et la maquette. construit(forge, immeuble, zones des images, enseignes)
Repere de l'immeuble : x vers l'est, z vers la rue (poteaux a z = 4,44), planchers de 4,6 m derriere. Un immeuble moderne : poteaux et poutres peints en orange, dalles cassees d'ou sortent les fers, murs peints et jamais de papier ni de brique de refend. On voit a travers."""
import math, json, os, numpy as np
from forge import T, RX, RY, RZ, X, lin, hasard, norme
import gravats
BETON, ROUILLE, FER, BOIS, SAPIN, ORANGE = '#b3aa9c', '#8a4a2a', '#4a423c', '#7a4a30', '#c98f55', '#e8560f'
UP, DOWN = RX(-math.pi / 2), RX(math.pi / 2)   # dessus : (x, y) -> (x, -z) ; dessous : (x, y) -> (x, z)
DUS, SOUS = .13, -.13   # dessus et dessous d'une dalle, autour de la hauteur de l'etage
def construit(f, b, Z, enseignes, debris=None):
    c = b['couleurs']; w, d, h, h0 = b['largeur'], b['profondeur'], b['h_etage'], b['h_rdc']; N = b['profil']; l = w / 3; zf = d / 2; za = zf - 4.6; F = X(T(b['x'], 0, b['z']), RY(math.radians(b['orientation']))); q = np.random.default_rng(b['graine'] * 31 + 7); r = q.random; u_ = q.uniform; f.usure = []
    yy = lambda k: 0. if k <= 0 else h0 + (k - 1) * h; xb = [-w / 2 + i * l for i in range(4)]; XC = [xb[0] + .2, xb[1] - .19, xb[2] - .19, xb[3] - .2]; NL = [N[0], max(N[0], N[1]), max(N[1], N[2]), N[2]]; ZP, ZQ = zf - .25, za + .2   # lignes de poteaux : devant et contre le mur du fond
    mur, rou, ble, clair, be = lin(c['mur']), lin(c['menuiserie']) * .95, lin(c['accent']), lin('#e8a070'), lin(BETON); TO = (0, .08, .28)
    f.regle = lambda P, n, dn, seul: 12 if P[..., 1].min() < 15 else 4
    G = X(F, T(0, 0, zf)); B = X(F, T(0, 0, za)); ME = lambda x: X(F, T(x, 0, 0), RY(math.pi / 2)); MO = lambda x: X(F, T(x, 0, 0), RY(-math.pi / 2))
    var = lambda k, a=.08: lin(k) * (1 + (r() - .5) * 2 * a)
    def use(M, x, y, z, ra, fo=1.): f.usure.append(np.r_[(M @ [x, y, z, 1])[:3], ra, fo])   # la, la peinture est tombee : beton nu
    def bo(m, M, x, y, z, a, b_, c_, col, bis=.006, faces='xXyYZ', seul=(0, 1), **o): f.boite(m, M, (x, y, z), (a, b_, c_), col, bis, faces, seul=seul, **o)
    def barre(m, M, a, b_, e, col, seul=(0, 1), g=None): f.poutre(m, M, a, b_, e, -(g or e) / 2, (g or e) / 2, col, min(e * .2, .012), ferme=True, bouts=(True, True), haut=(0, 1, .01) if abs(b_[1] - a[1]) < .8 * math.dist(a, b_) else (1, 0, .01), seul=seul)
    def casse(p0, p1, amp, cote, pas=.2):   # bord de beton casse : grands eclats francs, jamais des dents regulieres
        p0, p1, cote = (np.array(v, float) for v in (p0, p1, cote)); n = max(2, round(np.linalg.norm(p1 - p0) / pas)); t = np.sort(np.r_[0, (np.arange(1, n) + q.uniform(-.4, .4, n - 1)) / n, 1]); g = max(3, n // 3); m = np.interp(t, np.linspace(0, 1, g), q.random(g)) * .7 + q.random(n + 1) * .3; return p0 + (p1 - p0) * t[:, None] + cote * (amp * m)[:, None]
    def fer(p, v, lo, seul=(0,), tord=.3, chute=-.14, ra=.011, n=4):   # un fer a beton tordu qui sort d'une cassure
        L = [np.array(p, float)]; v = norme(np.array(v, float))
        for k in range(4): v = norme(v + q.normal(0, tord, 3) + [0, chute, 0]); L.append(L[-1] + v * lo * u_(.2, .3))
        f.tube('fer', F, L, ra, lin(ROUILLE) * u_(.8, 1.4), n, 4, seul=seul)
    # ------------------------------------------------------------ poteaux : peints etage par etage, orange vif et orange passe comme dans la maquette, la peinture part par plaques
    CASSE = (3, 2)   # poteau de devant, ligne et niveau : il est rompu, son haut pend par ses fers
    for j in range(4):
        for k in range(NL[j]):
            y0, y1 = yy(k), yy(k + 1); co = rou if k % 2 else clair   # d'un etage a l'autre sans jour
            if (j, k) != CASSE:
                f.poutre('beton', F, (XC[j], y0, ZP), (XC[j], y1, ZP), .38, -.19, .19, co, .03, ferme=True)
                use(F, XC[j] + u_(-.2, .2), u_(y0, y1), ZP + .19, u_(.25, .55), .85)
                if (j * 3 + k) % 4 == 1:   # eclat au milieu du poteau : le beton est parti, les fers se voient
                    ym = u_(y0 + .7, y1 - .7); bo('beton', F, XC[j] + .02, ym, ZP + .185, .24, .5, .02, be * .85, .004, 'xXyYZ', (0,)); [f.tube('fer', F, [(XC[j] + s, ym - .27, ZP + .19), (XC[j] + s * 1.2, ym, ZP + .222), (XC[j] + s, ym + .27, ZP + .19)], .012, '#b0693f', 4, 4, seul=(0,)) for s in (-.07, .08)]
            f.poutre('beton', F, (XC[j], y0, ZQ), (XC[j], y1, ZQ), .38, -.2, .19, co * .92, .03, seul=(0, 1, 2) if j in (0, 3) else (0, 1)); use(F, XC[j], u_(y0, y1), ZQ + .19, .6, .8)
        # poutres de cote, de la rue au mur du fond, sous chaque dalle
        for k in range(1, NL[j] + 1): f.poutre('beton', F, (XC[j], yy(k), ZP - .18), (XC[j], yy(k), ZQ + .18), .3, -DUS + .01, .36, be * (.86 + .14 * r()) if (k + j) % 3 else rou * .9, .02, ferme=True, haut=(0, -1, 0), bouts=((j, k) == (3, 3), False)); use(F, XC[j], yy(k) - .2, u_(ZQ, ZP), .7, .7)
            # au rez-de-chaussee, la peinture claire est partie par plaques franches : beton nu dessous
        for m in range(4): y = [.3, 1.15, 2.0, 2.8][m] + u_(-.2, .2); t = u_(-.1, .1); g = u_(.09, .17); a_ = np.sort(u_(0, 6.28, 7)); f.facette('beton', X(F, T(XC[j] + (0 if m % 2 else -.1901), 0, ZP + (.1901 if m % 2 else 0))) if m % 2 else X(F, T(XC[j] - .1901, 0, ZP), RY(-math.pi / 2)), [(t * .6 + math.cos(v) * g * (.7 + .3 * r()) * .8, y + math.sin(v) * g * 2.1) for v in a_], .003, be * .8, seul=(0,))
        # attentes : le poteau depasse un peu la derniere dalle, ses quatre fers montent en l'air
        for zp, se in ((ZP, (0, 1)), (ZQ, (0,))):
            if (j, zp) == (3, ZP): continue
            y = yy(NL[j]); hs = [.45, .55, .33, .5][j]; f.poutre('beton', F, (XC[j], y - .02, zp), (XC[j] + .01, y + hs, zp), .36, -.18, .18, be, .03, ferme=True, bouts=(False, True), seul=(0, 1, 2) if zp == ZP else (0, 1)); [fer((XC[j] + a * .12, y + hs - .04, zp + e * .12), (-.2 * r() if j else .2 * r(), 1, (-.2 if zp == ZP else .05) * r()), u_(.5, .95) if zp == ZP else u_(.3, .5), se, .07, -.03, .014) for a in (-1, 1) for e in (-1, 1)]
    # le poteau rompu
    j, k = CASSE; y0, y1 = yy(k), yy(k + 1) + SOUS; x = XC[j]; f.poutre('beton', F, (x, y0, ZP), (x - .02, y0 + .85, ZP), .38, -.19, .19, clair, .03, ferme=True, bouts=(False, True)); use(F, x, y0 + .8, ZP, .4, .9); Q = X(F, T(x - .16, y1 - .12, ZP - .06), RZ(-.21), RX(.12)); f.poutre('beton', Q, (0, 0, 0), (0, -1.22, 0), .37, -.185, .185, clair, .03, ferme=True, bouts=(True, True)); use(Q, 0, -1.1, .18, .5, .95)
    iF = np.linalg.inv(F); dans = lambda M, *p: (iF @ M @ [*p, 1])[:3]   # place dans le repere de l'immeuble
    for a in (-1, 1):   # les quatre fers relient les deux morceaux
        for e in (-1, 1): f.tube('fer', F, [(x + a * .11, y0 + .81, ZP + e * .11), (x + a * .24, y0 + 1.1, ZP + e * .16), dans(Q, a * .13, -1.36, e * .12), dans(Q, a * .11, -1.18, e * .11)], .013, ROUILLE, 4, 5, seul=(0, 1) if e > 0 else (0,))
    # ------------------------------------------------------------ poutres de devant : entieres, ou rompues avec leurs fers
    ROMPUE = {(2, 1): .45, (1, 3): .62, (2, 3): .3}   # travee, etage : part qui tient encore du cote ouest
    for i in range(3):
        for k in range(1, N[i] + 1):
            a, e = XC[i] + .19, XC[i + 1] - .19; y = yy(k) - .15; P_ = [(a, e, 0, 0)]
            if (i, k) in ROMPUE: t = a + (e - a) * ROMPUE[i, k]; P_ = [(a, t, 0, -.06)] + ([(e - .34, e, -.03, 0)] if (i, k) != (2, 3) else [])
            if (i, k) == (0, N[0]): continue   # tout en haut la maquette n'a pas de poutre de devant
            for n, (p, s, dp, ds) in enumerate(P_):
                f.poutre('beton', F, (p, y + dp, zf - .2), (s, y + ds, zf - .2), .42, -.15, .15, rou, .03, ferme=True, bouts=(n == 1, n == 0 and len(P_) + ((i, k) in ROMPUE) > 1)); use(F, u_(p, s), y + u_(-.2, .2), zf - .05, u_(.3, .65), .85)
                if (i, k) in ROMPUE: v = -1 if n else 1; [fer((p if n else s, y + ds + m * .13, zf - .2 + o * .08), (v, -.2 * m - .1, .1 * o), u_(.6, 1.1), (0, 1) if m > 0 else (0,), .22, -.2, .013) for m in (-1, 1) for o in (-1, 1)]
            f.coulure(G, a, e, yy(k) - .36, .9, 1.)
    # ------------------------------------------------------------ dalles : bord casse, ferraillage qui traverse les trous
    NU = lambda i, k: (i + k) % 3 == 0   # ces planchers sont nus dans la maquette : rien que le beton
    TROU = {(0, 3): (1.5, .35), (1, 2): (1.9, .6), (2, 1): (2.2, .75), (1, 1): (.7, .2), (0, 5): (.8, .1), (2, 2): (1.0, .5), (1, 3): (1.0, .15), (0, 1): (.45, 0), (0, 2): (.1, 0), (0, 4): (.1, 0)}   # (profondeur du trou, retrait de tout le bord)
    BORD = {}
    for i in range(3):
        for k in range(1, N[i] + 1):
            a, e = xb[i], xb[i + 1]; haut = k == N[i]; am, re = ([.6, 1.1, .8][i], .5) if haut else TROU[i, k]; z1 = zf - .32 - re; li = casse((a, z1), (e, z1), am, (0, -1), .24); BORD[i, k] = li; y = yy(k); co = be * u_(.88, 1.05)
            f.facette('beton', X(F, T(0, y + SOUS, 0), DOWN), np.vstack([[a, za], [e, za], li[::-1]]), 0, co * .95, tol=TO); f.facette('beton', X(F, T(0, y + DUS, 0), UP), np.vstack([[a, za], [e, za], li[::-1]]) * [1, -1], 0, co * .95, tol=TO, seul=(0, 1, 2) if haut else (0, 1)); f.tranche('beton', X(F, UP), li * [1, -1], y + SOUS, y + DUS, co * .8, tol=TO)
            pas = .3; n = int((e - a) / pas)
            for m in range(n):   # fers dans l'epaisseur : ils sortent de la cassure ; dans les grands trous, quelques-uns vont encore jusqu'a la poutre
                x = a + (m + .5) * pas + u_(-.05, .05); z = np.interp(x, li[:, 0] + np.arange(len(li)) * 1e-6, li[:, 1]); lo = zf - .3 - z
                if lo > .5 and m % 3 == 1 and not haut and (i, k) not in ROMPUE: f.tube('fer', F, [(x, y - .02, z - .05), (x + u_(-.06, .06), y - .05 - .1 * r(), z + lo * .5), (x, y - .03, zf - .28)], .011, ROUILLE, 4, 4, seul=(0,))
                elif m % 2 == 0 or haut: fer((x, y - .02, z - .05), (u_(-.35, .35), u_(-.5, .25), 1), min(max(.4, lo * .9), 1.1), (0, 1) if haut and m % 3 == 0 else (0,), .3, -.16)
            if lo > .5 and am > 1.2 and not haut: zm = z1 - am * .35; f.tube('fer', F, [(a + .3, y - .03, zm), ((a + e) / 2, y - .09, zm + .05), (e - .3, y - .04, zm)], .011, ROUILLE, 4, 4, seul=(0,))
        for k in range(1, N[i] + 1):   # chants vus de cote : a l'ouest, et la ou la travee voisine est plus basse
            for s, x, vu in ((-1, xb[i], i == 0), (1, xb[i + 1], i == 2 or k > N[i + 1])):
                if vu: ze = BORD[i, k][0 if s < 0 else -1, 1]; A = MO(x) if s < 0 else ME(x); u0, u1 = sorted((-s * za, -s * ze)); f.facette('beton', A, [(u0, yy(k) + SOUS), (u1, yy(k) + SOUS), (u1, yy(k) + DUS), (u0, yy(k) + DUS)], 0, be * .9)
    # plafonds de platre peint, tombes vers la rue
    for i in range(3):
        for k in range(1, N[i] + 1):
            if NU(i, k - 1): continue
            a, e = xb[i] + .2, xb[i + 1] - .2; zp = min(BORD[i, k][:, 1]) - .15; pl = casse((e, zp), (a, zp), 1.5, (0, -1), .22); f.facette('beton', X(F, T(0, yy(k) + SOUS - .012, 0), DOWN), np.vstack([[a, za + .02], [e, za + .02], pl]), 0, lin('#efe6d2') * .9, tol=TO, seul=(0, 1))
    # ------------------------------------------------------------ mur du fond : peinture unie a deux tons (bas brillant, filet, haut clair), beton nu la ou le plancher est nu, et des fenetres sur le ciel tout en haut
    n_ = 0
    for i in range(3):
        a, e = xb[i], xb[i + 1]
        for k in range(N[i]):
            y0, y1 = yy(k) + (DUS if k else .1), yy(k + 1) + SOUS; co = lin(b['papiers'][n_ % 10]); n_ += 1; der = k == N[i] - 1; xm = (a + e) / 2 + .1; fen = [(xm - .55, y0 + .95, xm + .55, y0 + 2.2)] if der else []
            if NU(i, k): f.plan('beton', B, a, y0, e, y1, 0, be * [.96, .9, .78], fen); [bo('beton', B, (a + e) / 2, y0 + t, .004, l - .4, .025, .012, be * .6, .003, 'yYZ', (0,)) for t in (.95, 1.9)]
            else:
                pa = co * .5 + lin('#f4ead2') * .5; yd = y0 + 1.15; f.plan('beton', B, a, y0, e, yd, 0, co * .92, [(fe[0], fe[1], fe[2], yd + .1) for fe in fen]); f.plan('beton', B, a, yd, e, y1, 0, pa, [(fe[0], yd - .1, fe[2], fe[3]) for fe in fen]); f.poutre('beton', B, (a + .2, yd, 0), (e - .2, yd, 0), .05, 0, .012, co * .45, .004, seul=(0,)); f.poutre('boispeint', B, (a + .2, y0 + .06, 0), (e - .2, y0 + .06, 0), .12, 0, .025, pa * .8, .008, seul=(0,))
            for _ in range(2): use(B, u_(a, e), u_(y0, y1), 0, u_(.3, .7), .8)
            for X0, Y0, X1, Y1 in fen:   # le ciel derriere
                f.creux('beton', B, X0, Y0, X1, Y1, 0, .22, pa if not NU(i, k) else be)
                for p, s in (((X0 + .03, Y0), (X0 + .03, Y1)), ((X1 - .03, Y1), (X1 - .03, Y0)), ((X0, Y1 - .03), (X1, Y1 - .03)), ((X0, Y0 + .03), (X1, Y0 + .03)), ((xm, Y0), (xm, Y0 + .5 + .7 * (i == 0)))): f.poutre('boispeint', B, (*p, -.13), (*s, -.13), .06, 0, .05, ble, .01, ferme=True, seul=(0, 1))
        # derriere le dernier etage, le mur est a l'air libre des deux cotes ; son haut est casse
        yt = yy(N[i]) + DUS; hz = casse((e, yt + [.4, 0, 0][i]), (a, yt + [.4, 0, 0][i]), [.9, .75, .9][i], (0, 1), .26); hz[:, 1] = np.maximum(hz[:, 1], yt + [.45, .06, .06][i]); f.facette('beton', B, np.vstack([[a, yt - .02], [e, yt - .02], hz]), 0, mur * .95, tol=TO); f.tranche('beton', B, hz, -.22, 0, be * .85, tol=TO, seul=(0, 1)); y0 = yy(max(1, N[i] - 1)); Y0 = yy(N[i] - 1) + DUS + .95; X_ = -((a + e) / 2 + .1); D_ = X(F, T(0, 0, za - .22), RY(math.pi)); f.plan('beton', D_, -e, y0, -a, yt, 0, mur * .9, [(X_ - .55, Y0, X_ + .55, Y0 + 1.25)]); f.facette('beton', D_, np.vstack([[-e, yt - .02], [-a, yt - .02], hz[::-1] * [-1, 1]]), 0, mur * .9, tol=TO, seul=(0, 1) if i else (0, 1, 2))
        for s, x, bas in ((-1, a, yy(N[i - 1]) if i and N[i - 1] < N[i] else 0 if i == 0 else None), (1, e, yy(N[i + 1]) if i < 2 else 0)):
            if bas is not None: A = ME(x) if s > 0 else MO(x); u0, u1 = sorted((-s * za, -s * (za - .22))); f.plan('beton', A, u0, bas, u1, hz[-1 if s < 0 else 0, 1], 0, be * .85)
    # ------------------------------------------------------------ bloc arriere : jaune clair, bandes de beton a chaque etage. Le flanc ouest se voit de loin par-dessus R3
    zr = -d / 2; BR = X(F, T(0, 0, zr), RY(math.pi))
    for i in range(3):
        a, e = xb[i], xb[i + 1]; hb = yy(max(1, N[i] - 1)); f.plan('beton', BR, -e, 0, -a, hb, 0, mur * .85); f.facette('beton', X(F, T(0, hb, 0), UP), [(a, -za + .2), (e, -za + .2), (e, -zr), (a, -zr)], 0, be * .75, 4, tol=TO); hr = casse((-a, hb), (-e, hb), .7, (0, 1), .3); hr[:, 1] = np.maximum(hr[:, 1], hb + .08); f.facette('beton', BR, np.vstack([[-e, hb - .02], [-a, hb - .02], hr]), 0, mur * .85, tol=TO, seul=(0, 1)); f.facette('beton', X(F, T(0, 0, zr + .25)), np.vstack([[a, hb], [e, hb], (hr * [-1, 1])[::-1]]), 0, be * .8, tol=TO, seul=(0, 1)); f.tranche('beton', BR, hr, -.25, 0, be * .85, tol=TO, seul=(0, 1)); f.plan('beton', ME(e), -zr - .25, hb - .02, -zr, hr[-1, 1], 0, be * .8); f.plan('beton', MO(a), zr, hb - .02, zr + .25, hr[0, 1], 0, be * .8)
        for k in range(1, N[i] - 1): bo('beton', BR, -(a + e) / 2, yy(k), .03, l, .3, .06, be * .9, seul=(0,)); bo('boispeint', BR, -(a + e) / 2, yy(k) + 1.55, .01, 1.1, 1.2, .03, ble * .8, faces='xXYZ', seul=(0,))
        for s, x, bas in ((-1, a, 0 if i == 0 else None), (1, e, yy(max(1, N[i + 1] - 1)) if i < 2 else 0)):
            if bas is None: continue
            A = ME(x) if s > 0 else MO(x); u0, u1 = sorted((-s * zr, -s * (za - .2))); f.plan('beton', A, u0, bas, u1, hb, 0, mur); [use(A, u_(u0, u1), u_(max(bas, 3.6), hb), 0, u_(.5, 1.2), .85) for _ in range(6 if i == 0 else 3)]; hc = casse((u1, hb), (u0, hb), .6, (0, 1), .28); hc[:, 1] = np.maximum(hc[:, 1], hb + .08); f.facette('beton', A, np.vstack([[u0, hb - .02], [u1, hb - .02], hc]), 0, mur, tol=TO, seul=(0, 1, 2) if s < 0 else (0, 1)); f.facette('beton', X(F, T(x - s * .25, 0, 0), RY(-s * math.pi / 2)), np.vstack([[-u1, hb - .02], [-u0, hb - .02], (hc * [-1, 1])[::-1]]), 0, be * .7, tol=TO, seul=(0, 1)); f.tranche('beton', A, hc, -.25, 0, be * .8, tol=TO, seul=(0, 1))
            for k in range(1, 9):
                if bas + .3 < yy(k) < hb: bo('beton', A, (u0 + u1) / 2, yy(k), .02, u1 - u0, .32, .05, be, .01, seul=(0, 1, 2) if i == 0 else (0, 1)); f.coulure(A, u0, u1, yy(k) - .16, .9, 1.1)
                if i == 0 and k < 5:   # fenetres du flanc : cadre bleu, vitre noire ou planches clouees
                    y = yy(k) + 1.6; xm = -2.9 + .1 * (k % 2); bo('beton', A, xm, y, .004, 1.1, 1.25, .012, lin('#2b2a2c'), .002, 'Z', (0, 1, 2)); [f.poutre('boispeint', A, p, t, .08, -.01, .05, ble, .01, seul=(0, 1)) for p, t in (((xm - .55, y - .64, 0), (xm - .55, y + .64, 0)), ((xm + .55, y + .64, 0), (xm + .55, y - .64, 0)), ((xm - .6, y + .62, 0), (xm + .6, y + .62, 0)))]; bo('beton', A, xm, y - .68, .06, 1.35, .1, .16, be * 1.1); f.coulure(A, xm - .6, xm + .6, y - .74, 1., 1.2)
                    if k in (2, 3): [barre('bois', A, (xm - .66, y - .35 + m * .36, .07), (xm + .66, y - .3 + m * .36 + u_(-.12, .12), .07), .17, lin(SAPIN) * u_(.7, 1.), g=.03) for m in range(3)]
    # ------------------------------------------------------------ les deux seuls murs de facade, travee ouest, etages 2 et 4 : jaune clair, fenetre a cadre orange
    x0, x1 = xb[0], xb[1]; xc = (x0 + x1) / 2; lw, wh = .46 * l, h * .52
    for k in (2, 4):
        y0, y1 = yy(k), yy(k + 1); X0, X1, Y0, Y1 = xc - lw / 2, xc + lw / 2, y0 + h * .28, y0 + h * .28 + wh; xj = x1 - .4; f.plan('beton', G, x0, y0 + .02, xj, y1 - .36, 0, mur, [(X0, Y0, X1, Y1)]); f.creux('beton', G, X0, Y0, X1, Y1, 0, .33, mur * .9); f.plan('beton', X(G, T(0, 0, -.33), RY(math.pi)), -xj, y0 + .02, -x0, y1 - .36, 0, mur * .7, [(-X1, Y0, -X0, Y1)])
        bd = casse((x1, y0 + .02), (x1, y1 - .36), .38, (-1, 0), .2); bd[:, 0] = np.maximum(bd[:, 0], xj + .02); f.facette('beton', G, np.vstack([[xj, y0 + .02], bd, [xj, y1 - .36]]), 0, mur, tol=TO); f.tranche('beton', G, bd, -.33, 0, be * .85, tol=TO); hh_ = casse((bd[-1, 0], y1 - .36), (x0, y1 - .36), .34, (0, 1), .22); f.facette('beton', G, np.vstack([[x0, y1 - .38], [bd[-1, 0], y1 - .38], hh_]), 0, mur, tol=TO); f.tranche('beton', G, hh_, -.33, 0, be * .85, tol=TO, seul=(0, 1)); f.plan('beton', MO(x0), zf - .33, y0 + .02, zf, y1 - .36, 0, mur * .95); f.plan('beton', X(G, T(0, y0 + .02, 0), DOWN), x0, -.33, x1 - .1, 0, 0, mur * .8)
        for t in ((x1 - .2, y0 + 1.1, .4), (x0 + .1, y0 + .2, .45)): use(G, t[0], t[1], 0, t[2], .85)
        for s in (-1, 1): bo('beton', G, xc + s * (lw / 2 + .1), (Y0 + Y1) / 2, .04, .2, wh + .3, .12, rou, .012, 'xXyYZ', (0, 1))
        bo('beton', G, xc, Y1 + .14, .05, lw + .5, .26, .16, rou, .012, seul=(0, 1, 2)); bo('beton', G, xc, Y0 - .06, .08, lw + .5, .14, .24, rou, .012, seul=(0, 1, 2)); f.coulure(G, X0 - .2, X1 + .2, Y0 - .13, .8, 1.3)
        for p, s in (((X0 + .03, Y0), (X0 + .03, Y1)), ((X1 - .03, Y1), (X1 - .03, Y0)), ((X0, Y1 - .03), (X1, Y1 - .03)), ((X0, Y0 + .04), (X1, Y0 + .04)), ((X0, Y0 + .95), (X1, Y0 + .95 - .1 * (k == 4)))): f.poutre('boispeint', G, (*p, -.2), (*s, -.2), .06, 0, .06, clair, .01, seul=(0, 1))
        for p in ([(X0 + .06, Y0 + .08), (X0 + .5, Y0 + .08), (X0 + .06, Y0 + .7)], [(X1 - .06, Y1 - .06), (X1 - .5, Y1 - .06), (X1 - .06, Y1 - .45)]): f.facette('verre', G, p, -.17, '#ffffff', 5)
        V = X(G, T(xc + lw * .75, (Y0 + Y1) / 2, .08), RZ([0, 0, .2, 0, -.05][k])); lv = lw * .45; bo('boispeint', V, 0, 0, 0, lv, wh, .035, ble, .004, 'xXyYzZ'); [bo('boispeint', V, 0, t * wh * .24, .025, lv * .8, wh * .19, .02, ble * 1.2, .004, 'xXyYZ', (0,)) for t in (-1.5, -.5, .5, 1.5)]
    # ------------------------------------------------------------ ce qui pend des derniers planchers, a la place exacte des poutres de la maquette : un vieux madrier, un morceau de poteau, un bout de poutre
    for i in range(3):
        a = xb[i]; yt = yy(N[i]); p, s = np.array((a + .3 * l, yt, zf - 1.5)), np.array((a + .6 * l, yt - 1.2, zf + .5)); f.poutre('bois' if i == 0 else 'beton', F, p, s, .2, -.1, .1, lin(BOIS) * 1.2 if i == 0 else [0, clair, rou][i], .02, ferme=True, bouts=(True, True), haut=(0, 1, .01))
        if i: [fer(s - (s - p) * .02 + [m * .06, .02, 0], (.2 * m, -.8, .3), .32, (0,), .2, -.3, .012) for m in (-1, 1)]; [f.tube('fer', F, [p + (s - p) * .04 + [m * .06, .05, 0], p + [m * .1, .2, -.1], p + [m * .16, DUS + .02, -.5]], .012, ROUILLE, 4, 4, seul=(0,)) for m in (-1, 1)]
    # morceau de dalle qui pend dans la travee du milieu, retenu par ses fers
    Q = X(F, T(.35, yy(3) - .72, zf - 1.25), RZ(-.34), RX(.5)); co = np.array([(-.62, -.42), (.1, -.5), (.6, -.3), (.55, .22), (.2, .45), (-.5, .38)]); f.facette('beton', X(Q, UP), co, .1, be, tol=TO, seul=(0, 1)); f.facette('beton', X(Q, UP), co, -.1, be * .9, tol=TO, dos=True, seul=(0, 1)); f.tranche('beton', X(Q, UP), co, -.1, .1, be * .8, ferme=True, tol=TO, seul=(0, 1))
    for x_, z_ in ((-.4, -.36), (0, -.42), (.42, -.3)): p = dans(Q, x_, .05, z_); f.tube('fer', F, [p, p + [0, .22, -.12], (p[0] - .03, yy(3) - .05, p[2] - .2)], .013, ROUILLE, 4, 5, seul=(0, 1))
    # ------------------------------------------------------------ escalier de beton a nu, etage 3 de la travee ouest : il monte et s'arrete dans le vide
    E_ = X(F, T(xb[0] + .55, yy(3) + DUS, za + .3)); n = 11; g, m_ = .24, .172; pr = [(0, 0)] + [p for t in range(n) for p in ((t * g, (t + 1) * m_), ((t + 1) * g, (t + 1) * m_))]; bas = [(n * g + .05, n * m_ - .2), (n * g - .15, n * m_ - .34), (.3, 0)]
    for s, M in ((1, X(E_, T(.95, 0, 0), RY(-math.pi / 2), RY(math.pi))), (-1, X(E_, RY(-math.pi / 2)))): f.facette('beton', M, np.array(pr + bas) * [-1 if s > 0 else 1, 1], 0, be * .95, tol=(0, .05, .2))
    M = X(E_, T(.95, 0, 0), RY(-math.pi / 2)); f.tranche('beton', M, np.array(pr), 0, .95, be * 1.05, sens=-1, seul=(0, 1), tol=(0, .05, .2)); f.tranche('beton', M, np.array([pr[-1]] + bas), 0, .95, be * .85, sens=-1, tol=(0, .05, .2)); [fer((xb[0] + .65 + t * .18, yy(3) + DUS + n * m_ - .12, za + .3 + n * g), (0, .3, 1), .7, (0, 1), .25, -.1, .013) for t in range(5)]
    f.tube('fer', E_, [(.98, .95, .1), (.98, .95 + .172 * 6, .1 + .24 * 6), (1.05, 2.45, 2.1), (1.3, 2.5, 2.6)], .02, ble, 5, 5, seul=(0, 1)); [f.tube('fer', E_, [(.98, .17 * (t + 1), .1 + .24 * t), (.98, .95 + .172 * t, .1 + .24 * t)], .012, ble, 4, 4, seul=(0,)) for t in range(0, 8, 2)]
    # ------------------------------------------------------------ bache orange tendue du haut de la travee ouest jusqu'au toit de celle du milieu, son pan de devant claque dans le vide
    xs = np.linspace(XC[1] + .2, XC[2] + .12, 8); te = (xs - xs[0]) / (xs[-1] - xs[0]); hx = 15.15 - 2.35 * te - .42 * np.sin(te * math.pi); hx[-1] = 12.72; zs = [za + .25, za + 1.6, za + 3.0, zf - .16]; pend = np.array([2.35, 1.9, 2.15, 1.45, 1.62, 1.05, 1.2, .75]); P = []
    for z in zs: P.append([[x, y - .16 * math.sin((z - za) / 4.4 * math.pi) * math.sin(t * math.pi), z] for x, y, t in zip(xs, hx, te)])
    for v in (.12, .55, 1.): P.append([[x + .1 * v * math.sin(m * 2.1), y - v * o, zf + .02 + .1 * v * math.sin(m * 1.7 + 1) * (v > .2)] for m, (x, y, o) in enumerate(zip(xs, hx, pend))])
    P = np.array(P); No = norme(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); No *= np.sign(No[..., 1:2] + No[..., 2:3] + 1e-9); pli = 1 + .10 * np.sin(np.arange(8) * 2.4)[None, :, None] - .05 * (np.arange(7) % 2)[:, None, None]; f.nappe('toile', F, P, No, P[..., :2], lin(ORANGE) * pli, 12, seul=(0, 1, 2), lod=(None, None, ([0, 3, 6], [0, 2, 4, 7], None)), mini=(0, 0, 0))
    for p, s in (((xs[0] - .02, 15.1, zf - .2), (XC[1], 15.5, ZP + .2)), ((xs[-1], 12.72, zf - .16), (XC[2] + .15, 12.55, ZP + .2)), ((xs[0], 15.1, za + .3), (XC[1], 15.4, za + .3))): f.tube('plastique', F, [p, (np.array(p) + s) / 2 + [0, -.03, 0], s], .012, '#e8dcc0', 4, 4, seul=(0,))
    # ------------------------------------------------------------ pieces : un immeuble des annees soixante, chaque meuble au bord du vide
    def coin(i, k, x, z, a=0., p=0.): return X(F, T(xb[i] + x, yy(k) + DUS + .003 if k else .1, za + z), RY(a), RX(p))
    fin = lambda i, k, x: float(np.interp(xb[i] + x, BORD[i, k][:, 0] + np.arange(len(BORD[i, k])) * 1e-6, BORD[i, k][:, 1])) - za   # ou s'arrete la dalle, compte depuis le mur du fond
    creme, inox = lin('#f1e8d2'), lin('#b9bfc1')
    def pieds(M, a, b_, y, col, e=.035, m='fer'): [f.poutre(m, M, (s * a, y, t * b_), (s * a * 1.08, 0, t * b_ * 1.08), e, -e / 2, e / 2, col, .004, haut=(0, 0, 1), seul=(0, 1)) for s in (-1, 1) for t in (-1, 1)]
    def chaise(M, co): bo('plastique', M, 0, .45, 0, .42, .03, .42, co, .006); bo('plastique', X(M, T(0, .68, -.2), RX(-.14)), 0, 0, 0, .42, .4, .025, co, .006); pieds(M, .17, .17, .44, inox, .024)
    def porte(i, k, x, co): y = yy(k) + (DUS if k else .1); bo('boispeint', B, xb[i] + x, y + 1.02, .012, .98, 2.1, .03, creme * .85, .006, 'xXYZ'); bo('boispeint', B, xb[i] + x, y + 1., .035, .8, 2.0, .03, co, .006, 'xXYZ'); bo('laiton', B, xb[i] + x + .32, y + 1., .07, .1, .03, .04, '#b08038', .004, seul=(0,))
    def radiateur(M, x, y, n=7): [bo('fonte', M, x + t * .085, y + .4, .09, .065, .58, .12, creme * .95, .01, seul=(0, 1) if t % 3 == 0 else (0,)) for t in range(n)]
    # 0,0 : hall ouvert, a demi enseveli ; boites aux lettres bleues, porte de la cage
    [bo('tole', B, xb[0] + 1.75 + (t % 3) * .31, 1.35 + (t // 3) * .33, .1, .28, .3, .2, [ble, ble * .75, rou][(t * 5) % 3], .008) for t in range(6)]; porte(0, 0, .95, ble * .7)
    # 0,1 : cuisine : carrelage, refrigerateur bleu, evier, table rouge et chaise qui bascule
    z = fin(0, 1, 1.5); f.plan('carreaux', B, xb[0] + .2, yy(1) + DUS + .9, xb[0] + 1.5, yy(1) + DUS + 1.75, .013, '#f0e6c8'); M = coin(0, 1, .85, .42); bo('boispeint', M, 0, .43, 0, 1.25, .84, .56, rou * .9, .008); bo('zinc', M, 0, .87, .01, 1.3, .04, .6, inox, .006); [bo('boispeint', M, t * .31, .43, .29, .57, .7, .02, rou * 1.15, .006, 'xXYZ', (0,)) for t in (-1, 1)]; bo('boispeint', M, .0, 2.0, -.06, 1.25, .6, .34, creme, .008); [bo('boispeint', M, t * .31, 2., .12, .57, .54, .02, ble, .006, 'xXyYZ', (0,)) for t in (-1, 1)]
    M = coin(0, 1, 1.95, .45, -.12); bo('laque', M, 0, .8, 0, .66, 1.58, .62, ble * 1.15, .05); bo('laque', M, 0, 1.18, .325, .6, .74, .05, ble * 1.3, .02); bo('laque', M, 0, .42, .325, .6, .7, .05, ble * 1.3, .02); bo('zinc', M, -.22, 1.05, .37, .04, .36, .03, inox, .005, seul=(0,))
    M = coin(0, 1, 1.05, z - .62, .1); bo('laque', M, 0, .74, 0, 1.15, .045, .72, rou, .008); pieds(M, .45, .27, .72, inox); chaise(coin(0, 1, 1.95, z - .12, .5, .2), creme); f.tour_('laque', X(M, T(.2, .765, .1)), [(0, 0), (.09, 0), (.1, .13), (.03, .19), (0, .2)], ble, 9, 8, seul=(0,)); f.tour_('laque', X(F, T(xb[0] + 1.3, yy(2) + SOUS - .75, za + 2.3), RZ(.12)), [(.22, 0), (.18, .1), (.05, .2), (.02, .24)], creme, 12, 8); f.tube('plastique', F, [(xb[0] + 1.33, yy(2) + SOUS - .52, za + 2.3), (xb[0] + 1.36, yy(2) + SOUS, za + 2.3)], .008, '#22201e', 4, 3, seul=(0,))
    # 0,2 et 0,4 : chambres derriere les murs de facade
    porte(0, 2, .8, creme * .9); M = coin(0, 2, 1.8, .5); bo('boispeint', M, 0, .95, 0, .95, 1.9, .55, ble * .8, .01); porte(0, 4, 1.8, rou * .8); M = coin(0, 4, .85, .45); bo('boispeint', M, 0, .9, 0, .9, 1.8, .5, lin('#90b87c'), .01); k = 4; xr = xc - lw / 2; a, b_, c_, d_ = Z['rideau']; t = np.linspace(0, 1, 9); Y1 = yy(4) + h * .8
    f.nappe('rideau', G, [[[xr + .06 + (.5 - .12 * v) * u + .04 * v, Y1 - .06 - v * 1.3 * (1 - .22 * abs(math.sin(u * 7))), -.13 + .03 * math.sin(u * 19) + .24 * v * v] for u in t] for v in (0, .5, 1)], [[[-.7 * math.cos(u * 19), .1, 1] for u in t]] * 3, [[[a + (c_ - a) * u * .6, d_ + (b_ - d_) * v] for u in t] for v in (0, .5, 1)], creme, 6, seul=(0, 1))
    # 0,5 : salon du dernier etage : canape rouge au bord du vide, television, lampadaire
    z = fin(0, 5, 1.0); M = coin(0, 5, 1.05, z - .52, .16); co = lin('#c22f2a'); bo('toile', M, 0, .32, 0, 1.75, .22, .75, co, .04); bo('toile', X(M, T(0, .62, -.34), RX(-.18)), 0, 0, 0, 1.75, .58, .18, co * 1.1, .05); [bo('toile', M, s * .84, .47, .02, .13, .34, .78, co * .9, .04) for s in (-1, 1)]; [bo('toile', M, s * .39, .47, .05, .74, .12, .62, co * 1.25, .04, seul=(0,)) for s in (-1, 1)]; pieds(M, .75, .3, .22, inox, .03)
    M = coin(0, 5, 2.0, .5, -.3); bo('bois', M, 0, .3, 0, .8, .06, .42, '#a8683c', .006); pieds(M, .33, .16, .28, BOIS, .03, 'bois'); bo('boispeint', M, 0, .6, 0, .68, .5, .4, '#8a5230', .012); bo('plastique', M, -.07, .6, .2, .46, .38, .03, '#31403f', .02); f.tube('fer', M, [(0, .85, 0), (.22, 1.3, .05)], .008, inox, 4, 3, seul=(0,)); f.tube('fer', M, [(0, .85, 0), (-.2, 1.28, .02)], .008, inox, 4, 3, seul=(0,)); porte(0, 5, .55, creme)
    # 1,0 : laverie du rez-de-chaussee : quatre machines a hublot, une renversee
    f.plan('carreaux', B, xb[1] + .2, .1, xb[2] - .2, 1.5, .012, '#9fd0c4')
    for t in range(4):
        M = coin(1, 0, .55 + t * .67, .42) if t < 3 else X(coin(1, 0, 1.9, 1.85, .7), T(0, .3, 0), RZ(1.52), T(0, -.42, 0)); bo('laque', M, 0, .44, 0, .6, .86, .58, creme, .012); bo('laque', M, 0, .79, .295, .58, .13, .02, [ble, rou, ble, rou][t], .004, 'xXyYZ', (0,)); f.tour_('zinc', X(M, T(0, .4, .29), RX(math.pi / 2)), [(.21, 0), (.215, .035), (.16, .05)], inox, 14, 8); f.tour_('vitrage', X(M, T(0, .4, .29), RX(math.pi / 2)), [(.165, .03), (0, .045)], '#2c3f48', 10, 8)
    # 1,1 : chambre d'enfants : lits superposes jaunes qui penchent vers la rue, ballon, armoire
    z = fin(1, 1, .9); M = coin(1, 1, .82, z - 1.05, .0, .07); ja = lin('#f2bd2e'); [f.poutre('boispeint', M, (s * .47, 0, t * .96), (s * .47, 1.75, t * .96), .07, -.035, .035, ja, .008, ferme=True, haut=(0, 0, 1), seul=(0, 1)) for s in (-1, 1) for t in (-1, 1)]
    for y, cv in ((.38, ble), (1.32, rou)): [bo('boispeint', M, s * .47, y, 0, .04, .16, 1.9, ja * .95) for s in (-1, 1)]; [bo('boispeint', M, 0, y + .04 + .1 * (s < 0), s * .96, .9, .2, .04, ja) for s in (-1, 1)]; bo('toile', M, 0, y + .06, 0, .88, .15, 1.86, creme, .03); bo('toile', M, .0, y + .12, .3, .94, .1, 1.2, cv, .03); bo('toile', M, 0, y + .18, -.7, .6, .1, .34, creme * 1.05, .03, seul=(0,))
    [f.poutre('boispeint', M, (.52, .3 + t * .27, .5), (.52, .3 + t * .27, .82), .04, -.015, .015, ja * .9, .004, haut=(1, 0, 0), seul=(0,)) for t in range(5)]; f.tour_('plastique', X(coin(1, 1, 1.75, z - .5), T(0, .12, 0)), [(.001, -.12), (.085, -.085), (.12, 0), (.085, .085), (.001, .12)], rou * 1.1, 10, 8); M = coin(1, 1, 2.0, .4); bo('boispeint', M, 0, .55, 0, .85, 1.08, .45, lin('#8fc6a8'), .01); [bo('boispeint', M, 0, .22 + t * .33, .235, .76, .28, .02, creme, .005, 'xXyYZ', (0,)) for t in range(3)]
    # 1,3 : le piano, a moitie dans le vide
    z = fin(1, 3, 1.1); M = coin(1, 3, 1.15, z - .22, .22, .05); no = lin('#2a1d1a'); bo('bois', M, 0, .62, -.12, 1.42, 1.2, .34, no * 2.2, .012); bo('bois', M, 0, 1.24, -.1, 1.5, .05, .42, no * 2.6, .01); bo('bois', M, 0, .66, .2, 1.42, .1, .34, no * 2.4, .01); [bo('bois', M, s * .67, .32, .27, .08, .62, .1, no * 2.2, .008) for s in (-1, 1)]; bo('plastique', M, 0, .722, .24, 1.26, .02, .2, '#f6efdc', .003); [bo('plastique', M, -.6 + t * .086, .737, .2, .035, .02, .12, '#1c1816', .002, 'xXyYZ', (0,)) for t in range(15) if t % 7 not in (2, 6)]; M = coin(1, 3, 1.6, z - .95, .7); bo('bois', M, 0, .45, 0, .5, .07, .34, no * 2.4, .01); pieds(M, .2, .12, .42, no * 2, .04, 'bois'); radiateur(X(B, T(0, yy(3) + DUS, 0)), xb[1] + .4, 0)
    # 2,0 : salon : fauteuil, poste, radiateur ; 2,1 : colonne d'eau et lavabo restes accroches ; 2,2 : lit bleu qui glisse vers la rue
    radiateur(B, xb[2] + .45, .15); porte(2, 0, 1.9, ble * .8); M = coin(2, 0, 1.3, 2.2, -.3); co = lin('#d98a2a'); bo('toile', M, 0, .32, 0, .72, .24, .7, co, .04); bo('toile', X(M, T(0, .7, -.32), RX(-.2)), 0, 0, 0, .7, .66, .15, co * 1.1, .04); [bo('toile', M, s * .38, .46, .02, .12, .3, .7, co * .9, .04) for s in (-1, 1)]; pieds(M, .28, .26, .2, BOIS, .04, 'bois')
    f.tube('fonte', F, [(xb[2] + .42, .1, za + .1), (xb[2] + .42, 5.2, za + .1), (xb[2] + .42, 9.6, za + .1)], .06, rou * .8, 8, 5, seul=(0, 1)); [f.tube('fonte', F, [(xb[2] + .42, y, za + .1), (xb[2] + .8, y + .06, za + .1), (xb[2] + 1.1, y + .1, za + .12)], .04, rou * .8, 6, 5, seul=(0, 1)) for y in (4.0, 7.0)]; M = X(B, T(xb[2] + 1.25, yy(1) + .95, .0)); bo('pierre', M, 0, 0, .22, .58, .16, .44, '#f2ede0', .04); bo('zinc', M, 0, .75, .015, .5, .6, .02, '#cfd8d8', .004); f.plan('carreaux', B, xb[2] + .7, yy(1) + DUS + .5, xb[3] - .6, yy(1) + DUS + 1.7, .013, '#a8c8dc')
    z = fin(2, 2, .9); M = coin(2, 2, .95, z - .62, .1, .16); bo('fer', M, 0, .3, 0, 1.0, .06, 1.95, inox * .8); bo('toile', M, 0, .43, .02, 1.0, .2, 1.92, creme, .05); bo('toile', M, 0, .5, .32, 1.08, .16, 1.32, ble, .04); bo('toile', M, 0, .59, -.7, .62, .12, .36, creme * 1.05, .05); f.tube('fer', M, [(-.5, 0, -.98), (-.5, .95, -.98), (.5, .95, -.98), (.5, 0, -.98)], .022, inox, 5, 5, seul=(0, 1)); f.tube('fer', M, [(-.5, 0, .98), (-.5, .62, .98), (.5, .62, .98), (.5, 0, .98)], .022, inox, 5, 5, seul=(0, 1)); M = coin(2, 2, 2.1, .4, -.05); bo('boispeint', M, 0, .95, 0, .75, 1.88, .5, creme * .9, .01)
    # cables qui pendent des planchers casses
    for x, y, z, lo in ((xb[1] + .5, yy(2) - .15, zf - 1.9, 1.3), (xb[2] + 1.6, yy(1) - .15, zf - 2.6, 1.2), (xb[0] + 2.0, yy(4) - .15, zf - 1., 1.6), (xb[1] + 1.9, yy(3) - .15, zf - 1.6, 1.8)): f.tube('plastique', F, [(x, y, z), (x + .05, y - lo * .3, z + .1), (x - .04, y - lo * .7, z + .12), (x + .12, y - lo, z + .05), (x + .22, y - lo * .9, z + .1)], .01, '#241f22', 4, 3, seul=(0,))
    # sols du rez-de-chaussee
    for i, (m, co) in enumerate((('beton', be * .85), ('carreaux', lin('#d8cfae')), ('beton', be * .8))): li = casse((xb[i], zf - .12), (xb[i + 1], zf - .12), .5, (0, -1), .25); S_ = X(F, T(0, .1, 0), UP); f.facette(m, S_, np.vstack([[xb[i], za], [xb[i + 1], za], li[::-1]]) * [1, -1], 0, co, tol=TO); f.tranche('beton', S_, li * [1, -1], -.1, 0, be * .7, seul=(0, 1), tol=TO)
    # ------------------------------------------------------------ gravats : les debris solides de la conduite, sur un tas de poussiere de beton
    I4 = np.eye(4)
    for t in debris or []:
        n, m = 7, 20; rr = np.linspace(0, 1.06, n); an = np.linspace(0, 2 * math.pi, m + 1); bo_ = 1 + .16 * np.array([math.sin(a * 3 + t['x']) + .7 * math.sin(a * 5 + 1) for a in an]) * .5; bo_ = np.minimum(bo_, 1) * .93; bo_[-1] = bo_[0]
        P = np.array([[[t['x'] + math.sin(a) * v * t['r'] * o, .108 + t['h'] * .62 * max(0, 1 - v) ** .8 * (1 + .12 * math.sin(a * 4 + v * 7)) + .02 * (1 - v), t['z'] + math.cos(a) * v * t['r'] * o] for a, o in zip(an, bo_)] for v in rr]); P[:, -1] = P[:, 0]; Nn = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); Nn *= np.sign(Nn[..., 1:2] + 1e-9); Nn[0] = 0, 1, 0; Nn[:, 0] = Nn[:, -1] = Nn[:, 0] + Nn[:, -1]; P[-1, :, 1] = np.where(P[-1, :, 2] > -4.6 - .001, .0, .09)
        col = np.array([[lin('#a8947c') * (.8 + .35 * r()) for _ in an] for _ in rr]); col[:, -1] = col[:, 0]; f.nappe('boue', I4, P, Nn, P[..., [0, 2]] * [1, -1], col, 12, lod=(None, (list(range(0, n, 2)), list(range(0, m + 1, 2)), None), ([0, 2, 4, 6], list(range(0, m + 1, 4)), None)), mini=(0, 0, 0)); gravats.pose(f, t['morceaux'], hasard(9), gravats.poussiere(t), 0, clairs={i: ['#b9b0a2', '#c4bbab', '#e0602c', '#b0a798', c['mur']][i % 5] for i, g in enumerate(t['morceaux']) if max(g[3:6]) > .42 and i % 3}); gravats.menus(f, t, np.random.default_rng(int(abs(t['x']) * 10)), int(8 * t['r'] ** 2))
        for _ in range(7): a = r() * 6.28; p = iF @ [t['x'] + math.cos(a) * .9, t['h'] * .5, t['z'] + math.sin(a) * .9, 1]; fer(p[:3], (math.cos(a) * .5, 1, math.sin(a) * .5), u_(.7, 1.2), (0, 1), .3, -.18, .014)
    f.regle = None
