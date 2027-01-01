"""N6, Ramo et club Violine, a l'angle de la place : balcons fermes par des vitrages depareilles et des rideaux, comptoir de nouilles ouvert sur la rue, tabourets, conduit de hotte en inox, cabane de tole. Pieces : outils_neons.py"""
from outils_neons import *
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
            for A_, E_ in (((a + .02, ya, zf), (a + .02, yb, zf)), ((e - .02, yb, zf), (e - .02, ya, zf)), ((a, yb - .02, zf), (e, yb - .02, zf)), ((a, ya + .42, zf), (e, ya + .42, zf))): (f.poutre('tole', Gi, A_, E_, .05, -.02, .03, co, .006, dens=5, seul=(0, 1)) if fin else s.face('tole', Gi, min(A_[0], E_[0]) - .025 * (A_[0] == E_[0]), min(A_[1], E_[1]) - .025 * (A_[1] == E_[1]), max(A_[0], E_[0]) + .025 * (A_[0] == E_[0]), max(A_[1], E_[1]) + .025 * (A_[1] == E_[1]), zf + .025, None, co, 5, (0, 1)))
            s.face('tole', Gi, a + .03, ya, e - .03, ya + .41, zf, None, co * .7, 6, None if fin else (0, 1))
            if m in (0, 4, 1): s.face('rideau_allume', Gi, a + .03, ya + .44, e - .03, yb - .03, zf - .03, Z['rideau'], lin(TEINTES[(g + q) % 5][0]) * .7, 6)
            elif m == 5: s.face('vignette', Gi, a + .03, ya + .44, e - .03, yb - .03, zf, Z['grillage'], lin('#d8d2c4'), 6)
            else: s.face('rideau_allume', Gi, a + .03, ya + .44, a + .03 + (e - a) * .42, yb - .03, zf - .03, Z['rideau'], lin(TEINTES[(g + q) % 5][0]) * .6, 6)
            m != 5 and s.vitre(Gi, a + .03, e - .03, ya + .44, yb - .03, zf + .012)
    def loin():   # arriere et cote colle au voisin : une seule toile par balcon
        for (i, k, j), qs in L.items():
            if i >= 2: lo = [q[2] for q in qs]; s.face('vignette', s.G4[i], min(q[0] for q in qs), y0 + k * h + 2.2 - (min(lo) + max(lo)) / 2, max(q[0] + q[1] for q in qs), y0 + k * h + 2.2, .96, [Z['linge1'][v] + (.006, -.006 if 0 else .0, -.006, 0)[v] for v in range(4)], TE[(k + j) % 5], 2, (0,) if i == 3 else None)
    for i, l, T1, t in FA:
        Gi = s.G4[i]; pres = i < 2; xs = [-l / 2 + (j + .5) * t for j in range(T1)]
        if i == 3:   # colle a l'immeuble voisin : dalles seules, et le mur nu
            f.plan('enduit', Gi, -l / 2, 0, l / 2, H, 0, mur * .8, pas=99, dens=1); [s.b('enduit', Gi, x, y0 + k * h + .5, .475, t - .15, 1.1, .95, mur * .6, .01, 'YZ', 1, (0,)) for k in range(n) for x in xs]; continue
        f.plan('enduit', Gi, -l / 2, y0, l / 2, H, 0, mur * (1 if pres else .9), [(x - lw / 2, y0 + k * h + .14, x + lw / 2, y0 + k * h + .14 + lh) for x in xs for k in range(n)] if i == 0 else (), dens=12 if i == 0 else 9 if pres else 3)
        for k in range(n):
            for j, x in enumerate(xs):
                g = k * 7 + j * 3 + i; y = y0 + k * h; al = TE[(g * 3 + k) % 5]; lb = t - .15
                if not pres:   # arriere : fenetre plate, dalle et garde-corps pleins
                    s.face('piece', Gi, x - lw / 2, y + .14, x + lw / 2, y + 2.2, .012, None, np.array([(0., .5)[g % 2], .3, .5]), 2); s.b('beton', Gi, x, y + .06, .475, lb, .13, .95, s.toi * 1.6, .01, 'yZ', 2); s.b('enduit', Gi, x, y + .59, .9, lb, .93, .06, al, .01, 'YZ', 2)
                    continue
                zv = -.02 if i == 0 else .095; gf = FEN[g % 8] if i == 0 or FEN[g % 8] != 'lames' else 'store'   # cote place : baies posees au nu du mur, cachees par les balcons
                i == 0 and f.creux('enduit', Gi, x - lw / 2, y + .14, x + lw / 2, y + .14 + lh, 0, .1, mur * .8, 3); s.habillage(Gi, x - lw / 2, x + lw / 2, y + .14, y + .14 + lh, zv, gf); f.poutre('tole', Gi, (x, y + .14, zv), (x, y + .14 + lh, zv), .06, 0, .04, al, .006, dens=4, seul=(0,))
                s.balcon(Gi, x, y, lb, ('verre', 'plein', 'ondule' if i == 0 else 'plein', 'bandes')[(g + k) % 4], al, s.toi * 1.7, acc=al * .75 if (g + k) % 4 else lin('#a8c8c4') * .6, leger=i == 1)
                if (i, k, j) in L: fermes(Gi, x, y, lb, L[i, k, j], al, g, i == 0)
                if g % 3 == 0 and (i, k, j) not in L: s.palme(Gi, x - .4, y + .12, .55, .9, '#d86a5a' if g % 2 else '#3a7a9a', 6, None if i == 0 else (0, 1))
                elif g % 3 == 1 and i == 1: k % 2 and s.palme(Gi, x + .3, y + .12, .5, .8, '#8a5a3a', 5, (0, 1))
                elif g % 3 == 1: s.plantes(Gi, x + .1, y + .12, .7, 1, g % 2, '#8a5a3a', 1.3)
                elif i == 0: s.b('bois', Gi, x + .3, y + .36, .5, .6, .46, .4, '#c98d52', .01, dens=5, seul=(0, 1)); s.b('tole', Gi, x - .45, y + .5, .45, .4, .76, .4, '#e9e4da', .03, dens=5, seul=(0, 1))
    s.linge(lambda i, q: cote[i] < 2 and q[2][1] - q[0][1] < .7); loin(); s.soufflet(G, w / 6 + .52 if 0 else -1.03, 2.9, H + 1.1, .066, z=.085) if 0 else None
    # conduit de hotte en inox dans l'angle, entre les deux files de balcons de la facade
    s.f.tube('zinc', G, [(1.033, 3.0, .03), (1.033, 3.3, .07), (1.033, H + .6, .07)], .068, ZINC, 8, 7, seul=None); [f.tour_('zinc', X(G, T(1.033, v, .07)), [(.068, -.03), (.08, -.02), (.08, .02), (.068, .03)], lin(ZINC) * .8, 8, 6, seul=(0,)) for v in np.arange(3.9, H, 3)]; s.fils(G, -1.06, 3.5, H - .2)
    # ------------------------------------------------------------ rez-de-chaussee : comptoir ouvert, porte du club, angle vitre sur la place
    xa, xb, xc, xd = -w / 2 + .3, .75, 1.3, w / 2 - .4; f.plan('carreaux', G, -w / 2, 0, w / 2, y0, 0, lin('#e9dcc0') * .8, [(xa, .02, xb, yh), (xc, .02, xd, yh)], dens=13); m = (xa + xb) / 2; la = xb - xa
    s.salle(xa, xb, yh, 2.2, lin('#8a4a3a'), lin('#e8c890') * .8, '#f0e2c4', lampes=3, te='#ffe0a8', zf=0.); s.b('bois', G, m, .52, -.95, la - .12, 1.0, .14, '#b8642e', .015, 'YZ', 10); s.b('bois', G, m, 1.06, -.9, la - .1, .07, .42, '#e8a860', .02, 'yYZ', 11)
    for q in range(3): f.pose('tabouret', X(G, T(xa + .5 + q * (la - 1.) / 2, .03, -.45)), (orange, rose)[q % 2] * .9)
    s.b('zinc', G, m, .5, -1.85, la - .3, .96, .55, ZINC, .01, 'YZ', 6)
    for q in range(2): x = m - .6 + q * 1.1; f.tour_('zinc', X(G, T(x, .98, -1.85)), [(.24, 0), (.25, .34), (.23, .34), (.22, .3), (0, .3)], ZINC, 14, 8, seul=(0, 1)); [f.tour_('tole', X(G, T(x - .25 + v * .22, 1.1, -.86)), [(.05, 0), (.1, .07), (.095, .07), (0, .03)], (rose, lin('#f4efe4'), orange)[v] * .9, 9, 7, seul=(0,)) for v in range(3)]
    s.b('zinc', G, m, 2.3, -1.75, la - .5, .4, .7, lin(ZINC) * .9, .02, 'xXyZ', 6); f.tube('zinc', G, [(.6, 2.3, -1.5), (1.033, 2.45, -1.), (1.033, 2.9, -.2)], .07, ZINC, 7, 5, seul=(0, 1)) if 0 else None; z_ = Z['carte_soupe']; [s.face('vignette', G, xa + .25 + q * .5, 1.3, xa + .67 + q * .5, 1.9, -2.19, z_ if q % 2 else Z['affiche3'] if 0 else z_, '#ffffff', 9) for q in range(2)]; s.rangee(G, m, xb - .2, 1.5, -2.1, 1.2, .9, ('bouteille', 'paquet')); s.b('bois', G, m + .7, 1.48, -2.1, 1.3, .04, .2, '#8a4a2c', dens=5)
    for q in range(5):   # bandes de tissu au-dessus du comptoir
        a = xa + la * q / 5; U = np.linspace(a + .02, a + la / 5 - .02, 4); P = np.array([[[x, yy, -.06 - .03 * math.sin((x - a) * 9 + q) * (2.5 - yy)] for x in U] for yy in (2.0, 2.28, yh - .03)]); f.nappe('toile', G, P, np.full(P.shape, (0, 0, 1.)), P[..., :2] * 1.5, lin('#c8321e') if q % 2 else lin('#1f4a6a'), 9, lod=(None, ([0, 2], [0, 3], None), ([0, 2], [0, 3], None)))
    for a, e in (((xa + .04, 0, 0), (xa + .04, yh, 0)), ((xb - .04, yh, 0), (xb - .04, 0, 0)), ((xa, yh - .04, 0), (xb, yh - .04, 0))): f.poutre('bois', G, a, e, .1, -.1, .018, '#7a3a20', .012, dens=9)
    vi = lin('#7a30c8'); f.creux('tole', G, xc, .02, xd, yh, 0, .2, vi * .5, 8); s.face('caissonb', G, xc, 2.16, xd, yh - .03, -.17, s.un, lin('#b06bff'), 8); s.montants(G, xc, xd, .02, 2.14, -.19, vi * .7, 'laque', .08, .06)
    for sg in (-1, 1): x = (xc + xd) / 2 + sg * (xd - xc) / 4; s.face('laque', G, x - (xd - xc) / 4 + .04, .06, x + (xd - xc) / 4 - .04, 2.08, -.165, None, vi * .35, 12); s.disque('verre', X(G, T(x, 1.5, -.135)), .17, '#ffffff', 14, 6); s.disque('caissonb', X(G, T(x, 1.5, -.15)), .17, lin('#ff9af0') * .5, 14, 8, [*s.un], (0, 1)); s.anneau('laiton', X(G, T(x, 1.5, -.16)), [(.2, 0), (.2, .025), (.17, .035), (.165, 0)], '#ffc24a', 16, 8, (0, 1)); f.tube('laiton', G, [(x - sg * .2, .9, -.16), (x - sg * .2, .9, -.1), (x - sg * .2, 1.25, -.1), (x - sg * .2, 1.25, -.16)], .014, '#ffc24a', 5, 5, seul=(0,))
    z_ = Z['carte_club']; s.face('vignette', G, .84, 1.2, 1.2, 1.72, .02, z_, '#ffffff', 11); s.b('laque', G, 1.02, 1.46, .006, .42, .58, .012, NOIR, .003, dens=8, seul=(0, 1)); s.b('pierre', G, (xc + xd) / 2, .03, -.05, xd - xc, .06, .13, '#8a7a94', .01, 'YZ', 8); s.store(G, w, [orange * .85, orange * .85, lin('#14404a')], 12, True)
    # cote place : deux baies vitrees de la salle, soubassement de carreaux
    Gp = s.G4[1]; B_ = [(-3.9, .75, -1.1, yh), (-.6, .75, 2.2, yh)]; f.plan('carreaux', Gp, -d / 2, 0, d / 2, 1.0 if 0 else y0, 0, lin('#e9dcc0') * .75, [*B_, (2.9, .02, 3.9, 2.3)], dens=10)
    for x0, ya, x1, y1 in B_: s.salle(x0, x1, y1, .9, lin('#8a4a3a'), lin('#e8c890') * .7, '#f0e2c4', lampes=2, te='#ffe0a8', zsol=ya, G=Gp); s.montants(Gp, x0, x1, ya, y1, -.1, orange * .7, 'laque', .08, .09, (2.05,)); f.poutre('laque', Gp, ((x0 + x1) / 2, ya, -.1), ((x0 + x1) / 2, y1, -.1), .06, 0, .08, orange * .7, .008, dens=6); s.vitre(Gp, x0 + .07, x1 - .07, ya + .07, y1 - .07, -.05); [f.pose('lampionnet', X(Gp, T(x0 + (x1 - x0) * (q + .5) / 2, 2.15, -.5), ECH(.5, .5, .5)), '#ffb45a') for q in range(2)]; s.b('bois', Gp, (x0 + x1) / 2, .92, -.5, x1 - x0 - .1, .06, .5, '#b8642e', .01, 'YZ', 6)
    f.creux('tole', Gp, 2.9, .02, 3.9, 2.3, 0, .14, mur, 6); s.face('tole', Gp, 2.9, .02, 3.9, 2.3, -.13, None, orange * .55, 9); s.montants(Gp, 2.9, 3.9, .02, 2.3, -.13, orange * .5, 'tole', .07, .05); s.b('zinc', Gp, 3.7, 1.1, -.09, .05, .16, .06, ZINC, .01, dens=5, seul=(0,)); z_ = Z['affiche_micro']
    for q, (u, z_) in enumerate(((-4.5, 'affiche_micro'), (2.5, 'carte_club'), (4.45, 'affiche_theatre'))): s.face('vignette', Gp, u - .27, 1.15, u + .27, 1.95, .008, Z[z_], '#ffffff', 9)
    for k in range(3): s.b('tole', Gp, -2.4 + k * 2.2, 2.95, .06, .5, .1, .12, NOIR, .01, dens=6, seul=(0, 1)); s.quad('lampe', Gp, [[-2.6 + k * 2.2, 2.895, .1], [-2.2 + k * 2.2, 2.895, .1], [-2.6 + k * 2.2, 2.895, .03], [-2.2 + k * 2.2, 2.895, .03]], (0, -1, 0), s.bl, '#ffe0a8', 5, (0, 1))
    f.plan('beton', s.G4[2], -w / 2, 0, w / 2, y0, 0, mur * .6, pas=99, dens=3)
    # ------------------------------------------------------------ enseignes et toit
    s.bandeau(s.E['CLUB VIOLINE'], z=.965, ep=.13, h=.78); s.drapeau(s.E['RAMO'], 1.75, bras=(1.7 - .1, -1.55), tirant=False)
    s.toit('enduit', mur); s.machines(lambda x, z: z > 1.9 and x > -1.2); s.antennes(); s.cabane(lin('#3f8f8a'), orange * .6, 'tole', 'store', '#ff5aa8'); s.fin()
