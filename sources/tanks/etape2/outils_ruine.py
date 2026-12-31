"""Outils communs a R3, R4, R5 et R6 : pans de mur casses, planchers, refends, fenetres, lettres d'enseigne, meubles simples, tas de gravats. Rien ici n'est propre a un immeuble.
Repere : x vers la droite de la facade, z vers la rue (facade a z = zf), fond des pieces a z = za. La matiere d'un bord casse est a gauche quand on suit la ligne : a droite on monte, en haut on va vers les x negatifs, a gauche on descend."""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, hasard, norme
import gravats
BRIQUE, BETON, ROUILLE, FER, BOIS, SAPIN, CREME, INOX = '#b5583a', '#b3aa9c', '#8a4a2a', '#4a423c', '#7a4a30', '#c98f55', '#f1e8d2', '#b9bfc1'
UP, DOWN = RX(-math.pi / 2), RX(math.pi / 2)   # dessus : (x, y) -> (x, -z) ; dessous : (x, y) -> (x, z)
TO = (0, .08, .28)
# lettres en bandes de tole : traits dans un cadre large de 0,7 et haut de 1
TRAITS = {'C': [[(.64, .84), (.5, 1), (.2, 1), (.06, .8), (.06, .2), (.2, 0), (.5, 0), (.64, .16)]], 'I': [[(.35, 0), (.35, 1)]], 'N': [[(.07, 0), (.07, 1)], [(.07, 1), (.63, 0)], [(.63, 0), (.63, 1)]], 'E': [[(.08, 0), (.08, 1)], [(.08, 1), (.62, 1)], [(.08, .52), (.52, .52)], [(.08, 0), (.62, 0)]], 'M': [[(.03, 0), (.03, 1)], [(.03, 1), (.35, .35)], [(.35, .35), (.67, 1)], [(.67, 1), (.67, 0)]], 'A': [[(.04, 0), (.35, 1)], [(.35, 1), (.66, 0)], [(.16, .34), (.54, .34)]], 'P': [[(.08, 0), (.08, 1)], [(.08, 1), (.46, 1), (.62, .86), (.62, .64), (.46, .5), (.08, .5)]], 'R': [[(.08, 0), (.08, 1)], [(.08, 1), (.46, 1), (.62, .86), (.62, .64), (.46, .5), (.08, .5)], [(.36, .5), (.64, 0)]], 'U': [[(.06, 1), (.06, .2), (.2, 0), (.5, 0), (.64, .2), (.64, 1)]], 'S': [[(.62, .86), (.48, 1), (.2, 1), (.07, .86), (.07, .66), (.2, .53), (.5, .47), (.63, .34), (.63, .14), (.5, 0), (.2, 0), (.06, .14)]]}
TRAITS['É'] = TRAITS['E'] + [[(.28, 1.14), (.48, 1.32)]]


