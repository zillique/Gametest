"""N7, Takumo et l'arcade : facade lisse noire et violette barree de lattes de lumiere du store au toit, entree en tunnel d'arceaux de neon bordee de bornes de jeu, toit plat a antennes. Pieces : outils_neons.py"""
from outils_neons import *
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, vio = s.mur * .8, s.cad; noir = lin('#211530'); yh = 2.72; t = w / 3; xs = [-t, 0, t]; lw, lh = .98, 1.65; A, B_ = lin('#ff3fa8'), lin('#28d8f0')
    s.cotes('tole', s.mur); f.plan('laque', G, -w / 2, y0, w / 2, H, 0, mur, [(x - lw / 2, y0 + k * h + .84, x + lw / 2, y0 + k * h + .84 + lh) for x in xs for k in range(n)], dens=14)
    GEN = ['piece', 'rideau', 'store', 'noir', 'piece', 'lames', 'rideau', 'piece', 'noir', 'piece', 'store']
    for k in range(n):
        for j, x in enumerate(xs): s.fenetre(G, x, y0 + k * h + .84, lw, lh, GEN[(k * 5 + j * 3) % 11], al=noir * 1.5, prof=.12, vantaux=1, croise=False, appui=False, tab='laque', coltab=noir, te=('#8ff2ea', '#ffc46a', '#ff9ac8', '#c79bff')[(k * 3 + j) % 4])
        y = y0 + k * h + 2.86; f.poutre('laque', G, (-w / 2, y, 0), (w / 2, y, 0), .05, -.01, .02, noir, .004, dens=5, seul=(0, 1))
    # ------------------------------------------------------------ lattes : goulotte noire continue, tronçons allumes aux memes places que la maquette
    dx = lambda q: -.3 if q[0] > 1.5 and 9.4 < q[1] < 19 else 0.; ob = [(q[0] + dx(q), q[1], .45, .36) for q in s.M['clims']] + [(q[0] + dx(q), q[1] + .0, q[3] / 2 * (.72 if dx(q) else 1) + .04, .36) for q in s.M['auvents']]; devant = lambda x, ya, yb: any(abs(x - a) < lw / 2 - .02 for a in xs) and any(ya < y0 + k * h + .84 + lh and yb > y0 + k * h + .84 for k in range(n)); libre = lambda x, ya, yb: not devant(x, ya, yb) and not any(abs(x - a) < c and ya < y + e and yb > y - e for a, y, c, e in ob); z_ = [(s.un[0] + s.un[2]) / 2, (s.un[1] + s.un[3]) / 2]
    for i in range(15):
        u = (i + .5) / 15; x = -w / 2 + u * w; ya = 4.3 if abs(x) < 2.5 else y0
        while ya < H - .2:   # goulotte coupee la ou passe un climatiseur ou un petit auvent
            yb = ya
            while yb < H and libre(x, yb, min(yb + .1, H)): yb = min(yb + .1, H)
            if yb - ya > .4: s.b('laque', G, x, (ya + yb) / 2, .09, .1, yb - ya, .18, noir, .01, 'xXyYZ', 6)
            ya = yb + .1
        for v_ in range(2 * n):
            v = (v_ + .5) / (2 * n); y = y0 + v * (H - y0)
            plus = math.sin(u * 7 + v * 9) + math.sin(v * 15 - u * 4) <= -.5   # tube ajoute entre ceux de la maquette : il affleure la goulotte
            if plus and (i * 5 + v_ * 2) % 7 in (0, 3) or y < 4.3 + .5 and abs(x) < 2.5 or not libre(x, y - .5, y + .5): continue
            m = min(1, max(0, v * .8 + math.sin(u * 6) * .2)); col = (A * (1 - m) + B_ * m) * (.55, 1.1, .9, 1.25)[(i * 3 + v_ * 5) % 4] if (i * 7 + v_ * 3) % 13 else lin('#ffc24a') * .9; X_ = [-.035, -.035, .035, .035]; Z_ = [.178, .195, .195, .178] if plus else [.178, .26, .26, .178]; f.nappe('caissonb', G, [[(x + a, y + e, c) for a, c in zip(X_, Z_)] for e in (-.48, .48)], [[(-1, 0, .3), (-.6, 0, 1), (.6, 0, 1), (1, 0, .3)]] * 2, np.full((2, 4, 2), z_), col, 5, lod=(None, ([0, 1], [0, 1, 2, 3], None), ([0, 1], [1, 2], None)), mini=(0, 0, 0)); s.b('laque', G, x, y + .5, .2, .09, .03, .13, noir, .004, 'xXyYZ', 4, (0,)); s.b('laque', G, x, y - .5, .2, .09, .03, .13, noir, .004, 'xXyYZ', 4, (0,))
    s.clims(dx=dx, teinte=lambda q: ('#d8d4cc', '#8fb8c8', '#c8a878', '#d8d4cc', '#b8b0c8', '#d88a7a')[int(q[0] * 3 + q[1] * 7) % 6]); s.auvents([vio * .6, B_ * .45, A * .7, lin('#e8a020') * .7], dx=dx, k=lambda q: .72 if dx(q) else 1., tombe=.06); s.fils(G, -w / 2 + .05, 4.4, H - .3)
    # traces de vie : pots sur trois climatiseurs, un fil a linge en haut, boites lumineuses dans trois fenetres
    for q_, (i, g) in enumerate(((1, 0), (5, 1), (8, 0))): q = s.M['clims'][i]; f.pose(f'geranium{g}', X(G, T(q[0] + dx(q) - .1, q[1] + .41, .2), ECH(.62, .62, .55))); f.tour_('bois', X(G, T(q[0] + dx(q) - .1, q[1] + .26, .2)), [(.08, 0), (.12, .15), (0, .15)], ('#e8742a', '#f2efe6', '#2f8f8a')[q_], 7, 6, seul=(0, 1))
    yl = y0 + 7 * h + .7; [s.b('fer', G, x_, yl, .165, .03, .03, .33, GRIS, .004, 'xXyYZ', 4, (0, 1)) for x_ in (-.72, .72)]; s.cable(G, s.pend((-.72, yl, .32), (.72, yl, .32), .035, 5), .01, '#e8e4da', (0, 1))   # un vrai fil a linge, tendu entre deux bras, au dernier etage, la ou il n'y a ni climatiseur ni auvent
    for v, (x_, l_, z__) in enumerate(((-.38, .36, 'linge1'), (.02, .36, 'linge3'), (.4, .3, 'linge0'))): s.face('vignette', G, x_ - l_ / 2, yl - .53, x_ + l_ / 2, yl - .025, .325, Z[z__], '#ffffff', 5, (0, 1))
    for j, k, z__ in ((0, 1, 'jeu1'), (2, 3, 'jeu0'), (1, 5, 'jeu2')): x, y = xs[j], y0 + k * h + .84; s.b('plastique', G, x - .1, y + .3, -.1, .5, .44, .02, NOIR, .01, 'xXyYZ', 6, (0, 1)); s.face('caissonb', G, x - .31, y + .11, x + .11, y + .49, -.085, Z[z__], '#ffffff', 7, (0, 1)); s.accroche(2.0, 8.0, 1.2, 2.45) if j == 0 else None
    # ------------------------------------------------------------ rez-de-chaussee : tunnel
    xa = 1.95; f.plan('laque', G, -w / 2, 0, w / 2, y0, 0, noir * 1.2, [(-xa, .02, xa, yh)], dens=14); s.salle(-xa, xa, yh, 3.6, lin('#3a2a6a'), lin('#2a1450'), '#1a1030', lampes=1, te='#c79bff', zf=0., dens=6, force=.7)
    for i in range(5):   # arceaux de neon, de plus en plus loin
        z = -.25 - i * .72; a = xa - .06 - .0 * i; f.tube('neon', G, [(-a, .1, z), (-a, yh - .5, z), (-a + .15, yh - .2, z), (-a + .45, yh - .08, z), (a - .45, yh - .08, z), (a - .15, yh - .2, z), (a, yh - .5, z), (a, .1, z)], .028, (A, vio, B_)[i % 3], 6, 3, seul=None)
    for sg in (-1, 1):
        for i in range(4): f.pose('borne', X(G, T(sg * (xa - .13), .03, -.62 - i * .74), RY(-sg * math.pi / 2)), (lin('#3a3aa8'), lin('#c8285a'), lin('#1f8f86'), lin('#e8a020'))[(i + (sg > 0) * 2) % 4], (Z[f'jeu{(i * 3 + (sg > 0)) % 4}'][0] * 0, 0, 1))
    j = Z['jeu3']; s.face('caissonb', G, -.95, .75, .95, 2.1, -3.57, j, '#ffffff', 9); s.b('laque', G, 0, 1.42, -3.59, 2.06, 1.5, .02, NOIR, .004, 'xXyYZ', 7, (0, 1))
    for i in range(3): z = -.5 - i * .95; [s.quad('caissonb', G, [[sg * .05, .036, z], [sg * .42, .036, z + .34], [sg * .05, .036, z - .2], [sg * .42, .036, z + .14]], (0, 1, 0), s.un, (A, lin('#ffc24a'), B_)[i] * .8, 6, (0, 1)) for sg in (-1, 1)]   # fleches de lumiere au sol
    for sg, i in ((-1, 0), (1, 1), (-1, 2)): x, z = sg * (xa - .78), -.62 - i * .74; f.pose('tabouret', X(G, T(x, .03, z)), (A, lin('#ffc24a'), B_)[i] * .9)
    s.b('tole', G, .62, .78, -3.1, .62, 1.5, .5, lin('#e8a020'), .03, 'xXYZ', 7); s.face('caissonb', G, .38, 1.12, .86, 1.42, -2.845, s.un, '#fff0c0', 8, (0, 1)); s.b('plastique', G, .62, .62, -2.84, .34, .12, .03, NOIR, .006, seul=(0, 1)); [s.disque('laiton', X(G, T(.44 + v * .18, .92, -2.84)), .05, '#ffc24a', 8, 6, None, (0,)) for v in range(3)]   # changeur de monnaie
    s.b('bois', G, -.72, .22, -.42, .44, .38, .36, '#c98d52', .01, 'xXYZ', 7, (0, 1)); [f.pose('canette', X(G, T(-.84 + v * .13, .41, -.4 - .07 * v)), '#ffffff', s.emb(v * 3)) for v in range(3)]   # caisse retournee et canettes
    for a, e in (((-xa - .1, 0, 0), (-xa - .1, yh + .1, 0)), ((xa + .1, yh + .1, 0), (xa + .1, 0, 0)), ((-xa - .2, yh + .1, 0), (xa + .2, yh + .1, 0))): f.poutre('laque', G, a, e, .2, -.05, .02, vio * .5, .015, dens=10)
    for sg in (-1, 1): s.face('vignette', G, sg * 2.38 - .2, 1.15, sg * 2.38 + .2, 1.71, .008, Z['affiche_micro' if sg > 0 else 'film2'], '#ffffff', 11); f.tube('neon', G, [(sg * 2.25, .3, .018), (sg * 2.25, .95, .018)], .012, B_, 5, 2)
    s.b('tole', G, 0, .02, -.02, 2 * xa, .04, .06, vio * .4, .01, 'YZ', 7); s.store(G, w, [noir * 1.6, noir * 1.6, vio * .8], 15, False, bas=.14)
    s.bandeau(s.E['ARCADE'], z=.04, fx=(1.02, .4)); s.drapeau(s.E['TAKUMO'], 1.2, zmur=.0)
    s.toit('laque', mur); s.machines(); s.antennes(); f.tube('neon', G, [(-w / 2 + .1, H + .7, .03), (w / 2 - .1, H + .7, .03)], .025, vio, 5, 2, seul=None)
    for q in range(6): u = -w / 2 + .15 + (w - .3) * np.array([q, q + .5, q + 1]) / 6; f.tube('neon', G, [(a, H + (.58 if v == 1 else .16), .028) for v, a in enumerate(u)], .02, (A, B_)[q % 2], 4, 2, seul=(0, 1))   # couronne de chevrons sur le garde-corps
    [s.parabole(X(F, T(x, H + v, z - .12)), 0, 0, .12, .24, an) for x, v, z, an in ((1.046, 1.5, 1.02, .5),)]; s.fin()
