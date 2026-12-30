"""N1, superette au coin de la rue des neons : memes mesures, places et couleurs que plan.json et la maquette. construit(forge, immeuble, zones des images, enseignes)
Faces : 0 = rue (sud), 3 = place (ouest). Les faces 1 et 2 touchent les voisins : murs nus."""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, hasard, norme
from communs import ECH, tube_lettre
NOIR, GRIS, ZINC, CREME = '#1d1a24', '#8f8f98', '#9aa1a6', '#fff3dc'
TEINTES = [('#ffc46a', .75), ('#ff9ac8', .3), ('#8ff2ea', .45), ('#ffdf9a', .75), ('#c79bff', .6)]   # lumiere des pieces, comme la maquette ; le nombre choisit la meme couleur dans matiere.js
def construit(f, b, Z, enseignes):
    c = b['couleurs']; w, d, h, y0, n = b['largeur'], b['profondeur'], b['h_etage'], b['h_rdc'], b['etages']; H = y0 + n * h; F = X(T(b['x'], 0, b['z']), RY(math.radians(b['orientation']))); r = hasard(b['graine'] * 31 + 7); q_ = f.r
    mur, cad, sombre, rose = lin(c['mur']) * [1.42, 1.3, .68], lin(c['menuiserie']) * [.9, .82, .82], lin(c['toit']), lin(c['accent']); var = lambda q, a=.1: (lin(q) if isinstance(q, str) else q) * (1 + (r() - .5) * 2 * a) * [1, 1 + (r() - .5) * a * .5, 1 + (r() - .5) * a * .6]
    G4 = [X(F, RY(i * math.pi / 2), T(0, 0, (w if i % 2 else d) / 2)) for i in range(4)]
    def quad(m, G, P, n_, zone=None, col='#ffffff', dens=4, seul=None, k=1.):   # rectangle : P = bas gauche, bas droite, haut gauche, haut droite
        P = np.array(P, float).reshape(2, 2, 3); U = [[[zone[0], zone[1]], [zone[2], zone[1]]], [[zone[0], zone[3]], [zone[2], zone[3]]]] if zone else np.stack([np.array([[0, 1], [0, 1]]) * np.linalg.norm(P[0, 1] - P[0, 0]), np.array([[0, 0], [1, 1]]) * np.linalg.norm(P[1, 0] - P[0, 0])], 2) * k + [r() * 3, r() * 3]
        f.nappe(m, G, P, np.full((2, 2, 3), np.array(n_, float)), U, col, dens, mini=(0, 0, 0), seul=seul)
    face = lambda m, G, x0, ya, x1, y1, z, zone=None, col='#ffffff', dens=4, seul=None: quad(m, G, [[x0, ya, z], [x1, ya, z], [x0, y1, z], [x1, y1, z]], (0, 0, 1), zone, col, dens, seul)
    cable = lambda G, pts, ra=.008, col=NOIR, seul=(0,): f.tube('plastique', G, pts, ra, col, 4, 2, seul=seul)
    def pend(a, e, fl, m=7): return [tuple(np.array(a) * (1 - u) + np.array(e) * u - [0, fl * 4 * u * (1 - u), 0]) for u in np.linspace(0, 1, m)]
    # ------------------------------------------------------------ fenetres coulissantes, chacune differente
    def fenetre(G, x, ya, lw, wh, genre):
        x0, x1, y1, z = x - lw / 2, x + lw / 2, ya + wh, -.17; al = cad * .86 * q_.uniform(.9, 1.06); te, code = TEINTES[int(r() * 5)]; allume = genre != 'noir'
        f.creux('beton', G, x0, ya, x1, y1, 0, .2, mur * .9)
        for a, e in (((x0 + .03, ya, z), (x0 + .03, y1, z)), ((x1 - .03, y1, z), (x1 - .03, ya, z)), ((x0, y1 - .03, z), (x1, y1 - .03, z)), ((x0, ya + .03, z), (x1, ya + .03, z))): f.poutre('tole', G, a, e, .06, -.02, .075, al, .008, face=a[1] == e[1] == ya + .03)
        s = 1 if r() < .5 else -1; ouv = .0 if r() < .6 else .12 + .2 * r()
        for k, (xa, xb, zz) in enumerate(((x0 + .05, x + .03, z + .0), (x - .03, x1 - .05, z + .028))):   # deux vantaux qui se croisent
            if (k == 1) == (s > 0): xa, xb = xa - (ouv if k else -ouv), xb - (ouv if k else -ouv)
            for a, e in (((xa + .02, ya + .05, zz), (xa + .02, y1 - .05, zz)), ((xb - .02, y1 - .05, zz), (xb - .02, ya + .05, zz))): f.poutre('tole', G, a, e, .042, 0, .03, al, .005, dens=6)
            for yy in (ya + .075, y1 - .07): f.poutre('tole', G, (xa, yy, zz), (xb, yy, zz), .045, 0, .028, al, .005, dens=6, seul=(0, 1))
            f.nappe('verre', G, [[[xa + .03, ya + .08, zz + .012], [xb - .03, ya + .08, zz + .012]], [[xa + .03, y1 - .08, zz + .012], [xb - .03, y1 - .08, zz + .012]]], [[[(r() - .5) * .03, (r() - .5) * .03, 1] for _ in range(2)] for _ in range(2)], [[[xa, ya], [xb, ya]], [[xa, y1], [xb, y1]]], '#ffffff', 6)
        # appui en tole, un peu en pente, taches dessous
        f.nappe('tole', G, [[[x0 - .06, ya + .012, -.09], [x1 + .06, ya + .012, -.09]], [[x0 - .06, ya - .012, .07], [x1 + .06, ya - .012, .07]], [[x0 - .06, ya - .05, .075], [x1 + .06, ya - .05, .075]]], [[[0, 1, .15]] * 2, [[0, .8, .6]] * 2, [[0, -.1, 1]] * 2], [[[x0, 0], [x1, 0]], [[x0, .17], [x1, .17]], [[x0, .21], [x1, .21]]], al, 6)
        f.coulure(G, x0 - .02, x1 + .02, ya - .05, .9, .9)
        zi = z - .07; a, b_, c_, d_ = Z['rideau']; bl = [Z['blanc'][0] + .01, Z['blanc'][1] - .01, Z['blanc'][2] - .01, Z['blanc'][3] + .01]
        if genre == 'store':   # store a enrouler, baisse aux deux tiers, tringle et fil
            yb = ya + wh * (.12 + .5 * r()); face('rideau_allume', G, x0 + .03, yb, x1 - .03, y1 - .03, zi, bl, lin(te) * .72, 5); f.boite('plastique', G, (x, yb, zi + .01), (lw - .06, .03, .02), CREME, .004, 'yYZ', 4, seul=(0,)); cable(G, [(x1 - .14, y1 - .1, zi + .02), (x1 - .14, yb - .25, zi + .025)], .003, CREME)
        elif genre == 'lames':   # store a lames, un peu de travers
            m = 15; yb = ya + .1 + .25 * r(); pe = .03 * (r() - .5); P, N = [], []
            for i in range(m):
                yy = yb + (y1 - .05 - yb) * i / (m - 1)
                for dy, dz in ((-.022, .022), (.024, -.016)): P.append([[x0 + .04, yy + dy - pe, zi + dz], [x1 - .04, yy + dy + pe, zi + dz]]); N.append([[0, .55, .8]] * 2)
            f.nappe('rideau_allume', G, P, N, np.broadcast_to([bl[0], bl[1]], (2 * m, 2, 2)), lin(te) * .62, 5, lod=(None, (list(range(0, 2 * m, 5)) + [2 * m - 1], None, None), ([0, 2 * m - 1], None, None)))
        elif genre == 'rideau':
            for s in (-1, 1):
                ouv = .15 + .5 * r(); m = 9; u = np.linspace(0, 1, m); xs = x + s * (lw / 2 - u * lw / 2 * (1 - ouv) - .02); zz = zi + .024 * np.sin(u * 19 + r() * 6); P = np.array([[[x_, yb, z_] for x_, z_ in zip(xs, zz)] for yb in (ya + .05, y1 - .03)]); N = np.array([[[-.8 * math.cos(uu * 19), 0, 1] for uu in u]] * 2); U = np.array([[[a + (c_ - a) * uu, b_ + (d_ - b_) * yy] for uu in u] for yy in (0, 1)]); f.nappe('rideau_allume', G, P, N, U, lin(te) * .85, 5, lod=(None, ([0, 1], [0, 4, 8], None), ([0, 1], [0, 8], (0, 0, 1))))
        else:   # piece visible ; objets poses contre la vitre
            for k in range(int(r() * 4)): f.pose('bouteille' if r() < .5 else 'paquet', X(G, T(x0 + .16 + r() * (lw - .32), ya + .02, zi - .02), RY((r() - .5) * .8), ECH(1.1, 1.1, 1.1)), '#ffffff', emb(int(r() * 12)))
        face('piece', G, x0, ya, x1, y1, zi - .08, None, np.array([(.8 + .5 * r()) * .7 if allume else 0., r(), code if allume else (0. if r() < .5 else 1.)]), 3)
    # la piece lit ses propres metres : on refait la surface avec le bon repere
    def emb(i): p0, p1 = Z['pack0'], Z[f'pack{i}']; return (p1[0] - p0[0], p1[1] - p0[1], 1)
    nap = f.nappe
    def nappe_piece(m, G, P, N, U, *a, **o):
        if m == 'piece': P_ = np.asarray(P, float); U = P_[..., :2] - [(P_[0, 0, 0] + P_[0, 1, 0]) / 2, P_[0, 0, 1]]
        return nap(m, G, P, N, U, *a, **o)
    f.nappe = nappe_piece
    def clim(G, x, y, ex=1.):   # climatiseur sur ses equerres, tuyau blanc, trainee
        f.pose('clim', X(G, T(x, y, 0), ECH(ex, ex, 1)), var('#d8d4cc', .07)); s = 1 if r() < .5 else -1; f.tube('plastique', G, [(x + .34 * ex, y - .1, .12), (x + .47 * ex, y - .12, .1), (x + .5 * ex, y - .3, .05), (x + .5 * ex, y - .85, .035)], .022, '#e6e0d0', 5, 3, seul=(0, 1)); f.boite('plastique', G, (x + .5 * ex, y - .72, .02), (.09, .05, .05), GRIS, .006, 'xXyYZ', 5, seul=(0,)); f.coulure(G, x - .3, x + .3, y - .27, 1.2, 1.1)
    # ------------------------------------------------------------ etages de beton peint
    GENRES = {0: ['store', 'noir', 'rideau', 'noir', 'lames', 'noir', 'lames', 'piece', 'store', 'noir', 'rideau', 'noir', 'piece', 'noir', 'store'], 3: ['noir', 'piece', 'lames', 'noir', 'rideau', 'noir']}; CLIM = {(0, 0): 0, (0, 2): 1, (1, 1): 0, (1, 3): 0, (2, 0): 1, (2, 3): 1}
    for i in (1, 2): l = d if i % 2 else w; f.plan('beton', G4[i], -l / 2, 0, l / 2, H, 0, mur * .8, pas=99, dens=1)
    for i in (0, 3):
        G = G4[i]; l = d if i else w; t = b['travees'] if i == 0 else 2; B = l / t; lw, wh, al = B * .55, h * .55, h * .28; xs = [-l / 2 + (j + .5) * B for j in range(t)]
        for k in range(n):
            y = y0 + k * h; f.plan('beton', G, -l / 2, y, l / 2, y + h, 0, mur * q_.uniform(.96, 1.04), [(x - lw / 2, y + al, x + lw / 2, y + al + wh) for x in xs], duv=(i * 3.7, k * 1.7 + i))
            for j, x in enumerate(xs):
                fenetre(G, x, y + al, lw, wh, GENRES[i][k * t + j])
                if (i == 0 and (k, j) in CLIM and k) or (i == 3 and (k, j) in ((1, 1), (2, 0))): clim(G, x + .16 * (1 if j % 2 else -1), y + .42)
                if i == 0 and (k, j) in ((1, 0), (2, 1), (2, 4), (0, 2)) or i == 3 and (k, j) in ((0, 1),):   # petit auvent de toile rose, tendu sur deux bras
                    za, zb, ya, yb = .02, .5, y + al + wh + .17, y + al + wh - .06; col = rose * [.95, .9, .95] if (j + k) % 2 else lin(CREME) * .9; U = np.linspace(0, 1, 5); P = np.array([[[x + (u - .5) * (lw + .34), ya + (yb - ya) * v - .03 * math.sin(v * 3.14) - .012 * abs(math.sin(u * 6.28)), za + (zb - za) * v] for u in U] for v in (0, .5, 1)] + [[[x + (u - .5) * (lw + .34), yb - .11 - .02 * abs(math.sin(u * 12.6)), zb + .006] for u in U]]); N = np.full(P.shape, (0, .9, .45)); N[3] = 0, .1, 1; f.nappe('toile', G, P, N, np.stack([P[..., 0], P[..., 2] + P[..., 1]], 2), col, 7)
                    for s in (-1, 1): f.tube('fer', G, [(x + s * (lw / 2 + .12), yb, zb - .01), (x + s * (lw / 2 + .12), yb - .22, .02)], .009, GRIS, 4, 3, seul=(0,))
                elif (i, k, j) != (0, 0, 0): f.poutre('beton', G, (x - lw / 2 - .1, y + al + wh + .05, 0), (x + lw / 2 + .1, y + al + wh + .05, 0), .07, -.01, .09, mur * 1.05, .012, dens=6); f.coulure(G, x - lw / 2, x + lw / 2, y + al + wh, .3, .5)
            if k in (0, 2): f.poutre('tole', G, (-l / 2 - .08, y + h - .06, 0), (l / 2 + .08, y + h - .06, 0), .16, -.01, .085, cad * .92, .012, 0, 5, bouts=(True, True), dens=12); f.coulure(G, -l / 2, l / 2, y + h - .15, .8, .8)
            else: f.poutre('beton', G, (-l / 2 - .03, y + h - .04, 0), (l / 2 + .03, y + h - .04, 0), .1, -.01, .04, mur * 1.02, .012, dens=8); f.coulure(G, -l / 2, l / 2, y + h - .1, .6, .7)
    # ------------------------------------------------------------ rez-de-chaussee : carrelage, vitrines, rideaux de tole, porte
    yh = y0 - .6; carr = mur * [1.45, 1.5, 1.7]; pl = sombre * 2.3; BAIES = {0: ['tole', 'vitre', 'porte', 'vitre', 'vitre', 'demi', 'vitre'], 3: ['vitre', 'vitre', 'service']}
    def rangee(G, xa, xb, y, z, ha=1., plein=.93):   # articles serres, par familles
        x = xa; k = int(r() * 12); reste = 0
        while x < xb - .06:
            if reste <= 0: k = int(r() * 12); reste = 1 + int(r() * 4); nom = ('paquet', 'paquet', 'bouteille', 'canette')[int(r() * 4)]; e = (.85 + .4 * r()) * ha
            la = dict(paquet=.13, bouteille=.085, canette=.075)[nom] * e
            if r() < plein: f.pose(nom, X(G, T(x + la / 2, y, z + (r() - .5) * .03), RY((r() - .5) * .25), ECH(e, e, e)), np.ones(3) * (.9 + .2 * r()), emb(k))
            x += la + .012; reste -= 1
    for i in (0, 3):
        G = G4[i]; l = d if i else w; ge = BAIES[i]; nb = len(ge); B = (l - .6) / nb; xs = [-l / 2 + .3 + (j + .5) * B for j in range(nb)]; lb = B - .14; bas = lambda q: .0 if q in ('porte', 'service') else .45
        f.plan('carreaux', G, -l / 2, 0, l / 2, y0, 0, carr * 1. if i else (lambda q: carr * (1.7 + 1.5 * (q[:, 1:2] < yh + .01))), [(x - lb / 2, bas(q), x + lb / 2, yh) for x, q in zip(xs, ge)], duv=(i * 1.3, .05)); f.coulure(G, -l / 2, l / 2, yh + .4, .8, .5)
        # plinthe de carreaux sombres, coupee par les portes
        u = -l / 2 - .02
        for x, q in list(zip(xs, ge)) + [(l / 2 + .02 + lb / 2, 'porte')]:
            if q in ('porte', 'service'): f.poutre('carreaux', G, (u, .17, 0), (x - lb / 2, .17, 0), .34, -.02, .03, pl, .012, bouts=(True, True), dens=12); u = x + lb / 2
        for x, q in zip(xs, ge):
            x0, x1, ba = x - lb / 2, x + lb / 2, bas(q); f.creux('carreaux', G, x0, ba, x1, yh, 0, .16, carr * (.9 if i else 2.9))
            if q in ('tole', 'demi'):   # rideau de fer : lames bombees, rail, barre du bas
                yb = ba + .03 if q == 'tole' else 1.75; m = max(6, round((yh - yb) / .105)); P, N, U = [], [], []; te = cad * q_.uniform(.62, .8)
                for a in range(m):
                    ya, pa = yb + (yh - yb) * a / m, (yh - yb) / m
                    for v, dz, ny in ((.0, -.012, -.8), (.3, .012, -.2), (.75, .012, .35), (.98, -.012, .8)): P.append([[x0 + .03, ya + v * pa, -.1 + dz], [x1 - .03, ya + v * pa, -.1 + dz]]); N.append([[0, ny, 1]] * 2); U.append([[x0 + i * 2, ya + v * pa], [x1 + i * 2, ya + v * pa]])
                f.nappe('tole', G, P, N, U, te, 16, lod=(None, ([0, len(P) - 1], None, (0, 0, 1)), ([0, len(P) - 1], None, (0, 0, 1)))); f.boite('zinc', G, (x, yb + .03, -.09), (lb - .04, .07, .05), ZINC, .008, 'xXyYZ', 8)
                for s in (-1, 1): f.boite('zinc', G, (x + s * (lb / 2 - .02), (ba + yh) / 2, -.09), (.045, yh - ba, .07), ZINC, .006, 'xXZ', 6, seul=(0, 1))
                if q == 'tole': f.boite('laiton', G, (x, yb + .035, -.06), (.05, .07, .03), '#b08a40', .008, 'xXyYZ', 8, seul=(0,)); face('affiche', G, x - .42, 1.5, x + .0, 2.09, -.082, Z['affiche2'], '#e8e4e0', 12, (0, 1)); face('affiche', G, x - .06, 1.18, x + .34, 1.74, -.08, Z['affiche3'], '#f0ece6', 12, (0, 1)); continue
            if q == 'service': face('tole', G, x0, .02, x1, yh - .3, -.12, None, cad * .55, 14); face('tole', G, x0, yh - .3, x1, yh, -.12, None, cad * .4, 8); [f.poutre('tole', G, a, e, .07, -.13, -.05, cad * .7, .01, dens=8) for a, e in (((x0 + .03, 0, 0), (x0 + .03, yh, 0)), ((x1 - .03, yh, 0), (x1 - .03, 0, 0)), ((x0, yh - .3, 0), (x1, yh - .3, 0)))]; f.tube('zinc', G, [(x + .36, 1.0, -.1), (x + .36, 1.0, -.05), (x + .24, 1.0, -.05)], .012, ZINC, 5, 5, seul=(0,)); face('affiche', G, x - .38, 1.35, x + .12, 2.05, -.114, Z['affiche0'], '#f2ece8', 12, (0, 1)); face('article', G, x + .2, 1.55, x + .42, 1.77, -.112, Z['danger'], '#ffffff', 8, (0, 1)); continue
            # montants, vitre
            pr = .075; z = -.13
            for a, e in (((x0 + .03, ba, z), (x0 + .03, yh, z)), ((x1 - .03, yh, z), (x1 - .03, ba, z)), ((x0, yh - .035, z), (x1, yh - .035, z)), ((x0, 2.42, z), (x1, 2.42, z))): f.poutre('tole', G, a, e, .06, 0, pr, cad * .84, .009, dens=8)
            V = [(x0 + .05, x1 - .05)] if q != 'porte' else [(x0 + .05, x), (x, x1 - .05)]
            if q == 'porte': [f.poutre('zinc', G, (x + s * .02, .05, z), (x + s * .02, 2.4, z), .035, 0, .05, ZINC, .006, dens=6) for s in (-1, 1)]; [f.poutre('zinc', G, (x0 + .05, yy, z), (x1 - .05, yy, z), .07, 0, .045, ZINC, .006, dens=6) for yy in (.08, 2.36)]; face('article', G, x + .1, 1.42, x + .48, 1.57, z + .045, Z['ouvert'], '#ffffff', 8, (0, 1)); f.boite('zinc', G, (x, .015, .05), (lb, .03, .34), ZINC, .006, 'xXYZ', 10); f.boite('plastique', G, (x, 2.5, -.03), (.3, .07, .08), NOIR, .01, 'xXyYZ', 6, seul=(0,))
            else: f.boite('tole', G, (x, ba + .02, -.03), (lb, .04, .22), cad * .8, .01, 'YZ', 8)
            for xa, xb in V: f.nappe('verre', G, [[[xa, max(ba, .1) + .02, z + .03], [xb, max(ba, .1) + .02, z + .03]], [[xa, yh - .07, z + .03], [xb, yh - .07, z + .03]]], np.full((2, 2, 3), (0, 0, 1.)), [[[0, 0], [1.3, 0]], [[0, 2.5], [1.3, 2.5]]], '#ffffff', 5)
            if q == 'porte': continue
            # presentoir derriere la vitre
            for y_, za, prof in ((.5, -.42, .4), (.93, -.46, .3), (1.34, -.5, .26)): f.boite('plastique', G, (x, y_ - .02, za), (lb - .02, .038, prof), '#f8d4e6', .006, 'yYZ', 8, seul=(0, 1)); rangee(G, x0 + .05, x1 - .05, y_, za + .06, 1.05)
            f.boite('plastique', G, (x, .24, -.42), (lb, .46, .4), '#e2bcd0', .01, 'Z', 5)
            if x == xs[3 if i == 0 else 0]: face('affiche', G, x0 + .12, 1.62, x0 + .56, 2.24, z + .042, Z['affiche1'], '#ffffff', 12, (0, 1))
    # interieur : une seule piece, vue des deux rues ; carrelage clair, rayons, allee, plafonniers
    G = G4[0]; sx, zf, zb, ph = w / 2 - .35, -.3, -d + .35, 3.05
    quad('carreaux', G, [[-sx, .03, zf + .28], [sx, .03, zf + .28], [-sx, .03, zb], [sx, .03, zb]], (0, 1, 0), None, lin('#ecc2d6') * .8, 8); quad('enduit', G, [[-sx, ph, zf], [sx, ph, zf], [-sx, ph, zb], [sx, ph, zb]], (0, -1, 0), None, '#f6c4de', 8)
    m = 4; za = [(-sx + 2 * sx * k / m, -sx + 2 * sx * (k + 1) / m) for k in range(m)]
    for xa, xb in za: face('article', G, xa, .12, xb, 2.35, zb + .3, Z['rayon'], '#ffffff', 5)
    face('plastique', G, -sx, 2.35, sx, ph, zb + .28, None, cad * .7, 4); quad('article', X(G, T(sx - .02, 0, 0), RY(-math.pi / 2)), [[zb, .12, 0], [zf, .12, 0], [zb, 2.35, 0], [zf, 2.35, 0]], (0, 0, 1), Z['rayon'], '#ffffff', 4); face('enduit', X(G, T(-sx + .04, 0, 0), RY(math.pi / 2)), .4, 2.5, -zb - .2, ph, 0, None, '#eac4d6', 3)
    for xa, xb in ((-3.4, -1.7), (.2, 3.6)):   # gondole au milieu
        f.boite('plastique', G, ((xa + xb) / 2, .72, -1.95), (xb - xa, 1.4, .12), '#eac6d8', .01, 'xXYZ', 5, seul=(0, 1))
        for y_ in (.22, .62, 1.02): f.boite('plastique', G, ((xa + xb) / 2, y_ - .02, -1.76), (xb - xa, .038, .3), '#fbdcea', .005, 'YZ', 5, seul=(0, 1)); rangee(G, xa + .04, xb - .04, y_, -1.74, 1.25, .88)
    for x in (-3.7, -1.3, 1.2, 3.7):
        quad('lampe', G, [[x - .6, ph - .065, -1.15], [x + .6, ph - .065, -1.15], [x - .6, ph - .065, -1.02], [x + .6, ph - .065, -1.02]], (0, -1, 0), [Z['blanc'][0] + .01, Z['blanc'][1] - .01, Z['blanc'][2] - .01, Z['blanc'][3] + .01], lin('#ffb4da') * 1., 4, (0, 1))
        f.boite('plastique', G, (x, ph - .02, -1.085), (1.26, .06, .2), '#eef0f0', .008, 'xXZ', 4, seul=(0,))
    # ------------------------------------------------------------ store raye rose et creme, sur toute la longueur des deux faces
    for i in (0, 3):
        G = G4[i]; l = d if i else w; ns = round(l / .5); za, zb_, ya, yb = .03, 1.08, y0 - .53, y0 - .98
        for j in range(ns):
            xa, xb = -l / 2 + j * l / ns, -l / 2 + (j + 1) * l / ns; col = (rose * [.95, .92, .95] if j % 2 else lin(CREME)) * q_.uniform(.94, 1.03); U = np.linspace(xa, xb, 4); on = lambda x: .035 * math.sin(x * 2.9 + i) + .02 * math.sin(x * 7.1)
            P = np.array([[[x, ya + (yb - ya) * v - (.05 + on(x) * .5) * math.sin(v * 3.14), za + (zb_ - za) * v] for x in U] for v in (0, .33, .67, 1)] + [[[x, yb - .1, zb_ + .012 + on(x) * .3] for x in U], [[x, yb - .2 - .035 * math.sin((x - xa) / (xb - xa) * math.pi), zb_ + .02 + on(x) * .5] for x in U]]); N = np.full(P.shape, (0, .92, .4)); N[3] = 0, .6, .8; N[4:] = 0, .05, 1
            f.nappe('toile', G, P, N, np.stack([P[..., 0] * 1.4, (P[..., 2] + P[..., 1]) * 1.4], 2), col, 9)
        f.tube('zinc', G, [(-l / 2, yb, zb_ - .01), (l / 2, yb, zb_ - .01)], .016, ZINC, 5, 3); f.boite('tole', G, (0, ya + .03, .05), (l, .1, .1), cad * .7, .015, 'xXyYZ', 8)
        for x in ([-l / 2 + .2, l / 2 - .2] if i else [-l / 2 + .2, -1.75, 1.75, l / 2 - .2]): f.tube('zinc', G, [(x, yb - .01, zb_ - .02), (x + .04, yb - .06, .55), (x, yb - .22, .03)], .013, ZINC, 5, 3, seul=(0, 1)); f.boite('zinc', G, (x, yb - .22, .015), (.07, .12, .03), ZINC, .006, 'xXyYZ', 6, seul=(0,))
    # ------------------------------------------------------------ enseignes : caisson de plastique, lettres en tube, cadre en tube, fixations, fils
    def cadre(Q, l, hh, z, col, ra=.017):
        e = .07; a, b_ = l / 2 - e, hh / 2 - e; k = min(.09, hh * .1); pts = [(-a + k, -b_, z), (a - k, -b_, z), (a - k * .3, -b_ + k * .3, z), (a, -b_ + k, z), (a, b_ - k, z), (a - k * .3, b_ - k * .3, z), (a - k, b_, z), (-a + k, b_, z), (-a + k * .3, b_ - k * .3, z), (-a, b_ - k, z), (-a, -b_ + k, z), (-a + k * .3, -b_ + k * .3, z), (-a + k, -b_, z)]; f.tube('neon', Q, pts, ra, col, 5, 2)
        for x, y in [(x, s * b_) for x in np.linspace(-a * .8, a * .8, max(2, round(l / 1.2))) for s in (-1, 1)] + [(s * a, y) for y in np.linspace(-b_ * .7, b_ * .7, max(1, round(hh / 1.2))) for s in (-1, 1)]: f.boite('plastique', Q, (x, y, z - .02), (.028, .028, .05), '#d8dce0', .004, 'xXyY', 6, seul=(0,))
    for e in enseignes:
        u, y, l, hh = e['u'], e['y'], e['l'], e['h']; co, fo = lin(e['couleur']), lin(e['fond'])
        if e['type'] != 'drapeau':
            Q = X(G4[0], T(u, y, .06)); f.boite('laque', Q, (0, 0, .06), (l + .14, hh + .14, .2), fo * .75, .02, 'xXyY', 10); f.poutre('laque', Q, (-l / 2 - .07, hh / 2 + .035, .06), (l / 2 + .07, hh / 2 + .035, .06), .07, 0, .125, cad * .8, .012, dens=8); f.poutre('laque', Q, (-l / 2 - .07, -hh / 2 - .035, .06), (l / 2 + .07, -hh / 2 - .035, .06), .07, 0, .125, cad * .8, .012, dens=8)
            for s in (-1, 1): f.poutre('laque', Q, (s * (l / 2 + .035), -hh / 2 - .07, .06), (s * (l / 2 + .035), hh / 2 + .07, .06), .07, 0, .125, cad * .8, .012, dens=8)
            for k in range(5): z_ = Z['ens_LUNO']; xa, xb = -l / 2 + l * k / 5, -l / 2 + l * (k + 1) / 5; face('caisson', Q, xa, -hh / 2, xb, hh / 2, .165, [z_[0] + (z_[2] - z_[0]) * k / 5, z_[1], z_[0] + (z_[2] - z_[0]) * (k + 1) / 5, z_[3]], '#ffffff', 10)
            cadre(Q, l, hh, .176, lin('#7ffff0')); tube_lettre(f, Q, Z['lettres_LUNO'], l, hh, .172, np.array([1., .86, .62]), .0135)
            for s in (-1, 1): cable(X(G4[0], T(0, 0, 0)), pend((u + s * (l / 2 - .3), y + hh / 2 + .05, .12), (u + s * (l / 2 - .3) + .5, y + hh / 2 + .42, .03), .1), seul=(0, 1))
            f.boite('plastique', G4[0], (u - l / 2 + .95, y + hh / 2 + .2, .05), (.3, .16, .1), '#4c4a58', .012, 'xXyYZ', 8, seul=(0, 1)); f.coulure(G4[0], u - l / 2, u + l / 2, y - hh / 2 - .08, .6, .9); continue
        zc = .35 + l / 2; Q = X(G4[0], T(u, y, zc)); ep = .28; z_ = Z['ens_' + e['texte']]
        f.boite('laque', Q, (0, 0, 0), (ep, hh + .1, l + .1), co * .72, .02, 'yYZz', 10)
        for s in (-1, 1):
            S_ = X(Q, RY(s * math.pi / 2), T(0, 0, ep / 2)); m = 3 if hh > 3 else 2
            for k in range(m): ya, yb = -hh / 2 + hh * k / m, -hh / 2 + hh * (k + 1) / m; face('caisson', S_, -l / 2, ya, l / 2, yb, 0, [z_[0], z_[1] + (z_[3] - z_[1]) * k / m, z_[2], z_[1] + (z_[3] - z_[1]) * (k + 1) / m], '#ffffff', 10)
            for a_, b_ in (((-l / 2 - .02, -hh / 2, 0), (-l / 2 - .02, hh / 2, 0)), ((l / 2 + .02, hh / 2, 0), (l / 2 + .02, -hh / 2, 0)), ((-l / 2 - .05, hh / 2 + .02, 0), (l / 2 + .05, hh / 2 + .02, 0)), ((-l / 2 - .05, -hh / 2 - .02, 0), (l / 2 + .05, -hh / 2 - .02, 0))): f.poutre('laque', S_, a_, b_, .06, -.04, .035, co * .85, .008, dens=6)
            cadre(S_, l, hh, .014, co, .024); tube_lettre(f, S_, Z['lettres_' + e['texte']], l, hh, .008, co, .015)
        for yy in (hh / 2 - .3, -hh / 2 + .3):   # equerres d'acier et tirants
            f.poutre('fer', Q, (0, yy, -zc), (0, yy, -l / 2 - .02), .07, -.035, .035, GRIS, .006, haut=(1, 0, 0), dens=6); f.boite('fer', G4[0], (u, y + yy, .012), (.2, .26, .024), GRIS, .005, 'xXyYZ', 8, seul=(0, 1)); [f.tour_('zinc', X(G4[0], T(u + s * .07, y + yy + t * .09, .024), RX(math.pi / 2)), [(.014, 0), (0, .012)], ZINC, 5, 5, seul=(0,)) for s in (-1, 1) for t in (-1, 1)]
        f.tube('zinc', G4[0], [(u, y + hh / 2 + .65, .01), (u, y + hh / 2 + .03, zc + l * .3)], .009, ZINC, 4, 3, seul=(0, 1)); cable(G4[0], pend((u + .12, y + hh / 2 - .5, .03), (u, y + hh / 2 - .25, .36), .18), .009, seul=(0, 1)); f.coulure(G4[0], u - .12, u + .12, y + hh / 2 - .45, .9, 1.2); f.coulure(G4[0], u - .12, u + .12, y - hh / 2 + .15, .9, 1.2)
    # ------------------------------------------------------------ tuyaux, fils, compteurs
    def descente(G, x, ya, yb, col, ra=.05):
        f.tube('tole', G, [(x, yb, .09), (x, ya + .2, .09), (x, ya + .06, .11), (x, ya, .2)], ra, col, 7, 6)
        for y in np.arange(ya + .7, yb, 1.5): f.boite('fer', G, (x, y, .05), (.135, .035, .12), GRIS, .005, 'xXyYZ', 5, seul=(0,)); f.tour_('tole', X(G, T(x, y + .55, .09)), [(ra, -.05), (ra + .012, -.045), (ra + .012, .045), (ra, .05)], col, 7, 6, seul=(0,))
        f.coulure(G, x - .1, x + .1, yb - .4, 3., .7)
    descente(G4[0], -.84, 4.6, H + .1, cad * .7, .045); descente(G4[0], 1.28, 4.6, H + .1, cad * .6, .05); descente(G4[0], w / 2 - .12, .05, H + .1, cad * .66, .055); descente(G4[3], d / 2 - .14, .05, H + .1, cad * .6, .05)
    for s, x in ((0, -3.2), (0, .92), (3, .0)):   # colonnes de fils attaches au mur
        G = G4[s]
        for k in range(3): cable(G, [(x + k * .022 + .012 * math.sin(y * 3 + k * 2), y, .014 + .006 * (k % 2)) for y in np.linspace(4.7, H + .3, 9)], .0092, (NOIR, '#3a3644', '#cfc8b8')[k], (0, 1) if k < 2 else (0,))
        for y in (5.2, 8.0, 10.8): f.boite('zinc', G, (x + .022, y, .015), (.1, .02, .03), ZINC, .003, 'xXyYZ', 5, seul=(0,))
        f.boite('plastique', G, (x + .02, 6.42 if s == 0 else 6.3, .06), (.26, .34, .12), '#b9b6ae', .015, 'xXyYZ', 8, seul=(0, 1)); face('article', G, x - .05, 6.36, x + .09, 6.5, .122, Z['danger'], '#ffffff', 6, (0, 1))
    G = G4[3]; f.boite('tole', G, (1.92, 1.55, .07), (.24, .5, .14), '#8f939a', .015, 'xXyYZ', 8, seul=(0, 1)); cable(G, [(1.92, 1.8, .08), (1.92, 2.3, .03), (1.92, 3.4, .03)], .014, GRIS, (0, 1))
    face('affiche', G, -1.98, 1.35, -1.8, 1.6, .006, Z['affiche3'], '#e8e6e0', 8, (0, 1)); face('article', G, 1.62, 2.62, 2.08, 2.74, .012, Z['rue'], '#ffffff', 10, (0, 1))
    face('affiche', G4[0], 4.98, 1.3, 5.28, 1.72, .006, Z['affiche2'], '#eae6e0', 10, (0, 1)); face('affiche', G4[0], -5.27, 1.0, -4.99, 1.4, .006, Z['affiche0'], '#eae6e0', 10, (0, 1))
    # ------------------------------------------------------------ toit : dalle, parapet, machines, antennes, mat radar
    quad('beton', F, [[-w / 2, H + .06, d / 2], [w / 2, H + .06, d / 2], [-w / 2, H + .06, -d / 2], [w / 2, H + .06, -d / 2]], (0, 1, 0), None, sombre * 2.2, 5)
    for i in range(4):
        G = G4[i]; l = d if i % 2 else w; f.plan('beton', G, -l / 2, H, l / 2, H + .8, 0, mur * .97, duv=(i * 2.1, .4), dens=16 if i in (0, 3) else 2); f.plan('beton', X(G, T(0, 0, -.2), RY(math.pi)), -l / 2 + .2, H + .06, l / 2 - .2, H + .8, 0, mur * .85, dens=4)
        f.poutre('zinc', G, (-l / 2 - .03, H + .8, -.1), (l / 2 + .03, H + .8, -.1), .28, -.02, .035, ZINC, .003, 0, 3, haut=(0, 1, 0), bouts=(True, True), dens=6); f.coulure(G, -l / 2, l / 2, H + .77, .55, 1.)
    for x, z, an in ((-.6, -.7, .1), (1.3, .5, -.05), (2.6, -.8, 1.62), (4.2, .3, .0)):
        Q = X(F, T(x, H + .06, z), RY(an)); co = var('#c9c2b4', .1); f.boite('tole', Q, (0, .52, 0), (1.1, .8, .8), co, .025, 'xXYZz', 7); f.pose('grille', X(Q, T(0, .925, 0), RX(-math.pi / 2), ECH(.62, .62, 1)), '#ffffff'); face('article', Q, -.42, .3, .42, .76, .402, Z['fentes'], co * 1.1, 5, (0, 1))
        for s in (-1, 1): f.boite('fer', Q, (s * .42, .06, 0), (.08, .12, .8), GRIS, .006, 'xXZ', 4, seul=(0,))
    f.tube('zinc', F, [(-.05, H + .3, -.9), (.5, H + .3, -1.2), (2.0, H + .3, -1.3), (2.5, H + .3, -1.3)], .06, ZINC, 6, 4)
    for x, z, hh in ((.35, 1.35, 3.6), (4.6, -.9, 4.1)):
        f.tube('fer', F, [(x, H, z), (x, H + hh, z)], .022, GRIS, 5, 3)
        for k in range(5): yy = H + hh - .15 - k * .24; f.tube('zinc', F, [(x - .6 + k * .09, yy, z), (x + .6 - k * .09, yy, z)], .009, ZINC, 4, 2, seul=(0, 1))
        f.tube('zinc', F, [(x, H + hh - .1, z + .03), (x, H + hh - 1.2, z + .03)], .012, ZINC, 4, 2, seul=(0,)); cable(F, pend((x, H + hh * .6, z), (x + 1.2, H + .8, z - .4), .15), .007)
    if b.get('mat_radar'):
        x = -w / 2 + 2.2; Q = X(F, T(x, H, 0)); an = [(.35 - .13 * v / 4.4, v) for v in (0, .5, .95, 1.5, 1.95, 2.5, 2.95, 3.5, 3.95, 4.4)]; ro = lin('#e5432d')
        f.boite('beton', Q, (0, .14, 0), (1.1, .28, 1.1), '#8a8690', .03, 'xXYZz', 6)
        for k, (p, q) in enumerate(zip(an, an[1:])): f.tour_('tole', Q, [p, q], ro if k % 2 else lin('#e9e2d2'), 14, 8, seul=None)
        for v in (.5, 1.5, 2.5, 3.5): f.tour_('zinc', Q, [(.36 - .13 * v / 4.4, v - .03), (.385 - .13 * v / 4.4, v - .02), (.385 - .13 * v / 4.4, v + .02), (.36 - .13 * v / 4.4, v + .03)], ZINC, 12, 5, seul=(0,))
        for k in range(13): f.boite('fer', Q, (0, .45 + k * .3, .40 - .13 * (.45 + k * .3) / 4.4), (.3, .02, .02), GRIS, .004, 'yYZ', 4, seul={'y': (0,), 'Y': (0,), 'Z': (0, 1)}, mini=(0, .01, .1))
        for s in (-1, 1): f.tube('fer', Q, [(s * .15, .3, .43), (s * .15, 4.2, .3)], .012, GRIS, 4, 3, seul=(0, 1))
        for a in (.6, 2.7, 4.8): f.tube('zinc', Q, [(math.sin(a) * .26, 3.6, math.cos(a) * .26), (math.sin(a) * 1.45, .1, math.cos(a) * 1.35)], .008, ZINC, 4, 2, seul=(0, 1))
        A = X(Q, T(0, 5, 0), RY(.5)); ac = lin('#4c5a6a'); f.tour_('tole', X(Q, T(0, 4.4, 0)), [(.3, 0), (.3, .06), (.17, .08), (.17, .26)], ac, 12, 8, seul=None); f.boite('tole', A, (0, 0, 0), (.5, .7, .5), ac, .03, 'xXyYZz', 10); f.boite('fer', A, (0, .02, .27), (.3, .4, .05), GRIS, .01, 'xXyYZ', 8, seul=(0, 1))
        for i in range(-4, 5):   # antenne courbe : neuf panneaux, chacun un peu bombe, nervures derriere
            Ai = X(A, T(i * .42, .2, .5 - abs(i) * .05 + i * i * .02), RY(-i * .08)); f.boite('tole', Ai, (0, 0, 0), (.405, 1.3, .07), lin('#f4efe2') if i % 2 else lin('#ff8a2e'), .006, 'xXyYZz', 10, seul=(0, 1, 2)); f.boite('fer', Ai, (0, 0, -.05), (.05, 1.2, .05), GRIS, .006, 'xz', 4, seul=(0, 1))
            for yy in (-.55, .55): f.tour_('zinc', X(Ai, T(-.15, yy, .035), RX(math.pi / 2)), [(.014, 0), (0, .01)], ZINC, 5, 4, seul=(0,))
        for yy in (-.25, .6): f.tube('fer', A, [(i * .42, yy, .42 - abs(i) * .05 + i * i * .02) for i in range(-4, 5)], .025, GRIS, 5, 3, seul=(0, 1))
        f.tube('fer', A, [(0, -.1, .25), (0, -.25, .9), (0, .1, 1.35)], .035, ac, 6, 5); f.tour_('tole', X(A, T(0, .12, 1.42), RX(-math.pi / 2)), [(.05, -.12), (.14, .1), (.13, .12)], ac, 8, 8, seul=None); f.tube('plastique', Q, pend((.1, 4.9, .2), (.9, .25, .5), -.1), .014, NOIR, 5, 3, seul=(0, 1))
    f.nappe = nap
