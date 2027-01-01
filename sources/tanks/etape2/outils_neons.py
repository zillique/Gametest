"""Pieces de la rue des neons, communes a N2 a N11 : murs, fenetres, capsules, balcons, escaliers de fer, auvents de tuiles, enseignes, stores, toits. Chaque immeuble choisit et regle les siennes dans son propre fichier (n2.py...) ; N1 garde son code.
Mesures et places : plan.json, et neons_maquette.json pour ce que la maquette tire au hasard (climatiseurs, petits auvents, machines du toit)."""
import math, os, json, numpy as np
from visible import visible; from forge import *
from communs import ECH, LETTRES, tube_lettre, _a, clim as _c
NOIR, GRIS, ZINC, CREME = '#1d1a24', '#8f8f98', '#9aa1a6', '#fff3dc'; I4 = np.eye(4); MAQ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'neons_maquette.json')))
TEINTES = [('#ffc46a', .75), ('#ff9ac8', .3), ('#8ff2ea', .45), ('#ffdf9a', .75), ('#c79bff', .6)]   # lumiere des pieces, comme N1
# lettres et chiffres qui manquaient a N1, meme cadre
LETTRES.update({'C': [_a(.32, .5, .28, .5, 50, 310, 9)], 'G': [_a(.32, .5, .28, .5, 50, 330, 9) + [(.58, .44), (.36, .44)]], 'H': [[(.06, 0), (.06, 1)], [(.58, 0), (.58, 1)], [(.06, .5), (.58, .5)]], 'Q': [_a(.31, .5, .3, .5, 90, 450, 12), [(.38, .22), (.62, -.06)]], 'J': [[(.4, 1), (.4, .26)] + _a(.2, .24, .2, .26, 0, -140, 5)], 'X': [[(0, 0), (.62, 1)], [(0, 1), (.62, 0)]], 'Z': [[(.02, 1), (.6, 1), (.02, 0), (.6, 0)]], 'V': [[(0, 1), (.31, 0), (.62, 1)]], '7': [[(.02, 1), (.58, 1), (.2, 0)]], '2': [_a(.3, .74, .26, .26, 160, -20, 6) + [(.04, 0), (.58, 0)]], '4': [[(.42, 0), (.42, 1), (.02, .28), (.6, .28)]], '’': [[(.1, 1.02), (.04, .74)]]})
for a, b in (('Ê', 'E'), ('Ô', 'O'), ('Â', 'A')): LETTRES[a] = LETTRES[b] + [[(.14, 1.1), (.31, 1.25), (.48, 1.1)]]
def contour_rond(l, h, ra, k=5):   # rectangle a coins ronds, sens inverse des aiguilles, k + 1 points par coin
    return np.array([(sx * (l / 2 - ra) + ra * math.cos(a0 + t), sy * (h / 2 - ra) + ra * math.sin(a0 + t)) for sx, sy, a0 in ((1, -1, -math.pi / 2), (1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi)) for t in np.linspace(0, math.pi / 2, k + 1)])
def prepare(Z):
    W = np.ones(3); bl = uni(Z['blanc'])
    modele('boulon', lambda f: f.tour_('zinc*', X(I4, RX(math.pi / 2)), [(.017, 0), (.014, .01), (0, .012)], W, 5, 6, seul=(0,)), 8)
    def lampion(f):   # lanterne de papier, 60 cm, cerclee ; la ficelle est dessinee a part
        pr = [(.13, -.27), (.235, -.2), (.29, -.08), (.3, .03), (.265, .15), (.13, .26)]; n = 10; a = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[r_ * math.sin(t), y, r_ * math.cos(t)] for t in a] for r_, y in pr]); N = np.array([[[math.sin(t), y * 2.2, math.cos(t)] for t in a] for r_, y in pr]); f.nappe('rideau_allume*', I4, P, N, np.full((len(pr), n + 1, 2), ((bl[0] + bl[2]) / 2, (bl[1] + bl[3]) / 2)), np.array([[W * (.62 if i in (0, 5) else 1 - .2 * (j % 2)) for j in range(n + 1)] for i in range(len(pr))]), 6, lod=(None, ([0, 2, 4, 5], [0, 2, 4, 6, 8, 10], None), ([0, 3, 5], [0, 3, 7, 10], None)), mini=(0, 0, 0))
        for y, r_ in ((-.27, .135), (.26, .135)): f.tour_('laque', T(0, y, 0), [(0, -.03), (r_, -.03), (r_, .03), (0, .03)], '#2a1a1a', 8, 5, seul=(0, 1))
        for y, r_ in ((-.12, .28), (.07, .297)): f.tour_('bois', T(0, y, 0), [(r_, -.006), (r_ + .006, 0), (r_, .006)], '#5a2018', 10, 4, seul=(0,))
        f.tour_('laque', T(0, -.42, 0), [(.012, 0), (.03, .03), (.02, .12)], '#ffb43c', 5, 5, seul=(0,))
    modele('lampion', lampion, 7)
    def petit(f):   # le meme pour les rangs et les vitrines, moins de 30 cm
        pr = [(.13, -.27), (.28, -.1), (.29, .08), (.13, .26)]; n = 8; a = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[r_ * math.sin(t), y, r_ * math.cos(t)] for t in a] for r_, y in pr]); f.nappe('rideau_allume*', I4, P, np.array([[[math.sin(t), y * 2.2, math.cos(t)] for t in a] for r_, y in pr]), np.full((4, n + 1, 2), ((bl[0] + bl[2]) / 2, (bl[1] + bl[3]) / 2)), np.array([[W * (.62 if i in (0, 3) else 1 - .2 * (j % 2)) for j in range(n + 1)] for i in range(4)]), 6, lod=(None, (None, [0, 2, 4, 6, 8], None), ([0, 1, 3], [0, 3, 5, 8], None)), mini=(0, 0, 0))
        for y in (-.27, .26): f.tour_('laque', T(0, y, 0), [(0, -.03), (.135, -.03), (.135, .03), (0, .03)], '#2a1a1a', 6, 5, seul=(0,))
    modele('lampionnet', petit, 7)
    def tabouret(f): f.tour_('zinc', I4, [(.17, 0), (.15, .02), (.03, .05), (.026, .66)], ZINC, 8, 6, seul=(0, 1)); f.tour_('laque*', T(0, .66, 0), [(.15, 0), (.17, .02), (.165, .07), (0, .085)], W, 10, 7); f.tube('zinc', I4, [(math.sin(t) * .13, .26, math.cos(t) * .13) for t in np.linspace(0, 2 * math.pi, 9)], .009, ZINC, 4, 3, seul=(0,))
    modele('tabouret', tabouret, 8)
    def borne(f):   # borne de jeu, 62 x 168 x 62 cm ; l'ecran change par decalage d'image
        co = [(.0, 0), (.58, 0), (.58, .72), (.66, .82), (.64, .9), (.42, .98), (.34, 1.42), (.5, 1.5), (.48, 1.68), (0, 1.68)]
        for s in (-1, 1): f.facette('laque*', X(T(s * .31, 0, 0), RY(-math.pi / 2)), co, -s * 0. , W * .8, 6, dos=s > 0, seul=(0, 1))
        pl = [(0, 0), (.56, 0), (.56, .72), (.64, .83), (.62, .89), (.4, .97), (.32, 1.42), (.48, 1.5), (.46, 1.67)]; col = [W * .5, W * .55, W * .7, W * .9, W * .35, W * .2, W * .8, W]
        for (a, e), (b_, g), c in zip(pl[1:], pl[2:], col[1:]): n = norme(np.array([0, a - b_, g - e])); f.nappe('laque*', I4, [[[-.3, e, a], [.3, e, a]], [[-.3, g, b_], [.3, g, b_]]], np.full((2, 2, 3), n), [[[0, e], [.6, e]], [[0, g], [.6, g]]], c, 6, seul=(0, 1), mini=(0, 0, 0))
        j, t = Z['jeu0'], Z['fronton0']
        for z_, (a, e), (b_, g), l in ((j, (.409, 1.01), (.337, 1.39), .25), (t, (.49, 1.52), (.471, 1.66), .29)): f.nappe('caissonb', I4, [[[-l, e, a], [l, e, a]], [[-l, g, b_], [l, g, b_]]], np.full((2, 2, 3), (0, .15, 1.)), [[[z_[0], z_[1]], [z_[2], z_[1]]], [[z_[0], z_[3]], [z_[2], z_[3]]]], W, 8, mini=(0, 0, 0), seul=(0, 1))
        for x, c in ((-.13, '#e02030'), (.05, '#ffd83a'), (.12, '#22e6d4'), (.19, '#ff5fb0')): f.tour_('plastique', X(T(x, .935, .53), RX(.35)), [(.02, 0), (.02, .012), (0, .016)] if x > 0 else [(.008, 0), (.008, .07), (.022, .075), (.022, .1), (0, .115)], c, 6, 5, seul=(0,))
    modele('borne', borne, 8)
    def balustre(f): f.tour_('bois*', I4, [(.026, 0), (.026, .1), (.038, .22), (.03, .36), (.018, .5), (.026, .6), (.026, .78)], W, 4, 6, seul=(0,)); f.tour_('bois*', I4, [(.027, 0), (.027, .78)], W, 8, 6, seul=(1,))
    modele('balustre', balustre, 7)
