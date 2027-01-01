"""N5, hotel Zelo, Pixou jeux et Disques : brique peinte en bleu, grand escalier de fer rose en zigzag, vitrine de jeux video, marchand de disques, citerne jaune. Pieces : outils_neons.py"""
from outils_neons import *
def construit(f, b, Z, enseignes):
    s = Neon(f, b, Z, enseignes); G, F, w, y0, h, n, H, r = s.G, s.F, s.w, s.y0, s.h, s.n, s.H, s.r; mur, rose, jau = s.mur * 1.5, s.cad, s.acc; yh = 2.6; t = w / 3; xs = [-t, 0, t]; lw, lh = 1.14, 1.66; clair = lin('#e6e2f4') * .9
    s.cotes('brique', s.mur); f.plan('brique', G, -w / 2, y0, w / 2, H, 0, mur, [(x - lw / 2, y0 + k * h + .84, x + lw / 2, y0 + k * h + .84 + lh) for x in xs for k in range(n)], dens=14)
    GEN = ['store', 'piece', 'noir', 'rideau', 'lames', 'piece', 'noir', 'store', 'rideau', 'piece', 'noir', 'lames', 'rideau', 'piece', 'store', 'noir', 'piece', 'rideau', 'lames', 'noir', 'store']
    for k in range(n):
        y = y0 + k * h
        for j, x in enumerate(xs):   # encadrement clair, linteau de brique claire
            s.fenetre(G, x, y + .84, lw, lh, GEN[(k * 3 + j) % 21], al=clair, tab='enduit', coltab=clair, loin=True); f.poutre('enduit', G, (x - lw / 2 - .16, y + .84 + lh + .11, 0), (x + lw / 2 + .16, y + .84 + lh + .11, 0), .22, -.01, .05, clair, .01, dens=8)
            if j == 2: [f.poutre('enduit', G, a, e, .12, -.01, .03, clair * .95, .008, dens=6, seul=(0, 1)) for a, e in (((x - lw / 2 - .06, y + .84, 0), (x - lw / 2 - .06, y + .84 + lh, 0)), ((x + lw / 2 + .06, y + .84 + lh, 0), (x + lw / 2 + .06, y + .84, 0)))]
    for k in range(1, n + 1, 2): f.poutre('enduit', G, (-w / 2 - .02, y0 + k * h - .06, 0), (w / 2 + .02, y0 + k * h - .06, 0), .16, -.01, .07, clair * .9, .012, 0, 4, dens=7, bouts=(True, True)); f.coulure(G, -w / 2, w / 2, y0 + k * h - .15, .8, .8)
    for sg in (-1, 1):   # chaine d'angle en briques claires
        for i in range(int((H - y0) / .5)): s.b('enduit', G, sg * (w / 2 - (.17 if i % 2 else .11)), y0 + .25 + i * .5, .005, .34 if i % 2 else .22, .46, .05, clair * (.92 + .1 * (i % 3) / 3), .008, 'xXyYZ', 5, (0, 1))
    s.escalier(rose, 'barreaux', rose * .55); s.clims(lambda q: q[0] < 1.5, lambda q: -.2 if q[1] < 10.5 else 0.)
    s.marquises([jau * .9, lin(CREME), rose], .12, lambda q: -.2 if q[0] > 1 and q[1] < 10.5 else 0., lambda q: .78 if q[1] < 10.5 else 1.)
    s.descente(G, 1.26 if 0 else w / 2 - .42, 3.7, H + .1, mur * .45, .05, .08); s.fils(G, 1.42, 3.7, H - .3, 13.)
    # ------------------------------------------------------------ rez-de-chaussee
    A = (-w / 2 + .3, .5, .55, yh); P_ = (.75, .02, 1.65, yh); D = (1.9, .5, w / 2 - .28, yh); f.plan('carreaux', G, -w / 2, 0, w / 2, y0, 0, lin('#2a2f70') * 1.1, [A, P_, D], dens=13); m = (A[0] + A[2]) / 2; la = A[2] - A[0]
    s.salle(A[0], A[2], yh, 1.5, lin('#5a4a8a'), lin('#4a3a90'), '#2a2250', lampes=2, te='#b8c8ff', zsol=A[1]); z_ = Z['jeux']; [s.face('vignette', G, A[0] + la * i / 2, A[1] + .05, A[0] + la * (i + 1) / 2, yh - .25, -1.6, z_, '#ffffff', 8) for i in range(2)]
    s.b('laque', G, m, 1.0, -.75, la - .5, .9, .5, rose * .8, .02, 'xXYZ', 7)
    for i in range(4):   # quatre televiseurs allumes sur l'etal, manettes, boites de jeux
        x = A[0] + .5 + i * (la - 1.) / 3; yy = 1.47 + .27; f.boite('plastique', G, (x, yy, -.72), (.66, .54, .42), (NOIR, '#e8e0d0', NOIR, '#5a4a8a')[i], .03, 'xXYZ', 8); z_ = Z[f'jeu{(i + 1) % 4}']; s.face('caissonb', G, x - .27, yy - .2, x + .27, yy + .21, -.507, z_, '#ffffff', 11); [f.tube('zinc', G, [(x, yy + .27, -.75), (x + sg * .2, yy + .55, -.75)], .006, ZINC, 4, 2, seul=(0,)) for sg in (-1, 1)]
        s.b('plastique', G, x, .62 + .0, -.3, .3, .05, .16, ('#e02030', '#22c6b4', '#ffd83a', '#ff5fb0')[i], .012, 'xXYZ', 8, (0, 1)); s.cable(G, [(x, .6, -.38), (x + .1, .7, -.46), (x, .9, -.49)], .007)
    s.montants(G, A[0], A[2], A[1], yh, -.1, jau * .8, 'laque', .08, .09); [f.poutre('laque', G, (A[0] + la * q / 3, A[1], -.1), (A[0] + la * q / 3, yh, -.1), .05, 0, .07, jau * .8, .008, dens=6) for q in (1, 2)]; s.vitre(G, A[0] + .07, A[2] - .07, A[1] + .07, yh - .07, -.06); z_ = Z['fronton0']
    f.tube('neon', G, [(A[0] + .16, A[1] + .16, -.045), (A[2] - .16, A[1] + .16, -.045), (A[2] - .16, yh - .16, -.045), (A[0] + .16, yh - .16, -.045), (A[0] + .16, A[1] + .16, -.045)], .012, cy := lin('#22e6ff'), 5, 2)
    s.salle(P_[0], P_[2], yh, 1.5, lin('#7a3a6a'), rose * .6, '#f0e0f0', lampes=1, te='#ffc8e8'); s.porte(G, P_[0], P_[2], yh, -.14, rose * .8); s.b('bois', G, (P_[0] + P_[2]) / 2, .55, -1.3, .7, 1., .3, '#8a4a2c', .02, dens=5)
    s.salle(D[0], D[2], yh, 1.1, lin('#6a3a2a'), lin('#d06a3a') * .8, '#f6ead0', lampes=1, te='#ffd9a0', zsol=D[1]); s.face('vignette', G, D[0], D[1] + .05, D[2], D[1] + .05 + 1.35, -1.19, Z['disques'], '#ffffff', 9); s.montants(G, D[0], D[2], D[1], yh, -.1, lin('#ff8a3c') * .8, 'laque', .07, .09); s.vitre(G, D[0] + .06, D[2] - .06, D[1] + .06, yh - .06, -.06)
    for i, (x, y, q) in enumerate(((2.15, .78, .22), (2.55, .8, .24), (2.33, 2.2, .2))): C = X(G, T(x, y, -.35), RX(-.2)); s.disque('laque', C, q, NOIR, 18, 9, seul=None); s.disque('laque', X(C, T(0, 0, .004)), q * .38, (rose, jau, cy)[i], 12, 9, seul=(0, 1))
    s.b('laque', G, .66, 1.3, .0, .1, yh - .2, .03, rose, .006, dens=6, seul=(0, 1)) if 0 else None; s.store(G, w, [jau * .85, mur * .5], 12, False)
    # ------------------------------------------------------------ enseignes : Pixou au mur derriere le premier palier, l'hotel tres en avant, Disques a droite
    s.bandeau(dict(s.E['PIXOU JEUX'], u=.92), dy=4.02 - 3.75, l=3.5, h=.56, z=.09, fx=(-.15, .4))   # au mur, lue entre le palier et sa main courante
    s.drapeau(s.E['HÔTEL ZÉLO'], 2.15, bras=(4.35, -1.2, -4.75), tirant=False); s.drapeau(s.E['DISQUES'], 1.0, du=.12, tirant=False)
    s.toit('brique', mur); s.machines(lambda x, z: z > 1.5); s.antennes(); s.citerne('carree', jau * .95, jau * .6, '#3a3f6a'); s.fin()
