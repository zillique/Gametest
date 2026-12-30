"""Exemplaires communs a toute la ville : dessines une fois (3 niveaux de detail), poses partout avec leur place, leur taille, leur teinte et leur lumiere.
Le nom de matiere suivi de * prend la teinte de l'exemplaire."""
import math, numpy as np
from forge import *
I4 = np.eye(4); FER = '#4a423c'; ECH = lambda x, y, z: np.diag([x, y, z, 1.])
VL, VH = .42, 1.4   # taille d'origine du volet
def oriente(n, t): n = norme(np.array(n, float)); u = norme(np.cross(n, [.3, .9, .2])); v = np.cross(n, u); return u * math.cos(t) + v * math.sin(t), -u * math.sin(t) + v * math.cos(t)
def volet(cote):
    def fab(f):
        q = np.random.default_rng(11 + cote); l, hh, s = VL, VH, cote; g = -s * l / 2; np_ = 4; e = l / np_; W = np.ones(3); xs, zs, ns, co = [], [], [], []
        for i in range(np_):   # planches : face plate, aretes cassees, rainure entre deux
            a = -l / 2 + i * e; t = .86 + .2 * q.random()
            for x, z, n in ((a, .016, 0.), (a + .007, .035, -.35), (a + e - .007, .035, .35)): xs.append(x); zs.append(z); ns.append(n); co.append(t * (.55 if n == 0 else 1))
        xs.append(l / 2); zs.append(.016); ns.append(0.); co.append(.6); P = np.array([[[x, y, z] for x, z in zip(xs, zs)] for y in (-hh / 2, hh / 2)]); N = np.array([[[n, 0, 1] for n in ns]] * 2)
        f.nappe('boispeint*', I4, P, N, [[[y, x + 3] for x in xs] for y in (0, hh)], np.array([[W * c for c in co]] * 2), 16, lod=(([0, 1], list(range(13)), None), ([0, 1], [1, 11], (0, 0, 1)), ([0, 1], [1, 11], (0, 0, 1))))
        f.boite('boispeint*', I4, (0, 0, .016), (l, hh, .034), W * .9, .003, 'xXyYz', 12, seul={'x': (0, 1), 'X': (0, 1), 'y': (0,), 'Y': (0,), 'z': (0, 1)}, mini=(0, .02, .1))   # la tranche du volet reste au niveau moyen
        for k in (-1, 1): f.boite('boispeint*', I4, (0, k * hh * .33, .047), (l - .03, .085, .026), W * .95, .003, 'xXyYZ', 16, seul=(0, 1))
        f.poutre('boispeint*', I4, (-s * l * .4, -hh * .27, 0), (s * l * .4, hh * .27, 0), .075, .03, .056, W * .92, .006, seul=(0, 1))
        for k in (-1, 1):   # penture forgee : bande qui s'amincit, bout en pique, clous, noeud sur le gond
            y = k * hh * .33; fe = lin(FER) * q.uniform(.85, 1.25)
            f.poutre('fer', I4, (g - s * .012, y, 0), (g + s * l * .42, y, 0), .042, .055, .073, fe, .004, dens=10); f.poutre('fer', I4, (g + s * l * .42, y, 0), (g + s * l * .72, y, 0), .028, .055, .071, fe, .004, dens=10); f.boite('fer', X(T(g + s * l * .745, y, .062), RZ(math.pi / 4)), (0, 0, 0), (.036, .036, .018), fe, .003, 'xXyYZ', 10, seul=(0,))
            for m in (.1, .3, .52): f.tour_('fer', X(T(g + s * l * m, y, .072), RX(math.pi / 2)), [(.0095, 0), (0, .0078)], fe * 1.4, 5, 10, seul=(0,))
            f.tube('fer', I4, [(g - s * .012, y - .05, .058), (g - s * .012, y + .05, .058)], .0145, fe, 6, 10, seul=(0,)); f.tour_('fer', T(g - s * .012, y, .058), [(.0145, .05), (0, .06)], fe, 6, 10, seul=(0,))
    return fab