def uni(z): return [z[0] + .01, z[1] - .01, z[2] - .01, z[3] + .01]
class Neon:
    def __init__(s, f, b, Z, enseignes):
        prepare(Z); s.f, s.B, s.Z, s.E, s.C = f, b, Z, {e['texte']: e for e in enseignes}, b['couleurs']; s.w, s.d, s.h, s.y0, s.n, s.t = b['largeur'], b['profondeur'], b['h_etage'], b['h_rdc'], b['etages'], b['travees']; s.H = s.y0 + s.n * s.h; s.F = X(T(b['x'], 0, b['z']), RY(math.radians(b['orientation']))); s.G4 = [X(s.F, RY(i * math.pi / 2), T(0, 0, (s.w if i % 2 else s.d) / 2)) for i in range(4)]; s.G = s.G4[0]; s.r = hasard(b['graine'] * 31 + 7); s.q = f.r; s.M = MAQ[b['id']]
        s.mur, s.cad, s.toi, s.acc, s.vit = (lin(s.C[k]) for k in ('mur', 'menuiserie', 'toit', 'accent', 'vitres')); s.nap = f.nappe; f.nappe = s._nappe; q_ = b['orientation'] % 180 != 0; w_, d_ = (s.d, s.w) if q_ else (s.w, s.d); vu_ = visible(b['id'], [(b['x'] - w_ / 2 + .35, 0, b['z'] - d_ / 2 + .35, b['x'] + w_ / 2 - .35, s.H - .3, b['z'] + d_ / 2 - .35)]); f.regle = lambda P, N, dn, seul: (16 if P[..., 1].min() < 15 else 4) if vu_(P, N) else min(dn, 2); s.bl = uni(Z['blanc']); s.un = uni(Z['uni'])
    def fin(s): s.f.nappe = s.nap; s.f.regle = None
    def _nappe(s, m, G, P, N, U, *a, **o):   # une piece vue par la fenetre se mesure depuis le milieu du bas de la fenetre
        if m == 'piece' and U is None: P_ = np.asarray(P, float); U = P_[..., :2] - [(P_[..., 0].min() + P_[..., 0].max()) / 2, P_[..., 1].min()]
        return s.nap(m, G, P, N, U, *a, **o)
    def var(s, q, a=.1): r = s.r; return lin(q) * (1 + (r() - .5) * 2 * a) * [1, 1 + (r() - .5) * a * .5, 1 + (r() - .5) * a * .6]
    def quad(s, m, G, P, n_, zone=None, col='#ffffff', dens=4, seul=None, k=1., mini=(0, 0, 0)):
        P = np.array(P, float).reshape(2, 2, 3); U = [[[zone[0], zone[1]], [zone[2], zone[1]]], [[zone[0], zone[3]], [zone[2], zone[3]]]] if zone else None if m == 'piece' else np.stack([np.array([[0, 1], [0, 1]]) * np.linalg.norm(P[0, 1] - P[0, 0]), np.array([[0, 0], [1, 1]]) * np.linalg.norm(P[1, 0] - P[0, 0])], 2) * k + [s.r() * 3, s.r() * 3]; s.f.nappe(m, G, P, np.full((2, 2, 3), np.array(n_, float)), U, col, dens, mini=mini, seul=seul)
    def face(s, m, G, x0, ya, x1, y1, z, zone=None, col='#ffffff', dens=4, seul=None): s.quad(m, G, [[x0, ya, z], [x1, ya, z], [x0, y1, z], [x1, y1, z]], (0, 0, 1), zone, col, dens, seul)
    def cable(s, G, pts, ra=.008, col=NOIR, seul=(0,)): s.f.tube('plastique', G, pts, ra, col, 4, 2, seul=seul)
    def pend(s, a, e, fl, m=7): return [tuple(np.array(a) * (1 - u) + np.array(e) * u - [0, fl * 4 * u * (1 - u), 0]) for u in np.linspace(0, 1, m)]
    def b(s, mat, G, x, y, z, a, h, c, col, bis=.01, faces='xXyYZ', dens=6, seul=None): s.f.boite(mat, G, (x, y, z), (a, h, c), col, bis, faces, dens, seul=seul)
    # ------------------------------------------------------------ gros oeuvre
    def cotes(s, mat='beton', col=None, lesquels=(1, 2, 3)):
        for i in lesquels: l = s.d if i % 2 else s.w; s.f.plan(mat, s.G4[i], -l / 2, 0, l / 2, s.H, 0, (s.mur if col is None else col) * .8, pas=99, dens=1)
    def bandeaux(s, mat='tole', col=None, G=None, l=None, tous=False):   # saillies de 8 cm de la maquette, un etage sur deux
        G = s.G if G is None else G; l = l or s.w; col = s.cad * .92 if col is None else col
        for k in range(1, s.n + 1, 1 if tous else 2): y = s.y0 + k * s.h - .06; s.f.poutre(mat, G, (-l / 2 - .06, y, 0), (l / 2 + .06, y, 0), .16, -.01, .085, col, .012, 0, 4, bouts=(True, True), dens=10); s.f.coulure(G, -l / 2, l / 2, y - .09, .8, .8)
    def descente(s, G, x, ya, yb, col, ra=.05, z=.09, pas=1.5):
        f = s.f; f.tube('tole', G, [(x, yb, z), (x, ya + .2, z), (x, ya + .06, z + .02), (x, ya, z + .11)], ra, col, 7, 6)
        for y in np.arange(ya + .7, yb - .1, pas): f.boite('fer', G, (x, y, z / 2), (ra * 2 + .035, .035, z + .03), GRIS, .005, 'xXyYZ', 5, seul=(0,)); f.tour_('tole', X(G, T(x, y + pas * .4, z)), [(ra, -.05), (ra + .012, -.045), (ra + .012, .045), (ra, .05)], col, 7, 6, seul=(0,))
        f.coulure(G, x - .1, x + .1, yb - .4, 3., .7)
    def fils(s, G, x, ya, yb, boite=None):   # colonne de fils attaches au mur, boitier
        for k in range(3): s.cable(G, [(x + k * .022 + .012 * math.sin(y * 3 + k * 2), y, .014 + .006 * (k % 2)) for y in np.linspace(ya, yb, 9)], .0092, (NOIR, '#3a3644', '#cfc8b8')[k], (0, 1) if k < 2 else (0,))
        for y in np.linspace(ya + .4, yb - .4, max(2, int((yb - ya) / 2.6))): s.b('zinc', G, x + .022, y, .015, .1, .02, .03, ZINC, .003, dens=5, seul=(0,))
        if boite: s.b('plastique', G, x + .02, boite, .06, .26, .34, .12, '#b9b6ae', .015, dens=8, seul=(0, 1)); s.face('article', G, x - .05, boite - .06, x + .09, boite + .08, .122, s.Z['danger'], '#ffffff', 6, (0, 1))
    # ------------------------------------------------------------ fenetres
    def habillage(s, G, x0, x1, ya, y1, z, genre, te=None, lum=1.):   # ce qu'on voit derriere la vitre : store, lames, rideau, piece
        f, r = s.f, s.r; lw, wh, x = x1 - x0, y1 - ya, (x0 + x1) / 2; t_, code = TEINTES[int(r() * 5)]; te = lin(te or t_); a, b_, c_, d_ = s.Z['rideau']
        if genre == 'store': yb = ya + wh * (.12 + .5 * r()); s.face('rideau_allume', G, x0, yb, x1, y1, z, s.bl, te * .72 * lum, 5); s.b('plastique', G, x, yb, z + .01, lw, .03, .02, CREME, .004, 'yYZ', 4, (0,))
        elif genre == 'lames':
            m = 11; yb = ya + .08 + .25 * r(); pe = .03 * (r() - .5); P, N = [], []
            for i in range(m):
                for dy, dz in ((-.028, .022), (.03, -.016)): yy = yb + (y1 - .03 - yb) * i / (m - 1) + dy; P.append([[x0, yy - pe, z + dz], [x1, yy + pe, z + dz]]); N.append([[0, .55, .8]] * 2)
            f.nappe('rideau_allume', G, P, N, np.broadcast_to([s.bl[0], s.bl[1]], (2 * m, 2, 2)), te * .62 * lum, 5, lod=(None, ([0, 2 * m - 1], None, None), ([0, 2 * m - 1], None, None)))
        elif genre == 'rideau':
            for sg in (-1, 1): ouv = .15 + .5 * r(); m = 7; u = np.linspace(0, 1, m); xs = x + sg * (lw / 2 - u * lw / 2 * (1 - ouv)); zz = z + .024 * np.sin(u * 15 + r() * 6); P = np.array([[[x_, yb, z_] for x_, z_ in zip(xs, zz)] for yb in (ya, y1)]); N = np.array([[[-.8 * math.cos(uu * 15), 0, 1] for uu in u]] * 2); U = np.array([[[a + (c_ - a) * uu, b_ + (d_ - b_) * yy] for uu in u] for yy in (0, 1)]); f.nappe('rideau_allume', G, P, N, U, te * .85 * lum, 5, lod=(None, ([0, 1], [0, 3, 6], None), ([0, 1], [0, 6], (0, 0, 1))))
        s.face('piece', G, x0, ya, x1, y1, z - .08, None, np.array([(.8 + .5 * r()) * .7 * lum if genre != 'noir' else 0., r(), code if genre != 'noir' else (0. if r() < .5 else 1.)]), 3)
    def fenetre(s, G, x, ya, lw, wh, genre, al=None, prof=.17, croise=True, tab='beton', coltab=None, vantaux=2, appui=True, te=None, loin=False):   # loin : montants des battants gardes au deuxieme niveau
        f, r = s.f, s.r; x0, x1, y1, z = x - lw / 2, x + lw / 2, ya + wh, -prof; al = (s.cad * .86 if al is None else lin(al)) * s.q.uniform(.9, 1.06); f.creux(tab, G, x0, ya, x1, y1, 0, prof + .03, (s.mur if coltab is None else coltab) * .9, 5)
        for a, e in (((x0 + .03, ya, z), (x0 + .03, y1, z)), ((x1 - .03, y1, z), (x1 - .03, ya, z)), ((x0, y1 - .03, z), (x1, y1 - .03, z)), ((x0, ya + .03, z), (x1, ya + .03, z))): f.poutre('tole', G, a, e, .06, -.02, .075, al, .008, dens=8, face=a[1] == e[1] == ya + .03)
        sg = 1 if r() < .5 else -1; ouv = 0. if r() < .6 or not croise else .1 + .2 * r()
        for k in range(vantaux):
            e = (x1 - x0 - .1) / vantaux; xa, xb, zz = x0 + .05 + k * e - .02 * (k > 0), x0 + .05 + (k + 1) * e + .02 * (k < vantaux - 1), z + .028 * (k % 2)
            if vantaux == 2 and (k == 1) == (sg > 0): xa, xb = xa - (ouv if k else -ouv), xb - (ouv if k else -ouv)
            for a, e_ in (((xa + .02, ya + .05, zz), (xa + .02, y1 - .05, zz)), ((xb - .02, y1 - .05, zz), (xb - .02, ya + .05, zz))): f.poutre('tole', G, a, e_, .042, 0, .03, al, .005, dens=5, seul=(0, 1) if loin else (0,))
            for yy in (ya + .075, y1 - .07): f.poutre('tole', G, (xa, yy, zz), (xb, yy, zz), .045, 0, .028, al, .005, dens=5, seul=(0,))
        f.nappe('verre', G, [[[x0 + .05, ya + .06, z + .012], [x1 - .05, ya + .06, z + .012]], [[x0 + .05, y1 - .06, z + .012], [x1 - .05, y1 - .06, z + .012]]], [[[(r() - .5) * .03, (r() - .5) * .03, 1] for _ in range(2)] for _ in range(2)], [[[x0, ya], [x1, ya]], [[x0, y1], [x1, y1]]], '#ffffff', 4)
        if appui: f.nappe('tole', G, [[[x0 - .06, ya + .012, -.09], [x1 + .06, ya + .012, -.09]], [[x0 - .06, ya - .012, .07], [x1 + .06, ya - .012, .07]], [[x0 - .06, ya - .05, .075], [x1 + .06, ya - .05, .075]]], [[[0, 1, .15]] * 2, [[0, .8, .6]] * 2, [[0, -.1, 1]] * 2], [[[x0, 0], [x1, 0]], [[x0, .17], [x1, .17]], [[x0, .21], [x1, .21]]], al, 6)
        f.coulure(G, x0 - .02, x1 + .02, ya - .05, .9, .9); s.habillage(G, x0 + .03, x1 - .03, ya + .03, y1 - .03, z - .07, genre, te)
    def disque(s, mat, M, R_, col, n=18, dens=5, zone=None, seul=None, cy=.6, y0=-1., y1=1., z=0., rond=False):   # rond plat, ou tranche de rond entre y0 et y1 (de -1 a 1)
        m = 2 if y0 <= -1 and y1 >= 1 else 5
        if m == 2: t = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[k * R_ * math.cos(v), k * R_ * math.sin(v), z] for v in t] for k in (.02, 1)]); lod = (None, (None, list(range(0, n, 1 if rond else 2)) + [n], None), (None, list(range(0, n, 3)) + [n], None))
        else: P = np.array([[[u * R_ * math.sqrt(max(0, 1 - v * v)), v * R_, z] for u in (-1, 0, 1)] for v in np.linspace(max(y0, -.999), min(y1, .999), 7)]); lod = (None, ([0, 2, 4, 6], [0, 2], None), ([0, 3, 6], [0, 2], None))
        q = P[..., :2] / R_; U = np.stack([(zone[0] + zone[2]) / 2 + q[..., 0] * (zone[2] - zone[0]) / 2, (zone[1] + zone[3]) / 2 + q[..., 1] * (zone[3] - zone[1]) / 2], 2) if zone else P[..., :2] + [0, R_ * cy] if mat == 'piece' else P[..., :2]; s.f.nappe(mat, M, P, np.full(P.shape, (0, 0, 1.)), U, col, dens, lod=lod, mini=(0, 0, 0), seul=seul)
    def couronne(s, mat, M, pr, col, n=12, dens=8):   # anneau de trois rangs qui garde tous ses cotes de loin, mais un seul pan
        t = np.linspace(0, 2 * math.pi, n + 1); P = np.array([[[r_ * math.cos(v), r_ * math.sin(v), z] for v in t] for r_, z in pr]); N = norme(np.array([[[k * math.cos(v), k * math.sin(v), e] for v in t] for k, e in ((1, .3), (.3, 1), (-.5, 1))])); l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pr), axis=0).T))]; s.f.nappe(mat, M, P, N, np.stack(np.meshgrid(t * pr[0][0], l), 2), col, dens, lod=(None, ([0, 2], None, None), ([0, 2], list(range(0, n, 3)) + [n], None)), mini=(0, 0, 0), seul=(0, 1))
    def anneau(s, mat, M, pr, col, n=18, dens=6, seul=None): s.f.tour_(mat, X(M, RX(math.pi / 2)), pr, col, n, dens, seul=seul)   # pr : (rayon, avance)
    def boulons(s, G, pts, col=ZINC, e=1.): [s.f.pose('boulon', X(G, T(*p), ECH(e, e, e)), lin(col)) for p in pts]
    def coque(s, M, l, h, e, ra, col, mat='tole', bord=.1, k=4, z0=0., dens=8, nerv=0):   # boite a coins ronds et bord adouci, face avant a z = e
        f = s.f; co = contour_rond(1, 1, .5, k); n = len(co); ferme = lambda c: np.r_[c, c[:1]]; an = [(z0, 0), (e - bord, 0), (e - bord * .3, bord * .3), (e, bord)]; P = np.array([np.c_[ferme(contour_rond(l - 2 * i, h - 2 * i, max(ra - i, .02), k)), np.full(n + 1, z)] for z, i in an]); ce = ferme(contour_rond(2, 2, 1, k)); c0 = ferme(contour_rond(l, h, ra, k)); no = norme(np.array([(math.cos(-math.pi / 2 + (i // (k + 1)) * math.pi / 2 + (i % (k + 1)) / k * math.pi / 2), math.sin(-math.pi / 2 + (i // (k + 1)) * math.pi / 2 + (i % (k + 1)) / k * math.pi / 2)) for i in range(n)])); no = ferme(no)
        N = np.array([np.c_[no * (1 if i < 2 else .7 if i == 2 else .2), np.full(n + 1, (0, .1, .7, 1)[i])] for i in range(4)]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c0, axis=0), axis=1))]; o = s.q.random(2) * 5; c4 = [c * (k + 1) + v for c in range(4) for v in (0, k)] + [n]; c5 = sorted({c * (k + 1) + v for c in range(4) for v in (0, k // 2, k)} | {n})
        f.nappe(mat, M, P, N, np.array([np.c_[u + o[0], np.full(n + 1, z + o[1])] for z, _ in an]), col, dens, lod=(None, ([0, 1, 3], c5, None), ([0, 1, 3], c4, None)), mini=(0, 0, 0)); f.facette(mat, M, contour_rond(l - 2 * bord, h - 2 * bord, max(ra - bord, .02), k), e, col, dens, duv=tuple(o), tol=(0, .05, .12))
    # ------------------------------------------------------------ petites pieces de facade, a la place exacte de la maquette
    def clims(s, saute=lambda q: False, dx=lambda q: 0., dy=lambda q: 0., dz=lambda q: 0., teinte=lambda q: '#d8d4cc', e=lambda q: 1.):   # dz : pose sur des equerres plus longues, devant un garde-corps
        for q in s.M['clims']:
            if saute(q) or abs(q[3]) > .1: continue
            x, y, z = q[0] + dx(q), q[1] + dy(q), dz(q); f = s.f; f.pose('clim', X(s.G, T(x, y, .03 + z), ECH(e(q), 1, 1)), s.var(teinte(q), .07)); z and [s.b('fer', s.G, x + v, y - .285, z / 2 + .02, .035, .03, z + .06, '#4a4650', .004, 'xX', 4, (0, 1)) for v in (-.28, .28)]; sg = 1 if s.r() < .5 else -1; f.tube('plastique', s.G, [(x + .34 * e(q), y - .1, .12 + z), (x + .34 * e(q) + .12, y - .12, .1 + z), (x + .34 * e(q) + .15, y - .28, .05 + z), (x + .34 * e(q) + .15, y - (.7 if z < .1 else .34), .035 + z * (z < .1))], .022, '#e6e0d0', 5, 3, seul=(0, 1)); f.coulure(s.G, x - .3, x + .3, y - .27, 1.2, 1.1)
    def toile(s, G, x, l, ya, yb, za, zb, col, tombe=.11, m=4, creux=.03, feston=.02, dens=7):   # petit auvent de toile tendu sur deux bras
        U = np.linspace(0, 1, m + 1); P = np.array([[[x + (u - .5) * l, ya + (yb - ya) * v - creux * math.sin(v * math.pi) - .012 * abs(math.sin(u * 6.28)), za + (zb - za) * v] for u in U] for v in (0, .5, 1)] + [[[x + (u - .5) * l, yb - tombe - feston * abs(math.sin(u * 12.6)), zb + .006] for u in U]]); N = np.full(P.shape, (0, .9, .45)); N[3] = 0, .1, 1; s.f.nappe('toile', G, P, N, np.stack([P[..., 0], P[..., 2] + P[..., 1]], 2), col, dens, lod=(None, ([0, 2, 3], [0, m], None), ([0, 2, 3], [0, m], None)), mini=(0, 0, 0))
        for sg in (-1, 1): s.f.tube('fer', G, [(x + sg * (l / 2 - .03), yb, zb - .01), (x + sg * (l / 2 - .03), yb - .22, .02)], .009, GRIS, 4, 3, seul=(0,))
    def auvents(s, cols=None, saute=lambda q: False, tombe=.11, dx=lambda q: 0., k=lambda q: 1.):
        for i, q in enumerate(s.M['auvents']):
            if abs(q[4]) < .1 and not saute(q): s.toile(s.G, q[0] + dx(q), q[3] * k(q), q[1] + .17, q[1] - .15, .02, .6, lin(cols[i % len(cols)]) if cols else np.array(q[5]), tombe)
    def store(s, G, l, cols, ns=None, feston=True, za=.03, zb=1.08, bas=.2, bras=None, ya=None, yb=None):   # grand store du rez-de-chaussee, comme N1
        f = s.f; ns = ns or round(l / .5); ya = ya or s.y0 - .53; yb = yb or s.y0 - .98
        for j in range(ns):
            xa, xb = -l / 2 + j * l / ns, -l / 2 + (j + 1) * l / ns; col = lin(cols[j % len(cols)]) * s.q.uniform(.94, 1.03); U = np.linspace(xa, xb, 4); on = lambda x: .035 * math.sin(x * 2.9 + s.w) + .02 * math.sin(x * 7.1); fe = lambda x: bas * .5 + .035 * math.sin((x - xa) / (xb - xa) * math.pi) + .05 if feston else bas
            P = np.array([[[x, ya + (yb - ya) * v - (.05 + on(x) * .5) * math.sin(v * 3.14), za + (zb - za) * v] for x in U] for v in (0, .33, .67, 1)] + [[[x, yb - bas * .4, zb + .012 + on(x) * .3] for x in U], [[x, yb - fe(x), zb + .02 + on(x) * .5] for x in U]]); N = np.full(P.shape, (0, .92, .4)); N[3] = 0, .6, .8; N[4:] = 0, .05, 1
            f.nappe('toile', G, P, N, np.stack([P[..., 0] * 1.4, (P[..., 2] + P[..., 1]) * 1.4], 2), col, 9, lod=(None, ([0, 2, 3, 5], [0, 3], None), ([0, 3, 5], [0, 3], None)))
        f.tube('fer', G, [(-l / 2, yb, zb - .01), (l / 2, yb, zb - .01)], .016, GRIS, 5, 3); s.b('tole', G, 0, ya + .03, .05, l, .1, .1, s.cad * .7, .015, dens=8)
        for x in bras or (-l / 2 + .16, l / 2 - .16): f.tube('fer', G, [(x, yb - .01, zb - .02), (x + .03, yb - .06, .55), (x, yb - .22, .03)], .013, ZINC, 5, 3, seul=(0, 1)); s.b('zinc', G, x, yb - .22, .015, .07, .12, .03, ZINC, .006, seul=(0,))
    # ------------------------------------------------------------ enseignes : caisson, cadre et lettres en tube, fixations, fils
    def cadre(s, Q, l, hh, z, col, ra=.017):
        e = .07; a, b_ = l / 2 - e, hh / 2 - e; k = min(.09, hh * .1); pts = [(-a + k, -b_, z), (a - k, -b_, z), (a - k * .3, -b_ + k * .3, z), (a, -b_ + k, z), (a, b_ - k, z), (a - k * .3, b_ - k * .3, z), (a - k, b_, z), (-a + k, b_, z), (-a + k * .3, b_ - k * .3, z), (-a, b_ - k, z), (-a, -b_ + k, z), (-a + k * .3, -b_ + k * .3, z), (-a + k, -b_, z)]; s.f.tube('neon', Q, pts, ra, col, 5, 2)
        for x, y in [(x, sg * b_) for x in np.linspace(-a * .8, a * .8, max(2, round(l / 1.2))) for sg in (-1, 1)]: s.b('plastique', Q, x, y, z - .02, .028, .028, .05, '#d8dce0', .004, 'xXyY', 6, (0,))
    def bandeau(s, e, dy=0., l=None, h=None, z=.06, G=None, col_cadre=None, tubes=True, ep=.2, fil=.2, fx=.4):
        f, Z = s.f, s.Z; G = s.G if G is None else G; u, y, l, hh = e['u'], e['y'] + dy, l or e['l'], h or e['h']; co, fo = lin(e['couleur']), lin(e['fond']); cc = s.cad * .8 if col_cadre is None else lin(col_cadre); Q = X(G, T(u, y, z)); za = ep - .035; f.boite('laque', Q, (0, 0, za / 2), (l + .14, hh + .14, za), fo * .75 + .01, .02, 'xXyY', 8)
        for sg in (-1, 1): f.poutre('laque', Q, (-l / 2 - .07, sg * (hh / 2 + .035), .06), (l / 2 + .07, sg * (hh / 2 + .035), .06), .07, 0, za - .04, cc, .012, dens=8); f.poutre('laque', Q, (sg * (l / 2 + .035), -hh / 2 - .07, .06), (sg * (l / 2 + .035), hh / 2 + .07, .06), .07, 0, za - .04, cc, .012, dens=8)
        m = 4; z_ = Z['ens_' + e['texte']]
        for k in range(m): s.face('caissonb', Q, -l / 2 + l * k / m, -hh / 2, -l / 2 + l * (k + 1) / m, hh / 2, za, [z_[0] + (z_[2] - z_[0]) * k / m, z_[1], z_[0] + (z_[2] - z_[0]) * (k + 1) / m, z_[3]], '#ffffff', 8)
        clair = co.sum() > .6; ct = co if clair else fo; s.cadre(Q, l, hh, za + .012, ct * .9 + .05); tubes and clair and tube_lettre(f, Q, Z['lettres_' + e['texte']], l, hh, za + .008, co * .85 + .1, .0135)
        for sg in (-1, 1): s.cable(G, s.pend((u + sg * (l / 2 - .3), y + hh / 2 + .05, z + .06), (u + sg * (l / 2 - .3) + (fx[sg > 0] if isinstance(fx, tuple) else fx), y + hh / 2 + fil, .012 if z < .5 else z - .04), .04), seul=(0,))
        f.coulure(G, u - l / 2, u + l / 2, y - hh / 2 - .08, .6, .9)
    def drapeau(s, e, zc, l=None, dy=0., du=0., bras=None, G=None, tubes=True, tirant=True, zmur=0.):
        f, Z = s.f, s.Z; G = s.G if G is None else G; u, y, l, hh = e['u'] + du, e['y'] + dy, l or e['l'], e['h']; co, fo = lin(e['couleur']), lin(e['fond']); Q = X(G, T(u, y, zc)); ep = .26; z_ = Z['ens_' + e['texte']]; f.boite('laque', Q, (0, 0, 0), (ep, hh + .1, l + .1), co * .72, .02, 'yYZz', 8); m = max(2, round(hh / 2.2)); cla = co.sum() > .6
        for sg in (-1, 1):
            S_ = X(Q, RY(sg * math.pi / 2), T(0, 0, ep / 2))
            for k in range(m): s.face('caissonb', S_, -l / 2, -hh / 2 + hh * k / m, l / 2, -hh / 2 + hh * (k + 1) / m, 0, [z_[0], z_[1] + (z_[3] - z_[1]) * k / m, z_[2], z_[1] + (z_[3] - z_[1]) * (k + 1) / m], '#ffffff', 8)
            for a_, b_ in (((-l / 2 - .02, -hh / 2, 0), (-l / 2 - .02, hh / 2, 0)), ((l / 2 + .02, hh / 2, 0), (l / 2 + .02, -hh / 2, 0)), ((-l / 2 - .05, hh / 2 + .02, 0), (l / 2 + .05, hh / 2 + .02, 0)), ((-l / 2 - .05, -hh / 2 - .02, 0), (l / 2 + .05, -hh / 2 - .02, 0))): f.poutre('laque', S_, a_, b_, .06, -.04, .035, co * .85, .008, dens=5)
            s.cadre(S_, l, hh, .014, co, .022); tubes and tube_lettre(f, S_, Z['lettres_' + e['texte']], l, hh, .008, co if cla else fo, .015)
        for yy in bras or (hh / 2 - .3, -hh / 2 + .3):   # equerres d'acier
            f.poutre('fer', Q, (0, yy, -zc + zmur), (0, yy, -l / 2 - .02), .07, -.035, .035, GRIS, .006, haut=(1, 0, 0), dens=6); s.b('fer', G, u, y + yy, zmur + .012, .2, .26, .024, GRIS, .005, dens=8, seul=(0, 1)); s.boulons(G, [(u + a * .07, y + yy + t * .09, zmur + .024) for a in (-1, 1) for t in (-1, 1)])
        if tirant: f.tube('zinc', G, [(u, y + hh / 2 + .65, zmur + .01), (u, y + hh / 2 + .03, zc + l * .3)], .009, ZINC, 4, 3, seul=(0, 1)); s.b('zinc', G, u, y + hh / 2 + .65, zmur + .012, .1, .1, .024, ZINC, .005, seul=(0,))
        f.coulure(G, u - .12, u + .12, y - hh / 2 + .15, .9, 1.2)
    # ------------------------------------------------------------ rez-de-chaussee
    def salle(s, x0, x1, y1, prof, sol, murs, plaf, fond=None, zf=-.12, G=None, zsol=.03, dens=5, lampes=1, te='#ffe0b0', force=1.):   # piece peu profonde derriere la vitrine ; fond : (famille, zone)
        G = s.G if G is None else G; zb = zf - prof; q = s.quad; q('carreaux', G, [[x0, zsol, zf], [x1, zsol, zf], [x0, zsol, zb], [x1, zsol, zb]], (0, 1, 0), None, sol, dens); q('enduit', G, [[x0, y1, zf], [x1, y1, zf], [x0, y1, zb], [x1, y1, zb]], (0, -1, 0), None, plaf, 4)
        q('enduit', G, [[x0, zsol, zb], [x0, zsol, zf], [x0, y1, zb], [x0, y1, zf]], (1, 0, 0), None, murs, 4); q('enduit', G, [[x1, zsol, zf], [x1, zsol, zb], [x1, y1, zf], [x1, y1, zb]], (-1, 0, 0), None, murs, 4)
        if fond: s.face(fond[0], G, x0, zsol, x1, y1, zb, fond[1], '#ffffff', dens)
        else: s.face('enduit', G, x0, zsol, x1, y1, zb, None, murs, dens)
        for i in range(lampes): x = x0 + (x1 - x0) * (i + .5) / lampes; la = min(.55, (x1 - x0) / lampes * .4); s.quad('lampe', G, [[x - la, y1 - .05, zf - prof * .35], [x + la, y1 - .05, zf - prof * .35], [x - la, y1 - .05, zf - prof * .35 + .13], [x + la, y1 - .05, zf - prof * .35 + .13]], (0, -1, 0), s.bl, lin(te) * force, 4, (0, 1))
    def montants(s, G, x0, x1, ba, yh, z, col, mat='tole', la=.06, pr=.075, trav=(), dens=7):
        for a, e in (((x0 + la / 2, ba, z), (x0 + la / 2, yh, z)), ((x1 - la / 2, yh, z), (x1 - la / 2, ba, z)), ((x0, yh - la / 2, z), (x1, yh - la / 2, z)), ((x0, ba + la / 2, z), (x1, ba + la / 2, z)), *(((x0, y, z), (x1, y, z)) for y in trav)): s.f.poutre(mat, G, a, e, la, 0, pr, col, .009, dens=dens)
    def vitre(s, G, x0, x1, ya, y1, z): s.f.nappe('verre', G, [[[x0, ya, z], [x1, ya, z]], [[x0, y1, z], [x1, y1, z]]], np.full((2, 2, 3), (0, 0, 1.)), [[[0, 0], [1.3, 0]], [[0, 2.5], [1.3, 2.5]]], '#ffffff', 4)
    def porte(s, G, x0, x1, yh, z, col, plein=None, poignee=True):   # porte vitree a deux battants, ou pleine
        x = (x0 + x1) / 2; s.montants(G, x0, x1, 0, yh, z, col)
        if plein is None: [s.f.poutre('zinc', G, (x + sg * .025, .07, z), (x + sg * .025, yh - .06, z), .04, 0, .05, ZINC, .006, dens=6) for sg in (-1, 1)]; s.vitre(G, x0 + .06, x1 - .06, .1, yh - .06, z + .03); s.face('article', G, x + .1, 1.42, min(x + .48, x1 - .08), 1.57, z + .045, s.Z['ouvert'], '#ffffff', 8, (0, 1))
        else: s.face('tole', G, x0 + .05, .02, x1 - .05, yh - .05, z + .03, None, plein, 10)
        poignee and s.f.tube('zinc', G, [(x + .07, .95, z + .05), (x + .07, .95, z + .1), (x + .07, 1.3, z + .1), (x + .07, 1.3, z + .05)], .012, ZINC, 5, 5, seul=(0,)); s.b('zinc', G, x, .015, z + .16, x1 - x0, .03, .3, ZINC, .006, 'xXYZ', 8)
    def rideau_fer(s, G, x0, x1, yb, yh, col, z=-.1):
        P, N, U = [], [], []; m = max(5, round((yh - yb) / .12))
        for a in range(m):
            ya, pa = yb + (yh - yb) * a / m, (yh - yb) / m
            for v, dz, ny in ((.0, -.012, -.8), (.3, .012, -.2), (.75, .012, .35), (.98, -.012, .8)): P.append([[x0, ya + v * pa, z + dz], [x1, ya + v * pa, z + dz]]); N.append([[0, ny, 1]] * 2); U.append([[x0, ya + v * pa], [x1, ya + v * pa]])
        s.f.nappe('tole', G, P, N, U, col, 12, lod=(None, ([0, len(P) - 1], None, (0, 0, 1)), ([0, len(P) - 1], None, (0, 0, 1)))); s.b('zinc', G, (x0 + x1) / 2, yb + .03, z + .01, x1 - x0, .07, .05, ZINC, .008, dens=7); [s.b('zinc', G, x, (yb + yh) / 2, z + .01, .045, yh - yb, .07, ZINC, .006, 'xXZ', 5, (0, 1)) for x in (x0, x1)]
    def emb(s, i): p0, p1 = s.Z['pack0'], s.Z[f'pack{i}']; return (p1[0] - p0[0], p1[1] - p0[1], 1)
    def rangee(s, G, xa, xb, y, z, ha=1., plein=.93, noms=('paquet', 'paquet', 'bouteille', 'canette')):
        r = s.r; x = xa; k = int(r() * 12); reste = 0
        while x < xb - .06:
            if reste <= 0: k = int(r() * 12); reste = 1 + int(r() * 4); nom = noms[int(r() * len(noms))]; e = (.85 + .4 * r()) * ha
            la = dict(paquet=.13, bouteille=.085, canette=.075)[nom] * e
            if r() < plein: s.f.pose(nom, X(G, T(x + la / 2, y, z + (r() - .5) * .03), RY((r() - .5) * .25), ECH(e, e, e)), np.ones(3) * (.9 + .2 * r()), s.emb(k))
            x += la + .012; reste -= 1
    # ------------------------------------------------------------ toit
    def toit(s, mat='beton', col=None, avant=None, dalle=None, dens=12, pagode=False):   # dalle, garde-corps plein de 80 cm, chaperon, machines cachees derriere, antennes
        f, H, w, d, F = s.f, s.H, s.w, s.d, s.F; col = s.mur * .97 if col is None else col; s.quad('beton', F, [[-w / 2, H + .06, d / 2], [w / 2, H + .06, d / 2], [-w / 2, H + .06, -d / 2], [w / 2, H + .06, -d / 2]], (0, 1, 0), None, s.toi * 2.2 if dalle is None else dalle, 2)
        for i in range(4):
            hp = .28 if pagode and i != 2 else .8; G = s.G4[i]; l = d if i % 2 else w; m = mat if i == 0 or avant is None else 'beton'; f.plan(m, G, -l / 2, H, l / 2, H + hp, 0, col, duv=(i * 2.1, .4), dens=dens if i == 0 else 2); f.plan('beton', X(G, T(0, 0, -.2), RY(math.pi)), -l / 2 + .2, H + .06, l / 2 - .2, H + hp, 0, col * .85, dens=2); f.poutre('zinc', G, (-l / 2 - .03, H + hp, -.1), (l / 2 + .03, H + hp, -.1), .28, -.02, .035, ZINC, .003, 0, 2, haut=(0, 1, 0), bouts=(i == 0, i == 0), dens=5)
        if pagode: [s.b('beton', F, sg * (w / 2 - .1), H + .55, -d / 4 - .1, .2, .56, d / 2 - .2, col * .85, .01, 'xXYZz', 2) for sg in (-1, 1)]
        f.coulure(s.G, -w / 2, w / 2, H + hp - .03 if pagode else H + .77, .55, 1.)
    def machines(s, saute=lambda x, z: False, sens=1):
        P = []
        for x, y, z in s.M['machines'][::sens]:   # la maquette les pose au hasard, parfois l'une dans l'autre : la deuxieme se range contre la premiere
            if saute(x, z): continue
            for _ in range(3):
                for a, c in P:
                    i, j = 1.1 - abs(x - a), .8 - abs(z - c)
                    if min(i, j) > .03: x, z = (x + (1 if x > a else -1) * i, z) if i < j else (x, z + (1 if z > c else -1) * j)
            P.append((x, z)); s.b('tole', s.F, x, s.H + .46, z, 1.1, .8, .8, s.var('#c9c2b4', .1), .02, 'xXYZz', 3, (0, 1))
    def antennes(s, bouge=lambda x: x, base=0.):
        for i, (x, hh, z) in enumerate(s.M['antennes']):
            f, F, H = s.f, s.F, s.H; x = bouge(x); ba = base(x) if callable(base) else base; f.tube('fer', F, [(x, H + .05 + ba, z), (x, H + hh, z)], .022, GRIS, 5, 3, seul=None); [f.tube('zinc', F, [(x - .6 + k * .1, H + 2 + k * .28, z), (x + .6 - k * .1, H + 2 + k * .28, z)], .01, ZINC, 4, 2, seul=(0, 1)) for k in range(4)]; f.tube('zinc', F, [(x, H + 1.9, z + .03), (x, H + 2.95, z + .03)], .011, ZINC, 4, 2, seul=(0,)); s.cable(F, [(x + .03, H + hh * .7, z), (x + .05, H + hh * .4, z - .02), (x + .03, H + .5 + ba * .5, z - .03), (x + .2, H + .07 + ba, z - .15)], .007)
    def accroche(s, x, y, x0, x1):   # cable de la rue qui arrive devant une baie : une barre scellee de part et d'autre, et son anneau
        s.b('fer', s.G, (x0 + x1) / 2, y, .03, x1 - x0, .07, .05, '#4a4650', .006, 'xXyYZ', 5, (0, 1)); [s.b('zinc', s.G, v, y, .02, .12, .16, .04, ZINC, .006, 'xXyYZ', 5, (0,)) for v in (x0 + .06, x1 - .06)]; s.anneau('zinc', X(s.G, T(x, y, .05)), [(.06, 0), (.06, .02), (.03, .02), (.03, 0)], ZINC, 8, 6, (0,))
    def citerne(s, genre, col, chapeau, pieds=None):   # rayon 1,15 m, cuve de 1,70 m sur quatre pieds de 90 cm
        f, F = s.f, s.F; z, y = s.d / 2 - 2, s.H + .06; y1 = s.H + .9; C = X(F, T(0, y1, z)); pi = col * .8 if pieds is None else lin(pieds)
        for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1)): f.poutre('fer', F, (a * .9, y, z + e * .9), (a * .7, y1, z + e * .7), .12, -.06, .06, pi, .008, haut=(a, 0, e), dens=5); s.b('beton', F, a * .9, y + .05, z + e * .9, .3, .1, .3, '#8a8690', .01, 'xXYZ', 4, (0, 1))
        for a, e in (((-.86, .15, .86), (.74, .78, .74)), ((.86, .15, .86), (-.74, .78, .74))): f.tube('fer', F, [(a[0], y + a[1], z + a[2]), (e[0], y + e[1], z + e[2])], .016, pi, 4, 3, seul=(0, 1))
        if genre == 'cuve': f.tour_('tole', C, [(0, 0), (1.12, 0), (1.15, .03), (1.15, 1.67), (1.17, 1.7)], col, 20, 8, seul=None); [f.tour_('tole', C, [(1.15, v - .035), (1.185, v - .02), (1.185, v + .02), (1.15, v + .035)], col * .86, 20, 6, seul=(0, 1)) for v in (.12, .6, 1.1, 1.58)]; f.tour_('tole', C, [(1.3, 1.66), (1.3, 1.72), (.3, 2.16), (.2, 2.2), (.2, 2.3), (0, 2.32)], chapeau, 20, 6, seul=None)
        if genre == 'bois':
            n = 24; t = np.linspace(0, 2 * math.pi, 2 * n + 1); R_ = np.array([1.15 - .018 * (i % 2) for i in range(2 * n + 1)]); P = np.array([[[q * math.sin(v), yy, q * math.cos(v)] for q, v in zip(R_, t)] for yy in (0, 1.7)]); cc = np.array([[col * (.62 if i % 2 else .9 + .2 * ((i * 7) % 5) / 5) for i in range(2 * n + 1)]] * 2); f.nappe('bois', C, P, [[[math.sin(v), 0, math.cos(v)] for v in t]] * 2, [[[yy, v * 1.15] for v in t] for yy in (0, 1.7)], cc, 9, lod=(None, ([0, 1], list(range(0, 2 * n, 4)) + [2 * n], None), ([0, 1], list(range(0, 2 * n, 8)) + [2 * n], None)))
            for v in (.15, .5, .85, 1.2, 1.55): f.tour_('fer', C, [(1.15, v - .03), (1.168, v - .03), (1.168, v + .03), (1.15, v + .03)], '#4a4650', 20, 5, seul=(0, 1))
            f.tour_('bois', C, [(.9, 1.69), (1.3, 1.7), (1.3, 1.75), (0, 2.3)], chapeau, 16, 7, seul=None); f.tour_('bois', C, [(0, 0), (1.14, 0)], col * .5, 14, 3, seul=None)
        if genre == 'carree':   # reservoir de plastique a coins ronds, panneaux bombes
            for k, v in enumerate((0, .57, 1.14)): a = contour_rond(2.1, 2.1, .6, 3); a = np.r_[a, a[:1]]; no = norme(a); P = np.array([np.c_[a[:, 0] * q, np.full(len(a), v + yy), a[:, 1] * q] for yy, q in ((.0, .97), (.06, 1.03), (.5, 1.03), (.56, .97))]); N = np.array([np.c_[no[:, 0], np.full(len(a), q), no[:, 1]] for q in (-.5, -.1, .1, .5)]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; f.nappe('laque', C, P, N, np.array([np.c_[u, np.full(len(a), yy)] for yy in (0, .06, .5, .56)]), col * (.94 + .04 * k), 8)
            f.tour_('laque', C, [(0, .0), (1.05, 0)], col * .6, 14, 3, seul=(0, 1)); f.tour_('laque', C, [(1.18, 1.68), (1.2, 1.74), (.9, 1.92), (.3, 2.02), (0, 2.03)], chapeau, 16, 6, seul=None)
        for sg in (-1, 1): f.tube('fer', C, [(sg * .16 + .5, -.84, 1.17), (sg * .16 + .5, 1.8, 1.17)], .014, GRIS, 4, 3, seul=(0, 1))
        for k in range(8): f.tube('fer', C, [(.34, -.6 + k * .3, 1.17), (.66, -.6 + k * .3, 1.17)], .01, GRIS, 4, 3, seul=(0,))
        f.tube('zinc', C, [(-.4, .02, .5), (-.4, -.5, .6), (-.4, -.78, 1.2), (-.4, -.78, 1.7)], .05, ZINC, 6, 4, seul=(0, 1))
    def cabane(s, murs, toit, mat='bois', fen='store', porte=None, te='#ffc878'):   # cabane de toit 3,2 x 2 x 2,6 m, toit de tole penche
        f, F, H = s.f, s.F, s.H; z = s.d / 2 - 1.9; y = H + .06; Q = X(F, T(.4, 0, z)); f_ = X(Q, T(0, 0, 1.3)); x0, x1, ya, y1 = -1.1, .4, H + .75, H + 1.6; n = 16
        f.plan(mat, f_, -1.6, y, 1.6, H + 1.98, 0, murs, [(x0, ya, x1, y1)], dens=10)
        if mat == 'bois': [f.poutre('bois', f_, (x, y, 0), (x, H + 1.97, 0), .045, 0, .022, murs * .8, .004, dens=5, seul=(0,)) for x in np.linspace(-1.5, 1.5, 11) if not x0 - .03 < x < x1 + .03]
        for a, l in ((1, 2.6), (3, 2.6), (2, 3.2)): f.plan(mat, X(Q, RY(a * math.pi / 2), T(0, 0, 1.3 if a == 2 else 1.6)), -l / 2, y, l / 2, H + 1.98, 0, murs * .9, dens=3)
        s.fenetre(f_, (x0 + x1) / 2, ya, x1 - x0, y1 - ya, fen, tab='bois', coltab=murs, prof=.1, te=te)
        xp = 1.05; s.face('bois', f_, xp - .36, y + .02, xp + .36, H + 1.85, .012, None, (lin(porte) if porte else murs * .6), 7); [f.poutre('bois', f_, a, e, .07, 0, .035, murs * 1.15, .006, dens=5, seul=(0, 1)) for a, e in (((xp - .39, y, 0), (xp - .39, H + 1.9, 0)), ((xp + .39, H + 1.9, 0), (xp + .39, y, 0)))]; s.b('laiton', f_, xp - .27, H + .95, .03, .05, .1, .04, '#c9962e', .006, seul=(0,))
        R_ = X(F, T(.4, H + 2.15, z + .2), RX(.12)); m = 24; xs = np.linspace(-1.85, 1.85, 2 * m + 1)   # tole ondulee
        for dy, sg in ((.06, 1), (-.0, -1)): P = np.array([[[x, dy + .018 * (1 if i % 2 else -1), zz] for i, x in enumerate(xs)] for zz in (1.7, -1.7)]); f.nappe('tole', R_, P, np.full(P.shape, (0, float(sg), 0)), P[..., [0, 2]], toit * (1 if sg > 0 else .6), 6 if sg > 0 else 3, lod=(None, ([0, 1], [0, 2 * m], None), ([0, 1], [0, 2 * m], None)), seul=None if sg > 0 else (0, 1))
        s.b('bois', R_, 0, .0, 1.69, 3.7, .11, .03, toit * .8, .005, 'yYZ', 6); [s.b('bois', R_, sg * 1.84, .0, 0, .03, .11, 3.38, toit * .8, .005, 'xX', 4, (0, 1)) for sg in (-1, 1)]
    def serre(s, col):   # serre potagere, meme emprise que la cabane de la maquette : chassis blanc, vitres vertes, toit a deux pans, plantes et lampes chaudes
        f, F, H = s.f, s.F, s.H; z = s.d / 2 - 1.9; y = H + .06; Q = X(F, T(.4, 0, z)); a, p = 1.6, 1.3; yb, ys, yf = y + .5, H + 1.98, H + 2.42
        for i in range(4):
            l = a if i % 2 == 0 else p; G = X(Q, RY(i * math.pi / 2), T(0, 0, p if i % 2 == 0 else a)); s.b('bois', G, 0, y + .25, -.03, 2 * l, .5, .06, '#8a5a3a', .006, 'YZ', 6, {'Z': (0, 1), 'Y': (0,)}); m = 6 if i == 0 else 4 if i % 2 else 3
            for q in range(m):   # vitres : chaque carreau a sa lueur
                x0, x1 = -l + 2 * l * q / m, -l + 2 * l * (q + 1) / m; t = ((.42, .78, .40), (.62, .86, .46), (.34, .66, .42), (.95, .80, .42))[(q * 3 + i) % 4]; s.face('rideau_allume' if i == 0 else 'laque', G, x0, yb, x1, ys, -.05, s.bl if i == 0 else None, np.array(t) * (.55 if i == 0 else .5), 5, None if i == 0 else (0, 1))
            i and s.face('laque', G, -l, yb, l, ys, -.05, None, np.array((.5, .74, .42)) * .5, 5, (2,) if i != 2 else ())
            for q in range(m + 1): x = -l + 2 * l * q / m; s.b('laque', G, min(max(x, -l + .03), l - .03), (yb + ys) / 2, 0, .06, ys - yb, .05, col, .005, 'xXZ', 6, {'Z': None if i == 0 else (0, 1), 'x': (0,), 'X': (0,)})
            for v in (yb, (yb + ys) / 2 + .15, ys): s.b('laque', G, 0, v, .004, 2 * l, .06, .05, col, .005, 'yYZ', 6, {'Z': (0, 1), 'y': (0,), 'Y': (0,)})
        for sg in (-1, 1):   # deux pans vitres, faitage de gauche a droite
            ze = p + (.42 if sg > 0 else .1); ye = yf - (yf - ys + .02) * ze / (p + .1); P = [[-a - .08, ye, sg * ze], [a + .08, ye, sg * ze], [-a - .08, yf, 0], [a + .08, yf, 0]]; P = P if sg > 0 else [P[1], P[0], P[3], P[2]]; n_ = norme(np.array([0, p, sg * (yf - ys)])); s.quad('laque', Q, P, n_, None, np.array((.62, .84, .74)) * .75, 5)
            [f.poutre('laque', Q, (x, ye + .01, sg * ze), (x, yf + .02, 0), .05, 0, .03, col, .005, haut=(0, 1, 0), dens=4, seul=(0, 1)) for x in np.linspace(-a, a, 5)]
            s.quad('laque', Q, [[sg * a, ys, sg * p], [sg * a, ys, -sg * p], [sg * a, yf, 0], [sg * a, yf, 0]], (sg, 0, 0), None, np.array((.5, .75, .6)) * .6, 4)
        f.poutre('laque', Q, (-a - .1, yf, 0), (a + .1, yf, 0), .1, -.02, .05, col, .006, haut=(0, 1, 0), dens=5, seul=(0, 1)); G = X(Q, T(0, 0, p)); s.plantes(G, -.95, yb + .33, .13, 2, 0, '#b8603a', 1.15); s.plantes(G, .75, yb + .33, .13, 2, 1, '#2f8f8a', 1.15); [f.tour_('lampe' if 0 else 'caissonb', X(G, T(x, ys - .3, -.02)), [(.0, -.09), (.08, -.05), (.1, .02), (.05, .09), (0, .1)], '#ffc46a', 8, 5, seul=(0, 1)) for x in (-.8, .3)]
    # ------------------------------------------------------------ balcons : dalle a 46 cm du sol de l'etage, avancee 95 cm, garde-corps a 92 cm ; chacun le sien
    def balcon(s, G, x, y, l, genre, col, dalle, prof=.95, cote=(True, True), acc=None, leger=False):
        """y : bas de l'etage ; genre : barres, plein, lisses, grille, croix, ondule, verre, bandes"""
        f, r = s.f, s.r; zr = prof - .03; col = lin(col); acc = col if acc is None else lin(acc); s.b('beton', G, x, y + .055, prof / 2, l, .13, prof, dalle, .006 if leger else .014, 'yYZ' if leger else 'xXyYZ', 7, {'y': None, 'Y': (0, 1), 'Z': None} if leger else None); f.coulure(X(G, T(0, 0, prof)), x - l / 2, x + l / 2, y + .1, .1, .8)
        for sg in () if leger else (-1, 1): f.poutre('fer', G, (x + sg * (l / 2 - .16), y - .3, .02), (x + sg * (l / 2 - .16), y - .0, .5), .05, -.02, .02, col * .6, .004, haut=(1, 0, 0), dens=4, seul=(0, 1))
        pans = [(G, x, l, zr)] + [(X(G, T(x + sg * l / 2, 0, prof / 2), RY(sg * math.pi / 2)), 0, prof - .06, -.03) for k, sg in enumerate((-1, 1)) if cote[k]]; h0, h1 = y + .13, y + 1.06
        for i, (P, c, a, z) in enumerate(pans):
            av = i == 0; s.b('fer', P, c, h1, z + .003, a, .05, .05, col, .006, 'YZ', 6, (0, 1) if av else (0,)) if leger else f.poutre('fer', P, (c - a / 2, h1, z), (c + a / 2, h1, z), .05, -.025, .03, col, .008, dens=6, bouts=(av, av))
            if genre in ('barres', 'croix', 'lisses', 'grille', 'verre'): f.poutre('fer', P, (c - a / 2, h0 + .08, z), (c + a / 2, h0 + .08, z), .035, -.015, .02, col, .005, dens=5, seul=(0,) if leger else (0, 1)); [s.b('fer', P, c + q * (a / 2 - .02), (h0 + h1) / 2, z, .04, h1 - h0, .04, col, .005, 'xXZ', 5, (0,) if leger else None) for q in (-1, 1)]
            if genre == 'barres':
                n = max(3, round(a / .135)); [s.b('fer', P, c - a / 2 + (j + 1) * a / (n + 1), (h0 + h1) / 2 + .04, z, .022, h1 - h0 - .12, .022, col, .002, 'xXZ', 5, (0,)) for j in range(n)]; m = max(2, round(a / .28)); [s.face('fer', P, c - a / 2 + (j + .5) * a / m - .02, h0 + .09, c - a / 2 + (j + .5) * a / m + .02, h1 - .02, z + .012, None, col, 4, (1, 2)) for j in range(m)]
            if genre == 'croix':
                n = max(1, round(a / .48)); [f.tube('fer', P, [(c - a / 2 + (j + .5 - q * .5) * a / n, h0 + .1, z + q * .008), (c - a / 2 + (j + .5 + q * .5) * a / n, h1 - .02, z + q * .008)], .012, col, 4, 4, seul=(0, 1)) for j in range(n) for q in (-1, 1)]; [s.b('fer', P, c - a / 2 + j * a / n, (h0 + h1) / 2, z, .028, h1 - h0, .028, col, .003, 'xXZ', 4, (0, 1)) for j in range(1, n)]
                av and [f.tour_('laiton', X(P, T(c - a / 2 + (j + .5) * a / n, (h0 + h1) / 2 + .04, z + .012), RX(math.pi / 2)), [(.05, 0), (.045, .015), (0, .02)], acc, 8, 5, seul=(0,)) for j in range(n)]
            if genre == 'lisses': [f.poutre('bois' if av else 'fer', P, (c - a / 2, h0 + .2 + j * .2, z), (c + a / 2, h0 + .2 + j * .2, z), .13, -.01, .018, acc * (.9 + .2 * ((j * 7 + i) % 3) / 3), .005, dens=6) for j in range(4)]
            if genre == 'grille': s.face('vignette', P, c - a / 2 + .02, h0 + .09, c + a / 2 - .02, h1 - .02, z, [s.Z['grillage'][0], s.Z['grillage'][1], s.Z['grillage'][0] + (s.Z['grillage'][2] - s.Z['grillage'][0]) * min(1, a / 1.9), s.Z['grillage'][3]], col, 6)
            if genre == 'verre': s.face('tole', P, c - a / 2 + .03, h0 + .11, c + a / 2 - .03, h1 - .03, z - .012, None, acc, 7); [s.b('fer', P, c - a / 2 + a * q, (h0 + h1) / 2, z, .035, h1 - h0, .035, col, .004, 'xXZ', 5, (0,) if leger else (0, 1)) for q in ((1 / 3, 2 / 3) if av else (.5,))]
            if genre in ('plein', 'bandes', 'ondule'):
                if genre == 'ondule': n = max(4, round(a / .15)); xs = np.linspace(c - a / 2, c + a / 2, 2 * n + 1); Q = np.array([[[q, yy, z + .008 * (1 if k % 2 else -1)] for k, q in enumerate(xs)] for yy in (h0, h1)]); N = np.array([[[0, 0, 1.]] * len(xs)] * 2); f.nappe('tole', P, Q, N, Q[..., :2], acc, 7, lod=(None, ([0, 1], [0, 2 * n], None), ([0, 1], [0, 2 * n], None)))
                else: s.face('enduit' if genre == 'plein' else 'tole', P, c - a / 2, h0, c + a / 2, h1, z + .012, None, acc, 8, None if av or not leger else (0, 1))
                s.face('enduit' if genre == 'plein' else 'tole', X(P, T(c, 0, z - .02), RY(math.pi)), -a / 2, h0, a / 2, h1, 0, None, acc * .8, 3, (0,) if leger else (0, 1))
                if genre == 'bandes' and av: [f.poutre('tole', P, (c - a / 2, h0 + q, z + .012), (c + a / 2, h0 + q, z + .012), .12, 0, .012, col, .004, dens=7) for q in (.24, .6)]
    def linge(s, garde=lambda i, q: True, corde=True, dens=6, motif=lambda i, q: None):   # meme place que la maquette, avec la forme d'un vrai vetement
        F, f = s.F, s.f; rangs = {}
        for i, q in enumerate(s.M['linge']):
            a, b_, c, e = (np.array(v) for v in q[:4])
            if not garde(i, q): continue
            z_ = s.Z[f'linge{(i * 7 + s.n) % 5}']; n_ = np.cross(b_ - a, e - a); n_ = n_ / np.linalg.norm(n_); m_ = motif(i, q); s.quad(m_[0], F, [a, b_, e, c], n_, m_[1], m_[2], dens) if m_ else s.quad('vignette', F, [a, b_, e, c], n_, z_, np.array(q[4]) * .8 + .12, dens); rangs.setdefault((round(e[1], 1), round(e[2] if abs(n_[2]) > .7 else e[0], 1), abs(n_[2]) > .7), []).append((e, c))
        for (y, v, av), l in rangs.items() if corde else ():
            k = 0 if av else 2; xs = sorted([p[k] for q in l for p in q]); g = []
            for x in xs:
                if g and x - g[-1][1] < .9: g[-1][1] = x
                else: g.append([x, x])
            for x0, x1 in g: P = lambda x: (x, y + .012, v) if av else (v, y + .012, x); f.tube('plastique', F, [P(x0 - .08), P((x0 + x1) / 2), P(x1 + .08)], .006, '#e8e4da', 4, 2, seul=(0, 1)); haut = y > s.H - 1.05; [f.tube('fer', F, [P(x_), (P(x_)[0], y - 1.15, P(x_)[2]) if haut else (*(P(x_)[:2]), s.d / 2 + .0) if av else (s.w / 2 * np.sign(v), P(x_)[1], x_)], .008, GRIS, 4, 2, seul=(0,)) for x_ in (x0 - .08, x1 + .08)]
    def marquises(s, cols, tombe=.12, dx=lambda q: 0., k_=lambda q: 1.):   # petits auvents d'une facade a escalier : entiers, etroits ou retires, pour que la volee passe
        for i, q in enumerate(s.M['auvents']):
            k = int((q[1] - s.y0) // s.h); a, e = q[0] + dx(q), q[3] * k_(q)
            if abs(q[0]) < .5: continue
            if q[0] < 0 and k % 2:   # la volee passe devant : une applique qui eclaire les marches, plutot qu'un auvent rogne
                x, y = q[0] - .46, q[1] - .08; s.b('fer', s.G, x, y + .06, .26, .04, .04, .52, GRIS, .004, 'xXyYZ', 4, (0, 1)); s.b('laque', s.G, x, y, .5, .24, .2, .2, lin(cols[0]) * .8, .02, 'xXyYZ', 6, (0, 1, 2)); s.quad('lampe', s.G, [[x - .09, y - .105, .42], [x + .09, y - .105, .42], [x - .09, y - .105, .58], [x + .09, y - .105, .58]], (0, -1, 0), s.bl, '#ffe0a0', 5, (0, 1)); continue
            if q[0] < 0: a, e = q[0] - .1, q[3] - .2
            s.toile(s.G, a, e, q[1] + .17, q[1] - .15, .02, .6, lin(cols[i % len(cols)]), tombe)
    def plantes(s, G, x, y, z, n=1, k=0, pot='#b8603a', e=1.):   # jardiniere et feuillage
        s.b('bois', G, x, y + .1, z, .62 * n, .2, .2, lin(pot), .01, 'xXYZ', 6); [s.f.pose(f'geranium{(k + i) % 2}', X(G, T(x + (i - (n - 1) / 2) * .6, y + .2, z), ECH(e, e, e))) for i in range(n)]
    def palme(s, G, x, y, z, h=.9, pot='#2f8f8a', n=7, seul=None):   # grande plante en pot : feuilles retombantes
        f = s.f; f.tour_('bois', X(G, T(x, y, z)), [(.11, 0), (.16, .22), (.17, .26), (.13, .26), (.12, .22), (0, .22)], lin(pot), 8, 6); a, b_, c, e = s.Z['feuille0']
        for i in range(n):
            t = i * 2.4 + s.r(); L = h * (.7 + .4 * s.r()); d = np.array([math.sin(t), 0, math.cos(t)]); o = np.array([math.cos(t), 0, -math.sin(t)]) * .075; P = [[x, y + .22, z] + d * (u * L * .62) + [0, L * (1.25 * u - .75 * u * u), 0] + sg * o * (1.3 if u > .2 else .6) for u in (0, .5, 1) for sg in (-1, 1)]; f.nappe('divers', G, np.array(P).reshape(3, 2, 3), np.full((3, 2, 3), (0, 1, .4)), [[[a + (c - a) * q, b_ + (e - b_) * v] for q in (0, 1)] for v in (0, .5, 1)], '#7fd08a', 5, mini=(0, 0, .05), seul=seul, lod=(None, None, ([0, 2], [0, 1], None)))
    def cartons(s, G=None, garde=lambda q: True):   # cageots et cartons, a la place de la maquette
        G = s.F if G is None else G
        for i, q in enumerate(s.M['cartons']):
            if not garde(q): continue
            x, y, z, a, h, an = q; M = X(G, T(x, y, z), RY(an)); col = lin(('#c98d52', '#d9a86a', '#4aa0b8', '#d86a5a')[i % 4]); b_ = -h / 2
            if i % 2: s.b('bois', M, 0, 0, 0, a, h, .4, col, .008, 'xXYZ', 6); s.b('papier' if False else 'bois', M, 0, 0, .2, .07, h * .98, .006, col * 1.5, .001, 'Z', 5, (0,))
            else: [s.b('bois', M, 0, b_ + h * (k + .5) / 2, 0, a * (1 - .06 * k), h / 2 - .012, .4 * (1 - .08 * k), col * (1 - .15 * k), .006, 'xXYZ', 6) for k in range(2)]; [s.b('bois', M, 0, b_ + h * v, .2, a * .96, .035, .01, NOIR, .002, 'Z', 5, (0,)) for v in (.16, .33, .66, .83)]
    def velo(s, G, x, y, z, col, an=0.):
        f = s.f; M = X(G, T(x, y, z), RY(an)); R_ = .31
        for sg in (-1, 1): f.tube('plastique', M, [(sg * .5 + R_ * math.cos(t), R_ + .02 + R_ * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 15)], .018, NOIR, 5, 3); [f.tube('zinc', M, [(sg * .5 + .3 * math.cos(t), R_ + .02 + .3 * math.sin(t), 0), (sg * .5 - .3 * math.cos(t), R_ + .02 - .3 * math.sin(t), 0)], .004, ZINC, 3, 2, seul=(0,)) for t in np.linspace(0, math.pi, 7)[:-1]]
        A = [(-.5, .33), (-.08, .3), (.36, .78), (-.2, .74)]
        for a, b_ in ((A[0], A[1]), (A[1], A[2]), (A[3], A[2]), (A[1], (-.24, .86)), (A[3], A[0]), ((.5, .33), (.33, .9))): f.tube('laque', M, [(*a, 0), (*b_, 0)], .016, col, 5, 4, seul=(0, 1))
        s.b('plastique', M, -.25, .88, 0, .22, .045, .11, NOIR, .01, 'xXyYZ', 6, (0,)); f.tube('zinc', M, [(.28, .93, .22), (.33, .95, .05), (.33, .95, -.05), (.28, .93, -.22)], .011, ZINC, 4, 3, seul=(0,))
    def parabole(s, G, x, y, z, R_=.38, an=.5, col='#e9e4da'):
        M = X(G, T(x, y, z), RY(an), RX(1.2)); s.f.tour_('laque', M, [(0, 0), (R_ * .5, .035), (R_ * .85, .1), (R_, .15), (R_ * .97, .15), (R_ * .5, .045), (0, .012)], col, 14, 7, seul=None); s.f.tube('zinc', M, [(0, .0, R_ * .8), (0, .34, .1)], .01, ZINC, 4, 3, seul=(0,)); s.b('plastique', M, 0, .35, .08, .06, .1, .06, NOIR, .006, dens=5, seul=(0,)); s.f.tube('fer', G, [(x, y, z), (x, y - .06, z - .12), (x, y - .06, 0)], .02, GRIS, 5, 4, seul=(0, 1))
    # ------------------------------------------------------------ toits et auvents de tuiles a coins releves
    def tuilage(s, M, xa, xb, z0, z1, ya, yb, col, leve=.35, ex=3, pas=.16, creux=.06, clip=None, lignes=(0, .3, .65, 1), dos=None, dens=8):
        """pan de tuiles canal : de (z0, ya) en haut a (z1, yb) en bas ; leve : coins releves au bord ; clip(v) : demi-largeur a la hauteur v"""
        f = s.f; n = max(8, round((xb - xa) / pas)); n += n % 2; xs = np.linspace(xa, xb, n + 1); L = len(lignes); an = math.atan2(ya - yb, z1 - z0); P = np.zeros((L, n + 1, 3)); N = np.zeros_like(P); c0 = (xa + xb) / 2; w2 = (xb - xa) / 2
        for i, v in enumerate(lignes):
            for j, x in enumerate(xs): q = x if clip is None else max(c0 - clip(v), min(c0 + clip(v), x)); ond = .026 * (1 if j % 2 else -1) * (clip is None or abs(q - x) < 1e-6); P[i, j] = q, ya + (yb - ya) * v - creux * math.sin(v * math.pi) + leve * abs((x - c0) / w2) ** ex * v * v + ond * math.cos(an), z0 + (z1 - z0) * v + ond * math.sin(an); N[i, j] = -2.4 * leve * np.sign(x - c0) * abs((x - c0) / w2) ** 2 * v, math.cos(an), math.sin(an)
        U = np.stack([P[..., 0] / 1.2, np.broadcast_to(np.array(lignes)[:, None] * math.hypot(z1 - z0, ya - yb) / 1.2, P.shape[:2])], 2); cc = np.array([[col * (1.12 if j % 2 else .72) for j in range(n + 1)] for i in lignes]); d1 = sorted({0, n, *[int(round(k * n / 8 / 2)) * 2 + 1 for k in range(0, 8)]} - {n + 1}); d2 = sorted({0, n, n // 2 | 1, n // 6, n - n // 6}); f.nappe('tuiles', M, P, N, U, cc, dens, lod=(None, ([0, L // 2, L - 1], d1, None), ([0, L - 1], d2, None)), mini=(0, 0, 0))
        if dos is not None: ci = [round(k * n / 10) for k in range(11)]; Q = P[::-1][[0, L // 2, -1]][:, ci].copy(); Q[..., 1] -= .13; f.nappe('bois', M, Q, np.full(Q.shape, (0, -math.cos(an), -.3)), np.stack([Q[..., 2], Q[..., 0]], 2), dos, 4, seul=(0, 1), lod=(None, ([0, 1, 2], [0, 2, 5, 8, 10], None), None), mini=(0, 0, 0))
        return P
    def auvent(s, G, y, w, e, col, bois, lanternes=True, bouts=True, tuile='#ffb43c', leve=.35, pas=.16, joues=False):   # meme pente que la maquette : 1,15 a 1,35 m de long, penche de 0,55
        f = s.f; a = (e + .35) / 2; z0, z1, ya, yb = e / 2 - .1 - a * .853, e / 2 - .1 + a * .853, y + .33 + a * .523, y + .33 - a * .523; z0 = max(z0, .0); P = s.tuilage(G, -w / 2 - .04, w / 2 + .04, z0, z1, ya, yb, col, leve, creux=.05, dos=bois * .55, pas=pas); bd = P[-1]; n = len(bd) - 1
        for i in range(8):   # rive de bois sous les tuiles, et bouts ronds
            j0, j1 = i * n // 8, (i + 1) * n // 8; f.poutre('bois', G, bd[j0] - [0, .09, .0], bd[j1] - [0, .09, 0], .1, -.05, .012, bois, .006, haut=(0, 0, 1), dens=6, bouts=(i == 0, i == 7), seul=None if i % 2 == 0 and 0 else (0, 1))
        f.nappe('bois', G, np.array([[q - [0, .15, -.0] for q in bd[[0, n // 2, n]]], [q - [0, .02, 0] for q in bd[[0, n // 2, n]]]]), np.full((2, 3, 3), (0, 0, 1.)), [[[0, q], [.1, q]][0] and [[0., q], [0., q + 1], [0., q + 2]] for q in (0, .1)], bois, 5, seul=(2,))
        if bouts: [f.tour_('tuiles', X(G, T(*(bd[j] + [0, -.005, .0])), RX(math.pi / 2 + .5)), [(.06, 0), (.058, .022), (0, .034)], lin(tuile), 6, 7, seul=(0,)) for j in range(1, n, 2)]
        f.poutre('bois', G, (-w / 2, y + .6, 0), (w / 2, y + .6, 0), .22, 0, .12, bois, .012, dens=8); [f.poutre('bois', G, (x, y - .05, .0), (x, y + .12, .62 * e), .09, -.045, .045, bois * .85, .008, haut=(1, 0, 0), dens=5, seul=(0, 1)) for x in np.linspace(-w / 2 + .25, w / 2 - .25, max(3, round(w / 1.3)))]
        if joues:   # bouts du dernier auvent fermes par une planche : sinon on voit le ciel a travers, de cote
            for sg in (-1, 1): e_ = bd[0 if sg < 0 else n]; Q = [(.01, y - .06), (e_[2] - .04, e_[1] - .24), (e_[2] - .04, e_[1] - .1), (.01, ya - .05)]; [f.facette('bois', X(G, T(sg * (w / 2 - .03) + o, 0, 0), RY(-r_ * math.pi / 2)), [(r_ * q, v) for q, v in Q], 0, bois * .8, 6) for r_, o in ((1, .012), (-1, -.012))]
        for sg in (-1, 1): f.tube('laque', G, [bd[0 if sg < 0 else n] - [sg * .05, .05, .1], bd[0 if sg < 0 else n] + [sg * .0, .03, .04], bd[0 if sg < 0 else n] + [sg * .03, .15, .08]], [.05, .04, .015], lin(tuile), 6, 6, seul=(0, 1))
        if lanternes: [s.lampion(G, sg * .36 * s.w, y - (.34 if y < 4 else .6), e - .02, .6 if y < 4 else 1., corde=y + .12) for sg in (-1, 1)]
    def lampion(s, G, x, y, z, e=1., col='#ff4a2c', corde=None): s.f.pose('lampion' if e > .55 else 'lampionnet', X(G, T(x, y, z), ECH(e, e, e)), lin(col) * 1.15); corde is not None and s.cable(G, [(x, corde, z), (x, y + .28 * e, z)], .008, '#2a1a1a', (0, 1))
    def pagode(s, col, bois, mur, or_='#ffc24a'):   # toit en pagode : mur bas de bois, quatre pans, aretes, deux cornes
        f, F, H = s.f, s.F, s.H; C = X(F, T(0, 0, s.d / 2 - 2.4)); w, d, y, h = s.w - .8, 4., H + .3, s.B['toit']['h'] * .7; W, D = w / 2 + .5, d / 2 + .5; m = min(W, D) * .999
        for i in range(4): a = (w - .4, 3.6)[i % 2]; f.plan('bois' if i == 0 else 'beton', X(C, RY(i * math.pi / 2), T(0, 0, (3.6, w - .4)[i % 2] / 2)), -a / 2, H + .06, a / 2, H + .6, 0, mur, dens=6 if i == 0 else 2)
        for i in range(4):
            A, B_ = (W, D) if i % 2 == 0 else (D, W); M = X(C, RY(i * math.pi / 2)); s.tuilage(M, -A, A, B_ - m, B_, y + h, y + .08, col, .27, 4, .18 if i in (0,) else .3, .2, clip=lambda v, A=A: A - m * (1 - v), lignes=(0, .2, .45, .7, .88, 1), dens=7 if i == 0 else 4)
            e = [(-A + 2 * A * u, y + .0 + .27 * abs(2 * u - 1) ** 4, B_ - .01) for u in np.linspace(0, 1, 9)]
            for a, b_ in zip(e, e[1:]): f.poutre('bois', M, a, b_, .13, -.06, .02, bois, .008, dens=6 if i == 0 else 3, seul=(0, 1))
            f.nappe('bois', M, [[(-A, y + .02, B_ - .02), (A, y + .02, B_ - .02)], [(-A + .7, y + .0, B_ - .7), (A - .7, y + .0, B_ - .7)]], np.full((2, 2, 3), (0, -1., 0)), [[[0, 0], [0, 2 * A]], [[.6, 0], [.6, 2 * A]]], bois * .5, 3, seul=(0, 1))
            f.tube('tuiles', M, [(A - m * (1 - v) - .0, y + h + (.08 - h) * v - .2 * math.sin(v * math.pi) + .27 * v * v + .05, B_ - m * (1 - v)) for v in (0, .2, .45, .7, .9, 1)] + [(A + .14, y + .5, B_ + .14)], [.09] * 5 + [.08, .03], col * .6, 6, 6, seul=(0, 1))
        u = W - m; f.tube('tuiles', C, [(-max(u, .3), y + h + .03, 0), (max(u, .3), y + h + .03, 0)], .12, col * .6, 7, 6, seul=(0, 1)) if u > .05 else None
        for sg in (-1, 1): f.tube('laque', C, [(sg * .3, y + h - .02, 0), (sg * .8, y + h + .02, 0), (sg * 1.15, y + h + .22, 0), (sg * 1.4, y + h + .6, 0)], [.09, .09, .07, .025], lin(or_), 7, 7)
    # ------------------------------------------------------------ escalier de fer en zigzag
    def escalier(s, col, panneau='barreaux', plat=None, marche=None):   # marche : teinte des marches, sinon celle des paliers
        f, G, w = s.f, s.G, s.w; x0, x1 = -w / 2 + 1., w * .12; l = x1 - x0 + 1.4; xm = (x0 + x1) / 2; plat = col * .7 if plat is None else plat; marche = plat * 1.1 if marche is None else marche
        for k in range(s.n):
            y = s.y0 + k * s.h; a, e = (x1, x0) if k % 2 else (x0, x1); s.b('tole', G, xm, y + .05, .55, l, .05, 1.1, plat, .006, 'yY', 7); [f.poutre('fer', G, (xm - l / 2, y + .05, z), (xm + l / 2, y + .05, z), .1, -.02, .02, col, .005, dens=6, bouts=(True, True)) for z in (1.085, .03)]; [f.poutre('fer', G, (xm + sg * l / 2, y + .05, .02), (xm + sg * l / 2, y + .05, 1.1), .1, -.02, .02, col, .005, haut=(1, 0, 0), dens=5) for sg in (-1, 1)]
            if k == s.n - 1: e -= .4 if e > a else -.4
            for z in (.1, 1.0): f.poutre('fer', G, (a, y + .1, z), (e, y + s.h, z), .2, -.03, .03, col * (1 if z > .5 else .8), .006, dens=7)
            for i in range(10): s.b('tole', G, a + (e - a) * (i + .5) / 10, y + .1 + (i + .5) * s.h / 10, .55, .3, .045, .86, marche, .005, {0: 'xXyYZ', 1: 'yYZ'}[0], 5, {c: (0,) if c in 'xX' else (0, 1, 2) if c == 'Z' else (0, 1) for c in 'xXyYZ'})
            for i in range(8): s.b('fer', G, x0 - .7 + i * l / 7, y + .57, 1.08, .035, .95, .035, col, .004, 'xXZ', 5); panneau != 'grille' and k and [s.b('fer', G, x0 - .7 + i * l / 7 + o, y + .57, 1.08, .02, .95, .02, col, .002, 'xXZ', 5, (0, 1)) for o in (-.17, .17) if 0 <= i * l / 7 + o <= l]
            f.tube('fer', G, [(xm - l / 2, y + .1, .04), (xm - l / 2, y + 1.05, .04), (xm - l / 2, y + 1.05, 1.08), (xm + l / 2, y + 1.05, 1.08), (xm + l / 2, y + 1.05, .04), (xm + l / 2, y + .1, .04)], .026, col, 5, 5)
            if panneau == 'grille' and k: z_ = s.Z['grillage']; [(s.face('vignette', G, xa_, y + .14, xb_, y + 1.0, 1.06, [z_[0], z_[1], z_[0] + (z_[2] - z_[0]) * (xb_ - xa_) / .9, z_[3]], col, 6), [s.b('fer', G, (xa_ + xb_) / 2, v, 1.07, xb_ - xa_, .025, .025, col, .003, 'yYZ', 5, (0, 1)) for v in (y + .14, y + 1.0)], [s.b('fer', G, v, y + .57, 1.07, .018, .86, .02, col, .002, 'xXZ', 5, (0,)) for v in (xa_, xb_)]) for xa_, xb_ in ((max(xm - l / 2, x0 - .7 + i * l / 7 - .18), min(xm + l / 2, x0 - .7 + i * l / 7 + .18)) for i in range(8))]; [s.face('vignette', X(G, T(xm + sg * l / 2, 0, .55), RY(sg * math.pi / 2)), -.52, y + .1, .52, y + 1.03, 0, [z_[0], z_[1], (z_[0] + z_[2]) / 2, z_[3]], col, 6) for sg in (-1, 1)]
            p = [(a, y + .95, 1.03), (e, y + s.h + .85, 1.03)]; d_ = (e - a) / 10; f.tube('fer', G, [(a + d_ * .4, y + .1 + .4 * s.h / 10 + .2, 1.02), (e - d_ * .4, y + .96 * s.h + .2, 1.02)], .014, col, 4, 4, seul=(0, 1))   # main courante basse, juste au-dessus du limon
            f.coulure(G, x0 - .7, x1 + .7, y + .0, 1.1, 1.)
        # la derniere volee s'arrete 40 cm plus tot, sur un palier au niveau du toit ; une echelle a crosses passe le garde-corps de 80 cm
        y = s.H; sg = 1 if s.n % 2 else -1; X1 = x1 if sg > 0 else x0; xa, xb = X1 - sg * .41, X1 + sg * .27; l = abs(xb - xa); xm = (xa + xb) / 2; xe = X1 - sg * .06; s.b('tole', G, xm, y + .03, .55, l, .05, 1.1, plat, .006, 'yY', 7, dict(Y=(0, 1, 2), y=(0, 1, 2))); [f.poutre('fer', G, (xm - l / 2, y + .03, z), (xm + l / 2, y + .03, z), .1, -.02, .02, col, .005, dens=6, bouts=(True, True), seul=(0, 1)) for z in (1.085, .03)]; f.poutre('fer', G, (xb, y + .03, .02), (xb, y + .03, 1.1), .1, -.02, .02, col, .005, haut=(1, 0, 0), dens=5, seul=(0, 1))
        zr = 1.06; f.tube('fer', G, [(xa + sg * .13, y + .3, zr), (X1, y + .34, zr), (xb - sg * .03, y + .16, zr), (xb - sg * .03, y + .16, .04)], .022, col, 5, 5, seul=(0, 1)); [s.b('fer', G, xa + sg * v, y + .19, zr, .03, .28, .03, col, .003, 'xXZ', 5, (0, 1)) for v in (.15, .3, .45)]   # lisse basse : la maquette n'a pas de rampe a cet endroit, une rampe haute depasserait sur la rue
        for q in (-.2, .2): f.tube('fer', G, [(xe + q, y + .05, .1), (xe + q, y + .95, .1), (xe + q, y + 1.06, -.02), (xe + q, y + 1.06, -.22), (xe + q, y + .95, -.34), (xe + q, y + .06, -.34)], .018, col, 5, 5, seul=(0, 1))
        for v in (.3, .55, .8): [f.tube('fer', G, [(xe - .2, y + v, z), (xe + .2, y + v, z)], .012, col, 4, 4, seul=(0,)) for z in (.1, -.34)]
    def soufflet(s, G, x, ya, yb, r_=.17, col=ZINC, z=.24):   # gros conduit d'inox de hotte
        f = s.f; f.tube('zinc', G, [(x, ya, -.1), (x, ya, z - .06), (x, ya + .12, z), (x, yb, z)], r_, lin(col), 10, 7, seul=None)
        for y in np.arange(ya + .9, yb, 1.1): f.tour_('zinc', X(G, T(x, y, z)), [(r_, -.03), (r_ + .015, -.02), (r_ + .015, .02), (r_, .03)], lin(col) * .8, 10, 6, seul=(0, 1)); s.b('fer', G, x, y, z / 2 - .05, .05, .05, z - .1, GRIS, .004, 'xXyY', 4, (0,))
