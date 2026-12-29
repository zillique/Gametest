"""V1, maison a colombages de la vieille ville : memes mesures, places et couleurs que plan.json et la maquette. construit(forge, immeuble, zones de l'image « divers »)"""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, hasard, norme
CREME, ZINC, FER = '#fff1d2', '#8f979a', '#4a423c'
def construit(f, b, Z, enseigne=None):
    c = b['couleurs']; w, d, h, y0, n = b['largeur'], b['profondeur'], b['h_etage'], b['h_rdc'], b['etages']; H = y0 + n * h; F = X(T(b['x'], 0, b['z']), RY(math.radians(b['orientation']))); r = hasard(b['graine'] * 31 + 7); alea = f.r
    bois, vert, mur = lin(c['menuiserie']) * 1.15, lin(c['accent']) * 1.15, lin(c['mur']); mur = (mur * .97 + mur @ [.2126, .7152, .0722] * .03) * [1.03, .95, .9]; vert = vert * .88 + vert @ [.2126, .7152, .0722] * .1; PI = lin('#dcbb84'); var = lambda q, a=.1: lin(q) * (1 + (r() - .5) * 2 * a) * [1, 1 + (r() - .5) * a * .4, 1 + (r() - .5) * a * .6]
    G4 = [X(F, RY(i * math.pi / 2), T(0, 0, (w if i % 2 else d) / 2)) for i in range(4)]
    def fleurs(G, x, y, z, l, k):   # jardiniere : bac, terre, feuilles et fleurs
        f.boite('bois', G, (x, y - .11, z), (l, .19, .22), bois * 1.1, .015, 'xXyYZ'); f.boite('bois', G, (x, y - .02, z), (l + .03, .035, .25), bois * 1.25, .008, 'xXyYZ')
        for s in (-1, 1): f.poutre('fer', G, (x + s * l * .38, y - .24, .03), (x + s * l * .38, y - .22, z + .1), .025, -.012, .012, FER, .004, dens=3)
        a = f.ancre(G, x - l / 2 - .1, y - .25, x + l / 2 + .1, y + .4, z + .2, 9); f.boite('bois', G, (x, y - .03, z), (l - .05, .02, .19), lin('#2a1c12'), .004, 'Y')
        q = alea; feu = [Z[f'feuille{i}'] for i in range(4)]; fl = [Z[f'fleur{i}'] for i in range(4)]
        def oriente(n, t):   # deux axes perpendiculaires a la direction n
            n = norme(n); u = norme(np.cross(n, [.3, .9, .2])); v = np.cross(n, u); return u * math.cos(t) + v * math.sin(t), -u * math.sin(t) + v * math.cos(t)
        # touffe de feuilles : dense et sombre en bas, plus claire dessus, quelques-unes retombent devant le bac
        for i in range(int(l * 150)):
            pend = i % 6 == 0; u_ = x + (q.random() - .5) * (l + .06); ha = q.random() ** .8; C = np.array([u_, y + .02 + ha * .17 * (1 + .35 * math.sin(u_ * 9 + k)), z - .07 + .2 * q.random()]) if not pend else np.array([u_, y - .17 * q.random(), z + .125 + .03 * q.random()]); n_ = np.array([q.normal(0, .5), .55 + .4 * ha, .7 + q.normal(0, .35)]) if not pend else np.array([q.normal(0, .4), .3, 1.]); e = q.uniform(.028, .052); a1, a2 = oriente(n_, q.random() * 6.28 if not pend else 3.1 + q.normal(0, .5))
            f.carton('divers', G, C, a1 * e, a2 * e, feu[q.choice(4, p=[.36, .36, .22, .06])], np.ones(3) * ((.35 + .65 * ha) if not pend else .85) * q.uniform(.8, 1.15), a, nor=norme(n_) * .5)
        # tetes de geranium : bouquets de petites fleurs a cinq petales, une couleur dominante par jardiniere
        dom = [('#e02a3c', '#f0637a'), ('#f07fae', '#fbd0dc'), ('#e8432a', '#ff9a5c'), ('#fff0ee', '#f59ab4'), ('#d2234f', '#ffc24a')][k % 5]
        for i in range(int(l * 13)):
            u_ = x + (i + .5 + q.normal(0, .3)) / int(l * 13) * l - l / 2; pend = q.random() < .16; C = np.array([u_, y + .15 + .13 * q.random() if not pend else y - .02, z + .02 + .1 * q.random() + .09 * pend]); R_ = q.uniform(.032, .06); t = lin(dom[int(q.random() < .24)]); f.tube('toile', G, [(u_ + q.normal(0, .02), y, z), C - [0, R_ * .3, 0]], .0028, '#5a7a34', 3, 2)
            for j in range(int(9 + R_ * 260)):
                n_ = norme(np.array([q.normal(), abs(q.normal()) * .9 - .15, q.normal() * .7 + .5])); e = q.uniform(.0115, .0175); a1, a2 = oriente(n_ + q.normal(0, .25, 3), q.random() * 6.28); f.carton('divers', G, C + n_ * R_ * [1, .75, 1], a1 * e, a2 * e, fl[q.integers(4)], t * q.uniform(.75, 1.2) * (.62 + .38 * max(0, n_[1])), a, nor=n_ * .6)
    def penture(Q, G, ch, yg, yq, l, cote):   # ferrure forgee : bande qui s'amincit, bout en palette, clous, noeud et gond scelle dans le bois
        g = -cote * l / 2; s = cote; e = alea.uniform(.9, 1.1); fe = lin(FER) * alea.uniform(.8, 1.3)
        f.poutre('fer', Q, (g - s * .012, yq, 0), (g + s * l * .4, yq, 0), .042 * e, .05, .073, fe, .005, dens=8); f.poutre('fer', Q, (g + s * l * .4, yq, 0), (g + s * l * .72, yq, 0), .028 * e, .05, .070, fe, .005, dens=8); f.boite('fer', X(Q, T(g + s * l * .74, yq, .06), RZ(math.pi / 4)), (0, 0, 0), (.036, .036, .018), fe, .006, 'xXyYZ', 8)
        for k in (.1, .3, .52, .74): f.tour_('fer', X(Q, T(g + s * l * k, yq, .07), RX(math.pi / 2)), [(.0095, 0), (.0085, .005), (.0, .0085)], fe * 1.4, 6, 8)
        f.tube('fer', G, [(ch - s * .012, yg - .045, .098), (ch - s * .012, yg + .045, .098)], .0145, fe, 8, 8); f.tour_('fer', X(G, T(ch - s * .012, yg, .098)), [(.0145, .045), (.012, .054), (0, .058)], fe, 6, 8); f.tube('fer', G, [(ch - s * .012, yg - .05, .098), (ch - s * .012, yg - .062, .07), (ch - s * .012, yg - .062, .0)], .009, fe, 6, 8); f.boite('fer', G, (ch - s * .012, yg - .062, .008), (.05, .07, .012), fe, .004, 'xXyYZ', 8)
    def volet(G, x, y, l, hh, cote, ang=0.):   # volet a planches, barres et ferrures ; charniere du cote de la fenetre
        ch = x - cote * l / 2; Q = X(G, T(ch, y, .05), RY(-cote * ang), T(cote * l / 2, 0, 0)); np_ = 4; t = var(vert, .06)
        for i in range(np_): f.boite('boispeint', X(Q, T(-l / 2 + (i + .5) * l / np_, 0, 0), RZ(math.pi / 2)), (0, 0, .018), (hh - .01 * r(), l / np_ - .006, .034), t * (.93 + .14 * r()), .006, 'YyZz' + ('x' if i % 2 else 'X'))
        for s in (-1, 1): f.boite('boispeint', Q, (0, s * hh * .33, .045), (l - .03, .085, .026), t * .97, .007); penture(Q, G, ch, y + s * hh * .33, s * hh * .33, l, cote)
        f.poutre('boispeint', Q, (-cote * l * .4, -hh * .29, 0), (cote * l * .4, hh * .29, 0), .075, .03, .056, t * .95, .006)
    def fenetre(G, x, ya, lw, wh, allume, prof=.2, volets=True, appui=True, simple=False):
        y1, x0, x1, z = ya + wh, x - lw / 2, x + lw / 2, -prof; cy = ya + wh / 2; cr = lin(CREME) * .92
        f.creux('enduit', G, x0, ya, x1, y1, 0, prof + .02, mur * .93)
        f.poutre('boispeint', G, (x0 + .035, ya, z), (x0 + .035, y1, z), .075, 0, .06, cr, .01); f.poutre('boispeint', G, (x1 - .035, y1, z), (x1 - .035, ya, z), .075, 0, .06, cr, .01); f.poutre('boispeint', G, (x0, y1 - .035, z), (x1, y1 - .035, z), .075, 0, .062, cr, .01); f.poutre('boispeint', G, (x0, ya + .045, z), (x1, ya + .045, z), .09, 0, .066, cr, .012); f.poutre('boispeint', G, (x, ya, z), (x, y1, z), .085, 0, .072, cr, .014)
        for s in (-1, 1):
            for k in (1, 2): f.poutre('boispeint', G, (x + s * .04, ya + wh * k / 3, z), (x + s * (lw / 2 - .07), ya + wh * k / 3, z), .028, .01, .04, cr, .006, dens=6)
        # vitre un peu inegale, une par battant
        for s in (-1, 1): xa, xb = sorted((x + s * .04, x + s * (lw / 2 - .07))); f.nappe('verre', G, [[[xa, ya + .09, z + .012], [xb, ya + .09, z + .012]], [[xa, y1 - .07, z + .012], [xb, y1 - .07, z + .012]]], [[[(r() - .5) * .03, (r() - .5) * .03, 1] for _ in range(2)] for _ in range(2)], [[[xa, ya], [xb, ya]], [[xa, y1], [xb, y1]]], '#ffffff', 6)
        # derriere : rideaux a plis, puis la piece
        zi = z - .06; genre = r(); a, b_, c_, d_ = Z['rideau']; lum = 1.0
        for s in (-1, 1):
            ouv = .42 + .42 * r();
            if genre < .2 and not allume: continue   # sans rideau
            m = 15; u = np.linspace(0, 1, m); xs = x + s * (lw / 2 - u * lw / 2 * (1 - ouv) - .02); zz = zi + .028 * np.sin(u * 25 + r() * 6); P = np.array([[[x_ + (0 if yy > 0 else s * .05 * uu), yb, z_] for x_, z_, uu in zip(xs, zz, u)] for yb, yy in ((ya + .03, 0), (y1 - .03 if genre > .42 or allume else ya + wh * .52, 1))]); N = np.array([[[-.8 * math.cos(uu * 25), 0, 1] for uu in u]] * 2); U = np.array([[[a + (c_ - a) * uu, b_ + (d_ - b_) * yy] for uu in u] for yy in (0, 1)])
            f.nappe('rideau_allume' if allume else 'divers', G, P, N, U, lin('#ffca7a') * 1.0 if allume else lin('#fffaf0') * .85, 5)
        if .2 <= genre <= .42 and not allume: f.tube('laiton', G, [(x0 + .05, ya + wh * .52, zi + .01), (x1 - .05, ya + wh * .52, zi + .01)], .008, '#b08038', 5, 4)
        f.nappe('piece', G, [[[x0, ya, zi - .06], [x1, ya, zi - .06]], [[x0, y1, zi - .06], [x1, y1, zi - .06]]], np.full((2, 2, 3), (0, 0, 1.)), [[[-lw / 2, 0], [lw / 2, 0]], [[-lw / 2, wh], [lw / 2, wh]]], np.array([1. if allume else 0., r(), r()]), 3)
        f.coulure(G, x0 - .08, x1 + .08, ya - .06, 1.1, 1.)
        if appui: f.boite('bois', G, (x, ya - .045, .045), (lw + .2, .085, .2), bois * 1.05, .02, 'xXyYZ')
        if volets: [volet(G, x + s * (lw / 2 + lw * .225), cy, lw * .44, wh, s, volets[(s + 1) // 2] if isinstance(volets, tuple) else .02 + .07 * r()) for s in (-1, 1)]
    OUV = {(0, 0, 0): (.05, .7), (0, 1, 2): (.5, .04), (0, 0, 2): (.2, .09), (3, 0, 1): (.32, .05), (3, 1, 2): (.06, .95)}   # volets pas tous ouverts pareil : (etage par face, angle gauche, angle droit)
    # ------------------------------------------------------------ etages : enduit entre les bois
    for i, G in enumerate(G4):
        l, av0 = (d, 0) if i % 2 else (w, 0); t = b['travees'] if i == 0 else 3; avant = i == 0
        if i == 1:   # contre la maison voisine : mur nu
            for k in range(n): f.plan('enduit', G, -l / 2 - .16 * (k + 1), y0 + k * h, l / 2, y0 + (k + 1) * h, 0, mur * .8, pas=99, dens=2)
            f.plan('pierre', G, -l / 2, 0, l / 2, y0, 0, PI * .7, pas=99, dens=2); continue
        for k in range(n):
            av = .16 * (k + 1) if avant else 0; Q = X(G, T(0, 0, av)); y = y0 + k * h; B = l / t; lw, wh, al = B * .36, h * .5, h * .3; xs = [-l / 2 + (j + .5) * B for j in range(t)]; ga, dr = -l / 2, l / 2
            if i == 3: dr += .16 * (k + 1)   # le mur de cote suit l'avancee de la facade
            f.plan('enduit', Q, ga, y, dr, y + h, 0, mur, [(x - lw / 2, y + al, x + lw / 2, y + al + wh) for x in xs], duv=(i * 3.7, k * 1.3 + i))
            for j, x in enumerate(xs):
                fenetre(Q, x, y + al, lw, wh, allume=(i == 3 and k == 0 and j == 2) or (i == 2 and k == 1 and j == 0), volets=False if i == 2 else OUV.get((i, k, j), True))
                if avant and (k, j) not in ((1, 1),): fleurs(Q, x, y + al - .02, .2, lw + .24, k + j)
            f.coulure(Q, ga, dr, y + h - .2, .7, .55)
            z = .055; P = lambda a, b_, l_=.17, e=.0, m=4, fr=1., bt=False: f.poutre('bois', Q, a, b_, l_, -.05 if not bt else -.19, z + e, bois * (.82 + .36 * r()) * fr, .022, .006, m, bouts=(bt, bt))
            P((ga, y + .1, 0), (dr, y + .1, 0), .23, .03, 6, bt=True); P((ga, y + h - .1, 0), (dr, y + h - .1, 0), .23, .022, 6, bt=True)
            for j in range(t + 1): x = -l / 2 + .1 + j * (l - .2) / t; P((x, y + .2, 0), (x, y + h - .2, 0), .18 if 0 < j < t else .21, .006)
            if i == 3: P((dr - .1, y + .2, 0), (dr - .1, y + h - .2, 0), .2, .008)
            for j in range(t):
                x = -l / 2 + j * B; u = (j + k) % 2; P((x + (.14 if u else B - .14), y + .2, 0), (x + (B * .3 if u else B * .7), y + h - .22, 0), .13, -.012); P((x + .19, y + h * .275, 0), (x + B - .19, y + h * .275, 0), .11, -.008, 3)
                for s in (-1, 1): P((x + B / 2 + s * (lw / 2 + .05), y + h * .3, 0), (x + B / 2 + s * (lw / 2 + .05), y + h - .2, 0), .09, -.014, 2)   # montants de la fenetre, sous les volets
            if avant:   # bouts de solives sous l'avancee
                for j in range(9): f.boite('bois', G, (-l / 2 + .25 + j * (l - .5) / 8, y - .085, av - .03), (.16, .19, .36), bois * (.8 + .4 * r()), .025, 'xXyZ')
                f.nappe('bois', G, [[[-l / 2, y, av - .17], [l / 2, y, av - .17]], [[-l / 2, y, av + .06], [l / 2, y, av + .06]]], np.full((2, 2, 3), (0, -1., 0)), [[[0, 0], [l, 0]], [[0, .25], [l, .25]]], bois * .8)
    # ------------------------------------------------------------ rez-de-chaussee de pierre
    for i, G in enumerate(G4):
        if i == 1: continue
        l = d if i % 2 else w; avant = i == 0; na = 3 if avant else 2; po = .6; B = (l - po) / na; xs = [-l / 2 + po / 2 + (j + .5) * B for j in range(na)]; lb = B - po; yh = y0 - .5; t = PI * 1.04
        if avant: tr = [(x - lb / 2, .7 if j != 1 else 0, x + lb / 2, yh) for j, x in enumerate(xs)]
        else: tr = [(x - lb / 2, .72, x + lb / 2, yh) for x in xs]
        f.plan('pierre', G, -l / 2, 0, l / 2, y0, 0, t, tr, duv=(i * 1.3, .1))
        for q in tr: f.creux('pierre', G, *q, 0, .09 if not avant else .2, t * .95)
        # soubassement et bandeau
        for a, e in ((-l / 2 - .05, xs[1] - lb / 2 if avant else l / 2 + .05), *(((xs[1] + lb / 2, l / 2 + .05),) if avant else ())): f.poutre('pierre', G, (a, .34, 0), (e, .34, 0), .68, -.02, .055, t * .82, .025, bouts=(True, True))
        f.coulure(G, -l / 2, l / 2, yh, .9, .7)
        f.poutre('pierre', G, (-l / 2 - .06, yh + .07, 0), (l / 2 + .06, yh + .07, 0), .14, -.02, .07, t * 1.03, .03)
        if avant: continue
        for j, x in enumerate(xs):
            f.plan('enduit', X(G, T(0, 0, -.09)), x - lb / 2, .72, x + lb / 2, yh, 0, (t + mur) / 2, [(x - .55, 1.05, x + .55, 2.45)], duv=(j * 1.7 + i, .4))
            if i == 2: f.plan('boispeint', X(G, T(0, 0, -.12)), x - .55, 1.05, x + .55, 2.45, 0, vert * .8); continue
            Q = X(G, T(0, 0, -.09)); fenetre(Q, x, 1.05, 1.1, 1.4, False, .14); f.poutre('pierre', Q, (x - .75, 2.56, 0), (x + .75, 2.56, 0), .2, -.02, .035, t, .02); f.boite('pierre', Q, (x, .985, .06), (1.4, .12, .24), t * 1.02, .025)
    # devanture : vitrines, pains, porte
    G = G4[0]; B = (w - .6) / 3; lb = B - .6; yh = y0 - .5; bl = Z['blanc']; ub = lambda P: np.broadcast_to([bl[0] + .01, bl[3] + .01], (*np.shape(P)[:2], 2)); pa = Z['pain']
    def pain(M, L, l_, hh, t, fin):   # miche, batard ou baguette : bosse irreguliere, croute dessinee en long
        n1, n2 = (13, 10) if fin else (7, 5); s = np.linspace(.02, math.pi - .02, n1); a_ = np.linspace(-.45, math.pi + .45, n2); g = alea.random(4) * 6; R_ = np.sin(s) ** .5 * (1 + .05 * np.sin(s * 5 + g[0])); co = .02 * np.sin(s * 2 + g[1]) * (L / .3)
        P = np.array([[[l_ / 2 * R_[i] * math.cos(t_) + co[i], hh * (.32 + .68 * math.sin(t_)) * R_[i] ** .8 * (1 + .05 * math.sin(t_ * 5 + s[i] * 4 + g[2])), -L / 2 * math.cos(s[i])] for t_ in a_] for i in range(n1)]); N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N[..., 1] += 1e-9; N *= np.sign((N * (P - [0, hh * .35, 0])).sum(2, keepdims=True) + 1e-12)
        f.nappe('divers', M, P, N, np.array([[[pa[0] + (pa[2] - pa[0]) * j / (n2 - 1), pa[1] + (pa[3] - pa[1]) * i / (n1 - 1)] for j in range(n2)] for i in range(n1)]), t, 14 if fin else 9)
    def rangee(xa, xb, y, za, zb, fin):   # pains melanges, jamais deux fois le meme rang
        u = xa; genre = alea.random()
        while u < xb - .08:
            if alea.random() < .22: genre = alea.random()
            zc = (za + zb) / 2 + alea.normal(0, .02); t = np.ones(3) * alea.uniform(.78, 1.12) * [1, alea.uniform(.9, 1.04), alea.uniform(.8, 1.05)]
            if genre < .35: l_, L, hh, ya = alea.uniform(.17, .23), alea.uniform(.2, .26), alea.uniform(.1, .14), alea.random() * 6
            elif genre < .75: l_, L, hh, ya = alea.uniform(.1, .13), alea.uniform(.24, .32), alea.uniform(.075, .1), alea.normal(.25, .2)
            else: l_, L, hh, ya = alea.uniform(.07, .09), alea.uniform(.1, .14), alea.uniform(.055, .07), alea.random() * 6
            la = max(l_, abs(math.sin(ya)) * L); pain(X(G, T(u + la / 2, y, zc), RY(ya)), min(L, (zb - za) * 1.05), l_, hh, t, fin)
            if genre >= .75: pain(X(G, T(u + la / 2 + .01, y + .045, zc + .02), RY(ya + 1)), L, l_, hh, t * .95, fin); pain(X(G, T(u + la / 2, y, zc - .13), RY(ya + 2)), L, l_, hh, t * 1.05, False)
            u += la + alea.uniform(.015, .05)
    # la piece : murs, plafond, carrelage, etageres du fond, comptoir, lampes
    sx, sz, sy = 3.5, -3.0, 2.9; fo = lambda m, P, n_, col, dens=7: f.nappe(m, G, P, np.broadcast_to(np.array(n_, float), np.shape(P)), [[[p[0] + p[2], p[1] + p[2] * (n_[1] != 0)] for p in q] for q in P], col, dens)
    fo('enduit', [[[-sx, .1, sz], [sx, .1, sz]], [[-sx, sy, sz], [sx, sy, sz]]], (0, 0, 1), lin('#d8b07c')); fo('enduit', [[[-sx, sy, -.22], [sx, sy, -.22]], [[-sx, sy, sz], [sx, sy, sz]]], (0, -1, 0), lin('#e8d6b4')); fo('dalles', [[[-sx, .115, -.2], [sx, .115, -.2]], [[-sx, .115, sz], [sx, .115, sz]]], (0, 1, 0), lin('#a8744c'))
    for s in (-1, 1): fo('enduit', [[[s * sx, .1, sz], [s * sx, .1, -.22]], [[s * sx, sy, sz], [s * sx, sy, -.22]]], (-s, 0, 0), lin('#d8b07c'))
    for y in (1.02, 1.42, 1.82, 2.22): f.boite('bois', G, (0, y - .02, sz + .17), (5.6, .035, .32), lin('#7a4c2a'), .006, 'yYZ', 8); rangee(-2.7, 2.7, y, sz + .04, sz + .3, False)
    for x in (-2.8, -.95, .95, 2.8): f.boite('bois', G, (x, 1.35, sz + .17), (.05, 2.45, .33), lin('#6a4024'), .006, 'xXZ', 8)
    f.boite('bois', G, (0, .6, -2.05), (4.4, .98, .55), lin('#8a5a34'), .02, 'xXYZ', 8); f.boite('pierre', G, (0, 1.11, -2.05), (4.55, .05, .65), lin('#e2d6c0'), .012, 'xXyYZ', 8); rangee(-2.0, -.9, 1.135, -2.25, -1.85, False)
    for x in (-1.3, .25, 1.7): f.tube('fer', G, [(x, sy, -1.75), (x, 2.36, -1.75)], .006, FER, 4, 3); f.tour_('laiton', X(G, T(x, 0, -1.75)), [(.02, 2.37), (.06, 2.33), (.15, 2.2)], '#b08038', 12, 6); f.tour_('lampe', X(G, T(x, 0, -1.75)), [(.02, 2.27), (.045, 2.24), (.045, 2.2), (.0, 2.16)], lin('#ffd49a'), 8, 6); P = [[[x - .13, 2.19, -1.88], [x + .13, 2.19, -1.88]], [[x - .13, 2.19, -1.62], [x + .13, 2.19, -1.62]]]; f.nappe('lampe', G, P, np.full((2, 2, 3), (0, -1., 0)), ub(P), lin('#ffc98a'), 4)
    for j in (0, 2):
        x = -w / 2 + .3 + (j + .5) * B; x0, x1, z = x - lb / 2, x + lb / 2, -.17; cr = vert * .92
        for a, b_, l_ in (((x0 + .045, .7, z), (x0 + .045, yh, z), .1), ((x1 - .045, yh, z), (x1 - .045, .7, z), .1), ((x0, .77, z), (x1, .77, z), .15), ((x0, yh - .06, z), (x1, yh - .06, z), .13), ((x, .8, z), (x, yh, z), .06), ((x0, 2.12, z), (x1, 2.12, z), .055)): f.poutre('boispeint', G, a, b_, l_, 0, .09, cr, .016)
        f.boite('pierre', G, (x, .665, .02), (lb + .16, .09, .3), PI * 1.05, .02)
        f.nappe('verre', G, [[[x0 + .08, .83, z + .03], [x1 - .08, .83, z + .03]], [[x0 + .08, yh - .1, z + .03], [x1 - .08, yh - .1, z + .03]]], np.full((2, 2, 3), (0, 0, 1.)), [[[0, 0], [1.5, 0]], [[0, 1.6], [1.5, 1.6]]], '#ffffff', 5)
        # presentoir en gradins derriere la vitre
        for y, za, zb in ((.80, -.72, -.24), (1.12, -1.02, -.68)): f.boite('bois', G, (x, y - .4, (za + zb) / 2), (lb - .06, .8, zb - za), lin('#7a4c2a'), .012, 'xXYZ', 10); rangee(x - lb / 2 + .1, x + lb / 2 - .1, y, za + .02, zb - .02, True)
        f.boite('bois', G, (x, 1.66, -.86), (lb - .1, .03, .3), lin('#7a4c2a'), .006, 'xXyYZ', 10); rangee(x - lb / 2 + .15, x + lb / 2 - .15, 1.675, -1.0, -.74, True)
        for s in (-1, 1): f.boite('fer', G, (x + s * (lb / 2 - .1), 1.4, -.98), (.02, .55, .02), FER, .003, 'xXZ', 6)
        P = [[[x - .3, yh + .16, -.75], [x + .3, yh + .16, -.75]], [[x - .3, yh + .16, -.4], [x + .3, yh + .16, -.4]]]; f.nappe('lampe', G, P, np.full((2, 2, 3), (0, -1., 0)), ub(P), lin('#ffc98a'), 3)
        # store de toile raye, use, un peu detendu, avec ses bras de fer
        m, nb = 13, 7; za, zb, ya, yb = .06, 1.0, yh + .02, yh - .42
        for s in range(6):
            for bas in (0, 1):
                u0, u1 = s / 6, (s + 1) / 6; U = np.linspace(u0, u1, 4); V = np.linspace(0, 1, 5) if not bas else np.linspace(0, 1, 3); col = (lin('#fff3dc') if s % 2 else vert) * (1 if not bas else .95)
                def pt(u, v): X_ = x - lb / 2 - .14 + u * (lb + .28); cr_ = .05 * math.sin(v * math.pi) * (1 + .5 * math.sin(u * 18.8 + j)); return [X_, ya + (yb - ya) * v - cr_, za + (zb - za) * v] if not bas else [X_ , yb - v * (.13 + .045 * abs(math.sin(u * 6 * math.pi))), zb + .015 * math.sin(u * 37)]
                P = np.array([[pt(u, v) for u in U] for v in V]); N = np.full(P.shape, (0, .9, .45) if not bas else (0, .1, 1.)); f.nappe('toile', G, P, N, np.stack([P[..., 0] * 1.5, (P[..., 2] + P[..., 1]) * 1.5], 2), col, 8)
        for s in (-1, 1): X_ = x + s * (lb / 2 + .1); f.tube('fer', G, [(X_, yb - .02, zb - .02), (X_, yb - .1, zb * .5), (X_, yb - .3, .04)], .011, FER, 5, 3)
        f.tube('fer', G, [(x - lb / 2 - .14, yb, zb), (x + lb / 2 + .14, yb, zb)], .014, FER, 5, 3)
    x = 0.; Q = X(G, T(0, 0, -.2)); x0, x1 = x - lb / 2, x + lb / 2
    f.poutre('bois', Q, (x0, yh - .09, 0), (x1, yh - .09, 0), .2, -.02, .13, bois * 1.6, .02, .004, 3)
    for s in (-1, 1): f.poutre('bois', Q, (s * (lb / 2 - .06), .1, 0), (s * (lb / 2 - .06), yh - .18, 0), .13, -.02, .11, bois * 1.5, .018)
    for s in (-1, 1):   # deux vantaux : cadre, panneau en bas, petits carreaux en haut
        a, e = sorted((s * .006, s * (lb / 2 - .125))); m = (a + e) / 2; l_ = e - a; t = var(vert, .05); yt = yh - .19; f.plan('boispeint', Q, a, .12, e, yt, .0, t * .8, [(a + .1, 1.12, e - .1, yt - .12)])
        for p, q, g in (((a + .055, .12, 0), (a + .055, yt, 0), .11), ((e - .055, yt, 0), (e - .055, .12, 0), .11), ((a, .24, 0), (e, .24, 0), .24), ((a, 1.05, 0), (e, 1.05, 0), .16), ((a, yt - .06, 0), (e, yt - .06, 0), .12)): f.poutre('boispeint', Q, p, q, g, 0, .035, t, .01)
        f.boite('boispeint', Q, (m, .66, .012), (l_ - .3, .5, .03), t * 1.05, .02)
        f.poutre('boispeint', Q, (m, 1.12, 0), (m, yt - .1, 0), .026, 0, .028, t, .006, dens=6); [f.poutre('boispeint', Q, (a + .1, 1.12 + (yt - 1.24) * k / 3, 0), (e - .1, 1.12 + (yt - 1.24) * k / 3, 0), .026, 0, .027, t, .006, dens=6) for k in (1, 2)]
        f.nappe('verre', Q, [[[a + .1, 1.12, .01], [e - .1, 1.12, .01]], [[a + .1, yt - .12, .01], [e - .1, yt - .12, .01]]], np.full((2, 2, 3), (0, 0, 1.)), [[[0, 0], [.6, 0]], [[0, 1.1], [.6, 1.1]]], '#ffffff', 5); pass
        f.tube('laiton', Q, [(s * .06, 1.0, .035), (s * .06, 1.0, .085), (s * .06, 1.13, .09), (s * .06, 1.13, .035)], .012, '#d8a848', 6, 3)
    f.boite('pierre', G, (0, .055, .16), (lb + .5, .13, .66), PI * .98, .03, 'xXYZ', 14)
    # ------------------------------------------------------------ pignons et toit
    e = b['toit']['h']; av = .16 * n
    for s, i in ((1, 0), (-1, 2)):
        Q = X(F, RY(0 if s > 0 else math.pi), T(0, 0, d / 2 + (av if s > 0 else 0))); hf = [(-1.12 - .38, H + e * .2 - .02, -1.12 + .38, H + e * .2 + 1.02), (1.12 - .38, H + e * .2 - .02, 1.12 + .38, H + e * .2 + 1.02)] if s > 0 else []
        # triangle : bandes horizontales, trouees par les deux lucarnes
        ys = sorted({H, H + e, *[v for t in hf for v in (t[1], t[3])], H + e * .75}); de = f.d; nw, nh = int(w * de) + 1, int(e * de) + 1; g = np.stack(np.meshgrid(np.linspace(-w / 2, w / 2, nw), np.linspace(H, H + e, nh)), 2); A = np.dstack([g, np.zeros((nh, nw))]); R = Q[:3, :3]; nn = R @ [0, 0, 1.]; ca = f.carte(A @ R.T + Q[:3, 3], np.broadcast_to(nn, A.shape).copy())
        for a, z_ in zip(ys, ys[1:]):
            wa, wb = w / 2 * (1 - (a - H) / e), w / 2 * (1 - (z_ - H) / e); co = [t for t in hf if t[1] < (a + z_) / 2 < t[3]]; bords = [(-wa, -wb)] + [v for t in co for v in ((t[0],) * 2, (t[2],) * 2)] + [(wa, wb)]
            for p, q in zip(bords[::2], bords[1::2]): V = np.array([[p[0], a, 0], [q[0], a, 0], [q[1], z_, 0], [p[1], z_, 0.]]); f.pousse('enduit', V @ R.T + Q[:3, 3], np.broadcast_to(nn, (4, 3)).copy(), V[:, :2] + [i * 2.1, .7], [[0, 1, 2], [0, 2, 3]], mur, np.stack([(V[:, 0] + w / 2) / w * (nw - 1) + .5, (V[:, 1] - H) / e * (nh - 1) + .5], 1), ca)
        for t in hf: fenetre(Q, (t[0] + t[2]) / 2, t[1], .76, 1.04, False, .14, volets=False)
        P = lambda a, b_, l_=.17, z=.055, m=4: f.poutre('bois', Q, a, b_, l_, -.05, z, bois * (.82 + .36 * r()), .022, .006, m)
        for u in (-1, 1): P((u * (w / 2 - .02), H - .13, 0), (u * .05, H + e - .23, 0), .2, .075, 6); P((u * w * .12, H + .15, 0), (u * w * .28, H + e * .42 - .08, 0), .13, .04) if s < 0 else None
        P((-w * .235, H + e * .5, 0), (w * .235, H + e * .5, 0), .19, .06, 5); P((0, H, 0), (0, H + e - .1, 0), .19, .058); P((-w / 2, H + .09, 0), (w / 2, H + .09, 0), .2, .07, 5)
        if s > 0:
            for u in (-1, 1): P((u * w * .36, H + .15, 0), (u * w * .245, H + e * .5, 0), .13, .04); P((u * .1, H + e * .55, 0), (u * w * .15, H + e * .68, 0), .11, .04, 2)
    a = math.atan2(e, w / 2); L = math.hypot(e, w / 2) + .5; za, zb = -d / 2 - .4, d / 2 + av + .42; larg = zb - za; tu = lin(c['toit']); nr = int(round(L / .25)); pas = L / nr; r0 = 33 / 1024 * 3.25; cz = 28
    for s in (-1, 1):
        M = X(F, T(0, H + e + .055, 0), RZ(-s * a)); flou = f.r.normal(0, .012, (nr + 1, cz + 1)); zs = np.linspace(za, zb, cz + 1)
        def creuse(u, z): v = (z - za) / larg; return -.075 * math.sin(v * math.pi) * math.sin(min(1, u / L) * math.pi) - .03 * math.sin(v * 9 + s) * math.sin(u * 1.4)
        nu, nv = int(L * f.d) + 1, int(larg * f.d) + 1; gu, gz = np.linspace(0, L, nu), np.linspace(za, zb, nv); A = np.array([[[s * u, .12 + creuse(u, z), z] for z in gz] for u in gu]); R = M[:3, :3]; ca = f.carte(A @ R.T + M[:3, 3], np.broadcast_to(R @ [0, 1., 0], A.shape).copy()); lu = lambda u, z: [(z - za) / larg * (nv - 1) + .5, u / L * (nu - 1) + .5]
        for i in range(nr):   # un rang de tuiles, releve de 3,5 cm sur le suivant
            u0, u1 = i * pas, (i + 1) * pas + .012; P = []; LL = []; U = []
            for u, y_ in ((u0, .052), (u1, .098)): P.append([[s * u, y_ + creuse(u, z) + flou[i, k], z] for k, z in enumerate(zs)]); LL.append([lu(u, z) for z in zs]); U.append([[z * s, -(r0 + u)] for z in zs])
            N = np.zeros((2, cz + 1, 3)); N[..., 1] = 1; N[..., 0] = -s * .13; ti = np.stack([np.stack([tu * (1 + .16 * math.sin(z * 1.9 + i * .7) * math.sin(i * 1.3 + z)) for z in zs])] * 2); f.nappe('tuiles', M, P, N, U, ti, carte=ca, L=LL)
            dernier = i == nr - 1
            if not dernier: q = np.array(P[1]); bas = q.copy(); bas[..., 1] -= .105; f.nappe('tuiles', M, [q, bas], np.full((2, cz + 1, 3), (s, .25, 0)), [U[1], [[t[0], t[1] - .045] for t in U[1]]], ti * .55, carte=ca, L=[LL[1], LL[1]])
        # bord bas : les tuiles y montrent leur onde
        nt = int(larg / .25 * 6); zz = np.linspace(za, zb, nt + 1); on = np.array([.028 * max(0, math.cos((z * s - 66 / 1024 * 3.25) / .25 * 6.2832)) ** 1.5 for z in zz]); hau = np.array([[s * (L + .012), .1 + creuse(L, z) + o, z] for z, o in zip(zz, on)]); ba = hau - [0, .03, 0]; ba2 = ba - [s * .25, .01, 0]; der = hau - [s * .1, .012, 0]; der[:, 1] = np.minimum(der[:, 1], hau[:, 1]); UL = [lu(L, z) for z in zz]; Uz = lambda v: [[z * s, v] for z in zz]
        f.nappe('tuiles', M, [der, hau, ba, ba2], [np.full((nt + 1, 3), (0, 1., 0)), np.full((nt + 1, 3), (s * .6, .8, 0)), np.full((nt + 1, 3), (s, -.2, 0)), np.full((nt + 1, 3), (0, -1., 0))], [Uz(-r0 - L + .1), Uz(-r0 - L), Uz(-r0 - L - .03), Uz(-r0 - L - .2)], tu * .9, carte=ca, L=[UL] * 4)
        # dessous de toit : voliges, chevrons, planche de rive, gouttiere
        f.nappe('bois', M, [[[s * (L - .02), 0, za], [s * (L - .02), 0, zb]], [[s * (L - .75), 0, za], [s * (L - .75), 0, zb]]], np.full((2, 2, 3), (0, -1., 0)), [[[za, 0], [zb, 0]], [[za, .73], [zb, .73]]], bois * .8); f.poutre('bois', M, (s * (L - .02), .03, za), (s * (L - .02), .03, zb), .03, -.05, .05, bois * .9, .006, haut=(0, 1, 0))
        for k in range(14): f.poutre('bois', M, (s * (L - .85), -.06, za + .3 + k * (larg - .6) / 13), (s * (L - .07), -.06, za + .3 + k * (larg - .6) / 13), .1, -.075, .055, bois * (.8 + .3 * r()), .012, ferme=True, haut=(0, 1, 0), bouts=(False, True), dens=6)
        for zc, sg in ((za, -1), (zb, 1)):
            f.poutre('bois', M, (0, 0, zc - sg * .02), (s * L, 0, zc - sg * .02), .05, -.13, .1, bois * 1.05, .012, .004, 5, haut=(0, 1, 0), ferme=True, bouts=(False, True)); ze = d / 2 + av if sg > 0 else -d / 2; f.nappe('bois', M, [[[0, -.005, ze - sg * .02], [s * L, -.005, ze - sg * .02]], [[0, -.005, zc], [s * L, -.005, zc]]], np.full((2, 2, 3), (0, -1., 0)), [[[0, 0], [L, 0]], [[0, .4], [L, .4]]], bois * .75)
            P = [[[s * u, y_, zc + dz] for u in np.linspace(0, L, 14)] for y_, dz in ((.13, -sg * .16), (.145, -sg * .02), (.12, sg * .035), (.03, sg * .035))]; P = [[[p[0], p[1] + creuse(abs(p[0]), zc), p[2]] for p in q] for q in P]; f.nappe('tuiles', M, P, [np.full((14, 3), v) for v in ((0, 1., 0), (0, 1, sg * .3), (0, .3, sg * 1.), (0, 0, sg * 1.))], [[[k * .25, v] for k in np.linspace(0, L / .25, 14)] for v in (0, .15, .2, .3)], tu * .85)
        yg = H + e - math.sin(a) * L + .02; xg = s * (math.cos(a) * L + .07); f.nappe('zinc', F, [[[xg + s * .075 * math.cos(t), yg + .075 * math.sin(t) - .02, z] for z in np.linspace(za + .05, zb - .05, 6)] for t in np.linspace(-math.pi, 0, 7)], [[[s * math.cos(t), math.sin(t), 0]] * 6 for t in np.linspace(-math.pi, 0, 7)], [[[z, t * .08] for z in np.linspace(za, zb, 6)] for t in range(7)], ZINC, 8)
        f.nappe('zinc', F, [[[xg + s * .072 * math.cos(t), yg + .072 * math.sin(t) - .018, z] for z in np.linspace(za + .05, zb - .05, 6)] for t in np.linspace(-math.pi, 0, 7)], [[[-s * math.cos(t), -math.sin(t), 0]] * 6 for t in np.linspace(-math.pi, 0, 7)], [[[z, t * .08] for z in np.linspace(za, zb, 6)] for t in range(7)], lin(ZINC) * .6, 4)
        f.tube('zinc', F, [(xg + s * .075, yg - .02, za + .05), (xg + s * .075, yg - .02, zb - .05)], .011, ZINC, 5, 6)
        if s < 0:   # descente d'eau, cote place
            zt = d / 2 - .33; f.tube('zinc', F, [(xg, yg - .08, zt), (xg, yg - .22, zt), (-w / 2 - .13, yg - .62, zt), (-w / 2 - .13, yg - .8, zt), (-w / 2 - .13, y0 + 1, zt), (-w / 2 - .13, .75, zt)], .045, ZINC, 8, 8); f.tube('fonte', F, [(-w / 2 - .13, .8, zt), (-w / 2 - .13, .0, zt)], .055, '#3f4a44', 8, 8)
            for y in (yg - .95, y0 + 2.5, y0 + .6, 1.9): f.tube('fer', F, [(-w / 2 - .13, y - .015, zt), (-w / 2 - .13, y + .015, zt)], .053, FER, 8, 3); f.boite('fer', F, (-w / 2 - .06, y, zt), (.12, .025, .02), FER, .003, 'yYZz', 3)
    # faitage : tuiles demi-rondes, joints de mortier
    k = int(larg / .36); lt = larg / k
    for i in range(k):
        z0_, z1_ = za + i * lt, za + (i + 1) * lt + .03; q = np.linspace(-.6, math.pi + .6, 9); yc = H + e + .075 - .06 * math.sin((i + .5) / k * math.pi) + f.r.normal(0, .006); t = tu * (.8 + .4 * r()); P = [[[-(R_) * math.cos(v), yc + R_ * math.sin(v) * .8, z_] for v in q] for z_, R_ in ((z0_, .14), (z1_, .155))]; f.nappe('terre', F, P, [[[-math.cos(v), math.sin(v), 0] for v in q]] * 2, [[[z_, v * .13] for v in q] for z_ in (z0_, z1_)], t, 10); f.nappe('terre', F, [P[1], [[p[0] * .85, p[1] - .02, p[2]] for p in P[1]]], np.full((2, 9, 3), (0, 0, 1.)), [[[0, v * .1] for v in q]] * 2, t * .6, 5)
    # cheminee
    x, y, z = w * .3, H + e * .3, -d * .2; f.boite('brique', F, (x, y + 1.3, z), (.75, 3.4, .75), '#c8674a', .012, 'xXZz'); f.boite('brique', F, (x, y + 2.78, z), (.84, .16, .84), '#c8674a', .012, 'xXyYZz'); f.boite('pierre', F, (x, y + 3.0, z), (.98, .12, .98), '#e6cb98', .03, 'xXyYZz'); yb = H + e - (abs(x) - .4) * e / (w / 2)
    f.boite('zinc', F, (x, yb - .3, z), (.82, .75, .82), lin(ZINC) * .8, .006, 'xXZz')
    for s in (-.2, .2): f.tour_('terre', F, [(.13, y + 3.05), (.125, y + 3.35), (.15, y + 3.38), (.15, y + 3.44), (.11, y + 3.46), (.09, y + 3.2)], '#d2622f', 12) if False else f.tour_('terre', X(F, T(x + s, 0, z)), [(.13, y + 3.05), (.115, y + 3.38), (.145, y + 3.41), (.145, y + 3.48), (.1, y + 3.5), (.085, y + 3.25)], '#d2622f', 12)
    # lierre qui grimpe, cote place, du cote cour
    G = G4[3]; l = d; yh_ = y0 + h * .85; an = f.ancre(G, -l / 2 - .6, 0, -l / 2 + 2.2, yh_ + .6, .16, 7); tige = [(-l / 2 + .45, 0, .08)] + [(-l / 2 + .45 + math.sin(u * 7) * .16 + u * .4, u * yh_, .1) for u in np.linspace(.1, 1, 9)]; f.tube('bois', G, tige, np.linspace(.035, .012, 10), '#6a5038', 5, 4)
    for i in range(300):
        u = r() ** .85; la = .55 * (1 - .55 * u) + .15; X0 = -l / 2 + .5 + math.sin(u * 7) * .22 + u * .45 + (r() - .5) * 2 * la; Y = .1 + u * yh_ + (r() - .5) * .4; q = .15 + .1 * r(); t = (r() - .5) * 1.6; C = np.array([max(X0, -l / 2 - .3), Y, .12 + .12 * r()]); f.carton('divers', G, C, q * np.array([math.cos(t), math.sin(t), .35 * (r() - .5)]), q * np.array([-math.sin(t), math.cos(t), .45 * (r() - .2)]), Z[f'lierre{2 if r() < .1 else int(r() * 2)}'], lin('#ffffff') * (.7 + .5 * r()), an)
    # enseigne en fer forge
    if enseigne:
        q = enseigne; u, y, l, hh = q['u'], q['y'], q['l'], q['h']; D = d / 2; zc = D + .35 + .2 + l / 2; Q = X(F, T(u, y, zc)); a, b_, c_, d_ = Z['enseigne']
        for s in (1, -1): f.nappe('enseigne', X(Q, RY(s * math.pi / 2), T(0, 0, .032)), [[[-l / 2, -hh / 2, 0], [l / 2, -hh / 2, 0]], [[-l / 2, hh / 2, 0], [l / 2, hh / 2, 0]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b_], [c_, b_]], [[a, d_], [c_, d_]]], '#ffffff', 16)
        for p, e_ in (((0, -hh / 2, -l / 2), (0, -hh / 2, l / 2)), ((0, hh / 2, l / 2), (0, hh / 2, -l / 2)), ((0, -hh / 2, l / 2), (0, hh / 2, l / 2)), ((0, hh / 2, -l / 2), (0, -hh / 2, -l / 2))): f.poutre('fer', Q, p, e_, .085, -.02, .02, FER, .008, haut=norme(np.array(p) + np.array(e_)), ferme=True, dens=5)
        yb = hh / 2 + .2; z1 = l / 2 + .12; zm = D + .32 - zc + .02; f.tube('fer', Q, [(0, yb, zm), (0, yb, z1)], .022, FER, 6, 5); f.tube('fer', Q, [(0, yb + .75, zm), (0, yb + .42, -.1), (0, yb + .02, z1 - .15)], .014, FER, 6, 5)
        for zz in (-l * .38, l * .38): f.tube('fer', Q, [(0, yb, zz), (0, hh / 2, zz)], .01, FER, 5, 3)
        def volute(z_, y_, R_, sg, tours=1.6): return [(0, y_ + R_ * (1 - t / (tours * 6.283) * .82) * math.sin(t * sg + 1.57), z_ + R_ * (1 - t / (tours * 6.283) * .82) * math.cos(t * sg + 1.57)) for t in np.linspace(0, tours * 6.283, 26)]
        f.tube('fer', Q, volute(zm + .28, yb + .2, .19, 1), .009, FER, 4, 4); f.tube('fer', Q, volute(z1 - .03, yb + .11, .1, -1), .009, FER, 4, 4); f.tube('fer', Q, volute(zm + .62, yb + .12, .115, -1), .008, FER, 4, 4); f.boite('fer', Q, (0, yb + .35, zm - .02), (.09, 1.0, .03), FER, .006)