def rang(moyen=(0, 2, 4, 6, 8, 10, 12)):   # un rang de tuiles, long et large de 1, cambre par la page ; sa lumiere vient de la carte du toit
  def fab(f):
    n = 12; u = np.linspace(0, 1, n + 1); W = np.ones(3); b = np.array([[[x, y, z] for x in u] for y, z in ((.052, 0), (.098, 1))]); L = [[[x, z] for x in u] for z in (0, 1)]; UV = [[[x, -z * .262] for x in u] for z in (0, 1)]; lo = ((None if moyen is None else ([0, 1], list(range(n + 1)), None)), ([0, 1], list(moyen or (0, 6, 12)), None), None); lo = (lo[1], ([0, 1], [0, 12], None), None) if moyen is None else lo
    f.nappe('tuiles*', I4, b, np.full(b.shape, (0, 1., -.034)), UV, W, carte=0, L=L, lod=lo, mini=(0, 0, 0), seul=(0, 1)); r = np.array([b[1], b[1] - [0, .105, 0]]); f.nappe('tuiles*', I4, r, np.full(r.shape, (0, .25, .26)), [UV[1], [[x, v - .045] for x, v in UV[1]]], W * .55, carte=0, L=[L[1]] * 2, lod=lo if moyen is None else (lo[0], ([0, 1], [0, 4, 8, 12], None), None), mini=(0, 0, 0), seul=(0, 1))
  return fab
def faitiere(f):   # tuile demi-ronde, longue de 1 selon z
    q = np.linspace(-.5, math.pi + .5, 7); P = [[[-R_ * math.cos(v), R_ * math.sin(v) * .8, z] for v in q] for z, R_ in ((0, .14), (1, .155))]; lo = (([0, 1], list(range(7)), None), ([0, 1], [0, 3, 6], None), ([0, 1], [0, 3, 6], None)); f.nappe('terre*', I4, P, [[[-math.cos(v), math.sin(v), 0] for v in q]] * 2, [[[z * .36, v * .13] for v in q] for z in (0, 1)], np.ones(3), 10, lod=lo, mini=(0, 0, 0), seul=(0, 1)); f.nappe('terre*', I4, [P[1], [[p[0] * .85, p[1] - .02, p[2]] for p in P[1]]], np.full((2, 7, 3), (0, 0, 1.)), [[[0, v * .1] for v in q]] * 2, np.ones(3) * .6, 8, seul=(0,))
