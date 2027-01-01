"""N11, Palais Jade et epices : mur vert a medaillons dores, auvents de tuiles rouge sombre, galeries de bois a balustres, rangs de lampions, etal d'epices en pyramides, toit en pagode. Pieces : outils_neons.py"""
from outils_neons import *
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, or_, tui, feu = s.mur * 1.2, s.cad, s.toi * 1.5, s.acc; yh = 2.6; t = w / 3; xs = [-t, 0, t]; lw = 1.02; bois = lin('#8a4a24')
    fe = [(x, y0 + k * h + (1.42 if k == 0 else .84), 1.07 if k == 0 else 1.62, k) for k in range(n) for x in xs]; s.cotes('enduit', s.mur); f.plan('enduit', G, -w / 2, y0, w / 2, H, 0, mur, [(x - lw / 2, y, x + lw / 2, y + hh) for x, y, hh, k in fe], dens=14)
    GEN = ['store', 'rideau', 'piece', 'noir', 'lames', 'piece', 'rideau', 'noir', 'store', 'piece', 'noir']
    for i, (x, y, hh, k) in enumerate(fe):
        s.fenetre(G, x, y, lw, hh, GEN[i % 11], al=bois * .9, tab='bois', coltab=bois, appui=False, croise=False, loin=True); f.poutre('bois', G, (x - lw / 2 - .12, y + hh + .07, 0), (x + lw / 2 + .12, y + hh + .07, 0), .13, 0, .06, bois, .01, dens=7)
        for a in (.33, .66): s.b('bois', G, x, y + hh * a, -.12, lw, .035, .02, bois, .002, 'YZ', 5, (0, 1))
    for k in range(1, n):   # galerie etroite de bois : plancher, balustres, main courante
        y = y0 + k * h; 
        if k != 2: f.poutre('bois', G, (-w / 2, y + .0, 0), (w / 2, y + .0, 0), .12, 0, .19, bois * .9, .008, dens=8); s.face('bois', G, -w / 2, y - .3, w / 2, y - .07, .012, None, bois * .7, 7)
        yb = y + (.06 if k != 2 else .68); zb = .135; hb = .72 if k != 2 else .2
        if k == 2: continue
        for q in range(4): x = -w / 2 + .05 + q * (w - .1) / 3; s.b('bois', G, x, yb + .42, zb, .07, .84, .07, bois * 1.1, .01, dens=6)
        f.poutre('bois', G, (-w / 2, yb + hb + .09, zb), (w / 2, yb + hb + .09, zb), .05, -.045, .045, bois * 1.25, .012, dens=8); f.poutre('bois', G, (-w / 2, yb + .07, zb), (w / 2, yb + .07, zb), .04, -.03, .03, bois, .006, dens=5, seul=(0, 1)); m = 11
        [f.pose('balustre', X(G, T(-w / 2 + .05 + (w - .1) * (q + .5) / m, yb + .06, zb), ECH(1, .9, 1)), (feu * .8 if k % 2 else bois * 1.3)) for q in range(m)]
    for x in (-t / 2, t / 2):   # medaillons dores entre les fenetres
        for k in range(n): y = y0 + k * h + (1.95 if k else 2.05); M = X(G, T(x, y, .0)); s.disque('vignette', X(M, T(0, 0, .035)), .3, '#ffffff', 12, 11, Z['medaillon'], rond=True); s.couronne('laiton', M, [(.34, -.01), (.32, .05), (.285, .03)], or_)
    for x in (-w / 2 + .1, w / 2 - .1): f.tour_('laque', X(G, T(x, 0, -.03)), [(.09, .02), (.09, y0)], tui * 1.1, 10, 7, sz=.5, seul=None); f.tour_('laque', X(G, T(x, 0, .0)), [(.08, y0 + .7), (.08, H)], tui * 1.1, 10, 6, seul=None)
    for k in (0, 2, n): s.auvent(G, y0 + k * h, w, 1. if k == n else .8, tui, bois, leve=.35, tuile='#ffd05a', pas=.3, joues=k == n); [s.lampion(G, x, y0 + k * h - .11, (1. if k == n else .8) - .02, .34, '#ffb43c' if q % 2 else '#ff4a2c', y0 + k * h + (.05 if k == 2 else .0)) for q, x in enumerate(np.linspace(-w * .25, w * .25, 3)) if k]
    bat = lambda q: -.25 if 0 else 0.; mil = lambda q: 9 < q[1] < 10   # ces deux-la tombent dans le petit toit du milieu : retires
    s.clims(mil, dz=lambda q: .19); s.auvents([tui, lin('#c8862a'), tui * 1.2], tombe=.08)
    # ------------------------------------------------------------ rez-de-chaussee : etal d'epices grand ouvert
    xa, xb = -w / 2 + .3, 1.2; xc, xd = 1.55, w / 2 - .3; f.plan('bois', G, -w / 2, 0, w / 2, y0, 0, bois * .75, [(xa, .02, xb, yh), (xc, .02, xd, yh)], dens=12); m, la = (xa + xb) / 2, xb - xa; s.salle(xa, xb, yh, 2.1, lin('#7a5a3a'), lin('#c8a468') * .8, '#e8d8b0', lampes=2, te='#ffd898', zf=0.)
    EP = ['#e8a010', '#c8281a', '#d8641a', '#6a3a1a', '#9aa83a', '#f0d060', '#a81a3a', '#e88a50']
    for q, (ze, yy) in enumerate(((-.42, .5), (-.95, .84))):   # deux gradins de bacs, une pyramide d'epice dans chacun
        s.b('bois', G, m, yy / 2, ze, la - .06, yy, .5, bois * (1.1 - .15 * q), .01, 'YZ', 9)
        for i in range(5):
            x = xa + .3 + i * (la - .6) / 4; c = lin(EP[(i * 3 + q * 2) % 8]); s.b('bois', G, x, yy + .06, ze, .54, .12, .44, '#c98d52', .01, 'xXYZ', 8); f.tour_('enduit', X(G, T(x, yy + .11, ze)), [(.215, 0), (.19, .05), (.05, .26), (0, .29)], c, 12, 11, sz=.92, seul=None); s.b('laque', G, x + .13, yy + .2, ze + .2, .12, .08, .01, '#fff6e0', .003, 'Z', 9, (0,)) if 0 else s.face('laque', G, x - .1, yy + .03, x + .1, yy + .1, ze + .223, None, '#fff6e0', 8, (0, 1))
    [s.face('vignette', G, xa + la * q / 2, 1.2, xa + la * (q + 1) / 2, 2.3, -2.08, Z['bar'], '#c8b898', 8) for q in range(2)]; s.b('bois', G, m, 1.2, -1.98, la, .05, .2, bois * 1.2, .006, 'YZ', 6)
    for q in range(3): x = xa + .5 + q * (la - 1.) / 2; f.pose('lampionnet', X(G, T(x, 2.24, -.35), ECH(.42, .42, .42)), lin('#ff4a2c' if q % 2 else '#ffb43c')); s.cable(G, [(x, yh, -.35), (x, 2.34, -.35)], seul=(0,))
    for q in range(2): x = m + (q - .5) * (la - 1.) / 2; [f.tube('divers' if 0 else 'laque', G, [(x + v * .03, yh - .02, -.75), (x + v * .05, 2.05 - .06 * v, -.75)], [.012, .03], '#c8201a', 5, 6, seul=(0, 1)) for v in (-1, 0, 1)]   # piments secs
    s.face('vignette', G, xb - .5, 1.2, xb - .1, 1.24, -2.09, Z['carte_epice'], '#ffffff', 6) if 0 else s.face('vignette', G, xb + .04, 1.15, xb + .31, 1.57, .008, Z['carte_epice'], '#ffffff', 11)
    for a, e in (((xa + .05, 0, 0), (xa + .05, yh, 0)), ((xb - .05, yh, 0), (xb - .05, 0, 0)), ((xa, yh - .05, 0), (xb, yh - .05, 0))): f.poutre('bois', G, a, e, .11, -.1, .018, tui * 1.1, .012, dens=9)
    f.creux('bois', G, xc, .02, xd, yh, 0, .2, bois * .7, 8); s.face('laque', G, xc + .05, .05, xd - .05, yh - .05, -.18, None, mur * .7, 12); s.montants(G, xc, xd, .02, yh, -.19, or_ * .8, 'laiton', .07, .06, (.95,)); xm = (xc + xd) / 2; s.disque('vignette', X(G, T(xm, 1.65, -.165)), .3, '#ffffff', 18, 12, Z['medaillon']); f.tube('laiton', G, [(xd - .18, .95, -.15), (xd - .18, .95, -.07), (xd - .18, 1.3, -.07), (xd - .18, 1.3, -.15)], .014, or_, 5, 5, seul=(0,)); s.b('pierre', G, xm, .03, -.05, xd - xc, .06, .13, '#8a8a7a', .01, 'YZ', 8)
    s.store(G, w, [tui * 1.1, tui * 1.1, lin('#e8c060')], 11, True, bas=.24)
    s.bandeau(s.E['ÉPICES'], dy=y0 + 1.0 - 3.8, z=.03, ep=.13, h=.6, l=4.3, fx=.62); s.drapeau(s.E['PALAIS JADE'], 1.95, bras=(4.2, -.15, -4.3), tirant=False)
    s.toit('enduit', mur, pagode=True); s.pagode(tui, bois, mur * .6); s.machines(lambda x, z: z > .5); s.antennes(); s.fin()
