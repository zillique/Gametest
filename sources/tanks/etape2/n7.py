"""N7, Takumo et l'arcade : facade lisse noire et violette barree de lattes de lumiere du store au toit, entree en tunnel d'arceaux de neon bordee de bornes de jeu, toit plat a antennes. Pieces : outils_neons.py"""
from outils_neons import *
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, vio = s.mur * .8, s.cad; noir = lin('#211530'); yh = 2.72; t = w / 3; xs = [-t, 0, t]; lw, lh = .98, 1.65; A, B_ = lin('#ff3fa8'), lin('#28d8f0')
    s.cotes('tole', s.mur); f.plan('laque', G, -w / 2, y0, w / 2, H, 0, mur, [(x - lw / 2, y0 + k * h + .84, x + lw / 2, y0 + k * h + .84 + lh) for x in xs for k in range(n)], dens=14)
    GEN = ['piece', 'noir', 'store', 'noir', 'piece', 'lames', 'noir', 'rideau', 'noir', 'piece', 'store']
    for k in range(n):
        for j, x in enumerate(xs): s.fenetre(G, x, y0 + k * h + .84, lw, lh, GEN[(k * 5 + j * 3) % 11], al=noir * 1.5, prof=.12, vantaux=1, croise=False, appui=False, tab='laque', coltab=noir, te=('#8ff2ea', '#c79bff', '#ff9ac8')[(k + j) % 3])
        y = y0 + k * h + 2.86; f.poutre('laque', G, (-w / 2, y, 0), (w / 2, y, 0), .05, -.01, .02, noir, .004, dens=5, seul=(0, 1))
    # ------------------------------------------------------------ lattes : goulotte noire continue, tronçons allumes aux memes places que la maquette
    dx = lambda q: -.3 if q[0] > 1.5 and 9.4 < q[1] < 19 else 0.; ob = [(q[0] + dx(q), q[1], .45, .36) for q in s.M['clims']] + [(q[0] + dx(q), q[1] + .0, q[3] / 2 * (.72 if dx(q) else 1) + .04, .36) for q in s.M['auvents']]; libre = lambda x, ya, yb: not any(abs(x - a) < c and ya < y + e and yb > y - e for a, y, c, e in ob); z_ = [(s.un[0] + s.un[2]) / 2, (s.un[1] + s.un[3]) / 2]
    for i in range(15):
        u = (i + .5) / 15; x = -w / 2 + u * w; ya = 4.3 if abs(x) < 2.5 else y0
        while ya < H - .2:   # goulotte coupee la ou passe un climatiseur ou un petit auvent
            yb = ya
            while yb < H and libre(x, yb, min(yb + .25, H)): yb = min(yb + .25, H)
            if yb - ya > .4: s.b('laque', G, x, (ya + yb) / 2, .09, .1, yb - ya, .18, noir, .01, 'xXyYZ', 6)
            ya = yb + .25
        for v_ in range(2 * n):
            v = (v_ + .5) / (2 * n); y = y0 + v * (H - y0)
            if math.sin(u * 7 + v * 9) + math.sin(v * 15 - u * 4) <= -.5 or y < 4.3 + .5 and abs(x) < 2.5 or not libre(x, y - .5, y + .5): continue
            m = min(1, max(0, v * .8 + math.sin(u * 6) * .2)); col = A * (1 - m) + B_ * m; X_ = [-.035, -.035, .035, .035]; Z_ = [.178, .26, .26, .178]; f.nappe('caissonb', G, [[(x + a, y + e, c) for a, c in zip(X_, Z_)] for e in (-.48, .48)], [[(-1, 0, .3), (-.6, 0, 1), (.6, 0, 1), (1, 0, .3)]] * 2, np.full((2, 4, 2), z_), col, 5, lod=(None, ([0, 1], [0, 1, 2, 3], None), ([0, 1], [1, 2], None)), mini=(0, 0, 0)); s.b('laque', G, x, y + .5, .2, .09, .03, .13, noir, .004, 'xXyYZ', 4, (0,)); s.b('laque', G, x, y - .5, .2, .09, .03, .13, noir, .004, 'xXyYZ', 4, (0,))
    s.clims(dx=dx); s.auvents([vio * .6, noir * 2, A * .7], dx=dx, k=lambda q: .72 if dx(q) else 1., tombe=.06); s.fils(G, -w / 2 + .05, 4.4, H - .3)
    # ------------------------------------------------------------ rez-de-chaussee : tunnel
    xa = 1.95; f.plan('laque', G, -w / 2, 0, w / 2, y0, 0, noir * 1.2, [(-xa, .02, xa, yh)], dens=14); s.salle(-xa, xa, yh, 3.6, lin('#3a2a6a'), lin('#2a1450'), '#1a1030', lampes=1, te='#c79bff', zf=0., dens=6, force=.7)
    for i in range(5):   # arceaux de neon, de plus en plus loin
        z = -.25 - i * .72; a = xa - .06 - .0 * i; f.tube('neon', G, [(-a, .1, z), (-a, yh - .5, z), (-a + .15, yh - .2, z), (-a + .45, yh - .08, z), (a - .45, yh - .08, z), (a - .15, yh - .2, z), (a, yh - .5, z), (a, .1, z)], .028, (A, vio, B_)[i % 3], 6, 3, seul=None)
    for sg in (-1, 1):
        for i in range(4): f.pose('borne', X(G, T(sg * (xa - .13), .03, -.62 - i * .74), RY(-sg * math.pi / 2)), (lin('#3a3aa8'), lin('#c8285a'), lin('#1f8f86'), lin('#e8a020'))[(i + (sg > 0) * 2) % 4], (Z[f'jeu{(i * 3 + (sg > 0)) % 4}'][0] * 0, 0, 1))
    j = Z['jeu3']; s.face('caissonb', G, -.62, .75, .62, 1.7, -3.57, j, '#ffffff', 9); s.b('laque', G, 0, 1.22, -3.59, 1.4, 1.1, .02, NOIR, .004, 'xXyYZ', 7, (0, 1))
    for a, e in (((-xa - .1, 0, 0), (-xa - .1, yh + .1, 0)), ((xa + .1, yh + .1, 0), (xa + .1, 0, 0)), ((-xa - .2, yh + .1, 0), (xa + .2, yh + .1, 0))): f.poutre('laque', G, a, e, .2, -.05, .02, vio * .5, .015, dens=10)
    for sg in (-1, 1): s.face('vignette', G, sg * 2.38 - .2, 1.15, sg * 2.38 + .2, 1.71, .008, Z['affiche_micro' if sg > 0 else 'film2'], '#ffffff', 11); f.tube('neon', G, [(sg * 2.25, .3, .018), (sg * 2.25, .95, .018)], .012, B_, 5, 2)
    s.b('tole', G, 0, .02, -.02, 2 * xa, .04, .06, vio * .4, .01, 'YZ', 7); s.store(G, w, [noir * 1.6, noir * 1.6, vio * .8], 15, False, bas=.14)
    s.bandeau(s.E['ARCADE'], z=.04); s.drapeau(s.E['TAKUMO'], 1.2, zmur=.0)
    s.toit('laque', mur); s.machines(); s.antennes(); f.tube('neon', G, [(-w / 2 + .1, H + .62, .03), (w / 2 - .1, H + .62, .03)], .025, vio, 5, 2, seul=None); s.fin()
