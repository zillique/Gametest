"""A1, tour a retraits de l'avenue des tours : memes mesures, places et couleurs que plan.json et la maquette. construit(forge, immeuble, zones des images, enseignes)
Faces : 0 = avenue (est), 3 = place (sud), 1 = cote de la tour ronde (nord), 2 = arriere. Les vitres (famille vitrage) montrent plafond, bureau et store sans triangle de plus."""
import math, numpy as np
from forge import T, RX, RY, RZ, X, lin, hasard, norme
from communs import ECH, oriente
from visible import visible
JOINT = np.array([1., 1., .25])   # joint entre deux dalles de l'ecran : matiere.js le fait palir puis disparaitre a 25 m
NOIR, ACIER, SOMBRE = '#17191c', '#b9bfc1', '#3b4246'
def construit(f, b, Z, enseignes):
    c = b['couleurs']; w, d, h, y0, n = b['largeur'], b['profondeur'], b['h_etage'], b['h_rdc'], b['etages']; H = y0 + n * h; F = X(T(b['x'], 0, b['z']), RY(math.radians(b['orientation']))); r = hasard(b['graine'] * 31 + 7); q_ = f.r
    mur, cad, dore = lin(c['mur']), lin(c['menuiserie']), lin(c['accent']); bande = lin('#65a1a5') * [.86, .98, .98]; oran = lin('#d8b05a')
    # lumiere : 12 points par metre sous 15 m, 4 au-dessus, 2 seulement sur ce qui ne se voit d'aucune chaussee ni de la place (visible.py le verifie par des rayons)
    NIV = [(y0 + q['etage'] * h, q['retrait']) for q in b['decrochements']] + [(H, 0)]; NIV = [(y0, 0)] * (NIV[0][0] > y0 + .1) + NIV; corps = [[b['x'] - d / 2 + s + .6, ya, b['z'] - w / 2 + s + .6, b['x'] + d / 2 - s - .6, yb - .6, b['z'] + w / 2 - s - .6] for (ya, s), (yb, _) in zip(NIV, NIV[1:])]; vu_ = visible('A1', corps)
    def regle(P, N, dn, seul): return (12 if P[..., 1].min() < 15 and seul in ((2,), (1, 2)) else max(dn, 12) if P[..., 1].min() < 15 else 4) if vu_(P, N) else min(dn, 2)
    f.regle = regle
    def G4(W, Q): return [X(F, RY(i * math.pi / 2), T(0, 0, (W if i % 2 else Q) / 2)) for i in range(4)]
    var = lambda q, a=.06: q * (1 + (r() - .5) * 2 * a)
    def plat(m, G, x0, y0_, x1, y1, z, zone=None, col='#ffffff', dens=4, seul=None, uv=None):   # rectangle tourne vers +z
        P = np.array([[[x0, y0_, z], [x1, y0_, z]], [[x0, y1, z], [x1, y1, z]]], float); U = uv if uv is not None else [[[zone[0], zone[1]], [zone[2], zone[1]]], [[zone[0], zone[3]], [zone[2], zone[3]]]] if zone else P[..., :2] + [r() * 3, r() * 3]
        f.nappe(m, G, P, np.full((2, 2, 3), (0, 0, 1.)), U, col, dens, mini=(0, 0, 0), seul=seul)
    def sol(m, G, x0, z0, x1, z1, y, col, dens=4, haut=1, zone=None, seul=None):   # rectangle a plat
        P = np.array([[[x0, y, z1], [x1, y, z1]], [[x0, y, z0], [x1, y, z0]]], float); U = [[[zone[0], zone[1]], [zone[2], zone[1]]], [[zone[0], zone[3]], [zone[2], zone[3]]]] if zone else P[..., [0, 2]]
        f.nappe(m, G, P, np.full((2, 2, 3), (0, haut, 0.)), U, col, dens, mini=(0, 0, 0), seul=seul)
    bl = [Z['blanc'][0] + .01, Z['blanc'][1] - .01, Z['blanc'][2] - .01, Z['blanc'][3] + .01]
    def vitre(G, x, y, lw, hv, z, dens=3, allume=None, seul=None, felee=False):   # une vitre : rouge = lampes du bureau (0,3 tout juste : vitre felee, les fentes sont dessinees par matiere.js), vert = teinte et hasard, bleu = largeur / 4 m
        k = r(); al = (.55 + .45 * r()) if (r() < .16 if allume is None else allume) else 0.; ve = .5 + .5 * r() if .05 <= k < .2 else .49 * r(); al = .3 if felee else al
        plat('vitrage', G, x - lw / 2, y, x + lw / 2, y + hv, z, None, np.array([al, ve, lw / 4]), dens, seul, uv=[[[-lw / 2, 0], [lw / 2, 0]], [[-lw / 2, hv], [lw / 2, hv]]])
    def garde(G, xa, xb, y, z):   # garde-corps : lisse, poteaux, trois cables
        f.tube('acier', G, [(xa, y + 1.05, z), (xb, y + 1.05, z)], .024, ACIER, 6, 3, seul=(0, 1)); m = max(2, round((xb - xa) / 1.4))
        for i in range(m + 1): x = xa + (xb - xa) * i / m; f.boite('acier', G, (x, y + .52, z), (.045, 1.04, .02), ACIER, .004, 'xXzZ', 3, seul={'x': (0,), 'X': (0,), 'z': (0,), 'Z': (0, 1)}, mini=(0, .01, .1)); f.boite('acier', G, (x, y + .01, z), (.12, .02, .1), ACIER, .004, 'xXYZ', 4, seul=(0,))
        for k in range(4): f.tube('zinc', G, [(xa, y + .22 + k * .2, z), (xb, y + .22 + k * .2, z)], .005, ACIER, 3, 2, seul=(0, 1))
    def bac(G, xa, xb, y, z, touffes):   # bac d'acier plante : herbes et arbustes verts, comme la maquette
        f.boite('laque', G, ((xa + xb) / 2, y + .25, z), (xb - xa, .5, .5), cad * .8, .015, 'Z', 5); f.boite('laque', G, ((xa + xb) / 2, y + .25, z), (xb - xa, .5, .5), cad * .8, .015, 'xXyYz', 5, seul=(0, 1)); an = f.ancre(G, xa - .2, y + .2, xb + .2, y + 1.5, z + .1, 4); f.boite('enduit', G, ((xa + xb) / 2, y + .46, z), (xb - xa - .06, .04, .44), '#3a2a1c', .004, 'Y', 3, seul=(0,))
        for i in range(touffes):
            x0 = xa + (xb - xa) * (i + .5) / touffes; R_ = .42 + .16 * r()
            for j in range(22):
                a = r() * 6.283; u = r() * 1.7 - .7; s = math.sqrt(max(0, 1 - u * u)); D_ = np.array([math.cos(a) * s, u * .85, math.sin(a) * s]); C = np.array([x0, y + .62 + R_ * .5, z]) + D_ * R_ * (.55 + .45 * r()) * [1.05, 1, .75]; a1, a2 = oriente(D_ + [0, .35, .1], r() * 6.28); e = .15 + .08 * r(); f.carton('divers', G, C, a1 * e, a2 * e, Z[('lierre0', 'lierre1', 'grappe0', 'grappe1')[int(r() * 4)]], lin('#ffffff') * (.72 + .5 * r()) * [1.05, 1.0, .8] * (.8 + .3 * (u + .7)), an, nor=D_ * .8, moyen=(3, 1.4))
    # ------------------------------------------------------------ facades : quatre blocs de plus en plus petits
    D_ = [q for q in b['decrochements'] if q['retrait']]; P_ = [dict(etage=0, retrait=0)] + D_ + [dict(etage=n)]; OUV = {(0, 1, 3), (0, 3, 1), (3, 2, 2), (0, 6, 2), (3, 7, 0), (0, 10, 1)}
    for t in range(len(P_) - 1):
        s = P_[t]['retrait']; W, Q = w - 2 * s, d - 2 * s; e0, e1 = P_[t]['etage'], P_[t + 1]['etage']; y = y0 + e0 * h; nb = max(3, round(b['travees'] * W / w))
        for i, G in enumerate(G4(W, Q)):
            l = Q if i % 2 else W; B = l / nb; vu = i in (0, 3); dg = 5 if vu else 3
            for k in range(e0, e1):
                yy = y0 + k * h; hv = h - .44
                for j in range(nb):
                    x = -l / 2 + (j + .5) * B
                    if (i, k, j) in OUV:   # chassis entrouvert : cadre et vitre basculent, la piece reste derriere
                        vitre(G, x, yy, B, hv, -.18, 3, False); Qo = X(G, T(x, yy + hv - .06, -.13), RX(-.13)); lo, ho = B - .34, 1.5
                        for a, e in (((-lo / 2, -ho, 0), (-lo / 2, 0, 0)), ((lo / 2, 0, 0), (lo / 2, -ho, 0)), ((-lo / 2, -.03, 0), (lo / 2, -.03, 0)), ((-lo / 2, -ho, 0), (lo / 2, -ho, 0))): f.poutre('laque', Qo, a, e, .06, -.02, .045, lin(SOMBRE), .006, dens=5, seul=(0, 1))
                        plat('vitrage', Qo, -lo / 2 + .03, -ho + .03, lo / 2 - .03, -.06, .02, None, np.array([0, .2, (lo - .06) / 4]), 3, uv=[[[-lo / 2 + .03, 1.2], [lo / 2 - .03, 1.2]], [[-lo / 2 + .03, 2.64], [lo / 2 - .03, 2.64]]])
                        for sg in (-1, 1): f.poutre('zinc', G, (x + sg * lo / 2, yy + hv - ho + .5, -.14), (x + sg * lo / 2, yy + hv - ho + .12, .02), .018, -.006, .006, ACIER, .002, dens=3, haut=(1, 0, 0), seul=(0,))
                    else: vitre(G, x, yy, B, hv, -.18, 3, None, (0, 1) if i == 1 else None, (i, k, j) in ((3, 1, 3), (0, 4, 4)))
                    # allege : un panneau de metal peint par travee, joint noir entre deux
                    f.boite('laque', G, (x, yy + h - .22, -.1), (B - (.02 if vu else 0), .44, .2), bande * q_.uniform(.94, 1.06), .012, 'yYZ' if k == e1 - 1 or not vu else 'yZ', dg, seul=(0,) if i == 2 else (0, 1))
                    if vu:   # visserie et larmier
                        for sg in (-1, 1):
                            for dy in (-.15, .15): f.tour_('zinc', X(G, T(x + sg * (B / 2 - .2), yy + h - .22 + dy, 0), RX(math.pi / 2)), [(.013, 0), (0, .008)], ACIER, 5, 3, seul=(0,))
                haut_ = .09 if k == e1 - 1 else 0; f.boite('laque', G, (0, yy + h - .235 - haut_ / 2, -.1), (l, .47 - haut_, .2), bande, .004, 'Z', 3, seul=(1, 2) if i == 2 else (2,))   # de loin : une seule bande par etage ; a l'arriere, des le niveau moyen
                f.poutre('laque', G, (-l / 2, yy + h - .425, 0), (l / 2, yy + h - .425, 0), .05, -.02, .045, bande * .8, .008, dens=5, seul=(0, 1)); f.coulure(G, -l / 2, l / 2, yy + h - .44, 1.1, .34 + .2 * r()); f.coulure(G, -l / 2, l / 2, yy + h - .03, .3, .5)
            if i == 1: plat('laque', G, -l / 2, y, l / 2, y0 + e1 * h, -.17, None, lin(c['vitres']) * .45, 2, (2,))   # cote colle a la tour ronde : de loin, un simple fond
            # nervures : profil d'acier clair, un troncon par etage
            for j in range(nb + 1):
                x = -l / 2 + j * B; f.poutre('acier', G, (x, y, 0), (x, y0 + e1 * h, 0), .24, -.12, .34, cad * .97, .02, dens=2, seul=(2,)) if i in (0, 3) else plat('acier', G, x - .12, y, x + .12, y0 + e1 * h, .34, None, cad * .97, 2, (2,)) if i == 2 else None
                pres = i != 1 or (G @ [x, 0, 0, 1])[0] > -14.5
                if i == 1: f.poutre('acier', G, (x, y, 0), (x, y0 + e1 * h, 0), .24, -.12, .34, cad * .97, .02, dens=2, seul=(9,) if pres else (1,))   # cote colle a la tour ronde : un seul troncon au niveau moyen, sauf pres du coin qui se voit de la rue
                for k in range(e0, e1):
                    ya, yb = y0 + k * h, y0 + (k + 1) * h; te = cad * q_.uniform(.93, 1.02)
                    f.poutre('acier', G, (x, ya, 0), (x, yb, 0), .24, -.12, .34, te, .02, dens=5 if vu else 2, seul=(0, 1) if pres else (0,))
                    if vu:
                        f.boite('acier', G, (x, yb - .22, .345), (.17, .3, .012), te * .97, .003, 'xXyYZ', 6, seul=(0,)); [f.tour_('zinc', X(G, T(x + sx * .05, yb - .22 + sy * .1, .351), RX(math.pi / 2)), [(.012, 0), (0, .008)], ACIER, 5, 3, seul=(0,)) for sx in (-1, 1) for sy in (-1, 1)]
                        f.coulure(G, x - .12, x + .12, yb - .38, 1.2, .45)
        # rive du bloc, terrasse, bacs plantes
        yt = y0 + e1 * h
        for i, G in enumerate(G4(W + .3, Q + .3)):
            l = Q + .3 if i % 2 else W + .3; k_ = len(f.cartes); f.boite('laque', G, (0, yt + .15, -.2), (l, .4, .4), cad * .95, .025, 'yYZ', 5); c_ = f.cartes[k_]; f.nappe('laque', G, [[[l / 2, yt + v, -.025], [l / 2 - .025, yt + v, 0]] for v in (-.025, .325)], np.full((2, 2, 3), (1, 0, 1.)), [[[0, 0], [.035, 0]], [[0, .35], [.035, .35]]], cad * .95, carte=k_, L=[[[c_.w - .5, .5], [c_.w - 1.5, .5]], [[c_.w - .5, c_.h - .5], [c_.w - 1.5, c_.h - .5]]], mini=(0, 0, 0)); f.boite('laque', G, (0, yt + .15, -.2), (l, .4, .4), cad * .95, .025, 'z', 5, seul=(0, 1)); f.coulure(G, -l / 2, l / 2, yt - .03, .5, .6)
        if t < len(P_) - 2:
            s2 = P_[t + 1]['retrait'] - s; sol('beton', F, -W / 2, -Q / 2, W / 2, Q / 2, yt + .1, lin('#8f9ca0'), 3)
            for i, G in enumerate(G4(W, Q)):
                l = Q if i % 2 else W; z = -.3
                for j in range(2): xa = -l / 2 + .35 + j * l / 2; bac(G, xa, xa + l / 2 - .7, yt + .1, z, 2)
                if i in (0, 3): garde(G, -l / 2 + .05, l / 2 - .05, yt + .35, -.02)
    # ------------------------------------------------------------ couronne : trois boites a lames, machines, mat rouge et blanc
    W, Q = w - 2 * P_[-2]['retrait'], d - 2 * P_[-2]['retrait']; sol('beton', F, -W / 2, -Q / 2, W / 2, Q / 2, H + .3, lin('#8f9ca0'), 3)
    for k in range(3):
        a, e, ya = W * (.8 - k * .22), Q * (.8 - k * .22), H + k * 1.5; co = mur * 1.0 if k % 2 else dore * .92
        for i, G in enumerate(G4(a, e)):
            l = e if i % 2 else a; f.plan('laque', G, -l / 2, ya, l / 2, ya + 1.6, 0, co, dens=5)
            for sg in (-1, 1): f.poutre('laque', G, (sg * (l / 2 - .05), ya, 0), (sg * (l / 2 - .05), ya + 1.6, 0), .1, -.01, .03, co * .9, .008, dens=5, seul=(0, 1))
            if i in (0, 3):
                for v in np.linspace(ya + .22, ya + 1.38, 8): f.poutre('laque', G, (-l / 2 + .12, v, 0), (l / 2 - .12, v, 0), .11, 0, .05, co * .82, .02, dens=5, haut=(0, .35, 1), seul=(0,))
            f.poutre('laque', G, (-l / 2 - .04, ya + 1.57, 0), (l / 2 + .04, ya + 1.57, 0), .08, -.02, .05, cad * .9, .01, dens=5)
        sol('laque', F, -a / 2, -e / 2, a / 2, e / 2, ya + 1.6, co * .8, 3)
    f.tube('laque', F, [(0, H + 4.6, 0), (0, H + 9.4, 0)], [.2, .05], dore, 8, 5)
    for v in (1.2, 2.6, 3.9): f.tour_('laque', X(F, T(0, H + 4.6 + v, 0)), [(.24 - v * .035, -.06), (.27 - v * .035, 0), (.24 - v * .035, .06)], lin('#e5432d'), 8, 5, seul=(0,))
    f.tour_('neon', X(F, T(0, H + 9.4, 0)), [(.05, 0), (.09, .06), (.09, .16), (0, .22)], lin('#ff3a28'), 7, 3)
    for sg in (-1, 1): f.boite('acier', F, (sg * 1.5, H + .75, 1.2), (.7, .85, .6), cad * .7, .02, 'xXYZz', 4, seul=(0, 1)); f.pose('grille', X(F, T(sg * 1.5, H + .75, 1.505), ECH(.5, .5, 1)), '#ffffff')
    f.poutre('laque', F, (1.9, H + .4, -1.2), (1.9, H + 2.2, -1.2), .14, -.07, .07, dore, .01, dens=4); f.poutre('laque', F, (1.9, H + 2.2, -1.2), (3.1, H + 2.7, .2), .12, -.06, .06, dore, .01, dens=4, haut=(0, 1, 0))   # bras de la nacelle
    # ------------------------------------------------------------ rez-de-chaussee : hall en retrait de 80 cm, vrai interieur, colonnes
    wi, di = w - 1.6, d - 1.6; yh = y0 - .7; pierre = lin('#e8dcc0'); zr = {0: 3.4, 3: 3.0}; ka, kp = round(wi / 1.7), round(di / 1.7)
    GH = G4(wi, di)
    for i, G in enumerate(GH):
        l = di if i % 2 else wi; k = round(l / 1.7); B = l / k; f.boite('pierre', G, (0, .2, .1), (l, .4, .3), pierre * .9, .02, 'YZ', 8) if i else None
        if i in (1, 2): f.plan('laque', G, -l / 2, 0, l / 2, y0, .0, mur * .55, dens=2)
        plat('laque', G, -l / 2, yh, l / 2, y0, .02, None, mur * .7, 4)
        if i not in (0, 3): continue
        porte = (k - 1) // 2 if i == 0 else None
        for j in range(k + 1): x = -l / 2 + j * B; f.poutre('acier', G, (x, .0 if not i else .4, 0), (x, yh + .05, 0), .12, -.04, .12, cad * q_.uniform(.9, 1.), .012, dens=6)
        for yy in (2.5,): f.poutre('acier', G, (-l / 2, yy, 0), (l / 2, yy, 0), .1, -.03, .1, cad * .92, .01, dens=5)
        for j in range(k):
            x = -l / 2 + (j + .5) * B; bas = .06 if i == 0 else .42
            for ya, yb in ((bas, 2.45), (2.55, yh)):
                te = '#ffffff' if i == 0 and abs(j - porte - .5) < 1.6 and ya < 2 or r() < .15 else lin(c['vitres']) * [.42, .92, .84] if r() < .7 else lin('#58b48c') if r() < .5 else lin('#7fc46a')
                f.nappe('verre', G, [[[x - B / 2 + .06, ya, .03], [x + B / 2 - .06, ya, .03]], [[x - B / 2 + .06, yb, .03], [x + B / 2 - .06, yb, .03]]], [[[(r() - .5) * .012, (r() - .5) * .012, 1] for _ in range(2)] for _ in range(2)], [[[x - .7, ya], [x + .7, ya]], [[x - .7, yb], [x + .7, yb]]], te, 5)
            if i == 0 and j in (porte, porte + 1):   # deux portes battantes : cadre, plinthe, grande poignee
                for a, e in (((x - B / 2 + .1, .05, .05), (x - B / 2 + .1, 2.44, .05)), ((x + B / 2 - .1, 2.44, .05), (x + B / 2 - .1, .05, .05))): f.poutre('acier', G, a, e, .07, 0, .05, ACIER, .006, dens=6)
                f.boite('acier', G, (x, .16, .07), (B - .2, .22, .04), ACIER, .006, 'YZ', 8); sg = 1 if j == porte else -1; hx = x + sg * (B / 2 - .24); f.tube('acier', G, [(hx, .75, .15), (hx, 1.75, .15)], .02, '#e0e4e4', 6, 6); [f.tube('acier', G, [(hx, v, .08), (hx, v, .15)], .012, '#e0e4e4', 5, 4, seul=(0,)) for v in (.85, 1.65)]
            elif i == 0: f.boite('acier', G, (x, .16, .05), (B - .12, .2, .06), ACIER, .008, 'YZ', 6)
            f.tube('plastique', G, [(x - B / 2 + .075, .45, .036), (x - B / 2 + .075, 2.42, .036)], .008, NOIR, 4, 2, seul=(0,))
        for v in (1.25, 1.33): plat('article', G, -l / 2 + .1, v, l / 2 - .1, v + .03, .034, bl, lin('#dfe9e8') * .8, 2, (0, 1))   # bandes de securite sur le verre
    # interieur du hall
    G = GH[0]; sx = wi / 2 - .06; prof = 4.2; plaf = yh - .02; sol('carreaux', G, -sx, -di + 1.5, sx, .0, .05, lin('#cfc9ba') * .9, 7); sol('enduit', G, -sx, -di + 1.5, sx, .0, plaf, '#efe9da', 5, -1)
    plat('bois', G, -sx, .05, sx, plaf, -prof, None, lin('#a86a36') * .8, 6); plat('enduit', X(G, T(sx - .02, 0, 0), RY(-math.pi / 2)), -prof, .05, 0, plaf, 0, None, '#e9dfca', 5)
    for j in range(9): x = -sx + .4 + j * (2 * sx - .8) / 8; f.boite('bois', G, (x, plaf / 2, -prof + .04), (.07, plaf - .1, .08), lin('#8a5526'), .008, 'xXZ', 5, seul=(0, 1))
    for x in (-3.1, -1.7):   # ascenseurs
        f.boite('acier', G, (x, 1.25, -prof + .1), (1.2, 2.5, .08), cad * .7, .01, 'xXYZ', 6, seul=(0, 1)); plat('acier', G, x - .47, .06, x - .006, 2.25, -prof + .145, None, cad * .95, 7, (0, 1)); plat('acier', G, x + .006, .06, x + .47, 2.25, -prof + .145, None, cad * .95, 7, (0, 1)); plat('lampe', G, x - .12, 2.31, x + .12, 2.4, -prof + .147, bl, lin('#ffb347') * .5, 6, (0,))
    plat('caisson', G, .6, 2.55, 3.9, 3.0, -prof + .12, Z['orion'], '#ffffff', 9)   # nom de la banque au-dessus de l'accueil
    f.boite('pierre', G, (2.2, .55, -2.7), (2.9, 1.05, .6), pierre, .02, 'xXYZz', 8, seul=(0, 1)); f.boite('laque', G, (2.2, 1.1, -2.7), (3.1, .06, .78), dore, .01, 'xXyYZ', 8, seul=(0, 1)); f.boite('plastique', G, (1.7, 1.36, -2.75), (.55, .36, .03), NOIR, .006, 'xXyYZz', 6, seul=(0,)); f.boite('plastique', G, (1.7, 1.15, -2.75), (.06, .1, .05), NOIR, .006, 'xXZ', 4, seul=(0,))
    for x, zc in ((-3.6, -1.15), (-2.2, -1.15)):   # banquettes de l'attente
        f.boite('toile', G, (x, .36, zc), (1.15, .2, .72), dore * .95, .05, 'xXYZz', 8, seul=(0, 1)); f.boite('toile', G, (x, .62, zc - .3), (1.15, .46, .16), dore * .9, .05, 'xXYZz', 8, seul=(0, 1)); [f.boite('acier', G, (x + s1 * .48, .15, zc + s2 * .28), (.05, .22, .05), ACIER, .005, 'xXZ', 4, seul=(0,)) for s1 in (-1, 1) for s2 in (-1, 1)]
    for x, zc, R_ in ((4.05, -.8, .5), (-4.2, -3.4, .55), (.55, -3.5, .5)):   # plantes en pot
        f.tour_('laque', X(G, T(x, .05, zc)), [(.2, 0), (.27, .5), (.25, .52), (.22, .47)], cad, 12, 8); an = f.ancre(G, x - .7, .4, x + .7, 2.1, zc, 5)
        for j in range(26): a = r() * 6.283; D = np.array([math.cos(a), .4 + .9 * r(), math.sin(a)]); D = D / np.linalg.norm(D); a1, a2 = oriente(D + [0, .2, .3], r() * 6.28); e = .15 + .09 * r(); f.carton('divers', G, np.array([x, .75 + .8 * r(), zc]) + D * R_ * .75 * r() ** .5, a1 * e, a2 * e, Z[('lierre0', 'lierre1', 'grappe0')[int(r() * 3)]], lin('#ffffff') * (.75 + .4 * r()), an, nor=D * .8, moyen=(3, 1.4))
    for zc in (-1.0, -2.6):   # rampes de lumiere au plafond
        sol('lampe', G, -sx + .5, zc - .07, sx - .5, zc + .07, plaf - .05, lin('#ffe2ae') * .58, 4, -1, bl, (0, 1)); f.boite('acier', G, (0, plaf - .02, zc), (2 * sx - .9, .06, .24), ACIER, .006, 'Zz', 4, seul=(0, 1))
    # colonnes, linteau, sous-face
    for i, G in enumerate(G4(w, d)):
        l = d if i % 2 else w; k = round(l / 3.4)
        for j in range(k + (0 if i % 2 else 1)):
            if i % 2 and j == 0: continue   # le coin est deja pose par l'autre face
            x = -l / 2 + .3 + j * (l - .6) / k; f.boite('laque', G, (x, 3.05, -.3), (.5, 5.3, .5), mur * .82, .03, 'xXZ', 7); f.boite('laque', G, (x, 3.05, -.3), (.5, 5.3, .5), mur * .82, .03, 'z', 7, seul=(0, 1)); f.boite('pierre', G, (x, .2, -.3), (.62, .4, .62), pierre * .85, .03, 'xXZ', 9); f.boite('pierre', G, (x, .2, -.3), (.62, .4, .62), pierre * .85, .03, 'Yz', 9, seul=(0, 1)); f.boite('acier', G, (x, .43, -.3), (.54, .06, .54), ACIER, .008, 'xXYZz', 6, seul=(0, 1))
            for v in (2.35, 4.2): f.boite('plastique', G, (x, v, -.3), (.505, .012, .505), mur * .45, .002, 'xXZz', 3, seul=(0,))
            f.coulure(G, x - .25, x + .25, 5.6, 2., .5)
        f.boite('acier', G, (0, y0 - .12, -.2), (l, .5, .5), cad * .96, .03, 'yZz', 6); f.coulure(G, -l / 2, l / 2, y0 - .1, .3, .5)
    sol('laque', F, -w / 2, -d / 2, w / 2, d / 2, y0 - .3, cad * .8, 3, -1)
    for i, G in enumerate(G4(w, d)):   # dalles du parvis sous les colonnes, spots encastres
        l = d if i % 2 else w; sol('carreaux', G, -l / 2, -.82, l / 2, 0, .035, lin('#b9b3a6'), 8) if i in (0, 3) else None
        if i in (0, 3):
            for x in np.linspace(-l / 2 + 1.2, l / 2 - 1.2, 5): f.tour_('lampe', X(G, T(x, y0 - .31, -.42), RX(math.pi)), [(.07, .004), (0, .005)], lin('#ffe2ae') * .6, 8, 5, seul=(0,)); f.tour_('acier', X(G, T(x, y0 - .31, -.42), RX(math.pi)), [(.11, 0), (.1, .012), (.07, .012)], ACIER, 8, 5, seul=(0,))
    # auvent dore, tirants, bandeau lumineux dessous
    G = G4(w, d)[0]; f.boite('laque', G, (0, 3.5, .5), (w * .5, .16, 1.9), dore, .02, 'xXyYZz', 8); f.poutre('acier', G, (-w * .25, 3.5, 1.45), (w * .25, 3.5, 1.45), .2, -.01, .03, ACIER, .008, dens=6)
    sol('lampe', G, -w * .23, -.3, w * .23, 1.3, 3.405, lin('#ffe6b8') * .5, 5, -1, bl)
    for s in (-1, 1): f.tube('acier', G, [(s * w * .2, 3.58, 1.25), (s * w * .2, 4.75, .06)], .016, ACIER, 5, 3, seul=(0, 1)); f.boite('acier', G, (s * w * .2, 4.75, .06), (.14, .2, .03), ACIER, .005, 'xXyYZ', 6, seul=(0,)); f.boite('acier', G, (s * w * .2, 3.6, 1.25), (.1, .06, .1), ACIER, .005, 'xXYZz', 6, seul=(0,))
    f.coulure(G, -w * .25, w * .25, 3.42, .2, .4)
    # ------------------------------------------------------------ enseignes : ecran de facade et bandeau de la banque
    for e in enseignes:
        l, hh = e['l'], e['h']
        if e['type'] == 'ecran':
            z = .75; Q_ = X(G, T(e['u'], e['y'], z)); f.boite('laque', Q_, (0, 0, -.12), (l + .24, hh + .24, .3), oran, .03, 'xXyYz', 5); m, k = 4, 5
            for a, e_, g in (((-l / 2 - .12, -hh / 2, 0), (-l / 2 - .12, hh / 2, 0), 0), ((l / 2 + .12, hh / 2, 0), (l / 2 + .12, -hh / 2, 0), 0), ((-l / 2 - .2, hh / 2 + .12, 0), (l / 2 + .2, hh / 2 + .12, 0), 1), ((-l / 2 - .2, -hh / 2 - .12, 0), (l / 2 + .2, -hh / 2 - .12, 0), 1)): f.poutre('laque', Q_, a, e_, .16, 0, .09, oran * 1.05, .015, dens=6)
            z_ = Z['ecran_soleil']; u = lambda q: z_[0] + (z_[2] - z_[0]) * q; v = lambda q: z_[1] + (z_[3] - z_[1]) * q
            for a in range(m):
                if a: x = -l / 2 + l * a / m; plat('caisson', Q_, x - .006, -hh / 2, x + .006, hh / 2, .052, [u(a / m), v(0), u(a / m) + 1e-4, v(1)], JOINT, 2, (0,))
            for g in range(1, k): yy = -hh / 2 + hh * g / k; plat('caisson', Q_, -l / 2, yy - .006, l / 2, yy + .006, .052, [u(0), v(g / k), u(1), v(g / k) + 1e-4], JOINT, 2, (0,))
            plat('caisson', Q_, -l / 2, -hh / 2, l / 2, hh / 2, .05, z_, '#ffffff', 2)
            for x in (-l * .4, l * .4):
                for yy in (-hh * .36, 0, hh * .36): f.boite('laque', Q_, (x, yy, -.48), (.15, .15, .56), oran * .9, .01, 'xXyY', 5, seul=(0, 1) if yy else None)
            f.poutre('acier', Q_, (-l / 2, hh / 2 + .3, -.35), (l / 2, hh / 2 + .3, -.35), .4, 0, .04, ACIER, .006, dens=4, haut=(0, 1, 0), seul=(0, 1)); f.tube('plastique', G, [(l / 2 - .4, e['y'] + hh / 2 + .1, .5), (l / 2 - .3, e['y'] + hh / 2 + .5, .2), (l / 2 - .3, e['y'] + hh / 2 + 1.6, .03)], .025, NOIR, 5, 3, seul=(0,))
            f.coulure(G, -l / 2, l / 2, e['y'] - hh / 2 - .3, 1.2, .5)
        else:
            Q_ = X(G, T(e['u'], e['y'], .12)); fo = lin(e['fond']); f.boite('laque', Q_, (0, 0, -.12), (l + .24, hh + .24, .3), fo * 1.05, .025, 'xXyYz', 9)
            for a, e_ in (((-l / 2 - .06, -hh / 2, 0), (-l / 2 - .06, hh / 2, 0)), ((l / 2 + .06, hh / 2, 0), (l / 2 + .06, -hh / 2, 0)), ((-l / 2 - .12, hh / 2 + .06, 0), (l / 2 + .12, hh / 2 + .06, 0)), ((-l / 2 - .12, -hh / 2 - .06, 0), (l / 2 + .12, -hh / 2 - .06, 0))): f.poutre('laque', Q_, a, e_, .11, 0, .07, dore * .9, .012, dens=8)
            z_ = Z['orion']; [plat('caisson', Q_, -l / 2 + l * a / 4, -hh / 2, -l / 2 + l * (a + 1) / 4, hh / 2, .05, [z_[0] + (z_[2] - z_[0]) * a / 4, z_[1], z_[0] + (z_[2] - z_[0]) * (a + 1) / 4, z_[3]], '#ffffff', 8) for a in range(4)]
    # ------------------------------------------------------------ a portee de main : distributeur, camera, plaque, cendrier, prise pompier
    x = 3.62; f.boite('acier', GH[0], (x, 1.2, .14), (.9, 1.9, .28), cad * .75, .02, 'xXyYZ', 9, seul=(0, 1, 2)); plat('caisson', GH[0], x - .24, 1.42, x + .24, 1.78, .284, Z['guichet'], '#ffffff', 10, (0, 1)); f.boite('plastique', GH[0], (x, 1.13, .3), (.44, .05, .22), NOIR, .008, 'xXyYZ', 9, seul=(0, 1)); f.boite('laque', GH[0], (x, 2.05, .2), (.9, .2, .34), dore, .015, 'xXyYZ', 9, seul=(0, 1))
    for a in range(4):
        for g in range(3): f.boite('acier', GH[0], (x - .1 + g * .055, 1.158, .24 + a * .04), (.04, .01, .028), '#e8ecec', .002, 'xYZ', 10, seul=(0,))
    f.boite('acier', G, (-w / 2 + .3, 1.75, -.035), (.34, .24, .02), dore * .8, .004, 'xXyYZ', 14, seul=(0, 1)); plat('article', G, -w / 2 + .16, 1.66, -w / 2 + .44, 1.84, -.022, Z['numero'], '#ffffff', 14, (0, 1))
    for i in (0, 3):
        Gc = G4(w, d)[i]; l = d if i else w; f.boite('plastique', Gc, (l / 2 - .3, 4.6, .06), (.1, .1, .22), cad * .7, .015, 'xXyYZ', 8, seul=(0, 1)); f.boite('acier', Gc, (l / 2 - .3, 4.72, .0), (.06, .16, .08), ACIER, .006, 'xXyYZ', 6, seul=(0, 1))
    G = G4(w, d)[3]; f.boite('laque', G, (-l / 2 + 3.6, .62, -.42), (.5, .5, .2), lin('#c8281e'), .015, 'xXyYZ', 9, seul=(0, 1)); [f.tour_('laiton', X(G, T(-l / 2 + 3.6 + s * .12, .62, -.32), RX(math.pi / 2)), [(.075, 0), (.075, .08), (.05, .09), (0, .09)], '#c89a48', 9, 8, seul=(0,)) for s in (-1, 1)]
    f.regle = None
