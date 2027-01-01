"""N6, Ramo et club Violine, a l'angle de la place : balcons fermes par des vitrages depareilles et des rideaux, colonne de climatiseurs alignes et conduit de hotte en inox sur carrelage creme, cuisine ouverte sur la rue et ses tabourets, arche de neon du club, terrasse sous berceau de toile et grand bol lumineux sur le toit. Pieces : outils_neons.py"""
from outils_neons import *
def terrasse(s, Z, orange, rose):   # terrasse du restaurant sur le toit : berceau de toile rayee sur arceaux, lampions, tables, et le grand bol rond de l'enseigne. Meme emprise que la cabane de la maquette
    f, F, H = s.f, s.F, s.H; z0, z1 = s.d / 2 - 3.4, s.d / 2 - .02; zc = s.d / 2 - 1.7; y = H + .06; x0, x1 = -1.28, 2.25; yb, fl = H + 1.9, .38; m = 12; t = np.linspace(0, 1, m + 1); X_ = x0 + (x1 - x0) * t; Y_ = yb + fl * np.sin(t * math.pi) ** .8
    for sg in (1, -1): P = np.array([[[a, b_ - (.0 if sg > 0 else .025) + (zc - z) * .11, z] for a, b_ in zip(X_, Y_)] for z in (z1, z0)]); N = np.array([[[-.9 * math.cos(v * math.pi) * sg, .9 * sg, 0] for v in t]] * 2); f.nappe('toile', F, P, N, P[..., [0, 2]] * 1.2, np.array([[(orange * .9 if (i // 2) % 2 else lin('#fff2dc') * .85) * (1 if sg > 0 else .6) for i in range(m + 1)]] * 2), 6 if sg > 0 else 3, lod=(None, ([0, 1], list(range(13)), None), ([0, 1], [0, 2, 6, 10, 12], None)), seul=None if sg > 0 else (0, 1))
    for z in (z1 - .03, zc, z0 + .03): f.tube('fer', F, [(a, b_ - .04 + (zc - z) * .11, z) for a, b_ in zip(X_, Y_)], .028, '#4a4650', 5, 4, seul=(0, 1) if z > zc + 1 else (0,)); [s.b('fer', F, a, (y + yb) / 2, z, .07, yb - y, .07, '#4a4650', .006, 'xXZz', 5, None) for a in (x0 + .04, x1 - .04)]
    for a in (x0 + .04, x1 - .04): s.b('fer', F, a, yb - .1, zc, .05, .05, z1 - z0, '#4a4650', .005, 'xXyY', 4, (0, 1))
    for q in range(5): a = x0 + .5 + q * (x1 - x0 - 1) / 4; i = np.interp(a, X_, Y_); s.lampion(F, a, i - .6, z1 - .25, .5, ('#ff5a3c', '#ffb45a')[q % 2], i - .18)
    # le bol : disque lumineux de 1,5 m, cercle d'orange, dessin en tubes, pose sur deux pieds
    M = X(F, T(1.05, H + 1.5, s.d / 2 - .42)); s.disque('laque', X(M, T(0, 0, -.09)), .8, NOIR, 20, 5, None, None, rond=True); s.anneau('laque', M, [(.8, -.09), (.8, .05), (.74, .06), (.72, .0)], orange * .9, 20, 8, None); s.disque('caissonb', M, .73, lin('#3c0f18') * 1.5, 20, 9, [*s.un]); f.tube('neon', M, [(.7 * math.cos(v), .7 * math.sin(v), .04) for v in np.linspace(0, 2 * math.pi, 17)], .018, orange, 5, 3, seul=(0, 1))
    f.tube('neon', M, [(.45 * math.cos(v), -.08 + .36 * math.sin(v), .04) for v in np.linspace(math.pi, 2 * math.pi, 9)] + [(-.45, -.08, .04)], .024, '#fff2dc', 5, 3, seul=None); [f.tube('neon', M, [(v + .05 * math.sin(u * 6), .02 + .42 * u, .04) for u in np.linspace(0, 1, 6)], .018, rose, 4, 3, seul=(0, 1)) for v in (-.22, 0, .22)]
    [s.b('fer', F, 1.05 + sg * .5, H + .5, s.d / 2 - .55, .06, .9, .06, '#4a4650', .006, 'xXZz', 4, (0, 1)) for sg in (-1, 1)]
    for a, z in ((-.3, zc + .5),): f.tour_('bois', X(F, T(a, y, z)), [(.2, 0), (.04, .05), (.04, .68), (.42, .7), (.42, .75), (0, .75)], '#c98d52', 10, 5, seul=(0,))
def montant(s, G, A, E, z0, z1, co, flancs):   # montant ou traverse de chassis : le devant est le meme aux deux niveaux, les flancs seulement de pres
    v = A[0] == E[0]; s.b('tole', G, (A[0] + E[0]) / 2, (A[1] + E[1]) / 2, (z0 + z1) / 2, abs(A[0] - E[0]) + .05 * v, abs(A[1] - E[1]) + .05 * (not v), z1 - z0, co, .004, ('xXZ' if v else 'yZ') if flancs else 'Z', 5, {'Z': (0, 1), 'x': flancs, 'X': flancs, 'y': flancs})
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, d, y0, h, n, H, r = s.G, s.F, s.w, s.d, s.y0, s.h, s.n, s.H, s.r; mur, orange, rose = s.mur * 1.35, s.cad, s.acc; yh = 2.6; lw, lh = 1.24, 2.1; TE = [orange * .8, rose * .7, lin('#e8e2d2') * .8, lin('#3fae9a') * .8, lin('#5a78c0') * .8]
    FA = [(0, w, 3, w / 3), (1, d, 5, d / 5), (2, w, 3, w / 3), (3, d, 5, d / 5)]; FEN = ['rideau', 'piece', 'noir', 'store', 'piece', 'rideau', 'lames', 'noir']
    L, cote = {}, []   # balcons fermes : la ou la maquette tend du linge au meme endroit
    for q in s.M['linge']:
        c = q[3]; k = round((c[1] - 2.2 - y0) / h); i, u = (0, c[0]) if abs(c[2] - d / 2 - .95) < .05 else (2, -c[0]) if abs(c[2] + d / 2 + .95) < .05 else (1, -c[2]) if c[0] > 0 else (3, c[2]); l, T1 = FA[i][1], FA[i][2]; u0 = min((p[0], -p[2], -p[0], p[2])[i] for p in q[:2]); u = u0 + np.linalg.norm(np.array(q[1]) - q[0]) / 2; j = int((u + l / 2) // (l / T1)); lg = np.linalg.norm(np.array(q[1]) - q[0]); L.setdefault((i, k, j), []).append((min((p[0], -p[2], -p[0], p[2])[i] for p in q[:2]), lg, c[1] - q[0][1])); cote.append(i)
    def fermes(Gi, x, y, lb, qs, al, g, fin):   # sur le garde-corps, des chassis vitres depareilles ; entre eux, des rideaux pendus (le reste du linge de la maquette)
        for q, (u, la, lon) in enumerate(qs):
            if lon < .7: continue
            a, e = max(u - .14, x - lb / 2), min(u + la + .14, x + lb / 2); ya, yb = y + 1.08, y + 2.34; zf = .9; m = (g * 5 + q * 3) % 7; co = (al, TE[(g + q) % 5])[q % 2]
            for A_, E_ in (((a + .02, ya, zf), (a + .02, yb, zf)), ((e - .02, yb, zf), (e - .02, ya, zf)), ((a, yb - .02, zf), (e, yb - .02, zf)), ((a, ya + .42, zf), (e, ya + .42, zf))): montant(s, Gi, A_, E_, zf - .004, zf + .018, co, (0,) if fin else ())
            s.face('tole', Gi, a + .03, ya, e - .03, ya + .41, zf, None, co * .7, 6, None if fin else (0, 1))
            if m in (0, 4, 1): s.face('rideau_allume', Gi, a + .03, ya + .44, e - .03, yb - .03, zf - .03, Z['rideau'], lin(TEINTES[(g + q) % 5][0]) * .7, 6)
            elif m == 5: s.face('vignette', Gi, a + .03, ya + .44, e - .03, yb - .03, zf, Z['grillage'], lin('#d8d2c4'), 6)
            else: s.face('rideau_allume', Gi, a + .03, ya + .44, a + .03 + (e - a) * .42, yb - .03, zf - .03, Z['rideau'], lin(TEINTES[(g + q) % 5][0]) * .6, 6)
            m != 5 and s.vitre(Gi, a + .03, e - .03, ya + .44, yb - .03, zf + .012)
    def verriere(Gi, x, y, lb, g):   # le fond du balcon, vitre d'un mur a l'autre : chassis de largeurs et de couleurs depareillees, rideaux derriere
        a = x - lb / 2 + .03; L_ = ((.3, .22, .48), (.5, .2, .3), (.24, .46, .3), (.36, .36, .28))[g % 4]
        for q, p_ in enumerate(L_):
            e = a + p_ * (lb - .06); c = TE[(g * 2 + q * 3) % 5]; m = (g * 3 + q * 2) % 5; yb = y + 2.5; te = TEINTES[(g + q) % 5][0]
            s.face('tole', Gi, a, y + .13, e, y + .95, .06, None, c * .75, 5, (0,) if 0 else (0, 1))
            if m in (0, 3): s.face('rideau_allume', Gi, a, y + .95, e, yb, .05, Z['rideau'], lin(te) * .75, 6)
            else: s.face('piece', Gi, a, y + .95, e, yb, .05, None, np.array([(1.1, .0, .9)[m % 3], (g * .37 + q * .21) % 1, .3 + .2 * q]), 4)
            m == 2 and s.face('rideau_allume', Gi, a, y + 1.5, a + (e - a) * .45, yb, .056, Z['rideau'], lin(te) * .7, 5, (0, 1)); m in (1, 4) and s.vitre(Gi, a + .05, e - .05, y + 1.0, yb - .05, .065)
            for A_, E_ in (((a + .025, y + .13, .05), (a + .025, yb, .05)), ((e - .025, yb, .05), (e - .025, y + .13, .05)), ((a, yb - .025, .05), (e, yb - .025, .05)), ((a, y + 1.5 + .35 * (q % 2), .05), (e, y + 1.5 + .35 * (q % 2), .05))): montant(s, Gi, A_, E_, .05, .072, c, (0,))
            a = e
    def loin():   # arriere et cote colle au voisin : une seule toile par balcon
        for (i, k, j), qs in L.items():
            if i >= 2: lo = [q[2] for q in qs]; s.face('vignette', s.G4[i], min(q[0] for q in qs), y0 + k * h + 2.2 - (min(lo) + max(lo)) / 2, max(q[0] + q[1] for q in qs), y0 + k * h + 2.2, .96, [Z['linge1'][v] + (.006, -.006 if 0 else .0, -.006, 0)[v] for v in range(4)], TE[(k + j) % 5], 2, (0,) if i == 3 else None)
    for i, l, T1, t in FA:
        Gi = s.G4[i]; pres = i < 2; xs = [-l / 2 + (j + .5) * t for j in range(T1)]
        if i == 3:   # colle a l'immeuble voisin : dalles seules, et le mur nu
            f.plan('enduit', Gi, -l / 2, 0, l / 2, H, 0, mur * .8, pas=99, dens=1); [s.b('enduit', Gi, x, y0 + k * h + .5, .475, t - .15, 1.1, .95, mur * .6, .005, 'YZ', 1, (0,)) for k in range(n) for x in xs]; continue
        f.plan('enduit', Gi, -l / 2, y0, l / 2, H, 0, mur * (1 if pres else .9), dens=12 if i == 0 else 9 if pres else 3)
        for k in range(n):
            for j, x in enumerate(xs):
                g = k * 7 + j * 3 + i; y = y0 + k * h; al = TE[(g * 3 + k) % 5]; lb = t - .15
                if not pres:   # arriere : fenetre plate, dalle et garde-corps pleins
                    s.face('piece', Gi, x - lw / 2, y + .14, x + lw / 2, y + 2.2, .012, None, np.array([(0., .5)[g % 2], .3, .5]), 2); s.b('beton', Gi, x, y + .06, .475, lb, .13, .95, s.toi * 1.6, .005, 'yZ', 2); s.b('enduit', Gi, x, y + .59, .9, lb, .93, .06, al, .005, 'YZ', 2)
                    continue
                if i == 0 and j == 1: continue   # la colonne technique, plus bas
                zv = -.02 if i == 0 else .095; gf = FEN[g % 8] if i == 0 or FEN[g % 8] != 'lames' else 'store'   # cote place : baies posees au nu du mur, cachees par les balcons
                if i == 0: verriere(Gi, x, y, lb, g)
                else: s.habillage(Gi, x - lw / 2, x + lw / 2, y + .14, y + .14 + lh, zv, gf); f.poutre('tole', Gi, (x, y + .14, zv), (x, y + .14 + lh, zv), .06, 0, .04, al, .006, dens=4, seul=(0,))
                s.balcon(Gi, x, y, lb, ('plein', 'plein', 'ondule' if i == 0 else 'plein', 'bandes')[(g + k) % 4], al, s.toi * 1.7, acc=al * .75 if (g + k) % 4 else lin('#a8c8c4') * .6, leger=i == 1 or k > 1)
                if i == 0 and (g + k) % 4 == 0:   # garde-corps en panneaux : montants identiques aux deux niveaux
                    for v in (-.5 + .02 / lb, -1 / 6, 1 / 6, .5 - .02 / lb): montant(s, Gi, (x + v * lb, y + .15), (x + v * lb, y + 1.03), .932, .95, al, (0,))
                    montant(s, Gi, (x - lb / 2, y + .16), (x + lb / 2, y + .16), .932, .95, al, (0,))
                if (i, k, j) in L: fermes(Gi, x, y, lb, L[i, k, j], al, g, i == 0)
                if g % 3 == 0 and (i, k, j) not in L: s.palme(Gi, x - .4, y + .12, .55, .9, '#d86a5a' if g % 2 else '#3a7a9a', 5, (0, 1) if k < 2 else (0,))
                elif g % 3 == 1 and i == 1: pass
                elif g % 3 == 1: (i == 0 or k < 2) and s.plantes(Gi, x + .1, y + .12, .7, 1, g % 2, '#8a5a3a', 1.3)
                elif i == 0: s.b('bois', Gi, x + .3, y + .36, .5, .6, .46, .4, '#c98d52', .01, dens=5, seul=(0, 1)); s.b('tole', Gi, x - .45, y + .5, .45, .4, .76, .4, '#e9e4da', .03, dens=5, seul=(0, 1))
    s.linge(lambda i, q: cote[i] < 2 and q[2][1] - q[0][1] < .7 and not (cote[i] == 0 and abs(q[0][0]) < .96)); loin()
    # colonne technique au milieu de la facade : carrelage creme aveugle, du store au toit, deux climatiseurs alignes a chaque etage sur leur plate-forme, gros conduit d'inox de la hotte
    cr = lin('#f2e2bc'); f.plan('carreaux', G, -1.0, y0, 1.0, H, .022, cr * .8, dens=12); [s.b('tole', G, v, (y0 + H) / 2, .03, .06, H - y0, .06, orange * .8, .006, 'xXZ', 6) for v in (-1.02, 1.02)]
    for k in range(n):
        y = y0 + k * h; s.face('carreaux', G, -.98, y + 2.5, .98, y + 2.86, .03, None, (orange, lin('#c8321e'))[k % 2] * .7, 7, (0, 1)) if k else None; xg = -.16; lg = 1.5
        s.b('tole', G, xg, y + .07, .47, lg, .1, .92, lin('#5a6a74'), .008, 'xXyYZ', 6, {c: (0, 1) if c in 'xX' else None for c in 'xXyYZ'}); [f.poutre('fer', G, (xg + sg * .6, y - .3, .03), (xg + sg * .6, y + .02, .5), .05, -.02, .02, '#4a4650', .004, haut=(1, 0, 0), dens=4, seul=(0, 1)) for sg in (-1, 1)]
        for sg in (-1, 1): M_ = X(G, T(xg + sg * .375, y + .5, .5), ECH(.93, 1.2, 1.15)); c_ = s.var(('#d8d4cc', '#c8d0cc', '#d8c8a8')[(k * 2 + (sg > 0)) % 3], .06); f.pose('clim', M_, c_) if k < 2 else (f.boite('tole', M_, (0, 0, .19), (.78, .54, .3), c_, .022, 'xXyYZ', 6, seul=dict(Z=(0, 1, 2), x=(0, 1, 2), X=(0, 1, 2), y=(0, 1, 2), Y=(0, 1))), s.disque('article', X(M_, T(-.13, 0, .344)), .225, c_, 12, 8, Z['grille'], (0, 1))); f.tube('plastique', G, [(xg + sg * .2, y + .83, .62), (xg + sg * .2, y + .95, .45), (xg + sg * .12, y + 1.05, .03)], .022, '#e6e0d0', 5, 3, seul=(0, 1))
        s.b('fer', G, xg, y + 1.02, .9, lg, .05, .05, orange * .7, .006, 'yYZ', 5, (0, 1)); [s.b('fer', G, xg + sg * (lg / 2 - .03), y + .57, .9, .05, .9, .05, orange * .7, .006, 'xXZ', 5, (0, 1)) for sg in (-1, 1)]; f.coulure(G, xg - .6, xg + .6, y + .0, .9, 1.)
    # deux caissons de neon tendus entre les plates-formes : le bol fumant de la maison, et sa carte
    Q = X(G, T(.07, y0 + h + 1.82, .86)); s.b('laque', Q, 0, 0, 0, 1.66, .74, .1, NOIR, .02, 'xXyYZ', 8, None); s.cadre(Q, 1.56, .64, .056, orange * 1.1); ar = lambda a0, a1, rx, ry, m: [(rx * math.cos(v), -.03 + ry * math.sin(v), .066) for v in np.linspace(a0, a1, m)]
    f.tube('neon', Q, ar(math.pi, 2 * math.pi, .4, .24, 9) + [(.4, -.03, .066), (-.4, -.03, .066)], .016, rose, 5, 3, seul=(0, 1)); [f.tube('neon', Q, [(v + .035 * math.sin(t * 6), .03 + .22 * t, .066) for t in np.linspace(0, 1, 6)], .012, '#fff2dc', 4, 3, seul=(0, 1)) for v in (-.2, 0, .2)]; [f.tube('neon', Q, [(.12 + v, .02, .07), (.62, .2 + v, .07)], .011, '#ffc24a', 4, 2, seul=(0, 1)) for v in (0, .07)]
    Q = X(G, T(-.12, y0 + 1.83, .86)); s.b('laque', Q, 0, 0, 0, 1.3, .7, .1, lin('#7a1f16'), .02, 'xXyYZ', 8, None); z_ = Z['carte_soupe']; [s.face('caissonb', Q, -.6 + v * .41, -.3, -.22 + v * .41, .3, .056, Z[('jeu1', 'jeu2', 'jeu0')[v]] if 0 else s.un, (orange, lin('#fff2dc'), rose)[v] * .8, 6) for v in range(3)]; [s.face('vignette', Q, -.57 + v * .41, -.27, -.25 + v * .41, .27, .062, z_, '#ffffff', 9, (0, 1)) for v in range(3)]
    for v, k in ((-.5, 0), (.3, 0), (-.5, 1), (.6, 1)): s.b('fer', G, v, y0 + k * h + 2.12, .42, .04, .04, .8, '#4a4650', .004, 'xXyY', 4, (0, 1))
    xh = .86; s.b('zinc', G, xh, (3.1 + H + .6) / 2, .105, .18, H - 2.5, .16, ZINC, .006, 'xXZy', 8, None)   # gaine de tole carree : meme forme aux trois niveaux
    [s.b('zinc', G, xh, v, .11, .2, .05, .17, lin(ZINC) * .9, .004, 'xXyYZ', 6, (0,)) for v in np.arange(3.9, H, 1.5)]; f.tour_('zinc', X(G, T(xh, H + .6, .105)), [(.11, 0), (.11, .1), (.16, .12), (0, .22)], ZINC, 10, 6, seul=(0, 1))
    # ------------------------------------------------------------ rez-de-chaussee : arche de neon du club a gauche, cuisine de rue a droite, comptoir de face et tabourets dans le renfoncement
    xc, xd, xa, xe, xb = -2.72, -1.12, -.62, .5, w / 2 - .3; yk = 1.02; cz = lin('#e9dcc0'); f.plan('carreaux', G, -w / 2, 0, w / 2, y0, 0, cz * .8, [(xc, .02, xd, yh), (xa, .02, xe, yh), (xe, yk, xb, yh)], dens=13); m = (xe + xb) / 2; lc = xb - xe
    s.salle(xa, xb, yh, 2.2, lin('#8a4a3a'), lin('#e8e0cc') * .85, '#f0e2c4', lampes=3, te='#ffe0a8', zf=0.)
    # comptoir en L : face de tole d'inox sur la rue, plateau de bois, retour vers le fond avec trois tabourets
    s.b('zinc', G, m, .52, -.003, lc, 1.0, .03, lin(ZINC) * .95, .006, 'xXyYZ', 10, (0, 1, 2)); [s.b('zinc', G, xe + lc * q / 5, .5, .014, .025, .84, .01, '#7d8488', .003, 'Z', 6, (0,)) for q in range(1, 5)]; s.b('bois', G, m - .05, yk + .03, -.2, lc + .1, .07, .5, '#e8a860', .02, 'xyYZ', 12, (0, 1, 2)); Ge = X(G, T(xe, 0, -1.05), RY(-math.pi / 2)); s.b('bois', Ge, 0, .52, 0, 1.3, 1., .05, '#b8642e', .01, 'yYZ', 8, (0, 1)); s.b('bois', G, xe - .05, yk + .03, -1.05, .45, .07, 1.3, '#e8a860', .02, 'xXyYZ', 9, (0, 1))
    for q in range(3): f.pose('tabouret', X(G, T(xe - .52, .03, -.5 - q * .55)), (orange, rose)[q % 2] * .9)
    for q in range(3):   # paniers de bambou empiles, marmites
        x = xe + .42 + q * .56; nb = (3, 2, 4)[q]; Mb = X(G, T(x, yk + .07, -.28)); f.tour_('bois', Mb, [(.2, 0), (.2, nb * .13), (.03, nb * .13 + .08)], lin('#d8a85a'), 14, 8, seul=(0, 1)); [f.tour_('bois', X(Mb, T(0, v * .13 + .1, 0)), [(.2, -.012), (.209, -.01), (.209, .01), (.2, .012)], lin('#c89a50'), 10, 6, seul=(0,)) for v in range(nb)]
    s.b('zinc', G, m, .5, -1.75, lc - .2, .96, .6, ZINC, .01, 'xYZ', 6, (0, 1)); [f.tour_('zinc', X(G, T(m - .7 + q * .7, .98, -1.75)), [(.26, 0), (.27, .4), (.25, .4), (.24, .35), (0, .35)], ZINC, 12, 8, seul=(0,)) for q in range(3)]
    P = np.array([[[m - a, v, c] for a, c in ((1.05, -2.15), (1.05, -1.3), (-1.05, -1.3), (-1.05, -2.15))] if v < 2.3 else [[m - a, v, c] for a, c in ((.35, -1.95), (.35, -1.6), (-.35, -1.6), (-.35, -1.95))] for v in (1.9, 2.05, 2.5)]); P[1] = P[0] + [0, .15, 0]; f.nappe('zinc', G, P, np.array([[(.9, .3, .3), (.5, .4, .8), (-.5, .4, .8), (-.9, .3, .3)]] * 3) * [-1, 1, 1], P[..., :2], lin(ZINC) * 1.1, 7, seul=(0, 1))   # hotte
    z_ = Z['carte_soupe']; [s.face('vignette', G, xa + .15 + q * .5, 1.35, xa + .57 + q * .5, 1.95, -2.19, z_, '#ffffff', 9) for q in range(2)]
    for q in range(3): x = xe + .35 + q * (lc - .7) / 2; f.pose('lampionnet', X(G, T(x, 2.14, -.3), ECH(.55, .55, .55)), lin('#ff5a3c') if q % 2 else lin('#ffb45a')); s.cable(G, [(x, yh, -.3), (x, 2.28, -.3)])
    for a, e in (((xa + .04, 0, 0), (xa + .04, yh, 0)), ((xb - .04, yh, 0), (xb - .04, 0, 0)), ((xa, yh - .04, 0), (xb, yh - .04, 0))): f.poutre('tole', G, a, e, .1, -.1, .018, orange * .7, .012, dens=9)
    # club Violine : porte pleine a hublot au fond d'une arche, trois arcs de neon, cordon de velours
    vi = lin('#7a30c8'); xm = (xc + xd) / 2; rp = (xd - xc) / 2; f.creux('laque', G, xc, .02, xd, yh, 0, .45, vi * .35, 8); s.face('laque', G, xc, .02, xd, yh, -.44, None, vi * .3, 10); yc = 1.72
    for q in range(3): R_ = rp - .08 - q * .15; z = -.03 - q * .13; f.tube('neon', G, [(xm - R_, .06, z), (xm - R_, yc, z)] + [(xm - R_ * math.cos(v), yc + R_ * math.sin(v), z) for v in np.linspace(0, math.pi, 9)[1:-1]] + [(xm + R_, yc, z), (xm + R_, .06, z)], .022, (vi * 1.3, rose, lin('#c79bff'))[q], 6, 3, seul=None)
    s.b('laque', G, xm, 1.03, -.42, .84, 2.0, .05, lin('#d8285a') * .8, .015, 'xXYZ', 10, (0, 1, 2)); M = X(G, T(xm, 1.5, -.39)); s.disque('caissonb', M, .2, lin('#ff9af0') * .6, 16, 8, [*s.un], (0, 1)); s.anneau('laiton', M, [(.235, 0), (.235, .025), (.2, .035), (.195, 0)], '#ffc24a', 16, 8, (0, 1)); f.tube('laiton', G, [(xm + .3, .85, -.39), (xm + .3, .85, -.33), (xm + .3, 1.2, -.33), (xm + .3, 1.2, -.39)], .016, '#ffc24a', 5, 5, seul=(0,))
    s.quad('toile', G, [[xm - .42, .034, -.02], [xm + .42, .034, -.02], [xm - .42, .034, -.43], [xm + .42, .034, -.43]], (0, 1, 0), None, '#b8203a', 8); [f.tour_('laiton', X(G, T(xm + sg * .5, .03, -.1)), [(.09, 0), (.08, .03), (.018, .05), (.018, .86), (.04, .9), (0, .93)], '#ffc24a', 8, 6, seul=(0, 1)) for sg in (-1, 1)]; f.tube('toile', G, [(xm + .5, .84, -.1), (xm + .47, .66, -.2), (xm + .42, .62, -.3), (xm + .4, .8, -.4)], .022, '#b8203a', 5, 5, seul=(0, 1))
    z_ = Z['carte_club']; s.face('vignette', G, -1.05, 1.2, -.69, 1.72, .022, z_, '#ffffff', 11); s.b('laque', G, -.87, 1.46, .006, .42, .58, .012, NOIR, .003, dens=8, seul=(0, 1)); s.store(G, w, [orange * .85, orange * .85, lin('#14404a')], 12, True)
    # cote place : deux baies vitrees de la salle, soubassement de carreaux
    Gp = s.G4[1]; B_ = [(-3.9, .75, -1.1, yh), (-.6, .75, 2.2, yh)]; f.plan('carreaux', Gp, -d / 2, 0, d / 2, 1.0 if 0 else y0, 0, lin('#e9dcc0') * .75, [*B_, (2.9, .02, 3.9, 2.3)], dens=10)
    for x0, ya, x1, y1 in B_: s.salle(x0, x1, y1, .9, lin('#8a4a3a'), lin('#e8c890') * .7, '#f0e2c4', lampes=2, te='#ffe0a8', zsol=ya, G=Gp); s.montants(Gp, x0, x1, ya, y1, -.1, orange * .7, 'laque', .08, .09, (2.05,)); f.poutre('laque', Gp, ((x0 + x1) / 2, ya, -.1), ((x0 + x1) / 2, y1, -.1), .06, 0, .08, orange * .7, .008, dens=6); s.vitre(Gp, x0 + .07, x1 - .07, ya + .07, y1 - .07, -.05); [f.pose('lampionnet', X(Gp, T(x0 + (x1 - x0) * (q + .5) / 2, 2.15, -.5), ECH(.5, .5, .5)), '#ffb45a') for q in range(2)]; s.b('bois', Gp, (x0 + x1) / 2, .92, -.5, x1 - x0 - .1, .06, .5, '#b8642e', .01, 'YZ', 6)
    f.creux('tole', Gp, 2.9, .02, 3.9, 2.3, 0, .14, mur, 6); s.face('tole', Gp, 2.9, .02, 3.9, 2.3, -.13, None, orange * .55, 9); s.montants(Gp, 2.9, 3.9, .02, 2.3, -.13, orange * .5, 'tole', .07, .05); s.b('zinc', Gp, 3.7, 1.1, -.09, .05, .16, .06, ZINC, .01, dens=5, seul=(0,)); z_ = Z['affiche_micro']
    for q, (u, z_) in enumerate(((-4.5, 'affiche_micro'), (2.5, 'carte_club'), (4.45, 'affiche_theatre'))): s.face('vignette', Gp, u - .27, 1.15, u + .27, 1.95, .008, Z[z_], '#ffffff', 9)
    for k in range(3): s.b('tole', Gp, -2.4 + k * 2.2, 2.95, .06, .5, .1, .12, NOIR, .01, dens=6, seul=(0, 1)); s.quad('lampe', Gp, [[-2.6 + k * 2.2, 2.895, .1], [-2.2 + k * 2.2, 2.895, .1], [-2.6 + k * 2.2, 2.895, .03], [-2.2 + k * 2.2, 2.895, .03]], (0, -1, 0), s.bl, '#ffe0a8', 5, (0, 1))
    f.plan('beton', s.G4[2], -w / 2, 0, w / 2, y0, 0, mur * .6, pas=99, dens=3)
    # ------------------------------------------------------------ enseignes et toit
    s.bandeau(s.E['CLUB VIOLINE'], z=.965, ep=.13, h=.78); s.drapeau(s.E['RAMO'], 1.75, bras=(1.7 - .1, -1.55), tirant=False)
    s.toit('enduit', mur); s.machines(lambda x, z: z > 1.9 and x > -1.7); s.antennes(); terrasse(s, Z, orange, rose); s.fin()
