"""Pieces de la vieille ville, communes a V2 a V8 : fenetres, volets, toits, enseignes, boutiques. Chaque immeuble choisit et regle les siennes dans son propre fichier (v2.py...) ; V1 garde son code.
Repere d'une face G : x a droite, y en haut, z vers la rue, 0 au nu du mur. Rien ici ne depend du niveau de detail : memes cartes de lumiere aux trois niveaux."""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, hasard, norme, modele
import communs; from communs import ECH, VL, VH, I4, oriente, disque
from visible import visible
CREME, ZINC, FER = '#fff1d2', '#8f979a', '#4a423c'; ID = np.eye(4); PI = '#dcbb84'
def arc(x0, x1, ys, fl, n=8):   # arc de cercle de (x0, ys) a (x1, ys), fleche fl
    l = (x1 - x0) / 2; fl = min(fl, l); R = (l * l + fl * fl) / (2 * fl); a = math.asin(min(1, l / R)); a = math.pi - a if fl > R else a; return np.array([((x0 + x1) / 2 + R * math.sin(t), ys + fl - R + R * math.cos(t)) for t in np.linspace(-a, a, 2 * n + 1)])
# ------------------------------------------------------------ exemplaires de la vieille ville, declares seulement si une maison les demande
def persienne(f):   # volet a lames inclinees
    l, hh = VL, VH; W = np.ones(3); m = 15; ys = np.linspace(-hh / 2 + .07, hh / 2 - .07, m + 1); p = [v for a, b in zip(ys, ys[1:]) for v in ((a + .004, .034), (b, .012))]; P = np.array([[[x, y, z] for x in (-l / 2 + .045, l / 2 - .045)] for y, z in p]); N = np.array([[[0, .45, .9]] * 2 if i % 2 == 0 else [[0, .7, .7]] * 2 for i in range(len(p))]); C = np.array([[W * (1 if i % 2 == 0 else .42)] * 2 for i in range(len(p))])
    f.nappe('boispeint*', I4, P, N, [[[y, x + 3] for x, y, _ in r] for r in P], C, 14, lod=(None, ([0, 10, 20, 29], [0, 1], (0, .3, 1)), ([0, 29], [0, 1], (0, 0, 1))), mini=(0, 0, 0))
    for s in (-1, 1): f.boite('boispeint*', I4, (s * (l / 2 - .03), 0, .02), (.06, hh, .042), W * .95, .004, 'xXZ', 14.5, seul={'x': (0, 1), 'X': (0, 1)}, mini=(0, 0, .2))
    for y, e in ((-hh / 2 + .05, .1), (0, .07), (hh / 2 - .04, .08)): f.boite('boispeint*', I4, (0, y, .02), (l - .11, e, .04), W * .98, .004, 'yYZ', 12, seul=(0, 1))
    f.boite('boispeint*', I4, (0, 0, .004), (l, hh, .01), W * .6, .002, 'z', 14.5, seul=(0, 1))
def volet_pan(f):   # volet a cadre et deux panneaux en relief
    l, hh = VL, VH; W = np.ones(3); f.boite('boispeint*', I4, (0, 0, .012), (l, hh, .03), W * .74, .003, 'xXyYz', 12, seul={'x': (0, 1), 'X': (0, 1), 'y': (0,), 'Y': (0,), 'z': (0, 1)}, mini=(0, 0, 9)); f.nappe('boispeint*', I4, [[[-l / 2, -hh / 2, .027], [l / 2, -hh / 2, .027]], [[-l / 2, hh / 2, .027], [l / 2, hh / 2, .027]]], np.full((2, 2, 3), (0, 0, 1.)), [[[0, 0], [0, l]], [[hh, 0], [hh, l]]], W * .8, 14, mini=(0, 0, 0))
    for s in (-1, 1): f.poutre('boispeint*', I4, (s * (l / 2 - .036), -hh / 2, 0), (s * (l / 2 - .036), hh / 2, 0), .072, .02, .044, W, .008, dens=14, seul=(0, 1))
    for y, e in ((-hh / 2 + .05, .1), (.12, .08), (hh / 2 - .045, .09)): f.poutre('boispeint*', I4, (-l / 2 + .07, y, 0), (l / 2 - .07, y, 0), e, .02, .043, W, .008, dens=14, seul=(0, 1))
    for a, b in ((-hh / 2 + .13, .05), (.19, hh / 2 - .12)): f.boite('boispeint*', I4, (0, (a + b) / 2, .03), (l - .2, b - a, .022), W * 1.04, .016, 'Z', 12, seul=(0, 1))
def rang_de(mat, n, graine, long_, ep, jeu, moyen):   # un rang de bardeaux ou d'ardoises : chaque piece a son ton et son bout ; meme boite que le rang de tuiles
    def fab(f):
        q = np.random.default_rng(graine); c = np.r_[0, np.cumsum(q.uniform(.72, 1.28, n))]; c /= c[-1]; bas = 1 + q.normal(0, jeu, n) - jeu; t = q.uniform(.68, 1.2, n); te = np.stack([t * q.uniform(.94, 1.08, n), t, t * q.uniform(.9, 1.08, n)], 1); ca = f.carte(np.zeros((2, 2, 3)), np.full((2, 2, 3), (0, 1., 0))); ca = 0; o = q.random((n, 2)) * 6
        k = f.niv
        if k > 1: return
        g = range(n) if k == 0 else range(0, n, moyen); pa = 1 if k == 0 else moyen
        for i in g:
            a, b = c[i], c[min(n, i + pa)]; z1 = bas[i]; j = .0009 if k == 0 else 0; ya, yb = .052, .052 + ep; V = np.array([[a + j, ya, 0], [b - j, ya, 0], [b - j, yb, z1], [a + j, yb, z1 + (q.normal(0, jeu * .5) if k == 0 else 0)]]); col = np.array([te[i] * .9, te[i] * .9, te[i], te[i]]); U = np.array([[o[i, 0], a * long_ + o[i, 1]], [o[i, 0], b * long_ + o[i, 1]], [o[i, 0] + .26, b * long_ + o[i, 1]], [o[i, 0] + .26, a * long_ + o[i, 1]]]); L = np.array([[a, 0], [b, 0], [b, 1], [a, 1]])
            f.pousse(mat + '*', V, np.full((4, 3), (0, 1., -.03)), U, [[0, 1, 2], [0, 2, 3]], col, L, ca)
            if k == 0: B = np.array([V[3], V[2], V[2] - [0, ep + .03, .004], V[3] - [0, ep + .03, .004]]); f.pousse(mat + '*', B, np.full((4, 3), (0, .2, 1.)), np.array([U[3], U[2], U[2] + [.04, 0], U[3] + [.04, 0]]), [[0, 1, 2], [0, 2, 3]], np.array([te[i] * .45] * 4), L[[3, 2, 2, 3]], ca)
    return fab