class Ruine:
    def __init__(s, f, b, Z, prof=4.6):
        s.f, s.b, s.Z, s.c = f, b, Z, b['couleurs']; s.w, s.d, s.h, s.h0 = b['largeur'], b['profondeur'], b['h_etage'], b['h_rdc']; s.N = b['profil']; s.n = len(s.N); s.l = s.w / s.n; s.zf = s.d / 2; s.za = s.zf - prof
        s.F = X(T(b['x'], 0, b['z']), RY(math.radians(b['orientation']))); s.q = np.random.default_rng(b['graine'] * 31 + 7); s.r = s.q.random; s.u = s.q.uniform; s.xb = [-s.w / 2 + i * s.l for i in range(s.n + 1)]
        f.usure = []; f.regle = lambda P, n, dn, seul: 12 if P[..., 1].min() < 15 else 4   # la densite de lumiere acceptee, partout
        s.G, s.B = X(s.F, T(0, 0, s.zf)), X(s.F, T(0, 0, s.za)); s.iF = np.linalg.inv(s.F); s.bord = {}
    def yy(s, k): return 0. if k <= 0 else s.h0 + (k - 1) * s.h
    def ME(s, x): return X(s.F, T(x, 0, 0), RY(math.pi / 2))    # mur vu de l'est : u = -z
    def MO(s, x): return X(s.F, T(x, 0, 0), RY(-math.pi / 2))   # mur vu de l'ouest : u = z
    def var(s, k, a=.08): return lin(k) * (1 + (s.r() - .5) * 2 * a)
    def dans(s, M, *p): return (s.iF @ M @ [*p, 1])[:3]
    def use(s, M, x, y, z, ra, fo=1.): s.f.usure.append(np.r_[(M @ [x, y, z, 1])[:3], ra, fo])   # la, le revetement est tombe
    def bo(s, m, M, x, y, z, a, b, c, col, bis=.01, faces='xXyYZ', seul=None, **o): s.f.boite(m, M, (x, y, z), (a, b, c), col, bis, faces, seul=seul, **o)
    def barre(s, m, M, a, b, e, col, seul=(0, 1), g=None, bouts=(True, True)): s.f.poutre(m, M, a, b, e, -(g or e) / 2, (g or e) / 2, col, min(e * .2, .012), ferme=True, bouts=bouts, haut=(0, 1, .01) if abs(b[1] - a[1]) < .8 * math.dist(a, b) else (1, 0, .01), seul=seul)
    # ------------------------------------------------------------ lignes cassees
    def dents(s, p0, p1, amp, cote, mini=0.):
        """mur de brique : paquets de 1 a 11 assises, avances d'un quart de brique, sur un profil lent ; aucun rythme"""
        p0, p1, cote = (np.array(v, float) for v in (p0, p1, cote)); q = s.q; n = max(2, round(np.linalg.norm(p1 - p0) / .0767)); lent = np.interp(np.arange(n + 12), np.cumsum(np.r_[0, q.integers(4, 21, 14)]), q.random(15) ** 1.3); i = 0; H = [0]; A = []
        while i < n:
            g = int(q.choice([1, 2, 3, 4, 6, 8, 11], p=[.1, .15, .17, .18, .18, .13, .09])); e = lent[i] * amp * .9 + q.normal(0, .05) + (.16 if q.random() < .13 else 0); e = float(np.clip(round(e / .0575) * .0575, mini, max(amp, mini))); g = g if n - i - g > 1 else n - i
            if A and abs(e - A[-1]) < .03: H[-1] = i + g
            else: A.append(e); H.append(i + g)
            i += g
        H = np.array(H) / n; return np.array([p0 + (p1 - p0) * H[k + e] + cote * A[k] for k in range(len(A)) for e in (0, 1)])
    def casse(s, p0, p1, amp, cote, pas=.22, mini=0.):   # beton, platre, plancher, papier : grands eclats francs
        p0, p1, cote = (np.array(v, float) for v in (p0, p1, cote)); q = s.q; n = max(2, round(np.linalg.norm(p1 - p0) / pas)); t = np.sort(np.r_[0, (np.arange(1, n) + q.uniform(-.4, .4, n - 1)) / n, 1]); g = max(3, n // 3); m = np.interp(t, np.linspace(0, 1, g), q.random(g)) * .7 + q.random(n + 1) * .3; return p0 + (p1 - p0) * t[:, None] + cote * np.maximum(amp * m, mini)[:, None]
    def crete(s, x0, x1, H, jeu=.13):
        """haut d'un mur casse, de droite a gauche, qui suit les hauteurs H relevees sur la maquette de x0 a x1 (a jeu pres) : la forme solide reste la meme"""
        q = s.q; x = x1; L = []; c = np.linspace(x0, x1, 2 * len(H) + 1)[1::2]
        while x > x0 + .02:
            p = max(x0, x - float(q.choice([.12, .22, .34, .46, .6], p=[.2, .25, .25, .2, .1]))); p = x0 if p < x0 + .1 else p; y = float(np.interp((x + p) / 2, c, H)) - .1 + q.uniform(-jeu, jeu); y = round(y / .0767) * .0767; L += [(x, y), (p, y)]; x = p
        return np.array(L)
    def harpe(s, x, y0, y1, A=(.44,), seul=None):   # A : avancees relevees sur la maquette, de bas en haut
        """chaine de briques arrachee au bout d'un mur de cote : elle avance devant la facade, comme dans la maquette"""
        y = y0; q = s.q; n = 0
        while y < y1 - .05:
            g = min(float(q.choice([2, 3, 4, 5, 7])) * .0767, y1 - y); g = y1 - y if y1 - y - g < .1 else g; z1 = s.zf + float(np.interp((y + g / 2 - y0) / (y1 - y0) * len(A) - .5, range(len(A)), A)) + q.uniform(-.08, .04); la = .24 + .05 * (n % 2); s.bo('brique', s.F, x, y + g / 2, (z1 + s.zf - .3) / 2, la, g, z1 - s.zf + .3, lin(BRIQUE) * q.uniform(.75, 1.15), .012, 'xXyYZ' if n % 3 else 'xXyYZ', seul or (0, 1)); y += g; n += 1
        s.bo('brique', s.F, x, (y0 + y1) / 2, s.zf + (min(A) - .3) / 2, .24, y1 - y0, min(A) + .3, lin(BRIQUE) * .95, .01, 'xXYZ', (2,))
    def fer(s, M, p, v, lo, seul=(0,), tord=.3, chute=-.14, ra=.011):
        L = [np.array(p, float)]; v = norme(np.array(v, float))
        for _ in range(4): v = norme(v + s.q.normal(0, tord, 3) + [0, chute, 0]); L.append(L[-1] + v * lo * s.u(.2, .3))
        s.f.tube('fer', M, L, ra, lin(ROUILLE) * s.u(.8, 1.4), 4, 4, seul=seul)
    # ------------------------------------------------------------ murs
    def pan(s, M, x0, y0, x1, y1, col, mat='platre', E=.35, trous=(), g=None, d=None, h=None, hm=.1, dos=None, mdos='platre', bri=BRIQUE, bas=False, us=2, ligne=None):
        """mur epais, face a z = 0. g, d : None = colle au voisin, 0 = tranche droite, nombre = bord casse de cette ampleur, vers l'interieur ; h : None ou ampleur de la cassure au-dessus de y1. dos : couleur de l'autre face (None : pas dessinee)"""
        f = s.f; col = lin(col); a, b = x0 + (g + .02 if g else 0), x1 - (d + .02 if d else 0); D = X(M, T(0, 0, -E), RY(math.pi)); bri = lin(bri); f.plan(mat, M, a, y0, b, y1, 0, col, trous)
        if dos is not None: f.plan(mdos, D, -b, y0, -a, y1, 0, lin(dos), [(-t[2], t[1], -t[0], t[3]) for t in trous])
        def bande(co):
            f.facette(mat, M, co, 0, col, tol=TO)
            if dos is not None: f.facette(mdos, M, co, -E, lin(dos), tol=TO, dos=True)
        for t in trous: f.creux(mat, M, *t, 0, E, col * .92)
        xg, xd = x0, x1
        if d: li = s.dents((x1, y0), (x1, y1), d, (-1, 0)); bande(np.vstack([[b, y0], li, [b, y1]])); f.tranche('brique', M, li, -E, 0, bri * s.u(.85, 1.05), tol=TO); xd = li[-1, 0]
        elif d == 0: f.tranche(mat, M, [(x1, y0), (x1, y1)], -E, 0, col * .95)
        if g: li = s.dents((x0, y1), (x0, y0), g, (1, 0)); bande(np.vstack([[a, y1], li, [a, y0]])); f.tranche('brique', M, li, -E, 0, bri * s.u(.85, 1.05), tol=TO); xg = li[0, 0]
        elif g == 0: f.tranche(mat, M, [(x0, y1), (x0, y0)], -E, 0, col * .95)
        if h is not None:
            li = s.dents((xd, y1), (xg, y1), h, (0, 1), hm) if ligne is None else np.asarray(ligne, float); bande(np.vstack([[xg, y1 - .02], [xd, y1 - .02], li])); f.tranche('brique', M, li, -E, 0, bri * s.u(.85, 1.05), tol=TO)
            for x, e, c_ in ((xd, d, li[0, 1]), (xg, g, li[-1, 1])):
                if e is not None: f.tranche('brique', M, [(x, y1), (x, c_)] if x == xd else [(x, c_), (x, y1)], -E, 0, bri * .95, seul=(0, 1))
        if bas: f.plan(mat, X(M, T(0, y0, 0), DOWN), x0, -E, x1, 0, 0, col * .8)
        for _ in range(us): s.use(M, s.u(x0, x1), s.u(max(y0, .4), y1), 0, s.u(.25, .6), .9)
        return xg, xd
    def papier(s, M, x0, y0, x1, y1, z, k, us=.6, cl=1., haut=.35, g=0., d=0., seul=None, taches=1):
        """papier peint k (0 a 8), dechire en haut et sur les cotes casses ; dessous, le platre du mur"""
        L = [(x0, y0), (x1, y0)]; L = np.vstack([L, s.casse((x1, y0 + .05), (x1, y1), d, (-1, 0), .3) if d else [[x1, y1]], s.casse((x1 - d * .5, y1), (x0 + g * .5, y1), haut, (0, -1), .26) if haut else np.zeros((0, 2)), s.casse((x0, y1), (x0, y0 + .05), g, (1, 0), .3) if g else [[x0, y1]]])
        s.f.facette('papier', M, L, z, np.array([(k % 9) / 15, us, cl]), duv=(s.r() * .5, s.r() * .5), seul=seul, tol=TO)
        for _ in range(taches): s.use(M, s.u(x0, x1), s.u(y0, y1), z, s.u(.25, .55), .9)
    def plancher(s, i, k, amp, ret, haut=False, sol='bois', col=SAPIN, z1=None, plafond='#efe6d2', droit=False, ep=(.1, .15), solives=True, x0=None, x1=None):
        """plancher de l'etage k dans la travee i : bord casse vers la rue (ampleur, retrait), lambourdes a nu dans la cassure"""
        f = s.f; a, e = s.xb[i] if x0 is None else x0, s.xb[i + 1] if x1 is None else x1; y = s.yy(k); z1 = (s.zf - .3 - ret) if z1 is None else z1; li = np.array([[a, z1], [e, z1]]) if droit else s.casse((a, z1), (e, z1), amp, (0, -1), .24); s.bord[i, k] = li; za = s.za; c2 = np.vstack([[a, za], [e, za], li[::-1]]); co = s.var(col, .06)
        f.facette(sol, X(s.F, T(0, y + ep[0], 0), UP), c2 * [1, -1], 0, co, tol=TO); f.facette('platre', X(s.F, T(0, y - ep[1], 0), DOWN), c2, 0, lin(plafond) * .9, tol=TO); f.tranche('bois', X(s.F, UP), li * [1, -1], y - ep[1], y + ep[0], lin(BOIS) * .9, tol=TO)
        if solives and not droit:
            for m in range(int((e - a) / .42)):
                x = a + .22 + m * .42 + s.u(-.04, .04); z = float(np.interp(x, li[:, 0] + np.arange(len(li)) * 1e-6, li[:, 1])); s.barre('bois', s.F, (x, y - .03, z - .02), (x + s.u(-.03, .03), y - .03 - s.u(0, .05), z + s.u(.1, .5)), .11, lin(BOIS) * s.u(.8, 1.3), (0, 1) if m % 2 else (0,), .15)
    def fin(s, i, k, x): li = s.bord[i, k]; return float(np.interp(x, li[:, 0] + np.arange(len(li)) * 1e-6, li[:, 1]))   # ou s'arrete le plancher
    def refend(s, x, k, cote, z1, amp, col=CREME, E=.2, autre='#efe6d2', haut=None, y1=None, us=2):
        """mur de cote a l'axe x, face tournee vers cote (1 : est, -1 : ouest) ; il va du mur du fond a z1, son bout vers la rue est casse"""
        M = s.ME(x) if cote > 0 else s.MO(x); u0, u1 = (-z1, -s.za) if cote > 0 else (s.za, z1); return M, s.pan(M, u0, s.yy(k) + (.0 if k else .1), u1, s.yy(k + 1) if y1 is None else y1, col, E=E, g=amp if cote > 0 else None, d=None if cote > 0 else amp, h=haut, dos=autre, us=us), (u0, u1)
    def arriere(s, i, col, amp=.8, cotes=(), mat='platre', fen=None, toit=BETON):
        """bloc plein derriere les pieces : dos, toit, acrotere casse ; cotes : (-1 ou 1, bas) pour les flancs visibles"""
        f, F = s.f, s.F; a, e = s.xb[i], s.xb[i + 1]; hb = max(s.yy(max(1, s.N[i] - 1)), 3); zr = -s.d / 2; R = X(F, T(0, 0, zr), RY(math.pi)); s.pan(R, -e, 0, -a, hb, col, mat, .3, h=amp, hm=.1, us=3, trous=()); f.facette('beton', X(F, T(0, hb, 0), UP), [(a, -s.za), (e, -s.za), (e, -zr), (a, -zr)], 0, lin(toit) * .8, tol=TO); f.facette('brique', X(F, T(0, 0, zr + .3)), [(a, hb), (e, hb), (e, hb + .1), (a, hb + .1)], 0, lin(BRIQUE) * .8, seul=(0, 1))
        for c, bas in cotes: M = s.ME(e) if c > 0 else s.MO(a); u0, u1 = (-s.za, -zr) if c > 0 else (zr, s.za); s.pan(M, u0, bas, u1, hb, col, mat, .3, h=amp * .8, hm=.1, us=3)
        for y in [s.yy(k) + s.h * .28 for k in range(1, s.N[i] - 1)] if fen else []: x = -(a + e) / 2; s.bo('boispeint', R, x, y + .75, .01, 1.0, 1.4, .05, fen, .008, 'xXyYZ', (0, 1)); s.bo('pierre', R, x, y - .02, .05, 1.2, .1, .14, CREME, .01, seul=(0, 1)); [s.barre('bois', R, (x - .6, y + .3 + m * .4, .05), (x + .6, y + .35 + m * .4 + s.u(-.1, .1), .05), .16, lin(SAPIN) * s.u(.7, 1.), (0,), .03) for m in range(3)]
    def rampant(s, M, p0, p1, larg, z0, z1, col, mat='bois', seul=None): s.f.poutre(mat, M, p0, p1, larg, z0, z1, col, .012, ferme=True, bouts=(True, True), haut=(0, 1, .01), seul=seul)
    # ------------------------------------------------------------ fenetre eventree
    def fenetre(s, M, X0, Y0, X1, Y1, cadre, bois, volet=None, tour=0., verre=True, moulure=0, E=.35, casse=0):
        """encadrement en relief (dans la tolerance de forme), chassis casse, eclats de verre, volet qui pend. moulure 1 : fronton et cles moulees"""
        f = s.f; bo = s.bo; xc, l, h = (X0 + X1) / 2, X1 - X0, Y1 - Y0; cadre = lin(cadre); bois = lin(bois)
        for c in (-1, 1): bo('pierre', M, xc + c * (l / 2 + .1), (Y0 + Y1) / 2, .04, .2, h + .02, .12, cadre * (.97 + .03 * c), .012, 'xXyYZ', None)
        bo('pierre', M, xc, Y1 + .14, .05, l + .5, .26, .16, cadre, .015); bo('pierre', M, xc, Y0 - .06, .08, l + .5, .14, .24, cadre, .015); f.coulure(M, X0 - .2, X1 + .2, Y0 - .13, .8, 1.2)
        if moulure: bo('pierre', M, xc, Y1 + .31, .08, l + .62, .09, .22, cadre * 1.03, .02, seul=(0, 1)); bo('pierre', M, xc, Y1 + .15, .14, .24, .3, .06, cadre * 1.05, .02, seul=(0, 1)); [bo('pierre', M, xc + c * (l / 2 + .12), Y0 - .22, .09, .16, .2, .16, cadre, .02, seul=(0, 1)) for c in (-1, 1)]
        z = -E * .55; P = [((X0 + .03, Y0), (X0 + .03, Y1)), ((X1 - .03, Y1), (X1 - .03, Y0)), ((X0, Y1 - .03), (X1, Y1 - .03)), ((X0, Y0 + .03), (X1, Y0 + .03))] + [[((xc, Y0), (xc, Y1))], [((xc, Y0), (xc + .03, Y0 + h * .45))], [((X0, Y0 + h * .62), (X1, Y0 + h * .57))], []][casse % 4]
        for p, t in P: f.poutre('boispeint', M, (*p, z), (*t, z), .06, -.03, .03, bois, .01, ferme=True, seul=(0, 1))
        if verre:
            for p in ([(X0 + .06, Y0 + .06), (X0 + .42, Y0 + .06), (X0 + .06, Y0 + .6)], [(X1 - .06, Y1 - .06), (X1 - .4, Y1 - .06), (X1 - .06, Y1 - .42)])[casse % 2:]: f.facette('verre', M, p, z + .01, '#ffffff', 5)
        if volet is not None:
            V = X(M, T(xc + l * .75, (Y0 + Y1) / 2, .09), RZ(tour)); lv = l * .45; v = lin(volet); bo('boispeint', V, 0, 0, 0, lv, h, .035, v, .004, 'xXyYzZ'); [bo('boispeint', V, 0, t * h * .24, .025, lv * .8, h * .19, .02, v * 1.2, .004, 'xXyYZ', (0,)) for t in (-1.5, -.5, .5, 1.5)]
    def lettres(s, M, mot, x0, y0, haut, pas, col, e=.09, prof=.05, penche=(), seul=(0, 1, 2), mat='laque'):
        """lettres decoupees, posees devant M ; penche : {rang: (tour, dx, dy)}"""
        for n, c in enumerate(mot):
            t, dx, dy = dict(penche).get(n, (0, 0, 0)); Q = X(M, T(x0 + n * pas + dx, y0 + dy, 0), T(.35 * haut, .5 * haut, 0), RZ(t), T(-.35 * haut, -.5 * haut, 0))
            for L in TRAITS[c]:
                if len(L) > 2:   # courbe : un seul ruban a coins coupes en onglet
                    P = np.array(L, float) * haut; d = np.array([norme(v) for v in np.diff(P, axis=0)]); no = np.c_[-d[:, 1], d[:, 0]]; m_ = np.vstack([no[:1], [norme(a + b_) / max(.5, float(norme(a + b_) @ a)) for a, b_ in zip(no, no[1:])], no[-1:]]) * e / 2; P[0] -= d[0] * e * .4; P[-1] += d[-1] * e * .4; co = np.vstack([P - m_, (P + m_)[::-1]]); z = prof + .008 * (L is not TRAITS[c][0])
                    s.f.facette(mat, Q, co, z, col, 8, seul=seul, tol=(0, .015, .04)); s.f.tranche(mat, Q, co, 0, z, lin(col) * .85, 8, seul=(0, 1), tol=(0, .015, .04), ferme=True); continue
                for m, (p, o) in enumerate(zip(L, L[1:])):   # chaque trait deborde un peu sur le suivant ; un millimetre de decalage evite deux faces confondues
                    p, o = np.array(p) * haut, np.array(o) * haut; v = norme(o - p) * e * .42; z = prof + .004 * (m % 2) + .008 * (L is not TRAITS[c][0]); s.f.poutre(mat, Q, (*(p - v), 0), (*(o + v), 0), e, 0, z, col, .006, seul=seul, dens=8)
    # ------------------------------------------------------------ meubles
    def coin(s, x, y, z, a=0., p=0., t=0.): return X(s.F, T(x, y, z), RY(a), RX(p), RZ(t))
    def pieds(s, M, a, b, y, col, e=.035, m='fer', seul=(0, 1)): [s.f.poutre(m, M, (c * a, y, t * b), (c * a * 1.06, 0, t * b * 1.06), e, -e / 2, e / 2, col, .004, haut=(0, 0, 1), seul=seul) for c in (-1, 1) for t in (-1, 1)]
    def porte(s, M, x, y, col, l=.86, h=2.04, ouv=None, cadre=CREME):
        bo = s.bo; cadre = lin(cadre) * .85; col = lin(col)
        for c in (-1, 1): bo('boispeint', M, x + c * (l / 2 + .05), y + h / 2 + .05, .025, .1, h + .1, .05, cadre, .008, 'xXYZ', (0, 1))
        bo('boispeint', M, x, y + h + .06, .025, l, .1, .05, cadre, .008, 'yYZ', (0, 1))
        if ouv is None: Q = X(M, T(x, y + h / 2, .015))
        else: s.f.facette('beton', M, [(x - l / 2, y), (x + l / 2, y), (x + l / 2, y + h), (x - l / 2, y + h)], .006, '#2a221c'); g = 1 if ouv > 0 else -1; Q = X(M, T(x - g * l / 2, y + h / 2, .03), RY(-ouv), T(g * l / 2, 0, 0))   # ouv < 0 : gonds a droite
        bo('boispeint', Q, 0, 0, 0, l, h, .03, col, .004, 'xXyYzZ'); [bo('boispeint', Q, u * l, v * h, .02, a * l, b * h, .018, col * 1.18, .005, 'xXyYZ', (0,)) for u, v, a, b in ((-.21, .24, .3, .36), (.21, .24, .3, .36), (-.21, -.22, .3, .42), (.21, -.22, .3, .42))]; bo('laiton', Q, l * .4, -.02, .05, .1, .03, .05, '#b08038', .004, seul=(0,))
    def tableau(s, M, x, y, la, ha, k, tour=0., bord='#a8823c', z=.0, seul=(0, 1)):
        a, b, c, d = s.Z[f'tableau{k}']; G = X(M, T(x, y, z), RZ(tour)); e = .05; s.f.nappe('image', G, [[[-la / 2, -ha / 2, .014], [la / 2, -ha / 2, .014]], [[-la / 2, ha / 2, .014], [la / 2, ha / 2, .014]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b], [c, b]], [[a, d], [c, d]]], np.ones(3) * .8, 8, seul=seul)
        for v in (-1, 1): s.f.poutre('boispeint', G, (v * (la / 2 + e / 2 - .006), -ha / 2 - e, 0), (v * (la / 2 + e / 2 - .006), ha / 2 + e, 0), e, 0, .035, bord, .008, seul=seul); s.f.poutre('boispeint', G, (-la / 2, v * (ha / 2 + e / 2 - .006), 0), (la / 2, v * (ha / 2 + e / 2 - .006), 0), e, 0, .035, bord, .008, seul=seul)
    def image(s, mat, M, nom, x0, y0, x1, y1, z, col='#ffffff', seul=(0, 1), zone=None):   # une image de l'atlas, a plat
        a, b, c, d = zone or s.Z[nom]; s.f.nappe(mat, M, [[[x0, y0, z], [x1, y0, z]], [[x0, y1, z], [x1, y1, z]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b], [c, b]], [[a, d], [c, d]]], col, 8, seul=seul)
    def radiateur(s, M, x, y, n=7, z=.09): [s.bo('fonte', M, x + t * .085, y + .4, z, .065, .58, .12, lin(CREME) * .95, .01, seul=(0, 1) if t % 3 == 0 else (0,)) for t in range(n)]
    def armoire(s, M, col, l=1., h=1.95, p=.52): s.bo('boispeint', M, 0, h / 2, 0, l, h, p, lin(col), .01); s.bo('boispeint', M, 0, h + .03, .01, l + .1, .07, p + .08, lin(col) * .85, .012, seul=(0, 1)); [s.bo('boispeint', M, v * l * .245, h * .5, p / 2 + .012, l * .45, h * .88, .025, lin(col) * 1.2, .006, 'xXyYZ', (0,)) for v in (-1, 1)]
    def table(s, M, col, a=1.2, b=.75, h=.74, pied=BOIS): s.bo('bois', M, 0, h, 0, a, .05, b, lin(col), .008); s.pieds(M, a * .42, b * .38, h - .02, lin(pied), .06, 'bois')
    def chaise(s, M, col): s.bo('boispeint', M, 0, .45, 0, .42, .035, .42, lin(col), .006); s.bo('boispeint', X(M, T(0, .72, -.2), RX(-.12)), 0, 0, 0, .4, .34, .025, lin(col), .006, 'xXyYzZ'); s.pieds(M, .18, .18, .44, lin(col) * .8, .035, 'boispeint'); [s.barre('boispeint', M, (v * .18, .45, -.18), (v * .18, .88, -.235), .032, lin(col) * .8) for v in (-1, 1)]
    def lit(s, M, drap, cadre=FER, couv=None): s.bo('fer', M, 0, .3, 0, 1.0, .06, 1.95, lin(cadre) * .9); s.bo('toile', M, 0, .43, .02, 1.0, .2, 1.92, lin(CREME), .05); s.bo('toile', M, 0, .5, .32, 1.1, .17, 1.32, lin(drap), .04); s.bo('toile', M, 0, .59, -.7, .62, .12, .36, lin(CREME) * 1.05, .05, seul=(0, 1)); [s.f.tube('fer', M, [(-.5, 0, z), (-.5, h, z), (.5, h, z), (.5, 0, z)], .024, lin(cadre), 5, 5, seul=(0, 1)) for z, h in ((-.98, 1.0), (.98, .62))]; [s.f.tube('fer', M, [(x, .3, -.98), (x, .98, -.98)], .012, lin(cadre), 4, 4, seul=(0,)) for x in (-.3, -.1, .1, .3)]
    def cheminee(s, M, x, y, manteau=CREME, l=1.12, h=1.06, foyer='#2a1d18'):
        bo = s.bo; m = lin(manteau); [bo('pierre', M, x + v * (l / 2 - .1), y + h / 2 - .04, .1, .2, h - .08, .2, m, .02) for v in (-1, 1)]; bo('pierre', M, x, y + h - .18, .1, l - .38, .22, .19, m * .97, .015); bo('pierre', M, x, y + h, .13, l + .16, .08, .3, m * 1.04, .02); s.f.facette('beton', M, [(x - l / 2 + .19, y), (x + l / 2 - .19, y), (x + l / 2 - .19, y + h - .28), (x - l / 2 + .19, y + h - .28)], .012, foyer); s.f.coulure(M, x - l / 2, x + l / 2, y + h + .1, -.9, 1.5)
    def baignoire(s, M, col='#f2ede0'):   # fonte emaillee : bord roule, quatre pieds
        n = 14; a = np.linspace(0, 2 * math.pi, n + 1); C = lambda rx, rz, y, o=0: [[math.copysign(abs(math.cos(t)) ** .7, math.cos(t)) * rx + o, y, math.copysign(abs(math.sin(t)) ** .7, math.sin(t)) * rz] for t in a]
        for R, sens in (([C(.56, .22, .14), C(.76, .34, .3), C(.82, .38, .6), C(.87, .43, .63), C(.85, .41, .67)], 1), ([C(.85, .41, .67), C(.79, .35, .62), C(.7, .29, .34), C(.5, .16, .24), C(.01, .01, .235)], -1)):
            P = np.array(R); N = np.array([[[p[0] * sens, .25 if sens > 0 else .9, p[2] * sens * 2] for p in l_] for l_ in R]); s.f.nappe('pierre', M, P, N, np.array([[[t * .6, i * .25] for t in a] for i in range(len(R))]), lin(col), 8, lod=(None, (list(range(5)), list(range(0, n + 1, 2)), None), ([0, 2, 4], [0, 3, 7, 10, 14], None)), mini=(0, 0, 0))
        [s.bo('fonte', M, x, .08, z, .1, .16, .1, '#8a7a5a', .02, seul=(0, 1)) for x in (-.5, .5) for z in (-.22, .22)]
    # ------------------------------------------------------------ tas de gravats : les debris solides de la conduite, sur un tas de poussiere
    def gravats(s, debris, clairs, poudre='#a8947c', fers=5):
        f, r = s.f, s.r; I4 = np.eye(4)
        for t in debris or []:
            n, m = 7, 20; rr = np.linspace(0, 1.06, n); an = np.linspace(0, 2 * math.pi, m + 1); bo_ = np.minimum(1 + .08 * np.array([math.sin(a * 3 + t['x']) + .7 * math.sin(a * 5 + 1) for a in an]), 1) * .93; bo_[-1] = bo_[0]
            P = np.array([[[t['x'] + math.sin(a) * v * t['r'] * o, .108 + t['h'] * .62 * max(0, 1 - v) ** .8 * (1 + .12 * math.sin(a * 4 + v * 7)) + .02 * (1 - v), t['z'] + math.cos(a) * v * t['r'] * o] for a, o in zip(an, bo_)] for v in rr]); P[:, -1] = P[:, 0]; Nn = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); Nn *= np.sign(Nn[..., 1:2] + 1e-9); Nn[0] = 0, 1, 0; Nn[:, 0] = Nn[:, -1] = Nn[:, 0] + Nn[:, -1]; P[-1, :, 1] = np.where(abs(P[-1, :, 2]) < 4.601, .0, .09)
            col = np.array([[lin(poudre) * (.8 + .35 * r()) for _ in an] for _ in rr]); col[:, -1] = col[:, 0]; f.nappe('boue', I4, P, Nn, P[..., [0, 2]] * [1, -1], col, 12, lod=(None, (list(range(0, n, 2)), list(range(0, m + 1, 2)), None), ([0, 2, 4, 6], list(range(0, m + 1, 4)), None)), mini=(0, 0, 0)); gravats.pose(f, t['morceaux'], hasard(9), gravats.poussiere(t), 0, clairs={i: clairs[i % len(clairs)] for i, g in enumerate(t['morceaux']) if max(g[3:6]) > .42 and i % 3}); gravats.menus(f, t, np.random.default_rng(int(abs(t['x']) * 10)), int(8 * t['r'] ** 2))
            for _ in range(fers if t['r'] > 1.5 else 0): a = r() * 6.28; s.fer(I4, (t['x'] + math.cos(a) * .8, t['h'] * .5, t['z'] + math.sin(a) * .8), (math.cos(a) * .5, 1, math.sin(a) * .5), s.u(.6, 1.1) * min(1, t['h'] / 1.2), (0, 1), .3, -.18, .014)
        f.regle = None
