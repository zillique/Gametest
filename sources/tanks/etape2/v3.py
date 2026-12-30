"""V3, fleuriste : toit parallele a la rue, losanges de bois, grande boutique peinte, fleurs partout. construit(forge, immeuble, zones des images, enseigne)"""
from maisons import *
def construit(f, b, Z, enseigne=None):
    declare(Z, 'tulipes', 'roses', 'tournesols', 'pot_fleur'); s = Maison(f, b, Z, enseigne, 1.); w, d, h, y0, n, H, e, r = s.w, s.d, s.h, s.y0, s.n, s.H, s.e, s.r
    MU = s.mur * [1.02, 1., .95]; BO = lin('#5c4a2a') * 1.15; VE = lin('#5f7a34') * 1.1; RO = lin('#c8485a'); s.bois = BO; CR = lin('#f3ead2') * .9; s.cr = CR
    G0 = s.G[0]; B = w / 3; xs = [-w / 2 + (j + .5) * B for j in range(3)]; lw, wh, al = 1.02, h * .5, h * .3
    for k in range(n):   # etages : losanges entre les fenetres
        f.niv = s.n0; av = .16 * (k + 1); G = X(G0, T(0, 0, av)); y = y0 + k * h; f.plan('enduit', G, -w / 2, y, w / 2, y + h, 0, MU, [(x - lw / 2, y + al, x + lw / 2, y + al + wh) for x in xs], duv=(k * 2.1, k * 1.3)); f.coulure(G, -w / 2, w / 2, y + h - .2, .7, .55); s.solives(G0, y, av)
        s.P(G, (-w / 2, y + .1), (w / 2, y + .1), .23, .03, 5, True); s.P(G, (-w / 2, y + h - .1), (w / 2, y + h - .1), .22, .022, 5, True)
        for j, x in enumerate(xs):
            s.baie(G, x, y + al, lw, wh, 'enduit', MU * .9, carreaux=(1, 2), imposte=.27, allume=(k, j) == (1, 0), rideau=['voile', 'brise', 'voile', None][(j + 2 * k) % 4])
            for g in (-1, 1): s.P(G, (x + g * (lw / 2 + .07), y + .2), (x + g * (lw / 2 + .07), y + h - .2), .14, .012)
            s.P(G, (x - lw / 2 - .12, y + al - .05), (x + lw / 2 + .12, y + al - .05), .1, .05, 1, seul=(0, 1)); s.P(G, (x - lw / 2 - .1, y + al + wh + .05), (x + lw / 2 + .1, y + al + wh + .05), .11, .02, 1)
            s.bac(G, x, y + al - .02, .2, lw + .2, j * 2 + k * 3, 'bois', VE * 1.1, 1.12)
            for g in (-1, 1): s.P(G, (x, y + al - .1), (x + g * lw * .45, y + .22), .09, -.012, 1, seul=(0, 1))
        for a, c in [(-w / 2 + .1, xs[0] - lw / 2 - .14), (xs[0] + lw / 2 + .14, xs[1] - lw / 2 - .14), (xs[1] + lw / 2 + .14, xs[2] - lw / 2 - .14), (xs[2] + lw / 2 + .14, w / 2 - .1)]:
            ya, yb = y + .22, y + h - .21; m = 2; p = (yb - ya) / m; mi = (a + c) / 2
            if c - a > .7:
                for q in range(m): Y = ya + (q + .5) * p; [s.P(G, u, v, .085, -.014, 1) for u, v in (((mi, Y + p / 2), (c, Y)), ((c, Y), (mi, Y - p / 2)), ((mi, Y - p / 2), (a, Y)), ((a, Y), (mi, Y + p / 2)))]
            else:
                bo = a if a < -w / 2 + .3 else c; s.P(G, (bo, y + .2), (bo, y + h - .2), .2, .008); u, v = (a, c) if a == bo else (c, a); s.P(G, (u, ya), (v, ya + p), .085, -.014, 1); s.P(G, (v, ya + p), (u, yb), .085, -.014, 1)
    s.flancs('enduit', MU, True, fen=[(1, 0, 0), (1, 1, 0)], lw=.8, wh=1.3, cbas=lin(PI) * .72)
    # ------------------------------------------------------------ la boutique : boiserie sur toute la largeur
    G = s.face(0); f.niv = s.n0; ym = y0 - .3; f.plan('pierre', G, -w / 2, 0, w / 2, y0, 0, lin(PI) * .95, [(-w / 2 + .32, 0, w / 2 - .32, ym - .1)]); f.coulure(G, -w / 2, w / 2, y0 - .1, .8, .6); [s.chaine(G, g * w / 2 + g * .03, g, .1, y0 - .05, lin(PI) * 1.02, 0, (.34, .24), .4) for g in (-1, 1)]
    x0, x1 = -w / 2 + .32, w / 2 - .32; pb = .56; s.devanture(G, x0, x1, ym, VE, [(x0 + .14, -pb - .16, 'vitre'), (-pb, pb, 'porte'), (pb + .16, x1 - .14, 'vitre')], .46, fronton=.44, carreaux=(3, 1), rel=.045)
    s.porte(G, 0, .12, 2 * pb, 2.05, VE * 1.15, -.3, .66, 2, (1, 2)); f.poutre('boispeint', X(G, T(0, 0, -.3)), (-pb, 2.2, 0), (pb, 2.2, 0), .08, -.02, .06, VE, .012); s.vitre(G, -pb, 2.2, pb, ym - .42, -.29); s.marche(G, 0, 1.7)
    f.boite('terre', G, (0, y0 - .16, .03), (w - .2, .05, .05), lin('#b8623a'), .01, 'yYZ', seul=(0,))
    for q, x in enumerate(np.linspace(x0 + .5, x1 - .5, 7)): u = .1; [disque_b(f, Z['uni'], X(G, T(x + u * math.cos(t), ym - .22 + u * math.sin(t), .06)), .055, s.var(['#f0a8bc', '#f4d27a', '#e8707a'][q % 3], .06), 6, 6, seul=(0,)) for t in np.linspace(0, 5.03, 5)]; disque_b(f, Z['uni'], X(G, T(x, ym - .22, .07)), .045, lin('#8a4a20'), 6, 6, seul=(0,))   # fleurs peintes sur le bandeau
    # dedans : gradins de seaux, comptoir, suspensions
    s.salle(G, x0, x1, .1, 2.95, -.34, -2.9, '#dfe6c4', '#a88a64'); NOMS = ['tulipes', 'roses', 'tournesols']
    for g in (-1, 1):
        for q, (y, z) in enumerate(((.62, -.52), (.95, -.86), (1.28, -1.2))):
            c = g * (pb + .16 + 1.02); f.boite('bois', G, (c, y - .27, z), (1.9, .5, .36), lin('#a87a4c') * (1 - .1 * q), .012, 'xXYZ', 7, seul=(0, 1))
            for u in range(5): f.pose('seau_' + NOMS[(u + q + (g > 0)) % 3], X(G, T(c + (u - 2) * .37 + s.alea.normal(0, .015), y - .02, z), RY(s.alea.uniform(-.5, .5)), ECH(1., s.alea.uniform(.9, 1.12), 1.)), lin('#ffffff') * s.alea.uniform(.85, 1.05))
        s.lampe(G, g * 1.75, 2.3, -.9, force=1.1); s.lampe(G, g * .9, 2.35, -1.9)
        for u in (1.05, 2.3): s.pot(G, g * u, 1.95, -1.6, int(u * 3), 1.1); [f.tube('fer', G, [(g * u + t * .13, 2.15, -1.6), (g * u, 2.9, -1.6)], .004, FER, 3, 3, seul=(0,)) for t in (-1, 1)]
    f.boite('bois', G, (0, .6, -2.3), (1.7, 1., .5), lin('#8a9a5c'), .02, 'xXYZ', 7); f.boite('bois', G, (0, 1.12, -2.28), (1.85, .05, .6), lin('#c89a64'), .012, 'xXyYZ', 7); s.lampe(G, 0, 2.3, -1.7)
    # stores ronds a rayures roses, au-dessus des deux vitrines
    for g in (-1, 1): s.toile(G, g * 2.07, 1.72, y0 - .42, .8, .4, ['#e8708a', '#fff6ea'], 'corbeille', 7, .1)
    # ------------------------------------------------------------ toit et lucarnes
    p = s.toit_rue(s.toit * 1.0, 'enduit', MU, .16 * n)
    for x, k in ((-.27 * w, 1), (.27 * w, 3)): s.lucarne(x, p, 'pignon', s.toit, 'enduit', CR, bois=BO)
    s.cheminee('enduit', CR * .9, 'pierre', 1, '#d9c39a', True); s.descente(X(G0, T(0, 0, 0)), [(-w / 2 + .12, H + .02, .5), (-w / 2 + .12, H - .35, .42), (-w / 2 + .12, y0 + .4, .25), (-w / 2 + .12, y0 - .1, .06), (-w / 2 + .12, 1., .03)]); s.enseigne('volutes')