def tourne(prof, mat, n=10, dens=8, col=None, seul=(0, 1)):   # objet tourne : pot, bouteille, seau
    def fab(f):
        p = np.array(prof, float); c = np.ones((len(p), n + 1, 3)) if col is None else np.repeat(np.array(col, float)[:, None], n + 1, 1); a = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[r * math.sin(t), y, r * math.cos(t)] for t in a] for r, y in p]); g = np.gradient(p, axis=0); N = np.array([[[math.sin(t) * dy, -dr, math.cos(t) * dy] for t in a] for dr, dy in g]) + 1e-9
        f.nappe(mat + '*', I4, P, N, [[[t * p[:, 0].max(), y] for t in a] for _, y in p], c, dens, lod=(None, (sorted({0, len(p) // 2, len(p) - 1}), list(range(0, n + 1, 2)) if n % 2 == 0 else None, None), None), seul=seul, mini=(0, 0, 9))
    return fab
PROFILS = {'jarre': [(.09, 0), (.15, .1), (.17, .2), (.13, .32), (.075, .38), (.1, .42), (.07, .4)], 'cruche': [(.07, 0), (.12, .07), (.12, .15), (.06, .24), (.055, .3), (.08, .34), (.05, .32)], 'bol': [(.05, 0), (.11, .035), (.14, .09), (.145, .12), (.12, .1), (.02, .03)], 'vase': [(.06, 0), (.08, .12), (.1, .25), (.05, .36), (.045, .44), (.075, .5), (.04, .48)], 'pot_fleur': [(.085, 0), (.115, .16), (.13, .165), (.13, .21), (.11, .2), (.1, .16)], 'flacon': [(.036, 0), (.037, .18), (.013, .235), (.014, .3)], 'chope': [(.045, 0), (.04, .02), (.042, .11), (.038, .115), (.036, .03)], 'tonneau': [(.24, 0), (.29, .2), (.31, .4), (.29, .6), (.24, .8), (.23, .77), (0, .765)]}
def bouquet_seau(Z, nom):
    a, b, c, d = Z[nom]
    def fab(f):
        W = np.ones(3); p = [(.085, 0), (.12, .26), (.128, .265), (.11, .25), (.02, .24)]; t = np.linspace(0, 6.2832, 9); f.nappe('zinc', I4, [[[r * math.sin(v), y, r * math.cos(v)] for v in t] for r, y in p], [[[math.sin(v), .1, math.cos(v)] for v in t]] * 5, [[[v * .12, y] for v in t] for _, y in p], lin(ZINC) * 1.05, 12, lod=(None, ([0, 1], [0, 3, 5, 8], None), None), seul=(0, 1), mini=(0, 0, 9))
        for i, (an, e, z) in enumerate(((0, .25, .03), (1.15, .23, 0), (-1.05, .24, -.01), (.3, .2, .1))):
            M = X(T(0, .16, z), RY(an), RX(.12 if i == 3 else -.06)); f.nappe('boutique', M, [[[-e, 0, 0], [e, 0, 0]], [[-e * 1.05, 2 * e, 0], [e * 1.05, 2 * e, 0]]], np.full((2, 2, 3), (0, .6, .8)), [[[a, b], [c, b]], [[a, d], [c, d]]] if i % 2 else [[[c, b], [a, b]], [[c, d], [a, d]]], W * (1 if i in (0, 3) else .8), 12, seul=(0, 1) if i in (0, 3) else (0,), mini=(0, 0, 9))
    return fab
def violon_ex(Z):   # 60 cm, deux faces et une tranche sombre
    a, b, c, d = Z['violon']
    def fab(f):
        for z, k, s in ((.032, 1, (0, 1)), (.016, .42, (0,)), (0, .3, (0,))): f.nappe('boutique*', I4, [[[-.13, -.3, z], [.13, -.3, z]], [[-.13, .3, z], [.13, .3, z]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b], [c, b]], [[a, d], [c, d]]], np.ones(3) * k, 32, seul=s, mini=(0, 0, 9))
    return fab
def pendule(Z):   # rond de 1 de rayon : cadran et cercle de laiton
    def fab(f): disque_b(f, Z['montre'], T(0, 0, .1), 1., np.ones(3), 14, 2.2); t = np.linspace(0, 6.2832, 17); f.nappe('laiton', I4, [[[r * math.cos(v), r * math.sin(v), z] for v in t] for r, z in ((1.06, 0), (1.08, .1), (1.02, .16), (.95, .11))], [[[math.cos(v) * k, math.sin(v) * k, q] for v in t] for k, q in ((1, 0), (1, .3), (.3, 1), (-.7, .7))], [[[v, z] for v in t] for z in range(4)], '#c9962e', 1.6, lod=(None, ([0, 1, 3], list(range(0, 17, 2)), None), None), seul=(0,), mini=(0, 0, 9))
    return fab
def disque_b(f, Z_, M, R_, col, n=14, dens=8, seul=None, mat='boutique*'):
    a, b, c, d = Z_; t = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[k * R_ * math.cos(v), k * R_ * math.sin(v), 0] for v in t] for k in (.02, 1)]); U = np.stack([(a + c) / 2 + P[..., 0] / R_ * (c - a) / 2, (b + d) / 2 + P[..., 1] / R_ * (d - b) / 2], 2); f.nappe(mat, M, P, np.full(P.shape, (0, 0, 1.)), U, col, dens, lod=(None, (None, list(range(0, n, 2)) + [n], None), (None, [0, n // 3, 2 * n // 3, n], None)), seul=seul, mini=(0, 0, 0))
def chaise(f):   # chaise de bistrot : assise ronde, dossier courbe
    W = np.ones(3); f.tour_('boispeint*', I4, [(0, .452), (.17, .45), (.19, .44), (.19, .425), (.17, .415)], W, 10, 8)
    for a in (.7, 2.4, 3.9, 5.5): f.tube('fer', I4, [(.15 * math.cos(a), .42, .15 * math.sin(a)), (.2 * math.cos(a), 0, .2 * math.sin(a))], .012, FER, 5, 3, seul=(0,))
    f.tube('fer', I4, [(-.16, .42, -.1), (-.17, .75, -.16), (-.1, .88, -.19), (.1, .88, -.19), (.17, .75, -.16), (.16, .42, -.1)], .013, FER, 5, 4, seul=(0, 1)); f.boite('boispeint*', I4, (0, .78, -.185), (.26, .13, .018), W, .005, 'yYZz', 8, seul=(0, 1))
def gueridon(f): f.tour_('pierre*', I4, [(0, .742), (.33, .74), (.345, .725), (.33, .71)], np.ones(3), 14, 8); f.tour_('fer', I4, [(.03, .71), (.022, .4), (.03, .12), (.2, .02), (.21, 0)], FER, 8, 4, seul=(0, 1))
def geranium_fin(Z, graine):   # celui des communs, avec 14 points de lumiere par metre au lieu de 10 : nos bacs l'etirent davantage que ceux de V1
    fab = communs.geranium(Z, graine)
    def fin(f): a = f.ancre; f.ancre = lambda M, x0, y0, x1, y1, z, dens: a(M, x0, y0, x1, y1, z, 14); fab(f); del f.ancre
    return fin
def declare(Z, *noms):   # a appeler en tete de chaque maison
    for k, g in enumerate((5, 8)): modele(f'geranium_fin{k}', geranium_fin(Z, g))
    for n in noms:
        if n in PROFILS: mat, k, c = {'jarre': ('plastique', 12, None), 'cruche': ('plastique', 10, None), 'vase': ('plastique', 10, None), 'bol': ('plastique', 12, None), 'pot_fleur': ('terre', 10, None), 'flacon': ('plastique', 6, None), 'chope': ('plastique', 8, None), 'tonneau': ('bois', 12, None)}[n]; modele(n, tourne(PROFILS[n], mat, k, seul=(0,) if n in ('flacon', 'chope') else (0, 1)), 6)
        elif n in ('tulipes', 'roses', 'tournesols'): modele('seau_' + n, bouquet_seau(Z, n), 6)
        elif n == 'bardeaux': modele(n, rang_de('bois', 23, 5, 9.3, .042, .055, 4))
        elif n == 'ardoises': modele(n, rang_de('pierre', 34, 9, 8., .02, .012, 5))
        else: modele(n, {'persienne': persienne, 'volet_pan': volet_pan, 'violon': violon_ex(Z), 'pendule': pendule(Z), 'chaise': chaise, 'gueridon': gueridon}[n], 1.6 if n == 'pendule' else 10)
class Maison:
    def __init__(s, f, b, Z, enseigne, menuiserie=1.2):
        s.f, s.b, s.Z, s.ens = f, b, Z, (enseigne or [None])[0]; c = s.c = b['couleurs']; s.w, s.d, s.h, s.y0, s.n, s.t = b['largeur'], b['profondeur'], b['h_etage'], b['h_rdc'], b['etages'], b['travees']; s.H = s.y0 + s.n * s.h; s.e = b['toit']['h']; s.F = X(T(b['x'], 0, b['z']), RY(math.radians(b['orientation']))); s.r = hasard(b['graine'] * 31 + 7); s.alea = f.r; s.n0 = f.niv
        s.bois, s.mur, s.acc, s.toit = lin(c['menuiserie']) * menuiserie, lin(c['mur']), lin(c['accent']), lin(c['toit']); s.G = [X(s.F, RY(i * math.pi / 2), T(0, 0, (s.w if i % 2 else s.d) / 2)) for i in range(4)]; s.cr = lin(CREME) * .92; s.vol = {}
        r = .35; vu = visible(b['id'], [(b['x'] - s.d / 2 + r, 0, b['z'] - s.w / 2 + r, b['x'] + s.d / 2 - r, s.H - .3, b['z'] + s.w / 2 - r)]); f.regle = lambda P, N, dn, seul: 12 if vu(P, N) else 3 if dn >= 12 else min(dn, 6)   # 12 points de lumiere par metre sur ce qui se voit d'une chaussee, 3 sur les murs caches, 6 dans les boutiques
    var = lambda s, q, a=.1: lin(q) * (1 + (s.r() - .5) * 2 * a) * [1, 1 + (s.r() - .5) * a * .4, 1 + (s.r() - .5) * a * .6]
    def face(s, i): s.f.niv = min(2, s.n0 + (i == 2)); return s.G[i]   # l'arriere donne sur la cour : un cran de detail de moins
    # ------------------------------------------------------------ baies
    def cintre(s, G, mat, x0, x1, ys, y1, prof, col, duv=(0, 0), n=6, col2=None, z=0.):   # haut arrondi devant un trou carre : deux coins et le dessous de l'arc ; ys : naissance
        a = arc(x0, x1, ys, y1 - ys, n)
        for co in (np.r_[a[:n + 1], [[x0, y1]]], np.r_[a[n:], [[x1, y1]]]): s.f.facette(mat, G, co, z, col, duv=duv, tol=(0, .05, .2))
        if prof: s.f.tranche(mat, G, a, z - prof, z, (lin(col) if col2 is None else lin(col2)) * .95, tol=(0, .05, .2))
    def claveaux(s, G, mat, x0, x1, ys, fl, ep, haut, n, col, clef=None, z=0., seul=(0, 1), joint=.55, ouv=0., dens=None, alt=None):   # arc de briques ou de pierres : une bande courbe, une teinte par piece, joints sombres
        a = arc(x0, x1, ys, fl, 40); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; q = []; co = []
        for i in range(n):
            c = lin(col) * s.alea.uniform(.8, 1.18) if not (clef is not None and i == n // 2) else lin(clef); j = .006 / L[-1]
            if alt is not None and i % 2 == (n // 2) % 2: c = lin(alt) * s.alea.uniform(.9, 1.1)
            for u, m in ((i / n, joint), (i / n + j, 1), ((i + 1) / n - j, 1)): q.append(u); co.append(c * m)
        q.append(1.); co.append(lin(col) * joint)
        u = np.array(q) * L[-1]; P0 = np.stack([np.interp(u, L, a[:, k]) for k in (0, 1)], 1); l_ = (x1 - x0) / 2; fl_ = min(fl, l_); R_ = (l_ * l_ + fl_ * fl_) / (2 * fl_); ce = np.array([(x0 + x1) / 2, ys + fl_ - R_]); nn = P0 - ce; nn /= np.linalg.norm(nn, axis=1)[:, None]; m = len(u); de = lambda k, z_: np.c_[P0 + nn * k, np.full(m, z_)]
        P = [de(-ouv, z - .01), de(-ouv, z + ep), de(haut, z + ep), de(haut, z - .01)]; N = [np.c_[-nn, np.zeros(m)], np.full((m, 3), (0, 0, 1.)), np.full((m, 3), (0, 0, 1.)), np.c_[nn, np.zeros(m)]]; s.f.nappe(mat, G, P, N, [np.stack([u, np.full(m, v)], 1) for v in (0, ep, ep + haut, haut + 2 * ep)], np.array([co] * 4), dens, lod=(([0, 1, 2, 3], list(range(m)), None), ([1, 2], sorted({0, m - 1, *range(0, m, 8)}), (0, 0, 1)), ([1, 2], [0, m // 2, m - 1], (0, 0, 1))), seul=seul, mini=(0, 0, 0))
    def vitre(s, G, xa, ya, xb, yb, z, seul=None): r = s.r; s.f.nappe('verre', G, [[[xa, ya, z], [xb, ya, z]], [[xa, yb, z], [xb, yb, z]]], [[[(r() - .5) * .03, (r() - .5) * .03, 1] for _ in range(2)] for _ in range(2)], [[[xa, ya], [xb, ya]], [[xa, yb], [xb, yb]]], '#ffffff', 6, seul=seul)
    def rideaux(s, G, x, x0, x1, ya, y1, zi, allume, genre, lw):   # voile a plis, plus ou moins tire ; genre 'brise' : a mi-hauteur sur une tringle
        f, r = s.f, s.r; a, b_, c_, d_ = s.Z['rideau']; wh = y1 - ya
        if genre is None and not allume: return
        for g in (-1, 1):
            ouv = .35 + .45 * r(); u = np.linspace(0, 1, 10); xs = x + g * (lw / 2 - u * lw / 2 * (1 - ouv) - .02); zz = zi + .028 * np.sin(u * 18 + r() * 6); P = np.array([[[x_ + (0 if yy > 0 else g * .05 * uu), yb, z_] for x_, z_, uu in zip(xs, zz, u)] for yb, yy in ((ya + .03, 0), (y1 - .03 if genre != 'brise' or allume else ya + wh * .52, 1))])
            f.nappe('rideau_allume' if allume else 'rideau', G, P, np.array([[[-.8 * math.cos(uu * 18), 0, 1] for uu in u]] * 2), np.array([[[a + (c_ - a) * uu, b_ + (d_ - b_) * yy] for uu in u] for yy in (0, 1)]), lin('#ffca7a') if allume else lin('#fffaf0') * .85, 5, lod=(([0, 1], list(range(10)), None), ([0, 1], [0, 5, 9], None), ([0, 1], [0, 9], (0, 0, 1))), seul=None if allume else (0, 1))
        if genre == 'brise' and not allume: f.tube('laiton', G, [(x0 + .05, ya + wh * .52, zi + .01), (x1 - .05, ya + wh * .52, zi + .01)], .008, '#b08038', 5, 4, seul=(0,))
    def baie(s, G, x, ya, lw, wh, mat='enduit', col=None, cadre=None, prof=.2, battants=2, carreaux=(1, 3), imposte=0., allume=False, rideau='voile', gros=.075, petit=.028, vitrail=None, loin=True, ep=.07, piece=True, ton=None):
        """fenetre complete dans un trou deja perce : cotes du trou, cadre, battants, petits bois, vitre, rideau, piece. imposte : part du haut separee par une traverse"""
        f, r = s.f, s.r; y1, x0, x1, z = ya + wh, x - lw / 2, x + lw / 2, -prof; cr = s.cr if cadre is None else lin(cadre); g = gros; pb = dict(dens=6) if loin else dict(dens=6, seul=(0,)); col = s.mur * .93 if col is None else col; se = None if loin else (0, 1)
        f.creux(mat, G, x0, ya, x1, y1, 0, prof + .02, col); P = lambda a, b, l, e=.06, bi=.01, **k: f.poutre('boispeint', G, (*a, z), (*b, z), l, 0, e, cr, bi, **k)
        P((x0 + g * .47, ya), (x0 + g * .47, y1), g, seul=se); P((x1 - g * .47, y1), (x1 - g * .47, ya), g, seul=se); P((x0, y1 - g * .47), (x1, y1 - g * .47), g, .062, seul=se); P((x0, ya + g * .6), (x1, ya + g * .6), g * 1.2, .066, .012, seul=(0, 1)); yh = y1 - wh * imposte if imposte else y1
        if imposte: P((x0, yh), (x1, yh), g * 1.05, .074, .012, seul=(0, 1) if loin else (0,))
        for i in range(1, battants): u = x0 + lw * i / battants; P((u, ya), (u, yh), g * 1.13, .072, .014, seul=se if battants > 2 else None)
        nx, ny = carreaux; bw = lw / battants
        for i in range(battants):
            a, b = x0 + i * bw + g * .55, x0 + (i + 1) * bw - g * .55
            for k in range(1, ny): P((a, ya + (yh - ya) * k / ny), (b, ya + (yh - ya) * k / ny), petit, .04, .006, **pb)
            for k in range(1, nx): P((a + (b - a) * k / nx, ya + g), (a + (b - a) * k / nx, yh - g * .6), petit, .042, .006, **pb)
            if imposte: s.vitre(G, a, yh + .02, b, y1 - g * .8, z + .012); [P((a + (b - a) * k / (nx + 1), yh), (a + (b - a) * k / (nx + 1), y1 - g * .6), petit, .042, .006, **pb) for k in range(1, nx + 1)]
            s.vitre(G, a, ya + g, b, yh - g * .7, z + .012)
            if vitrail: a_, b_, c_, d_ = s.Z['plombs']; hz = min(1., (yh - ya) / (b - a) * .5); f.nappe('boutique', G, [[[a, ya + g, z + .02], [b, ya + g, z + .02]], [[a, yh - g * .7, z + .02], [b, yh - g * .7, z + .02]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a_, b_], [a_ + (c_ - a_) * .52, b_]], [[a_, b_ + (d_ - b_) * hz], [a_ + (c_ - a_) * .52, b_ + (d_ - b_) * hz]]], lin('#8a8a90'), 6, seul=(0,))
        zi = z - .06; s.rideaux(G, x, x0, x1, ya, y1, zi, allume, rideau, lw)
        if piece: f.nappe('piece', G, [[[x0, ya, zi - .06], [x1, ya, zi - .06]], [[x0, y1, zi - .06], [x1, y1, zi - .06]]], np.full((2, 2, 3), (0, 0, 1.)), [[[-lw / 2, 0], [lw / 2, 0]], [[-lw / 2, wh], [lw / 2, wh]]], np.array([1. if allume else 0., r(), [r(), ton][ton is not None]]), 3)   # ton : couleur de la lampe (matiere.js, F_PIECE) ; .72 jaune chaud
        f.coulure(G, x0 - .08, x1 + .08, ya - .06, 1.1, 1.)
    def volets(s, G, x, cy, lw, hh, genre, col, angles=(.05, .05), part=.44, ferrures=True, cotes=(-1, 1)):   # genre : modele d'exemplaire, 42 x 140 cm avant mise a la taille
        l = lw * part
        for g in cotes:
            ch = x + g * (lw / 2 + .012); an = angles[(g + 1) // 2]; nom = genre if genre != 'planches' else ('volet_d' if g > 0 else 'volet_g'); s.f.pose(nom, X(G, T(ch, cy, .05), RY(-g * an), T(g * l / 2, 0, 0), ECH(l / VL, hh / VH, 1.)), s.var(col, .06))
            if ferrures: [s.f.boite('fer', G, (ch - g * .012, cy + q * hh * .33, .035), (.03, .09, .07), FER, .004, 'xXYZ', 6, seul=(0,)) for q in (-1, 1)]
    # ------------------------------------------------------------ fleurs
    FL = ['#e02a3c', '#f07fae', '#e8432a', '#ffdfe2', '#d2234f', '#f6b23a', '#c78be0', '#fff4e0']
    def geraniums(s, G, x, y, z, l, k, m=2, ey=1.):
        for i in range(m): s.f.pose(f'geranium_fin{(k + i) % 2}', X(G, T(x + (i + .5) * l / m - l / 2, y, z), ECH((l + .02) / m / .6, s.alea.uniform(.9, 1.12) * ey, 1.)), lin(s.FL[k % 8]) * s.alea.uniform(.9, 1.1))
    def bac(s, G, x, y, z, l, k, genre='bois', col=None, ey=1.):   # jardiniere de bois, panier de fer ou pots de terre sur une planche
        f = s.f; c = s.bois if col is None else lin(col)
        if genre == 'bois':
            f.boite('boispeint' if col is not None else 'bois', G, (x, y - .11, z), (l, .19, .22), c * 1.1, .015, 'xXyYZ'); f.boite('boispeint' if col is not None else 'bois', G, (x, y - .02, z), (l + .03, .035, .25), c * 1.25, .008, 'xXyYZ'); f.boite('bois', G, (x, y - .03, z), (l - .05, .02, .19), lin('#2a1c12'), .004, 'Y')
            for g in (-1, 1): f.poutre('fer', G, (x + g * l * .38, y - .24, .03), (x + g * l * .38, y - .22, z + .1), .025, -.012, .012, FER, .004, dens=3)
        elif genre == 'fer':
            for yy in (y - .2, y - .02): f.tube('fer', G, [(x - l / 2, yy, .02), (x - l / 2, yy, z + .11), (x + l / 2, yy, z + .11), (x + l / 2, yy, .02)], .009, FER, 5, 4, seul=(0, 1))
            for i in range(6): u = x - l / 2 + l * i / 5; f.tube('fer', G, [(u, y - .2, z + .11), (u, y - .02, z + .11)], .005, FER, 4, 3, seul=(0,))
            f.boite('terre', G, (x, y - .1, z), (l - .06, .17, .17), '#b8623a', .02, 'xXyYZ')
        else:
            f.boite('bois', G, (x, y - .2, z - .02), (l, .035, .24), c, .008, 'xXyYZ', seul=(0, 1)); m = max(2, round(l / .28))
            for i in range(m): f.pose('pot_fleur', X(G, T(x - l / 2 + (i + .5) * l / m, y - .18, z), ECH(.9, .85, .9)), s.var(['#c8663a', '#b8542e', '#d88a52'][(i + k) % 3], .1))
        s.geraniums(G, x, y, z, l, k, 2 if l > .6 else 1, ey)
    def pot(s, G, x, y, z, k, e=1., nom='pot_fleur'): s.f.pose(nom, X(G, T(x, y, z), ECH(e, e, e)), s.var(['#c8663a', '#b8542e', '#d88a52'][k % 3], .1)); s.f.pose(f'geranium_fin{k % 2}', X(G, T(x, y + .2 * e, z), ECH(.5 * e, .9 * e, .9)), lin(s.FL[k % 8]))
    # ------------------------------------------------------------ toits
    def pan(s, M, L, za, zb, tu, modele='rang', borne=None, creux=-.09, vague=True, rel=.25, bout=.12, haut=0., loin=True, ds=None, sous=True):
        """un versant : M a son haut en 0, x descend la pente, y sort du toit, z suit le faitage. borne(u) : place des deux bords (croupes, tourelle)"""
        f, tu = s.f, lin(tu); larg = zb - za; nr = max(1, int(round((L - haut) / rel))); pas = (L - haut) / nr; bo = borne or (lambda u: (za, zb)); cu = lambda u, z: creux * math.sin(min(1, max(0, (z - za) / larg)) * math.pi) * max(0., math.sin(min(1, u / L) * math.pi)) ** .8
        de = ds or (12 if f.regle else f.d); nu, nv = int(L * de) + 2, int(larg * de) + 2; gu, gz = np.linspace(0, L, nu), np.linspace(za, zb, nv); A = np.array([[[u, .12 + cu(u, z), z] for z in gz] for u in gu]); R = M[:3, :3]; ca = f.carte(A @ R.T + M[:3, 3], np.broadcast_to(R @ [0, 1., 0], A.shape).copy()); lu = lambda u, z: [(z - za) / larg * (nv - 1) + .5, u / L * (nu - 1) + .5]; r0 = 33 / 1024 * 3.25; B4 = np.eye(4); B4[:3, 0] = 0, 0, -1; B4[:3, 2] = 1, 0, 0
        for i in range(nr):
            u0 = haut + i * pas; pw = pas + (.012 if i < nr - 1 else -bout * (modele.startswith('rang'))); a, b = bo(u0 + pw / 2); a, b = max(a, za), min(b, zb); j1, j2, j3 = f.r.normal(0, .007), f.r.normal(0, .0011), f.r.uniform(.86, 1.12); k = f.r.integers(13)
            if b - a < .12: continue
            lg = b - a; xl, yl = lu(u0, b); x2, y2 = lu(min(L, u0 + pw), a); f.pose(modele, X(M, T(u0, j1, b), B4, RZ(j2), ECH(lg, 1, pw)), tu * j3, (.25 * k, -(r0 + u0), lg) if modele.startswith('rang') else (.37 * k, .6 * k, 1), cu(u0 + pw / 2, (a + b) / 2), carte=ca, lm=(xl, yl, x2 - xl, y2 - yl))
        us = np.linspace(haut, L, 5); g = [[(u, bo(u)[0] + (bo(u)[1] - bo(u)[0]) * v) for v in np.linspace(0, 1, 5)] for u in us]
        if loin: f.nappe('tuiles' if modele.startswith('rang') else 'bois' if modele == 'bardeaux' else 'pierre', M, [[[u, .085 + cu(u, z), z] for u, z in q] for q in g], np.full((5, 5, 3), (.1, 1., 0)), [[[-z, -(r0 + u)] for u, z in q] for q in g], tu * .84, carte=ca, L=[[lu(u, z) for u, z in q] for q in g], seul=(2,), lod=(None, None, ([0, 2, 4] if creux else [0, 4], [0, 4], None)))
        if sous and not modele.startswith('rang'):   # sous-couche sombre et continue : les joints des bardeaux tombent au meme endroit a chaque rang et laissaient voir a travers. Meme carte de lumiere que le dessus : aucun point de lumiere en plus
            g_ = [[(u, za + larg * v) for v in np.linspace(0, 1, 5 if creux else 2)] for u in np.linspace(haut, L - .03, 4 if creux else 2)]; f.nappe('bois', M, [[[u, .022 + cu(u, z), z] for u, z in q] for q in g_], np.full((len(g_), len(g_[0]), 3), (0, 1., 0)), [[[z, u] for u, z in q] for q in g_], tu * .2, carte=ca, L=[[lu(u, z) for u, z in q] for q in g_], seul=(0, 1), mini=(0, 0, 0))
        a, b = bo(L)
        if modele.startswith('rang'):   # bord bas : l'onde des tuiles
            f0 = 66 / 1024 * 3.25; zz = np.array([a] + sorted(b - (f0 + q * .25 + o) for q in range(80) for o in (-.058, -.028, .028, .058) if a + .01 < b - (f0 + q * .25 + o) < b - .01) + [b]) if vague else np.linspace(a, b, 9); nt = len(zz) - 1; on = np.array([.056 * max(0, math.cos((b - z - f0) / .25 * 6.2832)) ** .9 for z in zz])
            hau = np.array([[L + .02, .046 + cu(L, z) + o, z] for z, o in zip(zz, on)]); ba = hau - [0, .036, 0]; ba2 = ba - [.25, .01, 0]; der = hau * 1.; der[:, 0] -= .15; der[:, 1] = .101 + np.array([cu(L, z) for z in zz]) + on * .1; UL = [lu(L, z) for z in zz]; Uz = lambda v: [[-z, v] for z in zz]
            f.nappe('tuiles', M, [der, hau, ba, ba2], [np.full((nt + 1, 3), n_) for n_ in ((0, 1., 0), (.6, .8, 0), (1, -.2, 0), (0, -1., 0))], [Uz(-r0 - L + .1), Uz(-r0 - L), Uz(-r0 - L - .03), Uz(-r0 - L - .2)], tu * .9, carte=ca, L=[UL] * 4, lod=(([0, 1, 2], None, None), ([1, 2], sorted({0, nt, *[q for q in range(1, nt) if (q - 1) % 4 in (0, 2)]}) if vague else [0, nt], None), ([1, 2], [0, nt], None)), mini=(0, 0, 0))
        return ca, lu, cu
    def dessous(s, M, L, za, zb, larg=.75, n=14, col=None, chevrons=True, seul=(0,)):   # avant-toit vu d'en bas : voliges, chevrons, planche
        f = s.f; c = s.bois if col is None else lin(col); f.nappe('bois', M, [[[L - .02, 0, za], [L - .02, 0, zb]], [[L - larg, 0, za], [L - larg, 0, zb]]], np.full((2, 2, 3), (0, -1., 0)), [[[za, 0], [zb, 0]], [[za, .73], [zb, .73]]], c * .8, seul=(0, 1)); f.poutre('bois', M, (L - .02, .03, za), (L - .02, .03, zb), .03, -.05, .05, c * .9, .006, haut=(0, 1, 0))
        if chevrons: [f.poutre('bois', M, (L - larg - .1, -.06, za + .15 + k * (zb - za - .3) / (n - 1)), (L - .07, -.06, za + .15 + k * (zb - za - .3) / (n - 1)), .1, -.055, .075, c * (.8 + .3 * s.r()), .012, haut=(0, -1, 0), bouts=(False, True), dens=6, seul=seul) for k in range(n)]
    def rive(s, M, L, zc, sg, tu, col=None, ze=None):   # bord du toit sur un pignon : planche, voliges, tuiles de rive
        f = s.f; c = s.bois if col is None else lin(col); f.poutre('bois', M, (0, 0, zc - sg * .02), (L, 0, zc - sg * .02), .05, -.13, .1, c * 1.05, .012, .004, 5, haut=(0, 1, 0), ferme=True, bouts=(False, True))
        if ze is not None: f.nappe('bois', M, [[[0, -.005, ze - sg * .02], [L, -.005, ze - sg * .02]], [[0, -.005, zc], [L, -.005, zc]]], np.full((2, 2, 3), (0, -1., 0)), [[[0, 0], [L, 0]], [[0, .4], [L, .4]]], c * .75)
        P = [[[u, y_, zc + dz] for u in np.linspace(0, L, 14)] for y_, dz in ((.13, -sg * .16), (.145, -sg * .02), (.12, sg * .035), (.03, sg * .035))]; f.nappe('tuiles', M, P, [np.full((14, 3), v) for v in ((0, 1., 0), (0, 1, sg * .3), (0, .3, sg * 1.), (0, 0, sg * 1.))], [[[k * .25, v] for k in np.linspace(0, L / .25, 14)] for v in (0, .15, .2, .3)], lin(tu) * .85)
    def faitage(s, M, a, b, tu, creux=.06, r_=1., nom='faitiere', loin=True):   # tuiles demi-rondes de a a b (points), aussi pour les aretiers
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); z = (b - a) / l; x = norme(np.cross([0, 1., 0], z)); y = np.cross(z, x); B = np.eye(4); B[:3, 0], B[:3, 1], B[:3, 2] = x, y, z; k = max(1, int(l / .4)); lt = l / k; f = s.f
        for i in range(k): p = a + z * i * lt + [0, -creux * math.sin((i + .5) / k * math.pi) + f.r.normal(0, .006), 0]; f.pose(nom, X(M, T(*p), B, RZ(f.r.normal(0, .03)), ECH(r_, r_, lt + .03)), lin(tu) * (.8 + .4 * s.r()))
        if loin: f.nappe('terre', X(M, T(*a), B), [[[g * .15, .12 * (g == 0), v * l] for v in (0, 1)] for g in (-1, 0, 1)], [[[g, 1, 0]] * 2 for g in (-1, .001, 1)], [[[v * l, g * .15] for v in (0, 1)] for g in (-1, 0, 1)], lin(tu), 2, seul=(2,), mini=(0, 0, 0))
    def gouttiere(s, M, x, y, za, zb, g=1, mat='zinc', col=ZINC):   # demi-tuyau le long de z
        f = s.f; t_ = np.linspace(-math.pi, 0, 7); f.nappe(mat, M, [[[x + g * .075 * math.cos(t), y + .075 * math.sin(t), z] for z in np.linspace(za, zb, 3)] for t in t_], [[[g * math.cos(t), math.sin(t), 0]] * 3 for t in t_], [[[z, t * .08] for z in np.linspace(za, zb, 3)] for t in t_], col, 8); f.nappe(mat, M, [[[x + g * .072 * math.cos(t), y + .002 + .072 * math.sin(t), z] for z in np.linspace(za, zb, 3)] for t in t_], [[[-g * math.cos(t), -math.sin(t), 0]] * 3 for t in t_], [[[z, t * .08] for z in np.linspace(za, zb, 3)] for t in t_], lin(col) * .6, 4, seul=(0, 1)); f.tube(mat, M, [(x + g * .075, y, za), (x + g * .075, y, zb)], .011, col, 5, 6, seul=(0, 1))
        for k in range(int((zb - za) / .8)): z = za + .4 + k * .8; f.tube('fer', M, [(x - g * .08, y + .02, z), (x - g * .05, y - .065, z), (x, y - .083, z), (x + g * .055, y - .06, z), (x + g * .083, y + .005, z)], .007, FER, 4, 4, seul=(0,))
    def descente(s, M, pts, col=ZINC, mat='zinc', pied='#3f4a44', r_=.045, colliers=3):   # tuyau de pluie ; le dernier metre en fonte
        f = s.f; f.tube(mat, M, pts, r_, col, 8, 8); x, y, z = pts[-1]; f.tube('fonte', M, [(x, y + .05, z), (x, 0, z)], r_ * 1.2, pied, 8, 8, seul=(0, 1)); ya = pts[-2][1]
        for k in range(colliers): yy = y + (ya - y) * (k + .6) / colliers; f.tube('fer', M, [(x, yy - .015, z), (x, yy + .015, z)], r_ * 1.18, FER, 8, 3, seul=(0,))
    def cheminee(s, mat='brique', col='#c8674a', cape='pierre', pots=2, col_c='#e6cb98', bande=True, tuyau='#d2622f'):
        f, F, w, d = s.f, s.F, s.w, s.d; x, y, z = w * .3, s.H + s.e * .3, -d * .2; f.boite(mat, F, (x, y + 1.3, z), (.75, 3.4, .75), col, .012, 'xXZz')
        if bande: f.boite(mat, F, (x, y + 2.76, z), (.84, .18, .84), lin(col) * 1.05, .012, 'xXyYZz', seul=(0, 1)); f.boite(mat, F, (x, y + 2.3, z), (.79, .07, .79), lin(col) * .9, .01, 'xXyYZz', seul=(0,))
        f.boite(cape, F, (x, y + 3.0, z), (.98, .12, .98), col_c, .03, 'xXyYZz')
        if pots == 2: [f.tour_('terre', X(F, T(x + g, 0, z)), [(.13, y + 3.05), (.115, y + 3.38), (.145, y + 3.41), (.145, y + 3.48), (.1, y + 3.5), (.085, y + 3.25)], tuyau, 12) for g in (-.2, .2)]
        elif pots == 1: f.tour_('terre', X(F, T(x, 0, z)), [(.2, y + 3.05), (.16, y + 3.2), (.15, y + 3.44), (.19, y + 3.47), (.19, y + 3.53), (.12, y + 3.5)], tuyau, 12)
        else:   # chapeau de pierre sur quatre pieds
            for a in (-1, 1):
                for b in (-1, 1): f.boite('pierre', F, (x + a * .3, y + 3.17, z + b * .3), (.14, .24, .14), col_c, .01, 'xXZz', seul=(0, 1))
            f.boite('pierre', F, (x, y + 3.34, z), (.94, .1, .94), lin(col_c) * .95, .03, 'xXyYZz')
        f.boite('zinc', F, (x, y - .55, z), (.84, .9, .84), lin(ZINC) * .8, .006, 'xXZz', seul=(0, 1))
    def pignon(s, Q, H, e, w, mat, col, trous=(), duv=(0, 0), z=0.):   # triangle perce de rectangles, une seule carte de lumiere
        f = s.f; ys = sorted({H, H + e, *[v for t in trous for v in (t[1], t[3])], H + e * .75}); co = np.array([[[x, y, z] for x in (-w / 2, w / 2)] for y in (H, H + e)]); R = Q[:3, :3]; nn = R @ [0, 0, 1.]; de = f.regle(co @ R.T + Q[:3, 3], np.broadcast_to(nn, co.shape), f.d, None); nw, nh = int(w * de) + 2, int(e * de) + 2; g = np.stack(np.meshgrid(np.linspace(-w / 2, w / 2, nw), np.linspace(H, H + e, nh)), 2); A = np.dstack([g, np.full((nh, nw), z)]); ca = f.carte(A @ R.T + Q[:3, 3], np.broadcast_to(nn, A.shape).copy())
        for a, b in zip(ys, ys[1:]):
            wa, wb = w / 2 * (1 - (a - H) / e), w / 2 * (1 - (b - H) / e); bo = [(-wa, -wb)] + [v for t in trous if t[1] < (a + b) / 2 < t[3] for v in ((t[0],) * 2, (t[2],) * 2)] + [(wa, wb)]
            for p, q in zip(bo[::2], bo[1::2]): V = np.array([[p[0], a, z], [q[0], a, z], [q[1], b, z], [p[1], b, z]]); f.pousse(mat, V @ R.T + Q[:3, 3], np.broadcast_to(nn, (4, 3)).copy(), V[:, :2] + duv, [[0, 1, 2], [0, 2, 3]], col, np.stack([(V[:, 0] + w / 2) / w * (nw - 1) + .5, (V[:, 1] - H) / e * (nh - 1) + .5], 1), ca)
    def gradins(s, Q, mat, col, coiffe, trous=(), av=.05, ar=.25, N=6, duv=(0, 0), chant=None, cmat='pierre'):   # pignon a marches : une tranche de mur par marche, dessus en pierre
        f, w, H, e = s.f, s.w, s.H, s.e; p = (e + .5) / N; col = lin(col); li = []
        for i in range(N): l = w + .1 - i * w / N; f.plan(mat, Q, -l / 2, H + i * p, l / 2, H + (i + 1) * p, av, col, trous, duv=duv); li += [(l / 2, H + i * p), (l / 2, H + (i + 1) * p)]
        f.tranche(mat, Q, li, -ar, av, col * .95, tol=(0, .02, .05)); f.tranche(mat, Q, [(-x, y) for x, y in li], -ar, av, col * .95, sens=-1, tol=(0, .02, .05)); f.facette(mat, Q, [(x, y) for x, y in li] + [(-x, y) for x, y in li[::-1]], -ar, col * .85, dos=True, duv=duv)
        for i in range(N):
            l = w + .1 - i * w / N; y = H + (i + 1) * p
            if i < N - 1: [f.boite(cmat, Q, (u * (l / 2 - w / N / 4 + .01), y + .04, (av - ar) / 2), (w / N / 2 + .14, .11, av + ar + .16), lin(coiffe) * s.alea.uniform(.88, 1.06), .02, 'xXyYZz', seul={'z': (0, 1), 'y': (0,)}) for u in (-1, 1)]
            else: f.boite(cmat, Q, (0, y + .05, (av - ar) / 2), (l + .16, .13, av + ar + .18), coiffe, .025, 'xXyYZz')
        return p
    def socle(s, haut=.7, mat='pierre', col=None, faces=(1, 2, 3), ep=.04):   # assise de pierre au pied des murs, comme dans la maquette
        for i in faces: G = s.face(i); l = s.d if i % 2 else s.w; s.f.poutre(mat, G, (-l / 2 - .02, haut / 2, 0), (l / 2 + .02, haut / 2, 0), haut, -.02, ep, lin(PI) * .8 if col is None else lin(col), .015, bouts=(True, True))
        s.f.niv = s.n0
    def appentis(s, G, x, l, y, zb, chute, tu, modele='rang', rel=.25, col=None):   # petit toit au-dessus d'une baie, sur deux consoles
        f = s.f; a = math.atan2(chute, zb); L = math.hypot(chute, zb); B = np.eye(4); B[:3, 0], B[:3, 1], B[:3, 2] = (0, -math.sin(a), math.cos(a)), (0, math.cos(a), math.sin(a)), (-1, 0, 0); M = X(G, T(x, y, 0), B); c = s.bois if col is None else lin(col); s.pan(M, L, -l / 2, l / 2, tu, modele, creux=0, rel=rel, bout=.02, vague=l < 2, sous=False)
        f.boite('bois', M, (L / 2, .03, 0), (L - .03, .035, l - .04), c * .75, .006, 'xXyYzZ', seul={'y': (0, 1), 'Y': (2,), 'x': (0,)})
        for g in (-1, 1):
            u = x + g * (l / 2 - .12); f.poutre('bois', G, (u, y - chute - .02, .0), (u, y - chute - .02, zb - .06), .08, -.05, .05, c, .01, haut=(0, 1, 0), ferme=True, bouts=(False, True), seul=(0, 1)); f.poutre('bois', G, (u, y - chute - .36, .03), (u, y - chute - .04, zb * .5), .07, -.03, .03, c * .9, .01, haut=(1, 0, 0), ferme=True, seul=(0, 1)); f.boite('bois', G, (u, y - chute - .2, .02), (.09, .42, .05), c, .01, 'xXyZ', seul=(0,))
    # ------------------------------------------------------------ boutique
    def salle(s, G, x0, x1, y0, y1, za, zb, mur, sol, plafond='#e8d6b4', mat='enduit', msol='bois'):   # la piece derriere la vitre
        fo = lambda m, P, n_, col: s.f.nappe(m, G, P, np.broadcast_to(np.array(n_, float), np.shape(P)), [[[p[0] + p[2], p[1] + p[2] * (n_[1] != 0)] for p in q] for q in P], lin(col), 6)
        fo(mat, [[[x0, y0, zb], [x1, y0, zb]], [[x0, y1, zb], [x1, y1, zb]]], (0, 0, 1), mur); fo('enduit', [[[x0, y1, za], [x1, y1, za]], [[x0, y1, zb], [x1, y1, zb]]], (0, -1, 0), plafond); fo(msol, [[[x0, y0 + .01, za], [x1, y0 + .01, za]], [[x0, y0 + .01, zb], [x1, y0 + .01, zb]]], (0, 1, 0), sol)
        for g, x in ((1, x0), (-1, x1)): fo(mat, [[[x, y0, zb], [x, y0, za]], [[x, y1, zb], [x, y1, za]]], (g, 0, 0), mur)
    def lampe(s, G, x, y, z, h=.3, l=.13, col='#b08038', force=1.):   # lampe pendue et sa plaque qui eclaire
        f = s.f; f.tube('fer', G, [(x, y + h, z), (x, y, z)], .006, FER, 4, 3, seul=(0,)); f.tour_('laiton', X(G, T(x, 0, z)), [(.02, y + .01), (.06, y - .03), (.15, y - .16)], col, 8, 6, seul=(0,)); s.plaque(G, x, y - .17, z, l, l, force)
    def plaque(s, G, x, y, z, a, b, force=1.): bl = s.Z['blanc']; P = [[[x - a, y, z - b], [x + a, y, z - b]], [[x - a, y, z + b], [x + a, y, z + b]]]; s.f.nappe('lampe', G, P, np.full((2, 2, 3), (0, -1., 0)), np.broadcast_to([bl[0] + .01, bl[3] + .01], (2, 2, 2)), lin('#ffc98a') * force, 4, seul=(0, 1))
    def unie(s):   # le verre des lampes lit le petit carre uni de la planche d'images : au hasard, il montrait un morceau d'enseigne
        bl = s.Z['blanc']; a = s.f.m.get('lampe')
        if a: a['u'] = [np.full((len(u), 2), (bl[0] + .01, bl[3] + .01)) for u in a['u']]
    def etagere(s, G, x, y, z, l, p, col='#7a4c2a', ep=.035, seul=(0, 1)): s.f.boite('bois', G, (x, y - ep / 2, z), (l, ep, p), lin(col), .006, 'xXyYZ', 8, seul=seul)
    def image(s, G, zone, x0, y0, x1, y1, z, col='#ffffff', dens=6, seul=None, mat='boutique', u=(0, 1)): a, b, c, d = s.Z[zone]; a, c = a + (c - a) * u[0], a + (c - a) * u[1]; s.f.nappe(mat, G, [[[x0, y0, z], [x1, y0, z]], [[x0, y1, z], [x1, y1, z]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b], [c, b]], [[a, d], [c, d]]], lin(col), dens, seul=seul, mini=(0, 0, 0))
    def porte(s, G, x, y, l, h, col, z=-.2, vitre=.5, vantaux=1, carreaux=(2, 2), poignee=1, mat='boispeint', panneau=True, imposte=0.):   # cadre, panneau en bas, petits carreaux en haut ; vitre : part vitree
        f = s.f; Q = X(G, T(0, 0, z)); lv = l / vantaux; col = lin(col)
        for i in range(vantaux):
            a, e = x - l / 2 + i * lv + .006, x - l / 2 + (i + 1) * lv - .006; m = (a + e) / 2; t = s.var(col, .05); yv = y + h * (1 - vitre) if vitre else y + h; yt = y + h
            f.plan(mat, Q, a, y, e, yt, 0, t * .8, [(a + .1, yv + .08, e - .1, yt - .11)] if vitre else [])
            for p, q, g in (((a + .055, y, 0), (a + .055, yt, 0), .11), ((e - .055, yt, 0), (e - .055, y, 0), .11), ((a, y + .11, 0), (e, y + .11, 0), .22), ((a, yv, 0), (e, yv, 0), .15), ((a, yt - .06, 0), (e, yt - .06, 0), .12)): f.poutre(mat, Q, p, q, g, 0, .035, t, .01, seul=(0, 1))
            if panneau and yv - y > .6: f.boite(mat, Q, (m, (y + .22 + yv - .08) / 2, .012), (lv - .3, yv - y - .42, .03), t * 1.05, .02, seul=(0, 1))
            if vitre:
                for k in range(1, carreaux[0]): u = a + .1 + (lv - .21) * k / carreaux[0]; f.poutre(mat, Q, (u, yv, 0), (u, yt - .1, 0), .026, 0, .028, t, .006, dens=6)
                for k in range(1, carreaux[1]): v = yv + (yt - yv - .1) * k / carreaux[1]; f.poutre(mat, Q, (a + .1, v, 0), (e - .1, v, 0), .026, 0, .027, t, .006, dens=6)
                s.vitre(Q, a + .1, yv + .07, e - .1, yt - .11, .01)
            g = (1 if i == 0 else -1) if vantaux == 2 else poignee; u = (e - .06) if g > 0 else (a + .06); f.tube('laiton', Q, [(u, y + .95, .035), (u, y + .95, .085), (u, y + 1.08, .09), (u, y + 1.08, .035)], .012, '#d8a848', 6, 3, seul=(0,)); f.boite('laiton', Q, (u, y + 1.01, .036), (.045, .2, .006), '#c0943c', .003, 'Z', 6, seul=(0,))
    def toile(s, G, x, l, y, zb, chute, cols, genre='droit', bandes=6, lam=.15, za=.05, feston=True):   # store de toile ; 'corbeille' : capote arrondie
        f = s.f; yb = y - chute
        for b in range(bandes):
            u0, u1 = b / bandes, (b + 1) / bandes; U = np.linspace(u0, u1, 4)
            for bas in (0, 1):
                V = np.linspace(0, 1, 7 if genre == 'corbeille' else 5) if not bas else np.linspace(0, 1, 3)
                def pt(u, v):
                    X_ = x - l / 2 + u * l
                    if bas: return [X_, yb - v * (lam + (.045 * abs(math.sin(u * bandes * math.pi)) if feston else 0)), zb + .012 * math.sin(u * 37)]
                    if genre == 'corbeille': t = v * 1.5708; return [X_, y - chute * (1 - math.cos(t)), za + (zb - za) * math.sin(t)]
                    return [X_, y - chute * v - .05 * math.sin(v * math.pi) * (1 + .5 * math.sin(u * 18.8 + x)), za + (zb - za) * v]
                P = np.array([[pt(u, v) for u in U] for v in V]); N = np.array([[(0, .1, 1.) if bas else (0, math.cos(v * 1.4), math.sin(v * 1.4) + .1) if genre == 'corbeille' else (0, .9, .45) for u in U] for v in V]); f.nappe('toile', G, P, N, np.stack([P[..., 0] * 1.5, (P[..., 2] + P[..., 1]) * 1.5], 2), lin(cols[b % len(cols)]) * (1 if not bas else .95), 8)
        if genre == 'corbeille':
            for g in (-1, 1): co = [(za, y - chute)] + [(za + (zb - za) * math.sin(t), y - chute * (1 - math.cos(t))) for t in np.linspace(0, 1.5708, 7)]; Q = X(G, T(x + g * l / 2, 0, 0), RY(-math.pi / 2)) ; f.facette('toile', Q, co, 0, lin(cols[0]) * .9, 8)
        else:
            for g in (-1, 1): X_ = x + g * (l / 2 - .04); f.tube('fer', G, [(X_, yb - .02, zb - .02), (X_, yb - .1, zb * .5), (X_, yb - .3, .04)], .011, FER, 5, 3, seul=(0,))
        f.tube('fer', G, [(x - l / 2, yb, zb), (x + l / 2, yb, zb)], .014, FER, 5, 3)
    def solives(s, G, y, av, n=9, col=None, larg=.16, prof=.36):   # bouts de poutres sous une avancee, et son dessous
        c = s.bois if col is None else lin(col); l = s.w
        for j in range(n): s.f.boite('bois', G, (-l / 2 + .25 + j * (l - .5) / (n - 1), y - .085, av - .03), (larg, .19, prof), c * (.8 + .4 * s.r()), .025, 'xXyZ', seul=(0, 1))
        s.f.nappe('bois', G, [[[-l / 2, y, av - .17], [l / 2, y, av - .17]], [[-l / 2, y, av + .06], [l / 2, y, av + .06]]], np.full((2, 2, 3), (0, -1., 0)), [[[0, 0], [l, 0]], [[0, .25], [l, .25]]], c * .8, seul=(0, 1))
    def enseigne(s, style='volutes', cadre=FER, avance=None):
        f, q, Z = s.f, s.ens, s.Z; u, y, l, hh = q['u'], q['y'], q['l'], q['h']; D = s.d / 2; col_ = s.b['modele'].startswith('colombages') or s.b['modele'] == 'tourelle'; av = .2 if col_ else 0.; zc = D + .35 + av + l / 2; Q = X(s.F, T(u, y, zc)); n = 'e_' + s.b['id']; a, b_, c_, d_ = Z[n]; bo = np.array(Z['formes'][n]); co = (bo - .5) * [l, hh]; nu = s.avance if hasattr(s, 'avance') else 0.
        for g in (1, -1): f.facette('boutique', X(Q, RY(g * math.pi / 2)), co, .03, '#ffffff', 16, tol=(0, 0, .2), uv=lambda p, g=g: np.stack([a + (p[:, 0] / l + .5) * (c_ - a), b_ + (p[:, 1] / hh + .5) * (d_ - b_)], 1))
        R_ = X(Q, RY(math.pi / 2)); f.tranche('fer', R_, co * 1.015, -.045, .045, cadre, 8, ferme=True, tol=(0, .02, .2), sens=1 if ((bo[:, 0] * np.roll(bo[:, 1], -1) - np.roll(bo[:, 0], -1) * bo[:, 1]).sum() > 0) else -1, seul=(0, 1)); m = len(co); an = norme(np.roll(co, -1, 0) - np.roll(co, 1, 0)); no = np.stack([an[:, 1], -an[:, 0]], 1); no *= np.sign((no * co).sum(1))[:, None]; e_ = np.r_[co, co[:1]] * 1.015; i_ = e_ - np.r_[no, no[:1]] * .045
        for g in (1, -1): f.nappe('fer', X(Q, RY(g * math.pi / 2)), [np.c_[e_ * [g, 1], np.full(m + 1, .045)], np.c_[i_ * [g, 1], np.full(m + 1, .04)]], np.full((2, m + 1, 3), (0, 0, 1.)), [np.stack([np.arange(m + 1) * .1, np.full(m + 1, v)], 1) for v in (0, .05)], cadre, 6, seul=(0, 1))
        yb = hh / 2 + .15; z1 = l / 2 + .1; zm = D + nu - zc + .02; f.tube('fer', Q, [(0, yb, zm), (0, yb, z1)], .022, FER, 6, 5); f.boite('fer', Q, (0, yb + .3, zm - .01), (.09, .95, .03), FER, .006, seul=(0, 1))
        for zz in (-l * .36, l * .36): f.tube('fer', Q, [(0, yb, zz), (0, hh / 2 - .06, zz)], .01, FER, 5, 3)
        V = lambda z_, y_, R__, sg, tours=1.6: f.tube('fer', Q, [(0, y_ + R__ * (1 - t / (tours * 6.283) * .82) * math.sin(t * sg + 1.57), z_ + R__ * (1 - t / (tours * 6.283) * .82) * math.cos(t * sg + 1.57)) for t in np.linspace(0, tours * 6.283, 22)], .009, FER, 4, 4, seul=(0,)); B = lambda pts, r=.014: f.tube('fer', Q, pts, r, FER, 6, 5, seul=(0, 1))
        if style == 'volutes': B([(0, yb + .7, zm), (0, yb + .24, zm * .5), (0, yb + .02, 0)]); V(zm + .28, yb + .2, .19, 1); V(z1 - .03, yb + .11, .1, -1)
        if style == 'droit': B([(0, yb + .7, zm), (0, yb + .02, z1 - .1)], .016); B([(0, yb + .02, zm + .45), (0, yb + .45, zm + .02)], .01); V(z1 + .0, yb + .06, .06, 1, 1.1)
        if style == 'cygne': B([(0, yb + .3, zm), (0, yb + .62, zm + .25), (0, yb + .36, zm + .6), (0, yb + .1, zm + .9), (0, yb + .02, zm + 1.1)], .016); V(zm + .2, yb + .16, .13, -1); V(z1 - .02, yb + .09, .08, 1)
        if style in ('coq', 'violon'):   # silhouette de tole posee sur la potence
            B([(0, yb + .7, zm), (0, yb + .02, z1 - .1)], .013); zo = Z[style]; e = .5 if style == 'coq' else .6; la = e * .94 if style == 'coq' else e * .435; cy = yb + e / 2 + .02; cz = zm + .32 if style == 'coq' else zm + .3
            for g in (1, -1): f.nappe('boutique', X(Q, T(0, 0, cz), RY(g * math.pi / 2)), [[[-la / 2, cy - e / 2, .006], [la / 2, cy - e / 2, .006]], [[-la / 2, cy + e / 2, .006], [la / 2, cy + e / 2, .006]]], np.full((2, 2, 3), (0, 0, 1.)), [[[zo[0], zo[1]], [zo[2], zo[1]]], [[zo[0], zo[3]], [zo[2], zo[3]]]] if g > 0 else [[[zo[2], zo[1]], [zo[0], zo[1]]], [[zo[2], zo[3]], [zo[0], zo[3]]]], lin('#2f8a58') if style == 'coq' else lin('#ffffff'), 12)
        if style == 'potence': f.poutre('bois', Q, (0, yb + .03, zm), (0, yb + .03, z1), .09, -.05, .05, s.bois, .01, ferme=True, haut=(1, 0, 0)); f.poutre('bois', Q, (0, yb + .62, zm + .02), (0, yb + .06, zm + .62), .07, -.04, .04, s.bois, .01, ferme=True, haut=(1, 0, 0))
    # ------------------------------------------------------------ murs, colombages, flancs
    def P(s, G, a, b, l=.17, e=.0, n=2, bt=False, seul=None, col=None, z0=-.05, mat='bois', bis=.022, tordu=.006): s.f.poutre(mat, G, (*a, 0), (*b, 0), l, z0, .055 + e, (s.bois if col is None else lin(col)) * (.82 + .36 * s.r()), bis, tordu, n, bouts=(bt, bt), seul=seul)
    def bout(s, G, x, y, l, z, sg):   # ferme, cote rue, le bout de la derniere poutre posee, sinon le mur clair se voit dans son creux ; garde la carte de lumiere de la poutre
        ca = len(s.f.cartes) - 1; q = s.f.cartes[ca]; v = sg * .001; pr = [(.0, l / 2), (z - .022, l / 2), (z, l / 2 - .022)]   # meme coupe que la poutre, chanfrein compris
        s.f.nappe('bois', G, [[[x + v, y + g * a, z_] for z_, a in pr] for g in (-1, 1)], np.full((2, 3, 3), (sg * 1., 0, 0)), [[[z_, l / 2 + g * a] for z_, a in pr] for g in (-1, 1)], s.bois * .8, carte=ca, L=[[[.5 if sg < 0 else q.w - .5, q.h / 2]] * 3] * 2, seul=(0,), lod=(([0, 1], [0, 1, 2], None), None, None), mini=(0, 0, 0))
    def flancs(s, mat, col, colombage=False, fen=(), av=.16, bas='pierre', cbas=None, lw=.8, wh=1.3, genre=None, k0=0, dens=None, cadre=None, trait=None, bfen=(), entoure=None):
        """les deux murs de cote et la cour. fen : (face, etage, place) des fenetres des cotes ; genre(G, x, ya, lw, wh, face, etage) ajoute ce que la maison veut autour"""
        f, d, w, h, y0 = s.f, s.d, s.w, s.h, s.y0; cb = lin(PI) * .75 if cbas is None else lin(cbas)
        for i in (1, 3):
            G = s.face(i); xb = [(-d / 2 + (q + .5) * d / 3) for (j, q) in bfen if j == i]; f.plan(bas, G, -d / 2, 0, d / 2, y0, 0, cb, [(x - .5, 1.0, x + .5, 2.3) for x in xb], duv=(i, 0), pas=99, dens=dens); [s.grille(G, x, 1.0, 1.0, 1.3, bas, cb, lin(PI) if entoure is None else entoure) for x in xb]; f.coulure(G, -d / 2, d / 2, y0 - .05, .9, .5)
            for k in range(s.n):
                a = av * (k + 1); ga, dr = (-d / 2 - a, d / 2) if i == 1 else (-d / 2, d / 2 + a); y = y0 + k * h; x_ = [(-d / 2 + (q + .5) * d / 3) for (j, kk, q) in fen if (j, kk) == (i, k)]; f.plan(mat, G, ga, y, dr, y + h, 0, col, [(x - lw / 2, y + h * .3, x + lw / 2, y + h * .3 + wh) for x in x_], duv=(i * 3.7, k * 1.3), pas=99, dens=dens)
                for x in x_:
                    s.baie(G, x, y + h * .3, lw, wh, mat, lin(col) * .92, cadre=cadre, prof=.14, loin=False, rideau='voile' if s.r() < .7 else 'brise', allume=(i, k) == (3, 1)); genre and genre(G, x, y + h * .3, lw, wh, i, k)
                f.coulure(G, ga, dr, y + h - .1, .8, .5)
                if colombage:
                    [(s.P(G, (ga, v), (dr, v), l_, e_, 3), s.bout(G, ga if i == 1 else dr, v, l_, .055 + e_, -1 if i == 1 else 1)) for v, l_, e_ in ((y + .1, .23, .02), (y + h - .1, .21, .015))]; po = [ga + .1, *[-d / 2 + j * d / 4 for j in range(1, 4)], dr - .1]; po = [p for p in po if all(abs(p - x) > lw / 2 + .1 for x in x_)]; [s.P(G, (x, y + .2), (x, y + h - .2), .18, .005) for x in po]
                    a_, b_ = (ga + .2, ga + d / 4 - .1) if i == 1 else (dr - .2, dr - d / 4 + .1); s.P(G, (a_, y + .22), (b_, y + h - .22), .13, -.012)
                elif trait is not None: f.poutre('pierre', G, (ga, y + .08, 0), (dr, y + .08, 0), .16, -.02, .05, trait, .025)
        G = s.face(2); f.plan(bas, G, -w / 2, 0, w / 2, y0, 0, cb, [(-.55, .1, .55, 2.25)], pas=99); f.plan('boispeint', G, -.55, .1, .55, 2.25, -.1, s.bois * .8); f.creux(bas, G, -.55, .1, .55, 2.25, 0, .12, cb); B = w / s.t; xs = [-w / 2 + (j + .5) * B for j in range(s.t)]; l2 = min(.9, B * .4)
        for k in range(s.n):
            y = y0 + k * h; f.plan(mat, G, -w / 2, y, w / 2, y + h, 0, col, [(x - l2 / 2, y + h * .3, x + l2 / 2, y + h * .3 + wh) for x in xs], duv=(5, k)); [s.baie(G, x, y + h * .3, l2, wh, mat, lin(col) * .92, cadre=cadre, prof=.12, loin=False, allume=(k, j) == (1, 1)) for j, x in enumerate(xs)]; f.coulure(G, -w / 2, w / 2, y + h - .1, .8, .5)
            if colombage: s.P(G, (-w / 2, y + .1), (w / 2, y + .1), .23, .02, 1); [s.P(G, (x, y + .2), (x, y + h - .1), .18, .005, 1) for x in np.linspace(-w / 2 + .1, w / 2 - .1, s.t + 1)]
        s.socle(faces=(1, 2, 3))
    def grille(s, G, x, ya, lw, wh, mat, col, ent):   # fenetre basse d'un cote, entouree de pierre, barreaux de fer
        s.baie(G, x, ya, lw, wh, mat, lin(col) * .9, prof=.16, carreaux=(1, 2), rideau=None); [s.f.tube('fer', G, [(x + (q - 1.5) * lw / 4, ya + .02, -.05), (x + (q - 1.5) * lw / 4, ya + wh - .02, -.05)], .011, FER, 5, 4, seul=(0, 1)) for q in range(4)]; s.entour(G, x, ya, lw, wh, ent)
    def entour(s, G, x, ya, lw, wh, col, l=.14, ep=.045, appui=True, mat='pierre', chapeau=0., seul=(0, 1)):   # encadrement de pierre autour d'une baie
        f = s.f; e = lw / 2 + l / 2; P = lambda a, b, l_=l, e_=ep, **k: f.poutre(mat, G, (*a, 0), (*b, 0), l_, -.02, e_, lin(col) * s.alea.uniform(.92, 1.06), .016, **k)
        [P((x + g * e, ya), (x + g * e, ya + wh), seul=seul) for g in (-1, 1)]; P((x - e - l / 2, ya + wh + l / 2), (x + e + l / 2, ya + wh + l / 2), l * 1.1, bouts=(True, True), seul=(0, 1))
        if chapeau: P((x - e - l / 2 - .06, ya + wh + l * 1.1 + .05), (x + e + l / 2 + .06, ya + wh + l * 1.1 + .05), .1, ep + chapeau, bouts=(True, True), seul=(0, 1))
        if appui: f.boite(mat, G, (x, ya - .055, .04 if ya > 1.7 else 0.), (lw + .34, .11, .16 if ya > 1.7 else .14), lin(col) * 1.04, .02, 'xXyYZ', seul=(0, 1) if seul == (0, 1) else {'x': (0,), 'X': (0,), 'y': (0,), 'Y': (0, 1), 'Z': (0, 1)})
    def versant(s, g, y, z, a):   # repere d'un versant dont le bas donne sur la rue (g = 1) ou sur la cour (-1)
        B = np.eye(4); B[:3, 0], B[:3, 1], B[:3, 2] = (0, -math.sin(a), g * math.cos(a)), (0, math.cos(a), g * math.sin(a)), (-g, 0, 0); return X(s.F, T(0, y, z), B)
    def toit_rue(s, tu, mat, col, av, modele='rang', deb=.2, bas=.27, col_bois=None, rel=.25):
        """toit parallele a la rue, pied adouci (coyau) du cote de la rue ; rend la hauteur du versant selon z"""
        f, H, e, w, d = s.f, s.H, s.e, s.w, s.d; f.niv = s.n0; hz = d / 2; a = math.atan2(e, hz); zc = hz - .62; yc = H + e * (1 - zc / hz); za, zb = -w / 2 - deb, w / 2 + deb; ze, ye = hz + av + bas, H + .04; b = math.atan2(yc - ye, ze - zc); up = .02
        s.pan(s.versant(1, H + e + up, 0, a), math.hypot(zc, e * zc / hz) + .06, za, zb, tu, modele, vague=False, bout=0, rel=rel); M = s.versant(1, yc + up, zc, b); L = math.hypot(ze - zc, yc - ye); s.pan(M, L, za, zb, tu, modele, creux=0, rel=rel); s.dessous(M, L, za, zb, .5, 13, col_bois); s.gouttiere(X(s.F, RY(-math.pi / 2)), ze + .06, ye - .02, -zb, -za)
        f.niv = min(2, s.n0 + 1); L2 = math.hypot(hz, e) + .3; M = s.versant(-1, H + e + up, 0, a); ca, lu, _ = s.pan(M, L2, za, zb, tu, modele, rel=rel * 1.45)
        f.nappe('bois', M, [[[u, y, za], [u, y, zb]] for u, y in ((L2 - .45, 0), (L2 + .018, .045))], np.full((2, 2, 3), (0, -1., 0)), [[[za, u], [zb, u]] for u in (0, .47)], s.bois * .3, carte=ca, L=[[lu(min(u, L2), za), lu(min(u, L2), zb)] for u in (L2 - .45, L2 + .02)], mini=(0, 0, 0)); f.niv = s.n0;   # dessous du debord arriere, sur la meme carte de lumiere
        s.faitage(s.F, (za, H + e + up + .03, 0), (zb, H + e + up + .03, 0), tu)
        for i, g in ((1, -1), (3, 1)):   # pignons des cotes
            G = s.G[i]; pt = [(-g * hz, H), (0, H + e - .06), (g * zc, yc - .06), (g * (hz + av), H)]; f.facette(mat, G, pt, 0, col, duv=(i, 0)); [s.P(X(G, T(0, 0, deb - .07)), p, q, .2, -.03, 1, col=col_bois) for p, q in ((pt[0], pt[1]), (pt[1], pt[2]), (pt[2], (g * ze, ye)))]
        return lambda z: H + e * (1 - z / hz)
    def lucarne(s, x, pente, style, tu, mat, col, cadre=None, bois=None, modele='rang', carreaux=(2, 2), fleurs=None):
        f, e, d, H = s.f, s.e, s.d, s.H; zf = .27 * d + .5; yt = H + .3 * e + 1.3; yb = pente(zf); Q = X(s.F, T(x, 0, 0)); G = X(Q, T(0, 0, zf)); lw = .84; ya = yb + .2; y1 = yt - .1 if style != 'rond' else yt + .12; dos = lambda y: (1 - (y - H) / e) * d / 2; co = s.cr if cadre is None else lin(cadre); bo = s.bois if bois is None else lin(bois); f.niv = s.n0
        f.plan(mat, G, -.75, yb - .12, .75, yt, 0, col, [(-lw / 2, ya, lw / 2, min(y1, yt))]); s.baie(G, 0, ya, lw, min(y1, yt) - ya, mat, lin(col) * .9, cadre=co, prof=.1, carreaux=carreaux, rideau='voile')
        for g in (-1, 1): R_ = X(Q, T(g * .75, 0, 0), RY(g * math.pi / 2)); f.facette(mat, R_, [(-g * zf, yb - .1), (-g * zf, yt), (-g * dos(yt), yt)], 0, lin(col) * .95, tol=(0, 0, 0))
        [s.P(G, (g * .66, yb - .05), (g * .66, yt), .18, -.01, 1, col=bo) for g in (-1, 1)]; s.P(G, (-.85, yt - .02), (.85, yt - .02), .17, .02, 1, True, col=bo); s.P(G, (-.6, ya - .05), (.6, ya - .05), .1, .05, 1, col=bo)
        if style == 'pignon':
            hr = .82; yr = yt + hr; a = math.atan2(hr, .75); L = math.hypot(hr, .75) + .2; f.facette(mat, G, [(-.75, yt), (.75, yt), (0, yr)], 0, col); zb = dos(yr) - .1
            for g in (1, -1): M = X(Q, T(0, yr + .03, 0), RY(0 if g > 0 else math.pi), RZ(-a)); za, zc = (zb, zf + .16) if g > 0 else (-zf - .16, -zb); s.pan(M, L, za, zc, tu, modele, creux=0, rel=.38, bout=0); f.poutre('bois', M, (0, -.01, zc - .02 if g > 0 else za + .02), (L, -.01, zc - .02 if g > 0 else za + .02), .05, -.1, .06, bo, .01, haut=(0, 1, 0), ferme=True, seul=(0, 1))
            s.faitage(Q, (0, yr + .05, zb), (0, yr + .05, zf + .17), tu, 0, .8, loin=False)
        else:   # fronton rond, couvert de zinc
            a = arc(-.86, .86, yt, .84, 7); f.facette(mat, G, a, 0, col); zb = dos(yt + .84) - .15; f.tranche('zinc', Q, a * [1.03, 1] + [0, .03], dos(yt) - .1, zf + .16, lin(ZINC) * .9, sens=-1, tol=(0, .02, .08)); s.claveaux(G, 'boispeint', -.86, .86, yt, .84, .13, .09, 1, co, joint=1, ouv=.0); f.tour_('boispeint', X(G, T(0, yt + .42, 0), RX(math.pi / 2)), [(.26, 0), (.25, .05), (.18, .05), (.17, .01)], co, 14, 8, seul=(0, 1)); disque_b(f, s.Z['uni'], X(G, T(0, yt + .42, .012)), .18, lin('#243038'), 12, mat='boutique', seul=(0, 1))
        if fleurs is not None: s.bac(G, 0, ya + .0, .17, .8, fleurs, 'bois')
    def chaine(s, G, x, g, ya, yb, col, z=0., l=(.42, .26), pas=.34, mat='pierre', seul=(0,)):   # pierres d'angle, une longue, une courte
        n = max(2, round((yb - ya) / pas)); p = (yb - ya) / n
        for q in range(n): t = l[q % 2]; s.f.boite(mat, G, (x - g * t / 2, ya + (q + .5) * p, z + .01), (t, p - .014, .07), lin(col) * s.alea.uniform(.86, 1.1), .014, 'xXZ', seul=seul if q % 2 == 0 else (0,))
    def devanture(s, G, x0, x1, y1, col, baies, allege=.55, z=.05, fronton=.42, carreaux=(3, 2), prof=.22, rel=.06, haut=None):
        """boiserie de boutique : panneaux en bas, montants, vitres, bandeau. baies : (x0, x1, 'vitre' ou 'porte')"""
        f = s.f; col = lin(col); m = lambda v=1.: s.var(col, .05) * v; Q = X(G, T(0, 0, -prof)); yv = y1 - fronton; f.niv = s.n0; mat = 'boispeint'
        f.poutre(mat, G, (x0 - .06, y1 - fronton / 2, 0), (x1 + .06, y1 - fronton / 2, 0), fronton, -.02, rel, m(), .015, bouts=(True, True)); f.poutre(mat, G, (x0 - .1, y1 + .02, 0), (x1 + .1, y1 + .02, 0), .09, -.02, rel + .06, m(1.1), .02, bouts=(True, True)); f.poutre(mat, G, (x0 - .06, yv + .02, 0), (x1 + .06, yv + .02, 0), .06, -.02, rel + .025, m(1.15), .012, seul=(0, 1))
        bords = [x0] + [v for a, b, _ in baies for v in (a, b)] + [x1]
        for a, b in zip(bords[::2], bords[1::2]):   # montants
            if b - a > .02: f.poutre(mat, G, ((a + b) / 2, .1, 0), ((a + b) / 2, yv, 0), b - a, -.02, rel, m(), .012); f.boite(mat, G, ((a + b) / 2, (yv + .75) / 2 + .3, rel), (max(.04, b - a - .1), yv - 1.0, .03), m(1.12), .012, 'xXyYZ', seul=(0,)) if b - a > .16 else None
        for a, b, g in baies:
            f.creux(mat, G, a, .1, b, yv, rel - .02, prof + rel, col * .8)
            if g == 'porte': continue
            f.plan(mat, Q, a, .1, b, .1 + allege, .1, m(.9)); n = max(1, round((b - a) / .7)); [f.boite(mat, Q, (a + (k + .5) * (b - a) / n, .1 + allege / 2, .1), ((b - a) / n - .14, allege - .2, .04), m(1.1), .02, 'xXyYZ', seul=(0, 1)) for k in range(n)]; f.boite(mat, Q, ((a + b) / 2, .1 + allege, .1), (b - a, .06, .24), m(1.15), .012, 'yYZ')
            P = lambda p, q, l, e_=.06, **k: f.poutre(mat, Q, (*p, 0), (*q, 0), l, 0, e_, m(), .01, **k); yb = .1 + allege + .03; nx, ny = carreaux
            for u in (a + .03, b - .03): P((u, yb), (u, yv), .06)
            P((a, yv - .03), (b, yv - .03), .06); P((a, yb + .02), (b, yb + .02), .05); yi = yv - (yv - yb) * (.24 if haut is None else haut)
            if ny > 0: P((a, yi), (b, yi), .05)
            [P((a + (b - a) * k / nx, yb), (a + (b - a) * k / nx, yv), .035, .05) for k in range(1, nx)]; [P((a, yb + (yi - yb) * k / ny), (b, yb + (yi - yb) * k / ny), .03, .045, dens=6) for k in range(1, ny)]
            s.vitre(Q, a + .05, yb, b - .05, yv - .05, .015)
    def marche(s, G, x, l, col='#c9b48c'): s.f.boite('pierre', G, (x, .06, .17), (l, .14, .64), lin(col), .03, 'xXYZ')
    def mur_bas(s, G, trous, col, mat='pierre', prof=.24, bande=True, socle=.68):   # rez-de-chaussee sur la rue, perce
        f, w, y0 = s.f, s.w, s.y0; f.niv = s.n0; f.plan(mat, G, -w / 2, 0, w / 2, y0, 0, col, trous, duv=(.4, .1)); [f.creux(mat, G, *t, 0, prof, lin(col) * .92) for t in trous]; f.coulure(G, -w / 2, w / 2, y0 - .15, .9, .7)
        if bande: f.poutre('pierre', G, (-w / 2 - .04, y0 - .12, 0), (w / 2 + .04, y0 - .12, 0), .2, -.02, .06, lin(col) * 1.08, .03, bouts=(True, True))
        if socle:
            b = [-w / 2 - .04] + [v for t in sorted(trous) if t[1] < .3 for v in (t[0], t[2])] + [w / 2 + .04]; [f.poutre('pierre', G, (p, socle / 2, 0), (q, socle / 2, 0), socle, -.02, .04, lin(col) * .82, .025, bouts=(True, True)) for p, q in zip(b[::2], b[1::2]) if q - p > .05]
