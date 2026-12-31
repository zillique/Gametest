"""V4, libraire : tourelle d'angle a fleche d'ardoise bleue, enduit creme et chaines de pierre, fenetres a meneaux et vitraux. construit(forge, immeuble, zones des images, enseigne)"""
from maisons import *
def construit(f, b, Z, enseigne=None):
    declare(Z); s = Maison(f, b, Z, enseigne, 1.25); w, d, h, y0, n, H, e, r = s.w, s.d, s.h, s.y0, s.n, s.H, s.e, s.r
    MU = s.mur * [.96, .93, .9]; PC = lin('#d9c6a0') * .92; BL = lin('#2f6fa3') * [.8, 1., 1.15]; CO = lin('#5c4634'); s.bois = s.bois * [1.0, 1.1, 1.1]; G0 = s.G[0]; B = w / 3; xs = [-B, 0.]; lw, wh, al = .92, 1.55, .78
    for k in range(n):
        f.niv = s.n0; av = .16 * (k + 1); G = X(G0, T(0, 0, av)); y = y0 + k * h; f.plan('enduit', G, -w / 2, y, w / 2, y + h, 0, MU, [(x - lw / 2, y + al, x + lw / 2, y + al + wh) for x in xs], duv=(k * 1.7, k * 1.1)); f.coulure(G, -w / 2, w / 2, y + h - .05, .8, .6)
        f.poutre('pierre', G, (-w / 2 - .05, y + .09, 0), (w / 2, y + .09, 0), .2, -.17, .07, PC, .03, bouts=(True, True)); f.poutre('pierre', G, (-w / 2 - .02, y - .04, 0), (w / 2, y - .04, 0), .1, -.17, .03, PC * .85, .02, seul=(0, 1)); [f.boite('pierre', G, (-w / 2 + .25 + q * .62, y - .13, -.08), (.2, .22, .2), PC * .9, .04, 'xXyZ', seul=(0,)) for q in range(8)]
        for j, x in enumerate(xs):
            s.baie(G, x, y + al, lw, wh, 'enduit', MU * .9, cadre='#8a5a3c', prof=.22, carreaux=(1, 1), imposte=.36, vitrail=True, rideau=['voile', None, 'brise'][(j + k) % 3], allume=(k, j) == (2, 0), gros=.07); z = X(G, T(0, 0, -.12)); f.poutre('pierre', z, (x, y + al, 0), (x, y + al + wh, 0), .1, -.05, .07, PC, .025); f.poutre('pierre', z, (x - lw / 2, y + al + wh * .64, 0), (x + lw / 2, y + al + wh * .64, 0), .09, -.05, .065, PC, .025, seul=(0, 1))
            s.entour(G, x, y + al, lw, wh, PC, .15, .05, chapeau=.05)
            if (k, j) not in ((2, 0), (0, 0)): s.bac(G, x, y + al - .02, .2, lw + .16, 1 + 2 * k + 4 * j, 'bois', BL * .9, 1.05)
        s.chaine(G, -w / 2 - .02, -1, y + .2, y + h - .05, PC)
    s.flancs('enduit', MU, False, fen=[(1, k, j) for k in range(n) for j in (1, 2)] + [(3, 2, 1)], lw=.9, wh=1.4, cbas=lin('#c9b48c') * .85, trait=PC * .95, bfen=[(1, 1), (1, 2)], entoure=PC, genre=lambda G, x, ya, l_, h_, i, k: s.entour(G, x, ya, l_, h_, PC, .13, seul=(0,)))
    G = s.face(1); [s.chaine(G, d / 2, 1, y0 + k * h + .2, y0 + (k + 1) * h - .05, PC) for k in range(n)]; f.niv = s.n0
    # ------------------------------------------------------------ rez-de-chaussee : grosses pierres, deux vitrines a petits carreaux
    G = G0; Bp = (w - .6) / 3; lv, ha = 1.62, 2.72; PB = lin('#cdb890') * .95; tr = [(-Bp - lv / 2, .74, -Bp + lv / 2, ha), (-.6, 0, .6, ha + .1), (Bp - lv / 2, .74, Bp + lv / 2, ha)]; s.mur_bas(G, tr, PB, prof=.26, bande=False, socle=.66)
    for q in range(4): f.boite('pierre', G, (0, .9 + q * .5, -.004), (w, .022, .02), PB * .4, .0, 'Z', 6, seul=(0,)) if False else None
    for g in (-1, 1):
        x = g * Bp; s.baie(G, x, .74, lv, ha - .74, 'pierre', PB * .9, cadre='#3a7ab0', prof=.26, battants=3, carreaux=(2, 4), imposte=0, rideau=None, piece=False, gros=.08); f.boite('pierre', G, (x, .7, -.02), (lv + .26, .1, .2), PC, .02, 'xXyYZ'); s.toile(G, *((x, 1.76, y0 - .42, .8, .42) if g < 0 else (x - .36, 1.04, y0 - .54, .72, .3)), [BL, BL * 1.14], 'droit', 6 if g < 0 else 4, .15)
    s.cintre(G, 'pierre', -.6, .6, ha - .28, ha + .1, .26, PB); s.claveaux(G, 'pierre', -.6, .6, ha - .28, .38, .055, .24, 11, PC, PC * 1.15, joint=.4, ouv=.006); [s.chaine(G, g * .6, -g, .12, ha - .28, PC, .0, (.3, .2), .37) for g in (-1, 1)]
    s.porte(G, 0, .12, 1.18, 2.28, BL * 1.15, -.26, .56, 1, (2, 3)); s.vitre(G, -.58, 2.42, .58, ha + .1, -.25); f.poutre('boispeint', X(G, T(0, 0, -.26)), (-.6, 2.43, 0), (.6, 2.43, 0), .08, 0, .05, BL, .01); s.marche(G, 0, 1.75, PC); s.chaine(G, -w / 2 - .02, -1, .72, y0 - .1, PC * 1.02, 0, (.5, .32), .42)
    # les livres : rayons au fond et sur les cotes, tables devant les vitres
    s.salle(G, -w / 2 + .3, w / 2 - .3, .1, 3., -.36, -2.7, '#a8743e', '#7a5232')
    for c in (-Bp, 0, Bp):
        for q in range(5): s.etagere(G, c, .55 + q * .46, -2.5, 2.2, .32, '#6a4228', seul=(0,)); a = .1 * ((q + int(c > 0)) % 3); s.image(G, 'livres', c - 1.08, .55 + q * .46, c + 1.08, .55 + q * .46 + .38, -2.42, '#ffffff', 6, u=(a, a + .8))
    for g in (-1, 1):
        x = g * Bp; f.boite('bois', G, (x, .56, -.72), (1.6, .9, .6), lin('#8a5a34'), .015, 'xXYZ', 7, seul=(0, 1))
        for q, (y, z, hh) in enumerate(((1.02, -.5, .34), (1.22, -.78, .36))): f.boite('bois', G, (x, y - .06, z - .06), (1.55, .1, .2), lin('#6a4228'), .01, 'xXYZ', 6, seul=(0, 1)); M = X(G, T(x + (.05 if q else -.05), y, z), RX(-.2)); s.image(M, 'couvertures', -.72, 0, .72, hh, 0, '#ffffff', 8, seul=(0, 1), u=(0, 1) if q == 0 else (1, 0))
        for q in range(4): s.image(G, 'livres', x + (q - 1.5) * .4 - .16, 1.42, x + (q - 1.5) * .4 + .16, 1.7, -1.05, '#ffffff', 7, seul=(0, 1), u=(.1 + q * .2, .22 + q * .2)); s.etagere(G, x, 1.42, -1.1, 1.62, .22, '#6a4228')
        s.lampe(G, x, 2.35, -.85, force=1.1); s.lampe(G, x * .8, 2.4, -1.9)
    s.lampe(G, 0, 2.35, -1.5)
    # ------------------------------------------------------------ toit, lucarnes
    p = s.toit_rue(s.toit, 'enduit', MU, .16 * n, col_bois=CO); [s.lucarne(x, p, 'pignon', BL * .9, 'enduit', MU * 1.02, cadre='#8a5a3c', bois=PC * .95, modele='rang', carreaux=(1, 2)) for x in (-.27 * w, .27 * w)]; s.cheminee('pierre', '#cdb48a', 'pierre', 0, '#e2cfa4', False)
    # ------------------------------------------------------------ tourelle : pans coupes, une fenetre par pan, fleche d'ardoise
    f.niv = s.n0; xc, zc, R = w / 2 - .5, d / 2 + .1, 1.31; C = X(s.F, T(xc, 0, zc)); yb = y0 + .1; pa = .85; lp = 2 * R * math.tan(pa / 2) + .004; yh = H + 1.62
    f.tour_('pierre', C, [(.1, yb - 1.42), (.2, yb - 1.36), (.24, yb - 1.22), (.36, yb - 1.12), (.62, yb - .82), (.7, yb - .8), (.72, yb - .66), (1.0, yb - .4), (1.1, yb - .38), (1.12, yb - .24), (1.34, yb - .06), (1.44, yb - .04), (1.44, yb + .1), (1.36, yb + .12)], PC, 14, seul=None)
    pans = [(-1.9 + pa * a, pa, a) for a in range(6)] + [(3.366 - .295, .592, 6), (3.366 + .297, .592, 7)]
    for an, la, a in pans:
        lq = 2 * R * math.tan(pa / 2) if la == pa else 2 * (R / math.cos(pa / 2)) * math.sin(la / 2); rr = R if la == pa else R / math.cos(pa / 2) * math.cos(la / 2); M = X(C, RY(an), T(0, 0, rr)); vf = 1 <= a <= 4
        for k in range(n + 1):
            ya = max(yb, y0 + k * h) if k < n else H; yz = y0 + (k + 1) * h if k < n else yh
            if not (vf or k == n or a == 5): continue
            if vf and k < n:
                q = (-.33, y0 + k * h + .75, .33, y0 + k * h + 2.2); f.plan('enduit', M, -lq / 2, ya, lq / 2, yz, 0, MU * 1.05, [q], duv=(a, k)); s.baie(M, 0, q[1], .66, 1.45, 'enduit', MU * .9, cadre='#8a5a3c', prof=.13, battants=1, carreaux=(1, 1), imposte=.3, vitrail=True, rideau='voile' if (a + k) % 2 else None, allume=(a, k) in ((2, 0), (3, 1), (1, 2)), gros=.055, petit=.022, loin=False); s.entour(M, 0, q[1], .66, 1.45, PC, .11, .035, seul=(0,)); f.poutre('pierre', M, (0, q[1], 0), (0, q[3], 0), .08, -.11, .03, PC, .02, seul=(0, 1))
            else: f.plan('enduit', M, -lq / 2, ya, lq / 2, yz, 0, MU * 1.02, [(-.26, H + .55, .26, H + 1.2)] if k == n and la == pa else [], duv=(a, k))
            if k == n and la == pa: f.plan('boispeint', M, -.26, H + .55, .26, H + 1.2, -.08, BL * .8); [f.poutre('boispeint', M, (-.26, H + .62 + q_ * .13, -.08), (.26, H + .62 + q_ * .13, -.08), .06, 0, .05, BL * 1.1, .005, dens=6, seul=(0,)) for q_ in range(5)]; f.creux('enduit', M, -.26, H + .55, .26, H + 1.2, 0, .08, MU * .9); s.entour(M, 0, H + .55, .52, .65, PC, .09, .03, appui=False, seul=(0,))
            if k: f.poutre('pierre', M, (-lq / 2 - .03, y0 + k * h + .02, 0), (lq / 2 + .03, y0 + k * h + .02, 0), .19, -.02, .08, PC, .03)
        f.poutre('pierre', M, (-lq / 2 - .06, yh - .1, 0), (lq / 2 + .06, yh - .1, 0), .2, -.02, .14, PC, .04, seul=(0, 1)); [f.boite('pierre', M, (u * lq * .3, yh - .28, .05), (.13, .18, .16), PC * .95, .03, 'xXyZ', seul=(0,)) for u in (-1, 0, 1)]
    # fleche : ardoises une par une, rangs qui se recouvrent
    hc, R0, m, nc = 4.62, 1.8, 15, 22; ra = lambda t: max(.02, R0 * (1 - t) - .16 * math.sin(math.pi * t)); y1 = H + 1.6; P = []; N = []; Co = []; U = []
    for i in range(m):
        t0, t1 = i / m, (i + 1.12) / m; a0 = (i % 2) * math.pi / nc; te = [s.alea.uniform(.72, 1.22) for _ in range(nc)]
        for t, dr in ((t0, .035), (min(1, t1), .0)):
            P.append([]); N.append([]); Co.append([]); U.append([])
            for q in range(nc):
                for g in (q, q + 1): an = a0 + g * 2 * math.pi / nc; P[-1].append([math.sin(an) * (ra(t) + dr), y1 + t * hc, math.cos(an) * (ra(t) + dr)]); N[-1].append([math.sin(an), .42, math.cos(an)]); Co[-1].append(BL * te[q] * (.82 if dr else .7)); U[-1].append([g * .3 + q * .13, t * hc + i * .07])
    L_ = list(range(2 * m)); cc = list(range(0, 2 * nc, 8)) + [2 * nc - 1]; f.nappe('pierre', C, P, N, U, np.array(Co), 7, lod=(None, ([0, *range(5, 2 * m - 1, 6), 2 * m - 1], sorted(set(range(0, 2 * nc, 4)) | {2 * nc - 1}), None), ([0, 2 * m - 1], cc, None)), mini=(0, 0, 0)); f.tour_('bois', C, [(R - .1, y1 - .02), (R0 + .02, y1 - .03), (R0 + .04, y1 + .01)], CO, 16, seul=(0, 1))
    f.tour_('zinc', C, [(.13, y1 + hc - .35), (.07, y1 + hc - .05), (.09, y1 + hc), (.03, y1 + hc + .1), (.025, H + 6.6), (0, H + 6.85)], ZINC, 8, seul=None); f.tour_('laiton', X(C, T(0, H + 6.3, 0)), [(.02, -.16), (.11, -.11), (.155, 0), (.11, .11), (.02, .16)], '#e0a83a', 10, seul=(0, 1)); s.descente(G0, [(-w / 2 + .75, H + .02, .55), (-w / 2 + .75, H - .3, .54)], pied=ZINC) if False else None; s.enseigne('droit', '#2a3440')