def geranium(Z, graine):   # 60 cm de geranium : grappes de feuilles, feuilles seules, tetes de fleurs
    def fab(f):
        q = np.random.default_rng(graine); a = f.ancre(I4, -.36, -.36, .36, .42, .1, 10); feu = [Z[f'feuille{i}'] for i in range(4)]; fl = [Z[f'fleur{i}'] for i in range(4)]; gr = [Z['grappe0'], Z['grappe1']]; om = [Z['ombelle0'], Z['ombelle1']]
        for i in range(28):   # masse du feuillage, un peu plus sombre au fond ; les dernieres grappes retombent devant le bac
            ha = q.random(); C = np.array([(i % 9 + .5 + q.normal(0, .3)) / 9 * .6 - .3, .02 + ha * .13, -.07 + .19 * q.random()]); n = np.array([q.normal(0, .4), .5 + .4 * ha, .75]); e = q.uniform(.05, .08)
            if i > 23: C = np.array([(i - 25.5) * .15 + q.normal(0, .02), -.07 - .05 * q.random(), .13]); n = np.array([q.normal(0, .3), .35, 1.]); ha = .8
            a1, a2 = oriente(n, q.random() * 6.28); f.carton('divers', I4, C, a1 * e, a2 * e, gr[i % 2], np.ones(3) * (.72 + .28 * ha) * q.uniform(.9, 1.1), a, nor=norme(n) * .5, moyen=(1, 1.2) if i % 7 else (10 ** 9, 1.))
        for i in range(42):
            pend = i % 2 == 0; ha = q.random() ** .7; C = np.array([(q.random() - .5) * .62, .03 + ha * .19, -.06 + .2 * q.random()]) if not pend else np.array([(q.random() - .5) * .6, .02 - .29 * q.random() ** 1.3, .125 + .035 * q.random()]); n = np.array([q.normal(0, .5), .55 + .4 * ha, .7 + q.normal(0, .35)]) if not pend else np.array([q.normal(0, .4), .3, 1.]); e = q.uniform(.027, .05); a1, a2 = oriente(n, q.random() * 6.28 if not pend else 3.1 + q.normal(0, .5)); f.carton('divers', I4, C, a1 * e, a2 * e, feu[q.choice(4, p=[.36, .36, .22, .06])], np.ones(3) * (.7 + .3 * ha if not pend else .95) * q.uniform(.85, 1.15), a, nor=norme(n) * .5, moyen=(10 ** 9, 1.))
        for i in range(9):
            x = (i + .5 + q.normal(0, .28)) / 9 * .6 - .3; pend = i % 5 == 4; C = np.array([x, .16 + .13 * q.random(), .02 + .1 * q.random()]) if not pend else np.array([x, -.03, .15]); R_ = q.uniform(.036, .058); t = np.ones(3) * q.uniform(.85, 1.1); f.tube('toile', I4, [(x + q.normal(0, .02), 0, .02), C - [0, R_ * .3, 0]], .0028, '#5a7a34', 3, 2)
            for j, n in enumerate(((q.normal(0, .3), .35, 1.), (.9, .5, .35), (-.9, .45, .4))): n = norme(np.array(n)); a1, a2 = oriente(n, q.random() * 6.28); f.carton('divers*', I4, C + n * R_ * .35, a1 * R_, a2 * R_, om[(i + j) % 2], t * (1 if j == 0 else .86), a, nor=n * .6, moyen=(1, 1.08) if j < 2 else (10 ** 9, 1.))
            for j in range(5): n = norme(np.array([q.normal(), abs(q.normal()) * .8, q.normal() * .6 + .6])); e = q.uniform(.012, .018); a1, a2 = oriente(n, q.random() * 6.28); f.carton('divers*', I4, C + n * R_ * 1.02, a1 * e, a2 * e, fl[q.integers(4)], t * q.uniform(.9, 1.15), a, nor=n * .6, moyen=(10 ** 9, 1.))
    return fab
def pain(pa, long_, larg, haut, n1, n2, g, dens):   # bosse irreguliere, croute dessinee en long
    def fab(f):
        s = np.linspace(.02, math.pi - .02, n1); a_ = np.linspace(-1, 1, n2); a_ = math.pi / 2 + (math.pi / 2 + .45) * np.sign(a_) * abs(a_) ** (1.25 if n2 < 7 else 1); R_ = np.sin(s) ** .5 * (1 + .05 * np.sin(s * 5 + g)); co = .02 * np.sin(s * 2 + g * 2) * (long_ / .3)
        P = np.array([[[larg / 2 * R_[i] * math.cos(t) + co[i], haut * (.32 + .68 * math.sin(t)) * R_[i] ** .8 * (1 + .05 * math.sin(t * 5 + s[i] * 4 + g)), -long_ / 2 * math.cos(s[i])] for t in a_] for i in range(n1)]); N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N[..., 1] += 1e-9; N *= np.sign((N * (P - [0, haut * .35, 0])).sum(2, keepdims=True) + 1e-12)
        k = lambda n, m: sorted({round(v) for v in np.linspace(0, n - 1, m)}); f.nappe('pain*', I4, P, N, [[[pa[0] + (pa[2] - pa[0]) * j / (n2 - 1), pa[1] + (pa[3] - pa[1]) * i / (n1 - 1)] for j in range(n2)] for i in range(n1)], np.ones(3), dens, lod=((list(range(n1)), list(range(n2)), None), ([1, n1 - 2], k(n2, 3) if n1 > 6 else [0, n2 - 1], None), None), mini=(0, 0, 9))
    return fab
