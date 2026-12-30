"""R1, immeuble eventre de la rue des ruines : memes volumes, memes trous et memes couleurs que plan.json et la maquette (profil 5, 4 et 2 niveaux par travee). construit(forge, immeuble, zones des images, enseignes)
Repere de l'immeuble : x vers l'est, z vers la rue (facade a z = 4,5), pieces de 4,6 m de profondeur derriere. Chaque piece a son papier, ses meubles et ses blessures ; rien n'est repete."""
import math, json, os, numpy as np
from forge import T, RX, RY, RZ, X, lin, hasard, norme
from communs import ECH, VL, VH
from visible import visible
import gravats
BRIQUE, MORTIER, FER, ROUILLE, CREPI, BETON, BOIS, SAPIN = '#b5583a', '#b09a7c', '#4a423c', '#8a4a2a', '#ead9b8', '#b9ab95', '#7a4a30', '#c98f55'
UP, DOWN = RX(-math.pi / 2), RX(math.pi / 2)   # dessus : (x, y) -> (x, -z) ; dessous : (x, y) -> (x, z)
def construit(f, b, Z, enseignes, debris=None):
    c = b['couleurs']; w, d, h, h0 = b['largeur'], b['profondeur'], b['h_etage'], b['h_rdc']; N = b['profil']; l = w / 3; zf = d / 2; za = zf - 4.6; E = .35; F = X(T(b['x'], 0, b['z']), RY(math.radians(b['orientation']))); q = np.random.default_rng(b['graine'] * 31 + 7); r = q.random; u_ = q.uniform
    TO = (0, .17, .3)   # bords casses des refends : ecart de forme tolere de loin
    yy = lambda k: 0. if k <= 0 else h0 + (k - 1) * h; hh = lambda k: h if k else h0; xb = [-w / 2 + i * l for i in range(4)]; mur, cre, acc = lin(c['mur']) * [.98, .93, .9], lin(c['menuiserie']) * .92, lin(c['accent']); P_ = b['papiers']; f.usure = []
    vu_ = visible('R1', [[b['x'] - w / 2 + i * l + (.3 if i == 0 else 0), 0, b['z'] - d / 2 + .3, b['x'] - w / 2 + (i + 1) * l - .3, yy(N[i]) - .5, b['z'] + za - .3] for i in range(3)])
    f.regle = lambda P, n, dn, seul: 12 if P[..., 1].min() < 15 else 4   # la regle partout, vu ou pas : plus rien a prouver
    var = lambda k, a=.08: lin(k) * (1 + (r() - .5) * 2 * a) * [1 + (r() - .5) * a * .5, 1, 1 - (r() - .5) * a * .6]
    ME = lambda x: X(F, T(x, 0, 0), RY(math.pi / 2)); MO = lambda x: X(F, T(x, 0, 0), RY(-math.pi / 2))   # murs vus de l'est (u = -z) et de l'ouest (u = z)
    def use(M, x, y, z, ra, fo=1.): f.usure.append(np.r_[(M @ [x, y, z, 1])[:3], ra, fo])   # la, l'enduit ou le papier est tombe
    def suie(M, x0, x1, y, haut, fo): f.coulure(M, x0, x1, y, -haut, fo)
    # ------------------------------------------------------------ outils
    rd = np.random.default_rng(b['graine'] * 53 + 11)
    def dents_(p0, p1, amp, cote, pas=.15, am=.075, m0=None):   # bord casse d'un mur de brique, en escalier : de p0 a p1, dents vers cote (dx, dy)
        p0, p1, cote = (np.array(v, float) for v in (p0, p1, cote)); m = r() if m0 is None else m0; L = []; h_ = [0.]   # rangs de hauteurs inegales, avancees d'un demi-brique ou d'une brique : jamais une fermeture eclair
        while h_[-1] < np.linalg.norm(p1 - p0) - pas * .3: h_.append(h_[-1] + pas * [.5, 1, 1, 1.5, 2][int(r() * 5)])
        if pas == .15:   # mur debout : 2 a 5 assises cassent ensemble, et parfois une seule brique depasse ou manque
            h_ = [0.]; A_ = []; n_ = max(2, round(np.linalg.norm(p1 - p0) / .0767)); e = amp * m
            while h_[-1] < n_:
                g_ = 2 + int(r() * 4); e = min(1.15 * amp + am * 2, max(0, e + (r() - .5) * (.55 * amp + .22))); seule = r() < .42 and g_ > 2; h_.append(min(n_, h_[-1] + g_)); A_.append(e)
                if seule and h_[-1] < n_: h_.append(h_[-1] + 1); A_.append(max(0, e + (.115 + .1 * r()) * (1 if r() < .7 else -1)))
            h_ = np.array(h_) / h_[-1]; return np.array([p0 + (p1 - p0) * h_[i + d] + cote * A_[i] for i in range(len(A_)) for d in (0, 1)])
        h_ = np.array(h_) / h_[-1]
        for i in range(len(h_) - 1): m = min(1, max(0, m + (r() - .5) * .8)); e = amp * m + am * [0, 1, 1, 1.7, 2.4][int(r() * 5)]; a, b_ = p0 + (p1 - p0) * h_[i], p0 + (p1 - p0) * h_[i + 1]; L += [a + cote * e, b_ + cote * e]
        return np.array(L)
    def dents(p0, p1, amp, cote, pas=.15, am=.075, m0=None):   # murs debout : profil lent (une grande morsure, un pan qui tient) et paquets de 1 a 11 assises, avances d'un quart de brique ; aucun rythme
        L = dents_(p0, p1, amp, cote, pas, am, m0)   # garde la meme suite de tirages pour le reste de l'immeuble
        if pas != .15: return L
        p0, p1, cote = (np.array(v, float) for v in (p0, p1, cote)); n = max(2, round(np.linalg.norm(p1 - p0) / .0767)); lent = np.interp(np.arange(n + 12), np.cumsum(np.r_[0, rd.integers(4, 21, 14)]), rd.random(15) ** 1.4); mx = 1.15 * amp + am * 2; i = 0; H = [0]; A = []
        while i < n:
            g = int(rd.choice([1, 2, 3, 4, 6, 8, 11], p=[.14, .16, .17, .17, .16, .12, .08])); e = lent[i] * mx * .85 + rd.normal(0, .05) + (.16 if rd.random() < .13 else 0); e = float(np.clip(round(e / .0575) * .0575, 0, mx)); g = g if n - i - g > 1 else n - i
            if A and abs(e - A[-1]) < .03: H[-1] = i + g
            else: A.append(e); H.append(i + g)
            i += g
        H = np.array(H) / n; return np.array([p0 + (p1 - p0) * H[k + d] + cote * A[k] for k in range(len(A)) for d in (0, 1)])
    def dechire(p0, p1, amp, cote, pas=.12):   # bord irregulier d'un papier ou d'un enduit
        p0, p1, cote = (np.array(v, float) for v in (p0, p1, cote)); n = max(2, round(np.linalg.norm(p1 - p0) / pas)); t = np.sort(np.r_[0, (np.arange(1, n) + q.uniform(-.35, .35, n - 1)) / n, 1]); m = np.interp(t, np.linspace(0, 1, max(3, n // 4)), q.random(max(3, n // 4))) * .75 + q.random(n + 1) * .25; return p0 + (p1 - p0) * t[:, None] + cote * (amp * m)[:, None]
    def papier(M, co, z, k, us=.6, cl=1., seul=None, dens=None): return f.facette('papier', M, co, z, np.array([(k % 9) / 15, us, cl]), dens, duv=(r() * .5, r() * .5), seul=seul, tol=TO)
    def bo(m, M, x, y, z, a, b_, c_, col, bis=.01, faces='xXyYZ', seul=None, **o): f.boite(m, M, (x, y, z), (a, b_, c_), col, bis, faces, seul=seul, **o)
    def barre(m, M, a, b_, e, col, seul=(0, 1), g=None): f.poutre(m, M, a, b_, e, -(g or e) / 2, (g or e) / 2, col, min(e * .2, .012), ferme=True, bouts=(True, True), haut=(0, 1, .01) if abs(b_[1] - a[1]) < .8 * math.dist(a, b_) else (1, 0, .01), seul=seul)
    def fers(M, x, y, z, dx, dy, dz, n, lo, et, seul=(0,)):   # fers a beton tordus qui sortent d'une cassure
        for i in range(n):
            t = (i + .5) / n - .5; p = np.array([x + et * t, y + (i % 2) * .09, z]); L = [p]; v = norme(np.array([dx, dy, dz], float) + q.normal(0, .12, 3))
            for k in range(4): v = norme(v + q.normal(0, .28, 3) + [0, -.12, 0]); L.append(L[-1] + v * lo * u_(.18, .34))
            f.tube('fer', M, L, .009, lin(ROUILLE) * u_(.8, 1.3), 5, 4, seul=seul)
    def cadre(M, x, y, z, la, ha, k, tour=0., seul=(0, 1), bord=None):   # tableau encadre, un seul de chaque
        G = X(M, T(x, y, z), RZ(tour)); co = lin(bord or ['#a8823c', '#4a3428', '#8a8478', '#c9a45a', '#6a4a30', '#2f3a3a', '#d8c090', '#7a2f28'][k]); a, b_, c_, d_ = Z[f'tableau{k}']; e = .045
        f.nappe('image', G, [[[-la / 2, -ha / 2, .012], [la / 2, -ha / 2, .012]], [[-la / 2, ha / 2, .012], [la / 2, ha / 2, .012]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b_], [c_, b_]], [[a, d_], [c_, d_]]], np.ones(3) * .8, 8, seul=seul)
        for s in (-1, 1): f.poutre('boispeint', G, (s * (la / 2 + e / 2 - .006), -ha / 2 - e, 0), (s * (la / 2 + e / 2 - .006), ha / 2 + e, 0), e, 0, .03, co, .008, dens=8, seul=seul); f.poutre('boispeint', G, (-la / 2, s * (ha / 2 + e / 2 - .006), 0), (la / 2, s * (ha / 2 + e / 2 - .006), 0), e, 0, .03, co, .008, dens=8, seul=seul)
    def porte(M, x, y, lp, hp, col, ouv=None, genre=0):   # porte : chambranle, vantail a panneaux ; ouv : angle
        n_ = lin('#33261e'); f.nappe('beton', M, [[[x - lp / 2, y, .006], [x + lp / 2, y, .006]], [[x - lp / 2, y + hp, .006], [x + lp / 2, y + hp, .006]]], np.full((2, 2, 3), (0, 0, 1.)), [[[0, 0], [lp, 0]], [[0, hp], [lp, hp]]], n_, 6)
        for s in (-1, 1): f.poutre('boispeint', M, (x + s * (lp / 2 + .05), y, 0), (x + s * (lp / 2 + .05), y + hp + .1, 0), .1, -.01, .045, cre * .8, .012, seul=(0, 1))
        f.poutre('boispeint', M, (x - lp / 2, y + hp + .05, 0), (x + lp / 2, y + hp + .05, 0), .1, -.01, .05, cre * .8, .012, seul=(0, 1))
        if ouv is None: return
        G = X(M, T(x - lp / 2, y + .015, .02), RY(-ouv), T(lp / 2, hp / 2 - .01, 0)); bo('boispeint', G, 0, 0, 0, lp - .02, hp - .03, .04, col, .004, 'xXYZz', (0, 1))
        for a, b_, la, ha in ([(0, -.28, .62, .36), (0, .24, .62, .4)] if genre == 0 else [(-.2, .22, .3, .42), (.2, .22, .3, .42), (0, -.3, .7, .3)] if genre == 1 else [(0, .02 + k * .27, .7, .2) for k in (-1.3, -.4, .5, 1.4)]): bo('boispeint', G, a * lp, b_ * hp, .022, la * lp, ha * hp, .018, lin(col) * 1.12, .009, 'Z', (0,))
        f.tour_('laiton', X(G, T(lp * .4, -.02, .02), RX(math.pi / 2)), [(.012, 0), (.012, .03), (.028, .04), (.026, .065), (0, .07)], '#b08038', 7, 8, seul=(0,))
    # ------------------------------------------------------------ facade de la travee ouest : enduit rose, fenetres, bord droit et sommet arraches
    G = X(F, T(0, 0, zf)); x0, x1 = xb[0], xb[1]; xj = x1 - .34; yt = yy(5); lw, wh = .46 * l, h * .52; xc = (x0 + x1) / 2; trous = [(xc - lw / 2, yy(k) + h * .28, xc + lw / 2, yy(k) + h * .28 + wh) for k in range(1, 5)]
    for k in range(1, 5): f.plan('platre', G, x0, yy(k), xj, yy(k + 1), 0, mur, [trous[k - 1]], pas=9)
    bd = np.vstack([dents((x1, yy(k)), (x1, yy(k + 1)), .30, (-1, 0)) for k in range(1, 5)]); bd[:, 0] = np.maximum(bd[:, 0], xj + .03); ha = dents((x1 - .05, yt), (x0, yt), 1.15, (0, 1), .22, .06, .5); ha[:, 1] = yt + .22 + 1.05 * (ha[:, 1] - ha[:, 1].min()) / np.ptp(ha[:, 1])
    f.facette('brique', G, np.vstack([[xj - .02, yy(1)], bd, [xj - .02, yt]]), -.02, lin(BRIQUE)); f.facette('platre', G, np.vstack([[xj, yy(1)], np.c_[np.maximum(xj + .01, np.interp(np.linspace(yy(1), yt, 90), bd[:, 1] + np.arange(len(bd)) * 1e-6, bd[:, 0]) - .02 - .16 * np.interp(np.arange(90), np.arange(0, 90, 5), q.random(18)) - .05 * q.random(90)), np.linspace(yy(1), yt, 90)], [xj, yt]]), 0, mur)
    f.facette('brique', G, np.vstack([[x0, yt - .02], [x1 - .05, yt - .02], ha]), -.02, lin(BRIQUE)); hx = np.linspace(x1 - .1, x0, 26); hv = np.interp(hx, ha[::-1, 0] + np.arange(len(ha)) * 1e-6, ha[::-1, 1]); f.facette('platre', G, np.vstack([[x0, yt], [x1 - .1, yt], np.c_[hx, np.maximum(yt + .02, hv - .04 - .3 * q.random(26))]]), 0, mur)
    f.tranche('brique', G, bd, -E, -.02, lin(BRIQUE) * .95); f.tranche('brique', G, ha, -E, -.02, lin(BRIQUE)); f.facette('brique', G, np.vstack([[x0, yt - 1], [x1 - .05, yt - 1], ha]), -E, lin(BRIQUE) * .8, dos=True)
    for k in range(1, 5):   # fenetres
        X0, Y0, X1, Y1 = trous[k - 1]; f.creux('platre', G, X0, Y0, X1, Y1, 0, .3, mur * .92); use(G, x1 - .2, yy(k) + u_(.5, 2.5), 0, .75, .8); use(G, [X0, X1][k % 2], [Y0, Y1][k // 2 % 2], 0, u_(.35, .7), .75)
        for s in (-1, 1): f.poutre('beton', G, (xc + s * (lw / 2 + .1), Y0 - .02, 0), (xc + s * (lw / 2 + .1), Y1 + .02, 0), .2, -.01, .06, cre * u_(.9, 1.04), .018, seul=(0, 1)); f.poutre('beton', G, (xc + s * (lw / 2 + .035), Y0, 0), (xc + s * (lw / 2 + .035), Y1, 0), .05, .0, .085, cre, .012, seul=(0,))
        bo('beton', G, xc, Y1 + .14, .05, lw + .5, .24, .14, cre, .02); bo('beton', G, xc, Y1 + .28, .08, lw + .62, .06, .2, cre * 1.05, .02, seul=(0,)); bo('beton', G, xc, Y0 - .07, .08, lw + .5, .12, .24, cre * 1.03, .025)
        for s in (-1, 1): bo('beton', G, xc + s * (lw / 2 + .1), Y0 - .2, .05, .13, .16, .13, cre * .95, .02, seul=(0,))
        f.coulure(G, X0 - .2, X1 + .2, Y0 - .13, 1.2, 1.2)
        for m, (a, b_) in enumerate((((X0 + .03, Y0), (X0 + .03, Y1)), ((X1 - .03, Y1), (X1 - .03, Y0)), ((X0, Y1 - .03), (X1, Y1 - .03)), ((X0, Y0 + .04), (X1, Y0 + .04)))): f.poutre('boispeint', G, (*a, -.22), (*b_, -.22), .06, 0, .07, acc * .95, .01, seul=(0, 1))
        for s in (-1, 1):   # battants : un reste ferme, l'autre pend ou manque ; eclats de verre
            if (k + s) % 4 == 0 or (k == 4 and s > 0): continue
            A = X(G, T(xc + s * (lw / 2 - .06), Y0 + .08, -.2), RY(s * [0, -.95, -1.9, -.4, -1.3][k]), RZ([0, 0, .0, s * .09, 0][k])); lb, hb = lw / 2 - .07, wh - .14
            for m, (a, b_) in enumerate((((0, 0), (0, hb)), ((-s * lb, hb), (-s * lb, 0)), ((0, hb), (-s * lb, hb)), ((0, 0), (-s * lb, 0)), ((0, hb * .62), (-s * lb, hb * .62)))): f.poutre('boispeint', A, (*a, 0), (*b_, 0), .05, -.018, .018, acc, .006, ferme=True, seul=(0, 1) if m in (1, 4) else (0,), dens=6)
            for m in range(3): cx, cy = (0, -s * lb)[m % 2], (0, hb * .62, hb)[m]; e = u_(.18, .42); f.facette('verre', A, [(cx, cy), (cx - s * e * (1 if m % 2 == 0 else -1), cy), (cx - s * e * .2 * (1 if m % 2 == 0 else -1), cy + (.5 if m < 2 else -.4) * e * 1.4)], 0, '#ffffff', 5)
        cv = [0, 1, 1, -1, 1][k]; an, pe = [0, .12, 1.15, .3, .06][k], [0, .02, 0, .0, -.21][k]; f.pose('volet_d' if cv > 0 else 'volet_g', X(G, T(xc + cv * (lw / 2 + .2), (Y0 + Y1) / 2, .07), RY(-cv * an), RZ(pe), T(cv * lw * .235, -.05 * (pe != 0), 0), ECH(lw * .47 / VL, wh / VH, 1.)), acc * u_(.92, 1.08))
        if k in (1, 3): s = -cv; [bo('fer', G, xc + s * (lw / 2 + .21), (Y0 + Y1) / 2 + t * wh * .33, .08, .05, .1, .03, FER, .004, 'xXYZ', (0,)) for t in (-1, 1)]   # gonds du volet parti
    suie(G, trous[2][0] - .15, trous[2][2] + .15, trous[2][3] - .1, 1.5, 2.2); suie(G, trous[3][0], trous[3][2], trous[3][3], .9, 1.4)
    for k in range(1, 5): xe = x1 - (.02 if k < 3 else .12); bo('beton', G, (x0 + xe) / 2, yy(k) + .02, .05, xe - x0, .2, .18, cre, .03, seul=(0, 1, 2) if k == 1 else (0, 1)); bo('beton', G, (x0 + xe) / 2, yy(k) + .14, .08, xe - x0, .05, .24, cre * 1.05, .02, seul=(0,)); f.coulure(G, x0, xe, yy(k) - .1, .8, 1.)
    for k in range(17):   # eclats d'impact groupes
        gx, gy = [(xc + .75, 5.0), (xc - .8, 9.3), (xc + .3, 12.05)][k % 3]; x, y = q.normal(gx, .24), q.normal(gy, .4); a, b_, c_, d_ = Z[f'impact{k % 4}']; e = u_(.05, .13)
        if any(t[0] - .32 < x < t[2] + .32 and t[1] - .25 < y < t[3] + .4 for t in trous) or not x0 + .15 < x < xj - .1: continue
        f.nappe('decal', X(G, T(x, y, .004), RZ(r() * 6)), [[[-e, -e, 0], [e, -e, 0]], [[-e, e, 0], [e, e, 0]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b_], [c_, b_]], [[a, d_], [c_, d_]]], '#ffffff', 8, seul=(0,))
    # descente de pluie en fonte, dessoudee en haut
    f.tube('fonte', G, [(x0 + .16, .25, .09), (x0 + .16, 3.2, .09), (x0 + .16, 9.2, .09)], .05, '#5d6a62', 8, 4, seul=(0, 1)); f.tube('fonte', G, [(x0 + .17, 9.24, .1), (x0 + .22, 10.4, .2), (x0 + .5, 11.9, .62), (x0 + .7, 12.7, .95)], .05, '#5d6a62', 8, 4, seul=(0, 1)); [bo('fer', G, x0 + .16, y, .07, .15, .05, .13, FER, .006, 'xXYZ', (0,)) for y in (1.1, 3.0, 5.4, 7.8)]
    # ------------------------------------------------------------ rez-de-chaussee des deux travees ouest : piliers, linteau, soubassement
    for i in (0, 1):
        a, b_ = xb[i], xb[i + 1]; o0, o1 = a + .44, b_ - .44; f.plan('platre', G, a, 0, b_, h0, 0, mur, [(o0, -.1, o1, h0 - .7)], pas=9); f.creux('platre', G, o0, 0, o1, h0 - .7, 0, E, mur * .92)
        for s in (a + .22, b_ - .22): bo('pierre', G, s, .3, .03, .5, .62, .1, cre * .8, .02); bo('beton', G, s, h0 - .82, .04, .5, .12, .12, cre, .025, seul=(0, 1))
        use(G, o0 - .1, .9, 0, .6, .8); use(G, o1 + .1, 2.2, 0, .5, .7); use(G, (o0 + o1) / 2 + .3, h0 - .5, 0, .7, .6 + .2 * i)
    use(G, xb[1], 1.6, 0, 1., .9); f.tranche('brique', X(F, T(0, 0, 0)), [(xb[2], 0), (xb[2], h0)], zf - E, zf, lin(BRIQUE))
    a, b_ = xb[0], xb[1]; bo('boispeint', G, (a + b_) / 2 - .1, .33, -.2, l - 1.05, .6, .08, acc * .9, .012, seul=(0, 1)); [bo('boispeint', G, a + .75 + k * .5, .33, -.155, .36, .36, .02, acc * 1.15, .012, 'Z', (0,)) for k in range(3)]   # soubassement de la boutique
    for x, y1_, ti in ((a + .5, 2.66, 0), (a + 1.3, 1.5, .13), (b_ - .5, 2.66, 0)): f.poutre('boispeint', G, (x, .6, -.2), (x + ti, y1_, -.2), .07, -.03, .04, acc, .01, seul=(0, 1))
    f.poutre('boispeint', G, (a + .46, 2.62, -.2), (b_ - .46, 2.62, -.2), .08, -.03, .04, acc, .01, seul=(0, 1)); [f.facette('verre', G, p, -.2, '#ffffff', 5) for p in ([(a + .53, .63), (a + 1.2, .63), (a + .8, .9), (a + .7, 1.5), (a + .55, 1.75)], [(a + .53, 2.58), (a + .53, 2.1), (a + .9, 2.4), (a + 1.3, 2.58)], [(b_ - .53, 2.58), (b_ - 1.1, 2.58), (b_ - .6, 1.9)])]
    a, b_ = xb[1], xb[2]; f.facette('platre', G, np.vstack([[a + .44, 0], [b_ - .44, 0], dechire((b_ - .44, .5), (a + .44, .28), .3, (0, -1))]), -.05, acc * .8); f.tranche('brique', G, dechire((b_ - .44, .5), (a + .44, .28), .12, (0, 1)), -.3, -.05, lin(BRIQUE))
    xe = xb[2] - .5; f.poutre('beton', G, (xb[0], h0 - .02, 0), (xe, h0 - .02, 0), .2, -.02, .16, cre, .03, haut=(0, 0, 1)); barre('beton', G, (xe + .02, h0 - .03, .06), (xe + .62, h0 - .3, .13), .17, cre * .95); fers(G, xe + .1, h0 - .03, .04, .8, -.4, .3, 3, 1., .02)
    e = enseignes[0] if enseignes else None
    if e:   # enseigne emaillee, un cote decroche
        S = X(G, T(e['u'] - .02, e['y'] + .02, .2), RZ(-.055)); a, b_, c_, d_ = Z['tailleur']; lx, ly = e['l'] / 2, e['h'] / 2; bo('laque', S, 0, 0, -.012, 2 * lx, 2 * ly, .03, lin(e['fond']), .006, 'xXyY', (0, 1)); f.nappe('image', S, [[[-lx, -ly, .005], [lx, -ly, .005]], [[-lx, ly, .005], [lx, ly, .005]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b_], [c_, b_]], [[a, d_], [c_, d_]]], '#ffffff', 12); f.coulure(G, e['u'] - lx, e['u'] + lx, e['y'] - ly - .03, .8, 1.4)
        for x in (-lx + .2, lx - .2): f.poutre('fer', S, (x, ly - .05, -.03), (x, ly + .1, -.14), .03, -.006, .006, FER, .003, haut=(1, 0, 0), seul=(0,))
    a, b_, c_, d_ = Z['cirque']; f.nappe('decal', G, [[[xb[1] - .4, 1.15, .012], [xb[1] + .4, 1.15, .012]], [[xb[1] - .4, 1.95, .012], [xb[1] + .4, 1.95, .012]]], np.full((2, 2, 3), (0, 0, 1.)), [[[a, b_], [c_, b_]], [[a, d_], [c_, d_]]], '#f4ecdc', 12, seul=(0, 1))
    # ------------------------------------------------------------ murs de refend : brique au bord, papier de chaque piece disparue
    def refend(j, haut, est, ouest, ep=.24):   # j : numero du mur ; est, ouest : (premier, dernier niveau, papiers) des faces visibles
        x = xb[j] + (ep / 2 if j == 0 else -ep / 2 if j == 3 else 0); L = []
        for k in range(haut):   # bord avant, casse etage par etage ; le dernier etage est plus court quand le voisin est plus bas
            z1 = zf - E if (j < 2 and k < haut and (j == 0 or k < N[1] or True) and j < 2) else zf - .3; z1 = zf - E if j == 1 else z1; am = .12 if j == 1 else .55
            if k == haut - 1 and j in (1, 2, 3): am = .7
            y0_, y1_ = yy(k), yy(k + 1); z1 = za + 3.45 + .35 if k == haut - 1 and j in (2, 3) else z1; L.append(dents((z1, y0_), (z1, y1_), am, (-1, 0)))
        av = np.vstack(L); yt_ = yy(haut); hz = dents((av[-1, 0], yt_), (za, yt_), 1.0 if j else 1.25, (0, 1), .2, .06, .15); hz[:, 1] = np.maximum(hz[:, 1], yt_ + .05); M = MO(x)
        f.tranche('brique', M, av, -ep / 2, ep / 2, lin(BRIQUE) * .97, tol=TO); f.tranche('brique', M, hz, -ep / 2, ep / 2, lin(BRIQUE), seul=(0, 1), tol=TO)
        for s, A, face in ((1, ME(x), est), (-1, MO(x), ouest)):   # s = 1 : face est, u = -z
            if not face: continue
            k0, k1, pa = face; g = np.array([-s, 1.]); ya_, yb_ = yy(k0), yt_ if k1 == haut else yy(k1); m = (av[:, 1] >= ya_ - .01) & (av[:, 1] <= yb_ + .01); fr = av[m]; ti = (0, 1, 2) if s > 0 and j else (0, 1)
            f.facette('brique', A, np.vstack([fr, [fr[:, 0].min() - .5, yb_], [fr[:, 0].min() - .5, ya_]]) * g, ep / 2 - .012, lin(BRIQUE), seul=ti, tol=TO)
            if k1 == haut: f.facette('brique', A, np.vstack([[za, yt_ - .24], [av[-1, 0] - .2, yt_ - .24], [av[-1, 0] - .2, yt_ - .02], [av[-1, 0], yt_ - .02], hz]) * g, ep / 2 - .012, lin(BRIQUE), seul=ti, tol=TO)
            for k in range(k0, k1):
                y0_, y1_ = yy(k) + (.06 if k else 0), yy(k + 1) - .2; ys = np.linspace(y0_, y1_, 22); fz = np.array([fr[np.abs(fr[:, 1] - y).argmin(), 0] for y in ys]); de = .06 + .3 * np.interp(np.arange(22), np.linspace(0, 21, 6), q.random(6)) ** 1.6 + .05 * q.random(22); lg = int(r() * 15) + 2; de[lg:lg + 3] = [-.03, -.05 - .07 * r(), -.02]; co = np.vstack([[za, y0_], np.c_[fz - de, ys], [za, y1_]])
                if j == 3 and s > 0 and k == 0:   # bas du pignon : soubassement peint en orange, comme le mur de la maquette ; le papier commence au-dessus
                    hs = 1.62; yb = np.linspace(y0_, hs, 9); xb_ = np.interp(yb, ys, fz - de); f.facette('platre', A, np.vstack([[za, y0_], np.c_[xb_, yb], [za, hs]]) * g, ep / 2, lin('#cf6a30'), seul=(0, 1, 2), tol=TO); f.poutre('boispeint', A, (-za, hs + .02, ep / 2), (-(xb_[-1] - .12), hs + .02, ep / 2), .07, -.005, .028, cre * .85, .008, seul=(0, 1)); ys = np.linspace(hs, y1_, 22); fz = np.array([fr[np.abs(fr[:, 1] - y).argmin(), 0] for y in ys]); co = np.vstack([[za, hs], np.c_[fz - de, ys], [za, y1_]])
                papier(A, co * g, ep / 2, pa[k - k0], .3 + .5 * r(), .78, seul=(0, 1, 2) if s > 0 and j else (0, 1)); use(A, -s * (za + 3.6), u_(y0_ + .5, y1_ - .4), ep / 2, .8, .75); use(A, -s * (za + u_(.4, 3)), y1_ - .1, ep / 2, u_(.5, 1.), .8); use(A, -s * (za + u_(.4, 3)), y0_ + .1, ep / 2, u_(.3, .6), .75)
                if k: # plancher disparu : saignee, abouts de solives
                    zz = fr[np.abs(fr[:, 1] - yy(k)).argmin(), 0] - .12; bo('beton', A, -s * (za + zz) / 2, yy(k) - .08, ep / 2 - .02, zz - za, .27, .07, lin(MORTIER) * .8, .01, 'yYZ', {'y': (0,), 'Y': (0,), 'Z': (0, 1, 2) if s > 0 and j else (0, 1)})
        return av, M
    PE = lambda k, i: (k * 2 + i + 3) % 9   # papier des pieces disparues, comme la maquette
    av1, _ = refend(1, 5, (0, 5, [5, 6, 7, 8, PE(4, 0)]), (0, 5, [0, 1, 2, 3, 4])); av2, _ = refend(2, 4, (0, 4, [0, 1, PE(2, 1), PE(3, 1)]), (0, 4, [5, 6, 7, 8])); av3, _ = refend(3, 2, (0, 2, [PE(0, 2), PE(1, 2)]), (0, 2, [0, 1])); refend(0, 5, (0, 5, [0, 1, 2, 3, 4]), (0, 5, [PE(k, 0) for k in range(5)]))
    # ------------------------------------------------------------ fonds des pieces, bloc arriere
    B = X(F, T(0, 0, za)); mb = (mur * .75 + lin('#a8553a') * .25); R_ = X(F, RY(math.pi))
    n_ = 0
    for i in range(3):
        a, b_ = xb[i], xb[i + 1]; yt_ = yy(N[i]); hz = dents((b_, yt_), (a, yt_), 1.3, (0, 1), .2, .06); hz[:, 1] = np.maximum(hz[:, 1], yt_ + .1); f.facette('brique', B, np.vstack([[a, yt_ - .02], [b_, yt_ - .02], hz]), 0, lin(BRIQUE), tol=TO); f.tranche('brique', B, hz, -.22, 0, lin(BRIQUE), seul=(0, 1), tol=TO); f.facette('brique', B, np.vstack([[a, yy(N[i] - 1)], [b_, yy(N[i] - 1)], hz]), -.22, lin(BRIQUE) * .9, dos=True, tol=TO)
        for k in range(N[i]):
            y0_, y1_ = yy(k) + (.06 if k else 0), yy(k + 1) - .2; papier(B, [(a, y0_), (b_, y0_), (b_, y1_), (a, y1_)], 0, n_, .3 + .5 * r(), 1., seul=(0, 1, 2)); n_ += 1; use(B, u_(a, b_), y1_, 0, u_(.5, 1.1), .85); use(B, a + (b_ - a) * (r() > .5), u_(y0_ + .3, y1_), 0, u_(.4, .8), .7)
            f.poutre('boispeint', B, (a + .12, y0_ + .08, 0), (b_ - .12, y0_ + .08, 0), .16, 0, .03, cre * u_(.6, .9), .012, seul=(0,)); (k + i) % 3 and f.poutre('beton', B, (a + .12, y1_ - .05, 0), (b_ - .12 - .6 * r(), y1_ - .05, 0), .11, 0, .08, cre * .85, .03, seul=(0, 1))
        hb = yy(max(1, N[i] - 1)); zr = -d / 2; hr = dents((-a, hb), (-b_, hb), .8, (0, 1), .3, .05); hr[:, 1] = np.maximum(hr[:, 1], hb + .05); BR = X(R_, T(0, 0, d / 2)); f.plan('platre', BR, -b_, 0, -a, hb, 0, mb, pas=99); f.facette('brique', BR, np.vstack([[-b_, hb - .02], [-a, hb - .02], hr]), -.01, lin(BRIQUE), tol=TO); f.tranche('brique', BR, hr, -.35, -.01, lin(BRIQUE), seul=(0, 1), tol=TO); f.facette('brique', BR, np.vstack([[-b_, hb - .3], [-a, hb - .3], hr]), -.35, lin(BRIQUE) * .85, dos=True, seul=(0, 1), tol=TO)
        f.facette('boue', X(F, T(0, hb, 0), UP), [(a, -za + .2), (b_, -za + .2), (b_, -zr), (a, -zr)], 0, '#a58a68', 4)
        for s, xx, bas in ((1, b_, 0 if i == 2 else yy(max(1, N[i + 1] - 1)) if i < 2 else 0), (-1, a, 0 if i == 0 else None)):
            if bas is None: continue
            A = ME(xx) if s > 0 else MO(xx); u0, u1 = sorted((-s * zr, -s * (za - .02))); f.plan('platre', A, u0, bas, u1, hb, 0, mb, pas=99); hc = dents((u1, hb), (u0, hb), .5, (0, 1), .3, .05); f.facette('brique', A, np.vstack([[u0, hb - .02], [u1, hb - .02], hc]), -.01, lin(BRIQUE), seul=(0, 1))
        for k in range(1, N[i] - 1):   # fenetres murees de la cour
            x = -(a + b_) / 2; bo('brique', BR, x, yy(k) + 1.55, -.05, .95, 1.4, .06, lin(BRIQUE) * .9, .005, 'Z', (0, 1)); bo('beton', BR, x, yy(k) + .8, .04, 1.15, .1, .14, cre * .8, .02, seul=(0,)); bo('beton', BR, x, yy(k) + 2.33, .02, 1.15, .16, .08, cre * .8, .02, seul=(0,))
    # ------------------------------------------------------------ planchers : solives, planches cassees une a une, plafond de platre en partie tombe
    def plancher(i, k, casse=1., ferme=False, za_=None):
        a, b_ = xb[i] + (.24 if i == 0 else .12), xb[i + 1] - (.24 if i == 2 else .12); y = yy(k); zb = zf - .32 if not ferme else zf - E; za_ = za if za_ is None else za_; m = 14; e = (b_ - a) / m
        fin = zb - np.zeros(m) if ferme else zb - casse * (np.interp(np.arange(m), np.linspace(0, m - 1, 5), q.random(5)) ** 1.5 * .75 + .16 * q.random(m)); li = np.array([[a + j * e + o, z] for j, z in enumerate(fin) for o in (0, e)])
        f.facette('bois', X(F, T(0, y + .045, 0), UP), np.vstack([[a, za_], [b_, za_], li[::-1]]) * [1, -1], 0, lin(SAPIN) * .8, uv=lambda t: t[:, ::-1] * [1, 1]); f.tranche('bois', X(F, T(0, y + .045, 0), UP), li * [1, -1], -.035, 0, lin(SAPIN) * 1.1, seul=(0, 1), k=.6, sens=1)
        zp = min(fin) - .1; pl = dechire((b_, zp), (a, zp), 0 if ferme else 1.1 * casse, (0, -1), .16); D_ = X(F, T(0, y - .2, 0), DOWN); f.facette('enduit', D_, np.vstack([[a, za_], [b_, za_], pl]), 0, lin(CREPI) * .8)
        if ferme: return
        zz = zb - .12
        while zz > pl[:, 1].min() - .3:   # solives visibles la ou le plafond manque
            ja, jb = a, b_
            if zz > fin.min() + .1: s = r() < .5; t = u_(.35, .8); ja, jb = (a, a + (b_ - a) * t) if s else (b_ - (b_ - a) * t, b_)
            f.poutre('bois', F, (ja, y - .19, zz), (jb, y - .19 - (.0 if jb - ja > 2 else u_(0, .12)) * 1, zz), .075, 0, .19, lin(BOIS) * u_(.9, 1.5), .008, haut=(0, 1, 0), ferme=True, bouts=(True, True), seul=(0, 1) if zz > zb - .7 else (0,)); zz -= .5
        for j in range(5): x = u_(a + .3, b_ - .5); z = pl[:, 1].min() + .1 + j * .09; z < fin.min() and bo('bois', F, x, y - .197, z, u_(.5, 1.2), .008, .032, lin(SAPIN) * .9, .002, 'xXyZz', (0,))
        for j in range(3): x = u_(a + .2, b_ - .2); z = np.interp(x, np.arange(m) * e + a, fin); L_ = u_(.4, .9); barre('bois', F, (x, y + .02, z - .15), (x + u_(-.1, .1), y - L_ * .5, z + L_ * .45), .13, lin(SAPIN) * u_(.7, 1.1), (0, 1) if j == 0 else (0,), .03)
    for k in range(1, 5): plancher(0, k, 0, True)
    for k in range(1, 4): plancher(1, k, [0, .55, 1.25, .9][k])
    plancher(2, 1, .9)
    for i, (m, co, k) in enumerate((('bois', lin('#a8683c'), 1.), ('carreaux', lin('#d9a27a'), 1.), ('bois', lin(SAPIN), 1.))):   # sols du rez-de-chaussee, casses vers la rue
        a, b_ = xb[i] + (.24 if i == 0 else .12), xb[i + 1] - (.24 if i == 2 else .12); li = dents((a, zf - .5), (b_, zf - .5), .5 if i < 2 else .9, (0, -1), .19, .05); S_ = X(F, T(0, .125, 0), UP); f.facette(m, S_, np.vstack([[a, za], [b_, za], li[::-1]]) * [1, -1], 0, co, uv=lambda t: t[:, ::-1], tol=TO); f.tranche(m, S_, li * [1, -1], -.12, 0, co * .8, seul=(0, 1), tol=TO)
    # derniers planchers : dalle de beton arrachee, fers tordus
    for i in range(3):
        a, b_ = xb[i], xb[i + 1]; y = yy(N[i]) - .1; z1 = za + [3.9, 2.6, 3.0][i]; li = dechire((a, z1), (b_, z1), [.4, 1.5, 1.2][i], (0, -1), .2); lb_ = dechire((a, z1 - .15), (b_, z1 - .15), [.4, 1.5, 1.2][i], (0, -1), .2); f.facette('beton', X(F, T(0, y + .1, 0), UP), np.vstack([[a, za], [b_, za], li[::-1]]) * [1, -1], 0, lin(BETON) * .9); f.facette('beton', X(F, T(0, y - .12, 0), DOWN), np.vstack([[a, za], [b_, za], li[::-1]]), 0, lin('#cdb48e') * .85); f.tranche('beton', X(F, T(0, 0, 0), UP), li * [1, -1], y - .12, y + .1, lin(BETON) * .75)
        for m in range(5): j = int((m + .5) / 5 * len(li)); fers(F, li[j, 0], y - .03, li[j, 1] - .05, u_(-.3, .3), u_(-.3, .25), 1, 1, u_(.5, 1.3), .1)
        for m in range(4): x, z = u_(a + .3, b_ - .3), za + u_(.3, 1.6); bo('brique', X(F, T(x, y + .16, z), RY(r() * 6), RZ(r())), 0, 0, 0, .3, .13, .2, var(BRIQUE), .01, seul=(0,))
        barre('bois', F, (a + .3 * l, y + .28, zf - 1.9), (a + .6 * l, y - 1.15, zf + .45), .19, lin(BOIS) * 1.1); use(ME(b_), -za - 2, y, 0, .7, .8)
    # sommet : deux chevrons et quelques tuiles encore accrochees au mur du fond
    for x, z2, dy in ((xb[0] + .5, 2.2, -.3), (xb[0] + 1.5, 1.4, .1), (xb[1] + .5, 1.8, -.5)): i = int(x > xb[1]); yt_ = yy(N[i]); barre('bois', F, (x, yt_ + .75, za - .1), (x + .1, yt_ + .75 + dy, za + z2), .11, lin(BOIS) * 1.2, g=.15)
    for m in range(12): i = m % 3; hb = yy(max(1, N[i] - 1)); bo('terre', X(F, T(u_(xb[i] + .2, xb[i + 1] - .2), hb + .06, u_(-d / 2 + .5, za - .5)), RY(r() * 6), RX(r() * .4)), 0, 0, 0, .3, .03, .4, var(c['toit'], .2), .006, seul=(0,))
    # ------------------------------------------------------------ pieces : une vie differente dans chacune
    def coin(i, k, x, z, a=0.): return X(F, T(xb[i] + x, yy(k) + (.047 if k else .13), za + z), RY(a))
    lit_bois = lin('#7a3f28')
    # 1,0 : entree de l'immeuble, escalier casse, boites aux lettres
    M = coin(1, 0, 0, 0); n = 9
    for j in range(n):
        x, y = .5 + j * .19, .17 * (j + 1)
        if j in (4,): continue
        bo('bois', M, x, y - .02, .62, .27, .04, .95 if j < 6 else .95 - .2 * (j - 5), lin('#a8683c') * u_(.85, 1.1), .008, seul=(0, 1)); bo('boispeint', M, x - .1, y - .1, .62, .02, .14, .93, cre * .75, .003, 'xZ', (0,))
    f.poutre('bois', M, (.36, .02, 1.1), (.4 + n * .19, .17 * n + .03, 1.1), .24, -.02, .02, lin('#8a5230'), .008, seul=(0, 1)); f.poutre('bois', M, (.42, 1.0, 1.1), (1.5, 1.97, 1.1), .055, -.03, .03, lin('#8a5230'), .015, seul=(0, 1)); [f.tube('fonte', M, [(.45 + j * .19, .17 * (j + 1), 1.1), (.45 + j * .19, .17 * (j + 1) + .86, 1.1)], .011, '#2f3a38', 5, 3, seul=(0,)) for j in range(6) if j != 3]
    porte(B, xb[1] + 1.98, 0, .78, 2.05, '#9a6a3a', .5, 0)
    A = MO(xb[2] - .12); [bo('tole', A, za + 2.0 + (j % 3) * .3, 1.2 + (j // 3) * .28, .08, .27, .25, .15, [acc, lin('#8f9a86'), lin('#c9803a')][(j * 5 + j // 3) % 3] * .9, .008, seul=(0, 1)) for j in range(6)]; cadre(A, za + 3.35, 1.75, 0, .34, .42, 5, .16)
    # 0,0 : atelier du tailleur : comptoir, rouleaux de tissu, mannequin
    M = coin(0, 0, 0, 0); bo('bois', M, 1.3, .46, 2.9, 1.5, .9, .55, lin('#8a5230'), .012, seul=(0, 1)); bo('bois', M, 1.3, .93, 2.9, 1.62, .05, .66, lin('#c9803a'), .012, seul=(0, 1)); bo('bois', M, 1.3, 1.5, .22, 1.9, .04, .36, SAPIN, .006, seul=(0, 1)); bo('bois', M, 1.3, 2.1, .22, 1.9, .04, .36, SAPIN, .006, seul=(0, 1))
    for j in range(10): y = 1.6 + (j // 5) * .6; x = .5 + (j % 5) * .36 + u_(-.03, .03); f.tour_('toile', X(M, T(x, y - .07 + .08, .06), RX(math.pi / 2)), [(0, 0), (.075, .0), (.078, .34), (.02, .345)], ['#c23a4c', '#e8b64a', '#3f7fa8', '#f0e4cc', '#5f8f5a', '#7a4a8a', '#e07a3a'][(j * 3) % 7], 8, 5, seul=(0, 1) if j % 5 == 0 else (0,))
    f.tour_('toile', X(M, T(1.75, .95, 2.95), RZ(1.35), RX(.2)), [(0, 0), (.07, 0), (.07, .7), (0, .7)], '#c23a4c', 8, 5, seul=(0, 1)); mn = X(M, T(.62, 0, 1.7), RZ(.05)); f.tube('bois', mn, [(0, 0, 0), (0, .85, 0)], .02, BOIS, 6, 4, seul=(0, 1)); f.tour_('toile', mn, [(.12, .8), (.155, .92), (.12, 1.12), (.165, 1.36), (.13, 1.47), (.05, 1.53), (.04, 1.6), (0, 1.62)], '#d9c3a0', 12, 8, sz=.72, seul=(0, 1)); porte(B, xb[0] + 2.0, 0, .8, 2.05, '#3f5a52', None)
    # 2,0 : cuisine : poele en fonte et son tuyau, evier carrele, table renversee
    M = coin(2, 0, 0, 0); f.plan('carreaux', B, xb[2] + .12, .8, xb[2] + 1.45, 1.75, .012, '#e8e2d0', pas=9); bo('pierre', M, .8, .8, .3, 1.1, .12, .52, '#e6e0d0', .03, seul=(0, 1)); bo('boispeint', M, .8, .38, .28, 1.0, .74, .46, acc * .75, .01, seul=(0, 1)); [bo('boispeint', M, .56 + .48 * j, .38, .52, .42, .62, .02, acc * .95, .008, 'xXYZ', (0,)) for j in (0, 1)]; f.tube('laiton', M, [(.8, 1.0, .03), (.8, 1.12, .06), (.8, 1.14, .2), (.8, 1.06, .22)], .014, '#c08a40', 6, 5, seul=(0,))
    g = X(M, T(1.95, 0, .5)); bo('fonte', g, 0, .5, 0, .56, .62, .5, '#2c2d30', .025, seul=(0, 1)); bo('fonte', g, 0, .83, .01, .64, .04, .58, '#3a3b3e', .012, seul=(0, 1)); bo('fonte', g, 0, .5, .26, .34, .3, .03, '#3d3e42', .01, seul=(0,)); [f.poutre('fonte', g, (a_ * .22, 0, b__ * .18), (a_ * .22, .2, b__ * .18), .05, -.025, .025, '#2c2d30', .008, haut=(0, 0, 1), seul=(0,)) for a_ in (-1, 1) for b__ in (-1, 1)]; f.tube('tole', g, [(0, .84, -.1), (0, 1.9, -.1), (0, 2.25, -.18), (0, 2.32, -.42)], .062, '#6f6a66', 9, 5, seul=(0, 1)); f.tour_('tole', g, [(.0, .86), (.1, .86), (.12, .95), (.11, 1.03), (.02, 1.06)], '#b5483a', 10, 6, seul=(0,)); suie(B, xb[2] + 1.65, xb[2] + 2.2, 2.0, 1.2, 2.)
    g = X(M, T(1.35, .42, 2.6), RY(.5), RZ(1.45)); bo('bois', g, 0, 0, 0, 1.0, .04, .7, '#c9803a', .008, 'xXyYZz', (0, 1)); [barre('bois', g, (a_, -.02, b__), (a_ * 1.02, -.7, b__), .055, lin('#8a5230')) for a_ in (-.43, .43) for b__ in (-.28, .28)]
    cadre(MO(xb[3] - .24), za + 1.9, 1.75, 0, .5, .4, 2, -.12)
    # 1,1 : chambre lilas : armoire verte penchee, lit de fer qui bascule dans le vide
    M = coin(1, 1, .62, .42, 0); g = X(M, RZ(-.045)); ve = lin('#3f7f74'); bo('boispeint', g, 0, .98, 0, 1.05, 1.86, .52, ve * .9, .012, seul=(0, 1)); bo('boispeint', g, 0, 1.95, .02, 1.17, .1, .6, ve * 1.1, .03, seul=(0, 1)); bo('boispeint', g, 0, .07, .02, 1.13, .12, .57, ve, .02, seul=(0, 1)); [bo('boispeint', g, s * .25, y, .262, .38, h_, .016, ve * 1.25, .012, 'Z', (0,)) for s in (-1, 1) for y, h_ in ((.55, .7), (1.4, .8))]; g2 = X(g, T(.52, .98, .27), RY(.9), T(-.25, 0, 0)); bo('boispeint', g2, 0, 0, 0, .5, 1.78, .025, ve * 1.05, .004, 'xXyYZz', (0, 1))
    g = X(coin(1, 1, 1.62, 3.05, .12), T(0, .0, 0), RX(.20)); fe = lin('#3a3530')
    for z, ht in ((-.95, 1.0), (.95, .72)): f.tube('fer', g, [(-.45, 0, z), (-.45, ht, z), (-.3, ht + .14, z), (.3, ht + .14, z), (.45, ht, z), (.45, 0, z)], .02, fe, 6, 5, seul=(0, 1)); [f.tube('fer', g, [(-.3 + .15 * j, .3, z), (-.3 + .15 * j, ht + .12, z)], .009, fe, 4, 4, seul=(0,)) for j in range(5)]
    [f.poutre('fer', g, (s * .44, .32, -.95), (s * .44, .32, .95), .04, -.02, .02, fe, .004, haut=(1, 0, 0), seul=(0, 1)) for s in (-1, 1)]; ns = np.linspace(-.9, .9, 9); f.nappe('toile', g, [[[x, .46 + .03 * math.sin(z * 4 + x * 3) - .16 * (abs(x) > .44) - .42 * (abs(x) > .5) + .0 * z, z] for x in (-.53, -.45, -.2, .2, .45, .53)] for z in ns], [[[x * .8, 1, 0] for x in (-1.2, -.5, -.1, .1, .5, 1.2)]] * 9, [[[x, z] for x in (-.5, -.4, -.2, .2, .4, .5)] for z in ns], '#e6dcc8', 6, seul=(0, 1)); a, b_, c_, d_ = Z['couvrelit']
    f.nappe('image', g, [[[x, .475 + .03 * math.sin(z * 4 + x * 3) - .15 * (abs(x) > .44) - .5 * (abs(x) > .5), z] for x in (-.56, -.46, -.2, .2, .46, .56)] for z in np.linspace(-.2, 1.0, 7)], [[[x * .8, 1, 0] for x in (-1.2, -.5, -.1, .1, .5, 1.2)]] * 7, [[[a + (c_ - a) * t, b_ + (d_ - b_) * v] for t in (0, .1, .3, .7, .9, 1)] for v in np.linspace(0, 1, 7)], np.ones(3) * .9, 8, seul=(0, 1)); bo('toile', g, 0, .56, -.7, .62, .13, .36, '#f4ecdc', .05, seul=(0, 1))
    cadre(B, xb[1] + 1.75, yy(1) + 1.62, 0, .42, .34, 3, -.24); f.tube('fer', F, [(xb[1] + 1.3, yy(2) - .2, za + 1.9), (xb[1] + 1.32, yy(2) - .75, za + 1.95)], .006, '#22201e', 4, 3, seul=(0,)); f.tour_('laque', X(F, T(xb[1] + 1.32, yy(2) - .95, za + 1.95), RZ(.2)), [(.17, 0), (.13, .08), (.03, .16), (.02, .2)], '#e8d8a8', 12, 8)
    # 2,1 : chambre jaune sans toit : lit de bois sous les gravats, table de nuit, tapis qui pend
    M = coin(2, 1, 1.05, 1.15, .06); bo('bois', M, 0, .55, -1.0, 1.15, 1.05, .07, lit_bois, .02, seul=(0, 1)); bo('bois', M, 0, .36, .95, 1.15, .6, .06, lit_bois, .02, seul=(0, 1)); [bo('bois', M, s * .54, .3, 0, .05, .2, 1.9, lit_bois * .9, .01, seul=(0, 1)) for s in (-1, 1)]; bo('toile', M, 0, .46, 0, 1.04, .2, 1.84, '#9fb8c4', .06, seul=(0, 1)); bo('toile', M, .02, .55, .35, 1.12, .07, 1.15, '#a8504a', .03, seul=(0, 1)); bo('toile', M, -.2, .6, -.72, .5, .13, .34, '#f0e6d2', .05, seul=(0, 1)); bo('toile', X(M, T(.3, .61, -.7), RY(.3), RX(-.2)), 0, 0, 0, .48, .13, .33, '#f0e6d2', .05, seul=(0,))
    for j in range(9): bo('brique' if j % 3 else 'enduit', X(M, T(u_(-.5, .5), .63 + .05 * r(), u_(-.2, .8)), RY(r() * 6), RZ(r())), 0, 0, 0, u_(.12, .3), u_(.08, .14), u_(.1, .2), var(BRIQUE if j % 3 else CREPI, .15), .01, seul=(0,) if j > 2 else (0, 1))
    M = coin(2, 1, 1.95, .3, -.2); bo('bois', M, 0, .3, 0, .42, .56, .36, '#a8683c', .012, seul=(0, 1)); bo('bois', M, 0, .4, .185, .34, .18, .02, '#c08048', .008, 'xXYZ', (0,)); f.tour_('laiton', M, [(.08, .59), (.02, .62), (.015, .85), (.0, .86)], '#b08038', 8, 8, seul=(0,)); f.tour_('laque', M, [(.15, .82), (.08, 1.02)], '#d9745a', 10, 8, seul=(0, 1)); cadre(B, xb[2] + .55, yy(1) + 1.75, 0, .5, .5, 1, .07); cadre(MO(xb[3] - .24), za + 1.3, yy(1) + 1.6, 0, .62, .44, 0, -.05)
    a, b_, c_, d_ = Z['tapis']; zt = np.array([2.2, 2.7, 3.15, 3.42, 3.5, 3.52, 3.5]); yt2 = np.array([.06, .06, .065, .05, -.12, -.45, -.8]); f.nappe('image', coin(2, 1, 0, 0), [[[x + .05 * math.sin(i * 1.3), y + .015 * math.sin(x * 9 + i), z + .02 * math.sin(x * 7)] for x in (.75, 1.1, 1.5, 1.85)] for i, (y, z) in enumerate(zip(yt2, zt))], [[[0, 1, .3]] * 4] * 4 + [[[0, .2, 1]] * 4] * 3, [[[a + (c_ - a) * t, b_ + (d_ - b_) * i / 6] for t in (0, .33, .66, 1)] for i in range(7)], np.ones(3) * .9, 8, seul=(0, 1))
    # 1,2 : salon creme : fauteuil au bord du vide, bibliotheque, lampadaire couche, horloge
    M = coin(1, 2, 1.85, 2.0, -.55); co = lin('#b0522e'); bo('toile', M, 0, .3, .02, .72, .26, .72, co, .05, seul=(0, 1)); bo('toile', M, 0, .47, .05, .56, .13, .62, co * 1.15, .05, seul=(0, 1)); g = X(M, T(0, .72, -.34), RX(-.16)); bo('toile', g, 0, 0, 0, .74, .72, .17, co * 1.05, .06, seul=(0, 1)); [bo('toile', M, s * .4, .45, .02, .16, .36, .74, co * .95, .06, seul=(0, 1)) for s in (-1, 1)]; [barre('bois', M, (a_ * .33, .18, b__ * .3), (a_ * .35, 0, b__ * .33), .05, lin(BOIS), (0,)) for a_ in (-1, 1) for b__ in (-1, 1)]
    M = coin(1, 2, .72, .24, 0); bb = lin('#6a4028'); [bo('bois', M, s * .5, .95, 0, .035, 1.9, .3, bb, .006, seul=(0, 1)) for s in (-1, 1)]; [bo('bois', M, 0, y, 0, .97, .03, .29, bb * 1.15, .005, seul=(0, 1)) for y in (.05, .5, .95, 1.4, 1.88)]; L_ = ['#8a2f2a', '#2f5a6a', '#c9a03a', '#4f6a3a', '#d8c8a8', '#6a3a5a', '#b86a3a']
    for j in range(4):
        x = -.46
        while x < (.44 if j != 1 else .05): e_, h_ = u_(.03, .07), u_(.24, .36); t_ = r() < .12; bo('boispeint', X(M, T(x + e_ / 2, .075 + j * .45 + h_ / 2 + (.0), .02), RZ(-.25 if t_ else 0)), 0, 0, 0, e_, h_, .2, var(L_[int(r() * 7)], .15), .004, 'xXYZ', (0,), mini=(0, 1, 1)); x += e_ + (.09 if t_ else .003)
        bo('boispeint', M, -.0 if j != 1 else -.2, .23 + j * .45, -.01, .9 if j != 1 else .5, .27, .2, L_[j], .004, 'YZ', (1,))
    f.tour_('laque', X(B, T(xb[1] + 1.85, yy(2) + 2.05, 0), RX(math.pi / 2)), [(.19, 0), (.2, .03), (.165, .05), (0, .045)], '#f2ead6', 16, 10, seul=(0, 1)); [f.poutre('fer', B, (xb[1] + 1.85, yy(2) + 2.05, .052), (xb[1] + 1.85 + a_, yy(2) + 2.05 + b__, .052), .014, 0, .004, '#1c1a1a', .001, seul=(0,)) for a_, b__ in ((.08, .04), (-.05, .13))]; g = X(coin(1, 2, .95, 2.6, .7), T(0, .16, 0), RZ(1.48)); f.tube('laiton', g, [(0, 0, 0), (0, 1.35, 0)], .014, '#b08038', 6, 4, seul=(0, 1)); f.tour_('laiton', g, [(0, -.02), (.16, -.02), (.15, .02), (.02, .04)], '#b08038', 12, 5, seul=(0,)); f.tour_('laque', g, [(.2, 1.25), (.11, 1.55)], '#e8c878', 12, 8, seul=(0, 1)); cadre(MO(xb[2] - .12), za + 1.2, yy(2) + 1.7, 0, .7, .5, 4, .0)
    # 1,3 : salle de bains bleue : baignoire a moitie dans le vide, carrelage, tuyaux arraches
    z_ = za + 1.9; f.plan('carreaux', B, xb[1] + .12, yy(3) + .06, xb[2] - .12, yy(3) + 1.32, .014, '#f0ead8', pas=9); f.poutre('carreaux', B, (xb[1] + .12, yy(3) + 1.35, 0), (xb[2] - .12, yy(3) + 1.35, 0), .07, 0, .026, acc * .8, .01, seul=(0, 1)); M = X(coin(1, 3, 1.25, 2.55, .32), T(0, .15, 0), RX(.13)); so = [(.27, .0), (.33, .03), (.385, .25), (.40, .5), (.445, .53), (.445, .56), (.385, .55), (.36, .3), (.29, .08), (0, .06)]; f.tour_('laque', X(M, ECH(.92, 1, 1.9)), so, '#ece6d8', 16, 8, seul=(0, 1)); [f.tour_('laiton', X(M, T(a_ * .22, -.13, b__ * .48)), [(.03, 0), (.045, .06), (.03, .16)], '#a87a3c', 6, 6, seul=(0,)) for a_ in (-1, 1) for b__ in (-1, 1)]
    M = coin(1, 3, 1.95, .0, 0); bo('pierre', M, 0, .82, .22, .56, .14, .42, '#f2ede0', .05, seul=(0, 1)); f.tube('zinc', M, [(0, .75, .2), (0, .55, .2), (0, .5, .1), (0, .5, 0)], .022, '#b9bfc1', 7, 5, seul=(0,)); f.nappe('zinc', M, [[[-.22, 1.35, .03], [.22, 1.35, .03]], [[-.22, 1.95, .05], [.22, 1.95, .05]]], np.full((2, 2, 3), (0, -.03, 1.)), [[[0, 0], [1, 0]], [[0, 1], [1, 1]]], '#cfd8d8', 8, seul=(0, 1)); [f.tube('laiton', F, [(xb[1] + x, yy(3) - .35 - dy, za + 3.0), (xb[1] + x, yy(3) + .1, za + 2.9), (xb[1] + x + .02, yy(3) + .12, za + 2.2), (xb[1] + x, yy(3) + .2, za + .05)], .016, '#a8623a', 6, 4, seul=(0, 1)) for x, dy in ((.32, .3), (.42, .05))]
    # pieces derriere les fenetres : on n'en voit qu'un bout
    M = coin(0, 1, 0, 0); bo('bois', M, 1.35, .74, 2.6, 1.1, .05, .75, '#c9803a', .01, seul=(0, 1)); [barre('bois', M, (1.35 + a_ * .48, .72, 2.6 + b__ * .3), (1.35 + a_ * .48, 0, 2.6 + b__ * .3), .06, lin('#8a5230'), (0,)) for a_ in (-1, 1) for b__ in (-1, 1)]; cadre(B, xb[0] + 1.35, yy(1) + 1.75, 0, .6, .46, 7, .05); cadre(B, xb[0] + 1.0, yy(2) + 1.75, 0, .44, .44, 6, -.3); M = coin(0, 3, 1.5, .4); bo('boispeint', M, 0, .95, 0, .95, 1.9, .5, '#b8683c', .012, seul=(0, 1)); porte(B, xb[0] + 1.6, yy(2) + .06, .78, 2.05, '#e8dcc0', None)
    a, b_, c_, d_ = Z['rideau']
    for k, s in ((1, -1), (3, 1)):   # rideaux qui sortent dechires
        n = 9; t = np.linspace(0, 1, n); f.nappe('rideau', G, [[[xc + s * (lw / 2 - .05 - (.34 - .10 * v) * u + .05 * v), trous[k - 1][3] - .06 - v * 1.35 * (1 - .25 * abs(math.sin(u * 7))), -.25 + .03 * math.sin(u * 19) + .32 * v * v] for u in t] for v in (0, .5, 1)], [[[-.7 * math.cos(u * 19), .1, 1] for u in t]] * 3, [[[a + (c_ - a) * u * .6, d_ + (b_ - d_) * v] for u in t] for v in (0, .5, 1)], lin('#fff4e0') * .85, 6, seul=(0, 1))
    # ------------------------------------------------------------ murs exposes : les traces des pieces disparues, toutes differentes
    A = ME(xb[3]); s_ = .0
    porte(A, -(za + 1.0), 0, .8, 2.05, '#4a3a30', None); [bo('bois', A, -(za + 2.6), 1.15 + j * .4, .1, .9, .035, .2, SAPIN, .006, seul=(0, 1)) for j in (0, 1)]; f.tour_('laque', X(A, T(-(za + 2.8), 1.17, .1)), [(0, 0), (.05, 0), (.07, .08), (.04, .16), (.045, .2)], '#3f7fa8', 9, 8, seul=(0,)); f.tour_('laque', X(A, T(-(za + 2.4), 1.17, .1)), [(0, 0), (.06, 0), (.065, .12), (0, .12)], '#e07a3a', 9, 8, seul=(0,)); cadre(A, -(za + 1.9), yy(1) + 1.55, 0, .5, .62, 1 + 4, .0, bord='#c9a45a')
    co = (-(za + 3.1), yy(1) + .06); [bo('fonte', A, co[0] + j * .09, co[1] + .42, .09, .07, .62, .13, '#e6dcc4', .025, seul=(0, 1) if j % 2 == 0 else (0,)) for j in range(7)]; f.tube('fer', A, [(co[0] + .7, co[1] + .15, .09), (co[0] + .95, co[1] + .15, .09), (co[0] + .95, co[1] - .7, .12), (co[0] + 1.05, co[1] - .95, .3)], .014, ROUILLE, 6, 4, seul=(0,))
    A = ME(xb[2] + .12)   # etages 2 et 3 : cheminee et son conduit de suie, miroir ovale, patere
    y = yy(2); g = X(A, T(-(za + 1.9), y, 0)); bo('pierre', g, 0, 1.02, .12, 1.25, .08, .32, '#e8dcc4', .02, seul=(0, 1)); [bo('pierre', g, s * .5, .5, .09, .16, .98, .2, '#e0d2b8', .02, seul=(0, 1)) for s in (-1, 1)]; f.plan('beton', g, -.42, 0, .42, .95, .02, '#1a1412', pas=9, dens=8); bo('pierre', g, 0, .88, .09, .86, .16, .19, '#e0d2b8', .02, seul=(0, 1)); suie(A, -(za + 2.2), -(za + 1.6), y + 1.1, 2.6, 2.6); f.tour_('laiton', X(g, T(0, 1.75, .02), RX(math.pi / 2), ECH(1, 1, 1.35)), [(.30, 0), (.31, .03), (.26, .035)], '#b8924a', 18, 8, seul=(0, 1)); f.tour_('zinc', X(g, T(0, 1.75, .02), RX(math.pi / 2), ECH(1, 1, 1.35)), [(.265, .02), (0, .021)], '#c4d0d0', 14, 6, seul=(0, 1)); f.tour_('laque', X(g, T(-.4, 1.06, .14)), [(0, 0), (.06, 0), (.08, .1), (.03, .2), (.04, .24)], '#2f6f8a', 9, 8, seul=(0,))
    y = yy(3); bo('bois', A, -(za + 1.6), y + 1.75, .015, 1.3, .1, .03, '#8a5230', .008, seul=(0, 1)); [f.tube('fer', A, [(-(za + 1.1 + j * .33), y + 1.75, .03), (-(za + 1.1 + j * .33), y + 1.72, .1), (-(za + 1.1 + j * .33), y + 1.79, .12)], .008, FER, 5, 6, seul=(0,)) for j in range(4)]; ns = np.linspace(-1, 1, 7); f.nappe('toile', A, [[[-(za + 1.43) + x * (.1 + .14 * v), y + 1.76 - .85 * v, .1 + .05 * math.cos(x * 5) * (1 - .3 * v)] for x in ns] for v in (0, .15, .6, 1)], [[[x, .1, 1] for x in ns]] * 4, [[[x * .3, v] for x in ns] for v in (0, .15, .6, 1)], '#3f5f8a', 8, seul=(0, 1)); cadre(A, -(za + .75), y + 1.35, 0, .42, .54, 4, .31)
    A = ME(xb[1] + .12); y = yy(4); porte(A, -(za + 2.4), y + .06, .8, 2.05, '#c9803a', None); bo('laque', A, -(za + 1.15), y + 1.0, .2, .5, .16, .4, '#ece6d8', .05, seul=(0, 1)); f.plan('carreaux', A, -(za + 1.6), y + 1.1, -(za + .7), y + 1.7, .012, '#8fc0b8', pas=9, dens=8, )
    # cables electriques qui pendent
    for x, y, z, lo in ((xb[2] + .2, 6.1, za + 3.1, 1.4), (xb[1] + .3, 9.1, za + 3.6, 1.7), (xb[2] - .5, 12.2, za + 2.4, 1.2), (xb[1] - .2, 14.9, zf + .04, 2.2)): f.tube('plastique', F, [(x, y, z), (x + .05, y - lo * .3, z + .1), (x - .04, y - lo * .7, z + .12), (x + .12, y - lo, z + .05), (x + .22, y - lo * .9, z + .1)], .009, '#241f22', 4, 3, seul=(0,))
    # ------------------------------------------------------------ gravats de l'immeuble : les debris solides de la conduite, sur un tas de poussiere et de brique pilee
    pl = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../maquette/plan.json')); I4 = np.eye(4)
    for t in debris or []:
        n, m = 7, 20; rr = np.linspace(0, 1.06, n); an = np.linspace(0, 2 * math.pi, m + 1); bo_ = 1 + .16 * np.array([math.sin(a * 3 + t['x']) + .7 * math.sin(a * 5 + 1) for a in an]) * .5; bo_[-1] = bo_[0]; base = .12
        P = np.array([[[t['x'] + math.sin(a) * v * t['r'] * o, max(.02, base * .9) + t['h'] * .62 * max(0, 1 - v) ** .8 * (1 + .12 * math.sin(a * 4 + v * 7)) + .02 * (1 - v), t['z'] + math.cos(a) * v * t['r'] * o] for a, o in zip(an, bo_)] for v in rr]); P[:, -1] = P[:, 0]; Nn = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); Nn *= np.sign(Nn[..., 1:2] + 1e-9); Nn[0] = 0, 1, 0; Nn[:, 0] = Nn[:, -1] = Nn[:, 0] + Nn[:, -1]; P[-1, :, 1] = np.where(P[-1, :, 2] > -4.6 - .001, .0, .12)
        col = np.array([[lin('#a5805e') * (.8 + .35 * r()) * [1 + .12 * (r() - .5), 1, 1 - .1 * (r() - .5)] for _ in an] for _ in rr]); col[:, -1] = col[:, 0]; f.nappe('boue', I4, P, Nn, P[..., [0, 2]] * [1, -1], col, 12, lod=(None, (list(range(0, n, 2)), list(range(0, m + 1, 2)), None), ([0, 2, 4, 6], list(range(0, m + 1, 4)), None)), mini=(0, 0, 0)); gravats.pose(f, t['morceaux'], hasard(9), gravats.poussiere(t), 0, clairs=gravats.CLAIRS if t['x'] < -20 else {}); gravats.menus(f, t, np.random.default_rng(int(abs(t['x']) * 10)), int(18 * t['r'] ** 2))
        for j in range(3): a = r() * 6.28; barre('bois', I4, (t['x'] + .1, t['h'] * .45, t['z']), (t['x'] + math.cos(a) * t['r'] * .85, t['h'] * 1.35 + r() * .5, t['z'] + abs(math.sin(a)) * t['r'] * .6), .13, lin(BOIS) * u_(1, 1.4))
        fers(I4, t['x'] - .3, t['h'] * .6, t['z'] + .3, .3, 1, .4, 4, 1.1, .5)
    f.regle = None