# lettres dessinees d'un trait, comme un tube de neon plie : cadre de 0 a 1 en hauteur, environ 0,62 de large
_a = lambda cx, cy, rx, ry, a, b, n=6: [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
LETTRES = {'S': [_a(.31, .74, .26, .24, 25, 270, 7) + _a(.31, .26, .28, .24, 90, -155, 7)[1:]], 'U': [[(.05, 1), (.05, .28)] + _a(.31, .27, .26, .26, 180, 360, 6) + [(.57, 1)]], 'P': [[(.06, 0), (.06, 1), (.32, 1)] + _a(.34, .74, .24, .26, 90, -90, 6) + [(.06, .48)]], 'E': [[(.56, 1), (.06, 1), (.06, 0), (.56, 0)], [(.06, .52), (.48, .52)]], 'R': [[(.06, 0), (.06, 1), (.32, 1)] + _a(.34, .75, .24, .25, 90, -90, 6) + [(.06, .5)], [(.32, .5), (.6, 0)]], 'T': [[(0, 1), (.62, 1)], [(.31, 1), (.31, 0)]], 'L': [[(.08, 1), (.08, 0), (.56, 0)]], 'N': [[(.05, 0), (.05, 1), (.58, 0), (.58, 1)]], 'O': [_a(.31, .5, .3, .5, 90, 450, 12)], 'M': [[(0, 0), (.06, 1), (.35, .3), (.64, 1), (.7, 0)]], 'I': [[(.31, 0), (.31, 1)]], 'K': [[(.07, 0), (.07, 1)], [(.58, 1), (.1, .45)], [(.24, .6), (.6, 0)]], 'A': [[(0, 0), (.31, 1), (.62, 0)], [(.12, .34), (.5, .34)]], 'D': [[(.06, 0), (.06, 1), (.24, 1)] + _a(.26, .5, .32, .5, 90, -90, 7) + [(.06, 0)]], 'B': [[(.06, 0), (.06, 1), (.3, 1)] + _a(.31, .76, .22, .24, 90, -90, 5) + [(.06, .52)], [(.31, .52)] + _a(.32, .26, .26, .26, 90, -90, 5)[1:] + [(.06, 0)]]}
LETTRES['É'] = LETTRES['E'] + [[(.24, 1.1), (.4, 1.24)]]
def tube_lettre(f, M, lettres, l, h, z, col, ra):
    """tubes poses au milieu du trait des lettres peintes ; lettres : places donnees par affiches.py ; l, h : taille de la plaque"""
    for q, cx, dl, y0, y1, ex, ey in lettres:
        tr = LETTRES[q]; xs = [p[0] for t in tr[:3] for p in t]; a, b = min(xs), max(xs); x0 = (cx - .5) * l - (dl - ex / 2) * l; la = 2 * (dl - ex / 2) * l; yb = (y0 + ey / 2 - .5) * h; ha = (y1 - y0 - ey) * h
        for t in tr:
            p = [(x0 + ((u - a) / (b - a) if b - a > .05 else .5) * la, yb + v * ha, z) for u, v in t]; f.tube('neon', M, p, ra, col, 5, 1, seul=(0,))
            for e in (p[0], p[-1]): f.tour_('plastique', X(M, T(e[0], e[1], z), RX(math.pi / 2)), [(ra * 1.1, -.03), (ra * 1.1, .003)], '#8a8480', 4, 1, seul=(0,))   # embout au bout de chaque tube
def disque(f, Z_, M, R_, col, n=14, dens=8, seul=None):   # rond plat qui lit une zone carree de l'image
    a, b, c, d = Z_; t = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[k * R_ * math.cos(v), k * R_ * math.sin(v), 0] for v in t] for k in (.02, 1)]); U = np.stack([(a + c) / 2 + P[..., 0] / R_ * (c - a) / 2, (b + d) / 2 + P[..., 1] / R_ * (d - b) / 2], 2); f.nappe('article*', M, P, np.full(P.shape, (0, 0, 1.)), U, col, dens, lod=(None, (None, list(range(0, n, 2)) + [n], None), (None, [0, n // 3, 2 * n // 3, n], None)), seul=seul)
def clim(Z):   # climatiseur exterieur, 78 x 54 x 30 cm, a 4 cm du mur, sur deux equerres
    def fab(f):
        W = np.ones(3); f.boite('tole*', I4, (0, 0, .19), (.78, .54, .3), W, .022, 'xXyYZ', 9); g = X(I4, T(-.13, 0, .342)); disque(f, Z['grille'], g, .225, W, 14, 9)
        a, b, c, d = Z['fentes']
        f.nappe('article*', I4, [[[.15, -.2, .342], [.35, -.2, .342]], [[.15, .2, .342], [.35, .2, .342]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b], [c, b]], [[a, d], [c, d]]], W, 6, seul=(0, 1)); f.tube('plastique*', I4, [(-.13 + .235 * math.cos(v), .235 * math.sin(v), .345) for v in np.linspace(0, 6.283, 15)], .012, W * .9, 4, 3, seul=(0,))
        for s in (-1, 1): f.poutre('fer', I4, (s * .28, -.285, 0), (s * .28, -.285, .36), .035, -.012, .012, FER, .004, dens=4, haut=(0, 1, 0)); f.poutre('fer', I4, (s * .28, -.52, .012), (s * .28, -.3, .32), .02, -.008, .008, FER, .003, dens=3, haut=(1, 0, 0), seul=(0,)); f.boite('fer', I4, (s * .28, -.4, .008), (.045, .3, .012), FER, .003, 'xXZ', 4, seul=(0,))
    return fab
def article(Z, genre):   # emballages : l'exemplaire decale la zone pour changer de marque
    a, b, c, d = Z['pack0']; W = np.ones(3)
    def fab(f):
        if genre == 'paquet':   # boite de 13 x 17 x 6, sommet un peu pince
            f.nappe('article*', I4, [[[-.065, 0, .03], [.065, 0, .03]], [[-.065, .17, .024], [.065, .17, .024]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b], [c, b]], [[a, d], [c, d]]], W, 5, seul=(0, 1), mini=(0, 0, 0))
            for s in (-1, 1): f.nappe('article*', I4, [[[s * .065, 0, -s * -.03], [s * .065, 0, -s * .03]], [[s * .065, .17, -s * -.024], [s * .065, .17, -s * .024]]], np.full((2, 2, 3), (s, 0, 0.)), [[[a, b], [a + .004, b]], [[a, d], [a + .004, d]]], W * .8, 4, seul=(0,))
            f.nappe('article*', I4, [[[-.065, .17, .024], [.065, .17, .024]], [[-.065, .17, -.024], [.065, .17, -.024]]], np.full((2, 2, 3), (0, 1, 0.)), [[[a, d], [c, d]], [[a, d - .004], [c, d - .004]]], W, 4, seul=(0,))
        else:
            R_, pr = (.037, [(1, 0, 0), (1, .13, .62), (.9, .16, .7), (.36, .2, .86), (.36, .235, .98)]) if genre == 'bouteille' else (.033, [(.92, 0, 0), (1, .006, .04), (1, .108, .92), (.86, .118, .99)]); n = 6; t = np.linspace(-1.9, 1.9, n + 1)
            f.nappe('article*', I4, [[[R_ * k * math.sin(v), y, R_ * k * math.cos(v)] for v in t] for k, y, _ in pr], [[[math.sin(v), .15, math.cos(v)] for v in t]] * len(pr), [[[a + (c - a) * (.5 + v / 3.8), b + (d - b) * u] for v in t] for _, _, u in pr], W, 5, lod=(None, ([0, len(pr) - 2 if genre == 'bouteille' else len(pr) - 1], [1, 3, 5], None), None), seul=(0, 1), mini=(0, 0, 0))
    return fab
def prepare(Z):
    modele('clim', clim(Z), 9); [modele(n, article(Z, n), 5) for n in ('paquet', 'bouteille', 'canette')]; modele('grille', lambda f: disque(f, Z['grille'], I4, .5, np.ones(3), 16, 6), 6)
    pa = Z['pain']; modele('volet_g', volet(-1)); modele('volet_d', volet(1)); modele('rang', rang()); modele('rang_arriere', rang(None)); modele('faitiere', faitiere); modele('geranium0', geranium(Z, 5)); modele('geranium1', geranium(Z, 8))
    for su, a, b in (('', 8, 7), ('_s', 6, 5)):   # quatre pains ; « _s » : ceux du fond de la boutique
        d = 12 if not su else 8; modele('miche' + su, pain(pa, .235, .2, .12, a, b, 1.3, d)); modele('batard' + su, pain(pa, .29, .115, .088, a, b, 3.1, d)); modele('boule' + su, pain(Z['pain1'], .21, .21, .135, a, b, 2.2, d)); modele('fendu' + su, pain(Z['pain2'], .26, .15, .1, a, b, 5.0, d))
    return MODELES
