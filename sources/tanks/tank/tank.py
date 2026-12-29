"""Fabrique la forme du tank dans Blender. python tank.py <dossier de sortie>  ->  tank.blend, reperes.json"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils3d import *
S = sys.argv[1]; random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- cotes du train ----------
PAS, L_CH, LARG = .168, 1.42, .60            # pas des maillons, axe des chenilles, largeur
RR, RP, RB_DENTS, RT = .32, .30, 12, .10                # rayons : roue, poulie, dents du barbotin, rouleau
EP_INT, EP_EXT = .030, .055                             # du plan des axes de maillon vers la roue, vers le sol
RB = PAS / 2 / math.sin(math.pi / RB_DENTS)             # rayon primitif du barbotin
ROUES = [(2.12 - .70 * i, EP_EXT + EP_INT + RR) for i in range(7)]
POULIE, BARB = (2.86, .73), (-2.86, .72)
ROUL = [(1.77 - 1.12 * i, .925) for i in range(4)]
PIV_T, PIV_C = (0, 0, 1.50), (1.02, 0, 1.90)
BOUCHE = 6.20; RECUL = .35

# ==================== CAISSE ====================
C = Piece('caisse')
def bl(c, n, r=.013, h=.012, P=None): (P or C).ajoute(boulon(c, n, r, h), PEINT, f'boulon{r}')
C.ajoute(profil([(-3.17, .80), (-2.95, .47), (2.50, .47), (3.17, .88), (3.0, 1.16), (-3.2, 1.2)], -1.06, 1.06, .012))
# avant : grande plaque inclinee, puis pont
C.ajoute(profil([(3.28, .93), (3.22, .84), (2.6, .80), (1.0, 1.0), (1.0, 1.42), (1.62, 1.42)], -1.09, 1.09, .014))
C.ajoute(profil([(1.02, 1.42), (1.02, 1.0), (-1.45, 1.0), (-1.45, 1.42)], -1.09, 1.09, .010))
for s in (1, -1):
    # caisses laterales au dessus des chenilles, bout avant incline
    C.ajoute(solide([(f, s * l, z) for f, l, z in [(2.42, 1.07, 1.17), (1.75, 1.07, 1.415), (2.36, 1.72, 1.17), (1.70, 1.66, 1.405), (1.70, 1.72, 1.35), (-1.45, 1.07, 1.415), (-1.45, 1.66, 1.405), (-1.45, 1.72, 1.35), (-1.45, 1.07, 1.17), (-1.45, 1.72, 1.17)]], .010))
    # garde-boue avant : tole pliee
    pr = [(2.30, 1.185), (2.95, 1.178), (3.20, 1.135), (3.36, 1.04), (3.40, .93)]
    for (f0, z0), (f1, z1) in zip(pr, pr[1:]): C.ajoute(solide([(f0, s * l, z) for l in (1.10, 1.74) for z in (z0, z0 - .022)] + [(f1, s * l, z) for l in (1.10, 1.74) for z in (z1, z1 - .022)], 0))
    C.ajoute(solide([(f, s * l, z) for f, z in pr for l in (1.095, 1.115)] + [(2.3, s * l, 1.12) for l in (1.095, 1.115)], .004))
    for x in (1.30, 1.54): C.ajoute(boite((2.70, s * x, 1.190), (.62, .045, .014), .004, R('l', -.6), '-z'))
    C.ajoute(solide([(3.40, s * l, .955) for l in (1.12, 1.73)] + [(3.425, s * l, .955) for l in (1.12, 1.73)] + [(3.47, s * l, .56) for l in (1.15, 1.70)] + [(3.485, s * l, .56) for l in (1.15, 1.70)], .003), CAOUT, 'bavette')
    C.ajoute(boite((3.42, s * 1.425, .93), (.02, .62, .05), .004), PEINT, 'serrebav')
    for x in (1.17, 1.34, 1.51, 1.68): bl((3.43, s * x, .93), (1, 0, 0))
    # bavette arriere
    C.ajoute(solide([(f, s * l, z) for f, z in ((-3.33, 1.06), (-3.345, 1.06), (-3.40, .58), (-3.415, .58)) for l in (1.13, 1.71)], .003), CAOUT, 'bavarr')
    C.ajoute(boite((-3.32, s * 1.42, 1.06), (.03, .62, .06), .004)); [bl((-3.335, s * x, 1.06), (-1, 0, 0)) for x in (1.17, 1.34, 1.51, 1.68)]
# pont moteur sureleve
C.ajoute(solide(sym([(-1.40, 1.30, 1.40), (-1.52, 1.27, 1.485), (-3.24, 1.27, 1.485), (-3.27, 1.27, 1.44), (-3.204, 1.27, 1.16), (-1.4, 1.30, 1.16)]), .012))
C.ajoute(solide(sym([(-3.206, 1.075, 1.17), (-3.10, 1.075, .72), (-2.9, 1.075, .60), (-1.6, 1.075, .60), (-1.6, 1.075, 1.17)]), .010))
for s in (1, -1): C.ajoute(solide([(f, s * l, z) for f, l, z in [(-1.43, 1.2, 1.40), (-1.43, 1.66, 1.40), (-1.43, 1.72, 1.35), (-1.43, 1.72, 1.17), (-3.22, 1.2, 1.40), (-3.22, 1.66, 1.40), (-3.22, 1.72, 1.35), (-3.235, 1.72, 1.155), (-3.235, 1.2, 1.155), (-1.43, 1.2, 1.17)]], .010))
# grilles du moteur : deux larges, a lamelles, et deux ventilateurs
for s in (1, -1):
    c = (-1.98, s * .62, 1.486); w, d = .92, .70
    C.ajoute(boite((c[0], c[1], 1.4875), (d - .06, w - .06, .004), 0, None, '-z'), NOIR)
    for t in (-1, 1):
        C.ajoute(boite((c[0] + t * (d / 2 - .02), c[1], 1.50), (.04, w, .034), .005, None, '-z'), PEINT, 'cadreg'); C.ajoute(boite((c[0], c[1] + t * (w / 2 - .02), 1.50), (d - .08, .04, .034), .005, None, '-z'), PEINT, 'cadred')
    for i in range(13): C.ajoute(boite((c[0] - d / 2 + .065 + i * (d - .13) / 12, c[1], 1.503), (.040, w - .08, .006), 0, R('l', 34)), PEINT, 'lame')
    C.ajoute(boite((c[0], c[1], 1.512), (d - .08, .035, .012), .003, None, '-z'), PEINT, 'travg')
    for a in (-1, 1):
        for b in (-1, 0, 1): bl((c[0] + a * (d / 2 - .02), c[1] + b * (w / 2 - .06), 1.515), (0, 0, 1), .011, .008)
    c = (-2.76, s * .62)
    C.ajoute(revolution([(0, .355), (.022, .35), (.028, .335), (.028, .315), (.006, .31, 1), (.004, 0, 1)], (c[0], c[1], 1.484), (c[0], c[1], 1.6), 24), mats=[PEINT, NOIR])
    for r in (.10, .19, .255): C.ajoute(barre([(c[0] + r * math.cos(t), c[1] + r * math.sin(t), 1.506) for t in (2 * math.pi * k / 16 for k in range(16))], .008, 3, True), METAL)
    for k in range(6): a = math.pi * k / 6; C.ajoute(barre([(c[0] + .32 * q * math.cos(a), c[1] + .32 * q * math.sin(a), 1.509) for q in (-1, 1)], .008, 4), METAL, 'rayon')
    for k in range(10): a = 2 * math.pi * (k + .5) / 10; bl((c[0] + .333 * math.cos(a), c[1] + .333 * math.sin(a), 1.511), (0, 0, 1), .009, .007)
# trappe centrale du moteur, charnieres, bouchons
C.ajoute(boite((-2.40, 0, 1.494), (1.44, .22, .022), .006, None, '-z'))
for f in (-1.80, -2.40, -3.00):
    C.ajoute(barre([(f, .075, 1.505), (f, .075, 1.537), (f, -.075, 1.537), (f, -.075, 1.505)], .009, 6), METAL, 'poignee')
for f in (-1.72, -2.1, -2.7, -3.08):
    for s in (.09, -.09): bl((f, s, 1.505), (0, 0, 1), .012, .009)
for s in (1, -1): C.ajoute(cyl((-2.40, s * 1.17, 1.48), (-2.40, s * 1.17, 1.515), .055, 14, ch=.008), PEINT, 'bouchon'); C.ajoute(boite((-2.40, s * 1.17, 1.522), (.10, .018, .016), .003), METAL, 'barreb')
# face arriere : echappements, feux, telephone, crochets, bidons
def arr(z, d=0): return -3.10 - (z - .72) * .17 / .72 - d              # plan de la plaque arriere
for s in (1, -1):
    z = 1.20; f = arr(z)
    C.ajoute(boite((f - .035, s * .66, z), (.09, .62, .30), .014, R('l', 13), '+f'))
    C.ajoute(boite((f - .083, s * .66, z), (.006, .54, .22), 0, R('l', 13), '+f'), NOIR)
    for i in range(6): C.ajoute(boite((arr(z + .09 - i * .036) - .086, s * .66, z + .09 - i * .036), (.045, .55, .007), 0, R('l', 35)), INOX, 'lamech')
    C.ajoute(boite((f - .092, s * .66, z), (.03, .03, .24), .004, R('l', 13)), INOX, 'montech')
    for a in (-1, 1):
        for b in (-1, 0, 1): bl((arr(z + b * .12) - .078, s * .66 + a * .29, z + b * .12), (-1, 0, .2), .012, .012)
    # feux arriere
    C.ajoute(boite((-3.27, s * 1.44, 1.27), (.08, .20, .11), .010, None, '+f'))
    for k, m in ((-.045, ROUGE), (.045, ROUGE)): C.ajoute(revolution([(0, .034), (.016, .031), (.016, .026, 1), (.026, 0, 1)], (-3.305, s * 1.44 + k, 1.27), (-3.5, s * 1.44 + k, 1.27), 10), cle='feuar', mats=[PEINT, m])
    # crochets et manilles
    f = arr(.80)
    C.ajoute(boite((f - .015, s * .78, .82), (.05, .20, .22), .010, R('l', 13)))
    for t in (-.05, .05): C.ajoute(solide([(f - .02, s * .78 + t + q, z_) for q in (-.014, .014) for z_ in (.74, .90)] + [(f - .13, s * .78 + t + q, z_) for q in (-.014, .014) for z_ in (.77, .86)], .008), PEINT, 'oreille')
    C.ajoute(barre([(f - .10 - .13 * math.sin(a), s * .78 + .088 * math.cos(a), .815 - .11 * math.sin(a)) for a in (math.pi * k / 7 for k in range(8))], .019, 5), METAL, 'manille')
    C.ajoute(cyl((f - .10, s * .78 - .115, .815), (f - .10, s * .78 + .115, .815), .017, 8, bout0=True), METAL, 'axemanille')
f = arr(.95); C.ajoute(boite((f - .05, 0, 1.22), (.12, .40, .34), .010, R('l', 13), '+f')); C.ajoute(boite((f - .175, 0, 1.22), (.012, .34, .28), .006, R('l', 13), '+f'))
C.ajoute(barre([(f - .185, .10, 1.13), (f - .215, .10, 1.13), (f - .215, -.10, 1.13), (f - .185, -.10, 1.13)], .009, 6), METAL)
for s in (.155, -.155):
    for z in (1.11, 1.31): bl((f - .175 - (z - 1.22) * .2, s, z), (-1, 0, .2))
C.ajoute(boite((arr(.90) - .04, 0, .86), (.10, .30, .16), .012, R('l', 13), '+f')); C.ajoute(cyl((arr(.86) - .08, 0, .86), (arr(.86) - .19, 0, .86), .045, 12, ch=.01), METAL)
for s in (1, -1):
    for x in (.36, 1.02): C.ajoute(soudure((arr(.75), s * x, .75), (arr(1.02), s * x, 1.02), (-1, 0, .2)), SOUD)
C.ajoute(soudure((arr(1.02), -1.25, 1.02), (arr(1.02), 1.25, 1.02), (-1, 0, .2), .010), SOUD)
# bidons dans leur support, coins arriere
def bidon(P, c, rot=None, cle='bidon', m=BIDON):
    r = rot or Matrix(); base = Matrix.Translation(V(*c)) @ r
    def loc(bm, mat, k): tourne(bm, base); P.ajoute(bm, mat, cle + k)
    loc(boite((0, 0, 0), (.165, .345, .43), .035), m, '')
    for t in (-1,):   # la face avant est cachee par les sacs
        loc(boite((t * .083, 0, -.02), (.012, .23, .27), .006), m, 'pan'); loc(barre([(t * .083 + t * .004, -.11, -.15), (t * .087, .11, .11)], .009, 4), m, 'croix'); loc(barre([(t * .087, .11, -.15), (t * .087, -.11, .11)], .009, 4), m, 'croix')
    for l in (-.05, 0, .05): loc(barre([(-.0 + l, -.09, .205), (l, -.09, .25), (l, .07, .25), (l, .07, .205)], .012, 4), m, 'anse')
    loc(cyl((0, .115, .19), (0, .135, .255), .032, 10, ch=.006), METAL, 'goulot')
# caisses de rangement, outils et cables sur les ailes
def coffre(P, c, t, n=2, dessus=True, cote=1, cle=None):
    f, l, z = c; a, b, h = t
    P.ajoute(boite(c, t, .012, None, '-z')); P.ajoute(boite((f, l, z + h / 2 - .02), (a + .022, b + .022, .050), .008))
    for i in range(n):
        x = f + (i - (n - 1) / 2) * a / n
        P.ajoute(boite((x, l + cote * (b / 2 + .012), z + h / 2 - .06), (.045, .016, .085), .004), METAL, 'loquet'); P.ajoute(boite((x, l + cote * (b / 2 + .022), z + h / 2 - .075), (.026, .012, .035), .003), METAL, 'loquet2')
        P.ajoute(cyl((x - .05, l - cote * (b / 2 + .008), z + h / 2 - .035), (x + .05, l - cote * (b / 2 + .008), z + h / 2 - .035), .011, 7, bout0=True), METAL, 'charn')
    for x in (-1, 1): P.ajoute(boite((f + x * a * .28, l, z + h / 2 + .008), (a * .30, b * .72, .010), .004, None, '-z'))
    for x in (-1, 1): P.ajoute(boite((f + x * (a / 2 + .004), l, z - .02), (.010, b * .7, h * .5), .004))
coffre(C, (-2.86, 1.485, 1.475), (.62, .36, .155), 2); coffre(C, (-2.86, -1.485, 1.475), (.62, .36, .155), 2, True, -1)
def sangle(P, f, l0, l1, z, h=.03): P.ajoute(barre([(f, l0, z), (f, l0, z + h), (f, l1, z + h), (f, l1, z)], .012, 4, plat=.35), TOILE, 'sangle')
# cote gauche : pelle, barre a mine ; cote droit : masse, hache ; posees sur des tasseaux
z = 1.425
for s in (1, -1):
    for f in (-.10, .75, 1.35): C.ajoute(boite((f, s * 1.40, z - .008), (.05, .34, .026), .004, None, '-z'), PEINT, 'tasseau')
C.ajoute(cyl((-.32, 1.34, z + .022), (.98, 1.34, z + .022), .017, 8, bout0=True), BOIS); C.ajoute(solide([(f, 1.34 + l, z + h) for f, l, h in [(.95, .02, .012), (.95, -.02, .012), (1.02, .10, .010), (1.02, -.10, .010), (1.30, .095, .016), (1.30, -.095, .016), (1.42, 0, .022), (.95, 0, .045), (1.2, 0, .030)]], .004), METAL)
C.ajoute(barre([(-.32, 1.29, z + .022), (-.32, 1.39, z + .022)], .016, 7), BOIS); C.ajoute(cyl((-.35, 1.48, z + .018), (1.42, 1.48, z + .018), .014, 6, bout0=True), METAL); C.ajoute(solide([(1.40, 1.48 + a, z + b) for a in (-.014, .014) for b in (.006, .032)] + [(1.52, 1.48 + a, z + .012) for a in (-.026, .026)], 0), METAL)
C.ajoute(cyl((-.25, -1.33, z + .024), (.72, -1.33, z + .024), .018, 8, bout0=True), BOIS); C.ajoute(boite((.72, -1.33, z + .036), (.085, .19, .085), .014), METAL)
C.ajoute(cyl((.15, -1.49, z + .022), (1.05, -1.49, z + .022), .016, 8, bout0=True), BOIS); C.ajoute(solide([(1.05 + a, -1.49 + b, z + c) for a, b, c in [(-.035, .03, .002), (-.035, .03, .045), (.035, .03, .002), (.035, .03, .045), (-.07, -.12, .022), (.07, -.12, .022), (-.07, -.12, .026), (.07, -.12, .026), (-.03, .07, .002), (.03, .07, .045)]], .004), METAL)
for s in (1, -1):
    for f in (-.10, .75): sangle(C, f, s * 1.29, s * 1.55, z, .048)
# cable de remorquage : deux longueurs sur le glacis et l'aile gauche
def lisse(pts, n):
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n): t = k / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
gl = lambda f: 1.42 - (f - 1.62) * .49 / 1.66 if f > 1.62 else 1.42     # hauteur du glacis
cab = [(2.80, 1.0, gl(2.80) + .025), (2.55, .93, gl(2.55) + .026), (2.0, .97, gl(2.0) + .026), (1.66, 1.03, 1.45), (1.2, 1.14, 1.447), (.4, 1.16, 1.447), (-.5, 1.17, 1.447), (-1.20, 1.15, 1.447), (-1.36, 1.22, 1.445)]
C.ajoute(barre(lisse(cab, 5), .017, 6, lobes=3, tours=24), CABLE)
for i, (f, l, z_) in enumerate(cab[1:-1]): C.ajoute(boite((f, l, z_ - .004), (.05, .075, .05), .008), PEINT, 'colcable')
C.ajoute(barre([(2.88 + .075 * math.cos(a), 1.0 + .05 * math.sin(a), gl(2.88 + .075 * math.cos(a)) + .028) for a in (2 * math.pi * k / 12 for k in range(12))], .015, 6, True), METAL)
# glacis : pare-eau, maillons de rechange, crochets, phares grillages
pg = Vector((0, 1.66, 0)); incl = math.degrees(math.atan2(.49, 1.66)); Rg = R('l', -incl)
def surg(f, l, h=0): n = Vector((math.sin(math.radians(incl)), 0, math.cos(math.radians(incl)))); p = Vector((f, l, gl(f))) + n * h; return tuple(p)
ng = V(math.sin(math.radians(incl)), 0, math.cos(math.radians(incl)))
for s in (1, -1):
    a, b = Vector(surg(2.22, 0, .02)), Vector(surg(1.95, s * .86, .02))
    C.ajoute(solide([tuple(p + Vector((df, 0, dz))) for p in (a, b) for df in (0, -.016) for dz in (-.03, .04)], .004))
    # crochets avant
    C.ajoute(boite((3.17, s * .76, .90), (.14, .20, .20), .014, R('l', 20)))
    for t in (-.05, .05): C.ajoute(solide([(3.20, s * .76 + t + q, z_) for q in (-.014, .014) for z_ in (.80, .96)] + [(3.36, s * .76 + t + q, z_) for q in (-.014, .014) for z_ in (.83, .90)], .008), PEINT, 'oreilav')
    C.ajoute(barre([(3.33 + .12 * math.sin(a), s * .76 + .088 * math.cos(a), .865 - .12 * math.sin(a)) for a in (math.pi * k / 7 for k in range(8))], .019, 5), METAL, 'manilav')
    C.ajoute(cyl((3.33, s * .76 - .115, .865), (3.33, s * .76 + .115, .865), .017, 8, bout0=True), METAL, 'axemanille2')
    # phares
    f, l = 2.74, s * 1.335
    C.ajoute(boite((f, l, 1.225), (.13, .30, .07), .010, None, '-z'))
    for k in (-.075, .075):
        C.ajoute(revolution([(0, .03), (.035, .069), (.088, .069), (.088, .062), (.076, .061, 1), (.082, 0, 1)], (f - .035, l + k, 1.325), (f + .5, l + k, 1.325), 20), cle='phare', mats=[PEINT, PHARE]); C.ajoute(cyl((f, l + k, 1.25), (f, l + k, 1.285), .022, 8), PEINT, 'piedph')
    for k in (-.15, 0, .15): C.ajoute(barre([(f + .10, l + k, 1.18), (f + .105, l + k, 1.38), (f + .06, l + k, 1.435), (f - .10, l + k, 1.435), (f - .13, l + k, 1.18)], .0085, 5), PEINT, 'grph')
    for z_ in (1.28, 1.385): C.ajoute(barre([(f + .103, l - .15, z_), (f + .103, l + .15, z_)], .0075, 5), PEINT, 'grph2')
    C.ajoute(barre([(f - .02, l - .15, 1.435), (f - .02, l + .15, 1.435)], .0085, 5), PEINT, 'grph2')
    # clignotant et retroviseur plie sur l'aile
    C.ajoute(boite((2.98, s * 1.66, 1.215), (.07, .09, .06), .010, None, '-z')); C.ajoute(boite((3.017, s * 1.66, 1.217), (.008, .06, .036), .003), PHARE, 'clig')
    C.ajoute(barre([(2.42, s * 1.60, 1.20), (2.42, s * 1.60, 1.40)], .010, 6), PEINT, 'tigeret'); C.ajoute(boite((2.42, s * 1.60, 1.46), (.03, .13, .17), .010), PEINT, 'retro'); C.ajoute(boite((2.403, s * 1.60, 1.46), (.004, .105, .145), 0), VERRE, 'retrov')
for i in range(5): # maillons de rechange, simplifies, tenus par une barre
    l = -.36 + i * .18
    C.ajoute(boite(surg(2.62, l, .034), (.33, .150, .060), .008, Rg, '-z'), CHENILLE, 'rech'); C.ajoute(boite(surg(2.70, l, .076), (.105, .118, .030), .008, Rg, '-z'), CAOUT, 'rechp'); C.ajoute(boite(surg(2.54, l, .076), (.105, .118, .030), .008, Rg, '-z'), CAOUT, 'rechp')
for f in (2.445, 2.62, 2.795): C.ajoute(boite(surg(f, 0, (.045 if f != 2.62 else .073)), (.035, 1.0, .012), .003, Rg), PEINT, 'barrech')
for s in (.51, -.51):
    for f in (2.42, 2.62, 2.82): C.ajoute(boite(surg(f, s, .03), (.045, .035, .062), .005, Rg, '-z'), PEINT, 'pattrech')
for s in (1, -1):
    C.ajoute(barre([(2.68, s * 1.30, 1.20), (2.50, s * 1.12, 1.19), (2.42, s * 1.045, gl(2.42) + .012), (1.98, s * 1.035, gl(1.98) + .012), (1.70, s * .985, 1.428)], .009, 5), CAOUT, 'gaine')
    for f in (2.3, 1.86): C.ajoute(boite(surg(f, s * 1.035, .010), (.03, .05, .026), .004, Rg, '-z'), PEINT, 'collier')
    C.ajoute(boite(surg(3.02, s * .42, .006), (.20, .34, .016), .005, Rg, '-z'))
    for a in (-1, 1):
        for b in (-1, 1): bl(surg(3.02 + a * .07, s * .42 + b * .14, .013), (.28, 0, .96), .011, .009)
C.ajoute(soudure(surg(2.98, -1.07), surg(2.98, 1.07), (.28, 0, .96), .010)); C.ajoute(boite(surg(1.80, .0, .004), (.20, .52, .014), .005, Rg, '-z')); [bl(surg(1.80, x, .010), (.28, 0, .96), .010, .008) for x in (-.22, 0, .22)]
# trappe du pilote, episcopes, bouche d'aeration
def episcope(P, c, az, w=.17, h=.075):
    m = Matrix.Translation(V(*c)) @ R('z', az)
    for bm, mat, k in ((solide(sym([(-.055, w / 2, -.02), (.055, w / 2, -.02), (.055, w / 2, h * .62), (.012, w / 2, h), (-.055, w / 2, h)]), 0), PEINT, 'ep'), (solide(sym([(.050, w / 2 - .016, .012), (.058, w / 2 - .016, .012), (.053, w / 2 - .016, h * .60), (.058, w / 2 - .016, h * .58)]), 0), VERRE, 'epv')): tourne(bm, m); P.ajoute(bm, mat, f'{k}{w}{h}')
dl = .46
C.ajoute(revolution([(0, .31), (.030, .31), (.036, .30), (.036, .262), (.020, .258), (.020, 0)], (1.28, dl, 1.415), (1.28, dl, 2), 24))
C.ajoute(revolution([(0, .252), (.030, .252), (.040, .235), (.046, .12), (.046, 0)], (1.28, dl, 1.430), (1.28, dl, 2), 24))
C.ajoute(barre([(1.20, dl - .08, 1.468), (1.20, dl - .08, 1.50), (1.20, dl + .08, 1.50), (1.20, dl + .08, 1.468)], .009, 6), METAL, 'poignee')
C.ajoute(boite((1.00, dl, 1.450), (.10, .16, .05), .010, None, '-z')); C.ajoute(cyl((1.0, dl - .10, 1.462), (1.0, dl + .10, 1.462), .017, 8, bout0=True), METAL)
for a in (-38, 0, 38): episcope(C, (1.28 + .345 * math.cos(math.radians(a)), dl + .345 * math.sin(math.radians(a)), 1.42), a)
C.ajoute(cyl((1.30, -.45, 1.415), (1.30, -.45, 1.47), .10, 16, ch=.02)); C.ajoute(cyl((1.30, -.45, 1.47), (1.30, -.45, 1.485), .125, 16, ch=.010, bout0=True))
for k in range(6): a = math.pi * k / 3; bl((1.30 + .145 * math.cos(a), -.45 + .145 * math.sin(a), 1.418), (0, 0, 1), .010, .008)
C.ajoute(cyl((1.45, -.90, 1.415), (1.45, -.90, 1.440), .07, 14, ch=.008)); C.ajoute(boite((1.45, -.90, 1.447), (.018, .11, .016), .003), METAL)
C.ajoute(cyl((1.05, -.90, 1.415), (1.05, -.90, 1.440), .07, 14, ch=.008)); C.ajoute(boite((1.05, -.90, 1.447), (.11, .018, .016), .003), METAL)
# couronne sous la tourelle
C.ajoute(revolution([(0, 1.20), (.035, 1.18), (.075, 1.14), (.075, 1.05)], (0, 0, 1.40), (0, 0, 2), 36))
for k in range(18): a = 2 * math.pi * k / 18; bl((1.215 * math.cos(a), 1.215 * math.sin(a), 1.415), (0, 0, 1), .014, .012)
# anneaux de levage, soudures, joints de plaques
for f, l in ((1.70, 1.0), (1.70, -1.0), (-1.62, 1.18), (-1.62, -1.18)): C.ajoute(barre([(f + .055 * math.cos(a), l, 1.425 + (.06 if f < 0 else 0) + .065 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))], .015, 5), PEINT, 'anneau')
for s in (1, -1):
    C.ajoute(soudure(surg(1.66, s * 1.085), surg(3.24, s * 1.085), (.28, s * .6, .96), .011), SOUD); C.ajoute(soudure((1.60, s * 1.082, 1.418), (-1.40, s * 1.082, 1.418), (0, 0, 1), .010), SOUD)
    C.ajoute(soudure((1.74, s * 1.655, 1.408), (-3.2, s * 1.655, 1.404), (0, s * .4, 1), .007), SOUD); C.ajoute(soudure((-1.44, s * 1.10, 1.418), (-1.44, s * 1.65, 1.41), (0, 0, 1), .009), SOUD)
    for f in (.55,): C.ajoute(soudure((f, s * 1.09, 1.417), (f, s * 1.65, 1.408), (0, 0, 1), .008), SOUD)
C.ajoute(soudure((1.63, -1.08, 1.42), (1.63, 1.08, 1.42), (0, 0, 1), .012), SOUD); C.ajoute(soudure((3.255, -1.07, .955), (3.255, 1.07, .955), (1, 0, .6), .012), SOUD)
# jupes : 5 panneaux par cote, celui n 4 a gauche est cabosse
JF = [(3.02, 1.86), (1.84, .70), (.68, -.46), (-.48, -1.62), (-1.64, -3.02)]
for s in (1, -1):
    for i, (f0, f1) in enumerate(JF):
        e = .028 if i < 2 else .032; o = (1.755 if i < 2 else 1.782); bas, haut = .66, 1.285
        p = [(f0, haut), (f1, haut), (f1, bas), (f0, bas)]
        if i == 0: p = [(f0 - .16, haut), (f1, haut), (f1, bas), (f0 - .30, bas), (f0, bas + .30), (f0, haut - .14)]
        if i == 4: p = [(f0, haut), (f1 + .14, haut), (f1, haut - .14), (f1, bas + .42), (f1 + .42, bas + .06), (f0, bas)]
        bm = solide([(f, s * (o - q), z_) for f, z_ in p for q in (0, e)], .012 if i < 2 else .007)
        if i == 3 and s == 1: # cabosse : on decoupe puis on enfonce
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=V(-.5, 0, 0), plane_no=(0, 1, 0))
            for k in range(1, 8): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=V(f0 - k * .1425, 0, 0), plane_no=(0, 1, 0))
            for k in range(1, 6): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, bas + k * .104), plane_no=(0, 0, 1))
            for v in bm.verts: d = math.hypot((-v.co.y + 1.12) / .36, (v.co.z - .84) / .24); v.co.x -= .055 * math.exp(-d * d * 1.3) + .012 * max(0, .80 - v.co.z) / .14 * math.exp(-((-v.co.y + 1.2) / .3) ** 2); v.co.z += .02 * math.exp(-((-v.co.y + 1.15) / .2) ** 2) * (v.co.z < .70)
        C.ajoute(bm)
        # nervures, boulons, charnieres
        w = f0 - f1
        if i < 2:
            n = 3; x0, x1 = f0 - (.02 if i else .20), f1 + .02; d = (x0 - x1) / n     # briques de protection, en deux rangs
            for q in range(n):
                for zb, hb in ((1.075, .235), (.830, .235)):
                    if i == 0 and q == 0 and zb < 1: continue
                    m = x0 - d * (q + .5); C.ajoute(solide([(m + a * (d / 2 - .008 - .012 * e_), s * (o - .012 + .030 * e_), zb + b * (hb / 2 - .014 * e_)) for a in (-1, 1) for b in (-1, 1) for e_ in (0, 1)], 0))
                    for a in (-1, 1): bl((m + a * (d / 2 - .045), s * (o + .017), zb + hb * .5 - .040), (0, s, 0), .010, .008)
        else:
            for t in (.18, .82) if i < 4 else (.18, .60): C.ajoute(boite((f0 - w * t, s * (o + .003), 1.0), (.045, .012, .46), .004, None, ('-l' if s > 0 else '+l')), PEINT, 'nervure')
        for t in ((.10, .5, .90) if i not in (0, 4) else (.24, .5, .90) if i == 0 else (.10, .5, .84)):
            f = f0 - w * t; C.ajoute(boite((f, s * 1.755, 1.300), (.11, .055, .035), .006), PEINT, 'charj'); C.ajoute(cyl((f - .055, s * 1.772, 1.322), (f + .055, s * 1.772, 1.322), .014, 5, bout0=True), METAL, 'axej')
            for q in (-.032, .032): bl((f + q, s * (o - .001), 1.238), (0, s, 0), .012, .011)
        if i in (2, 3):
            for t in (.06, .94): bl((f0 - w * t, s * (o - .001), .72), (0, s, 0), .014, .012)
        # bande de caoutchouc du bas
        if i in (1, 2, 3): C.ajoute(boite((f0 - w / 2, s * (o - .034), bas - .045), (w - .02, .012, .15), 0), CAOUT, 'bandej')
        if i == 2: C.ajoute(barre([(f0 - w / 2 - .10, s * (o - .002), .86), (f0 - w / 2 - .10, s * (o + .016), .86), (f0 - w / 2 + .10, s * (o + .016), .86), (f0 - w / 2 + .10, s * (o - .002), .86)], .008, 5), METAL, 'marche')
# bras de suspension et moyeux fixes, vus derriere les roues ; butees
for s in (1, -1):
    for f, z in ROUES: C.ajoute(cyl((f + .30, s * 1.03, z + .10), (f + .30, s * 1.12, z + .10), .085, 6), PEINT, 'arbre')
    C.ajoute(cyl((BARB[0], s * 1.02, BARB[1]), (BARB[0], s * 1.14, BARB[1]), .20, 16)); C.ajoute(cyl((POULIE[0], s * 1.02, POULIE[1]), (POULIE[0], s * 1.14, POULIE[1]), .12, 14))
    for f, z in ROUL: C.ajoute(cyl((f, s * 1.0, z), (f, s * 1.22, z), .04, 8))

# ==================== TOURELLE ====================
T = Piece('tourelle', PIV_T, 'B'); bt = lambda c, n, r=.013, h=.012: bl(c, n, r, h, T)
T.ajoute(cyl((0, 0, 1.485), (0, 0, 1.60), 1.10, 28), PEINT)
bas, mil, haut = 1.565, 1.88, 2.22
T.ajoute(solide(sym([(.70, 1.10, bas), (.70, 1.24, mil), (.52, 1.02, haut), (-1.05, 1.22, bas), (-1.10, 1.32, mil), (-1.10, 1.06, haut), (-2.02, 1.02, bas + .06), (-2.10, 1.08, mil), (-2.06, .92, haut - .01)]), .014))
for s in (1, -1):
    k = lambda pts, b=.012: solide([(f, s * l, z) for f, l, z in pts], b)
    # joue pleine de part et d'autre du canon
    T.ajoute(k([(.66, .42, bas), (1.22, .42, bas), (1.42, .42, mil), (.92, .42, haut), (.66, .42, haut), (.66, 1.12, bas), (.95, 1.08, bas), (1.10, 1.14, mil), (.68, .98, haut), (.5, 1.0, haut)]))
    # blocs de blindage avant : deux par cote, en coin
    T.ajoute(k([(1.36, .43, 1.60), (1.93, .43, 1.84), (1.90, .43, 1.90), (1.06, .43, 2.205), (1.23, .80, 1.60), (1.735, .80, 1.84), (1.705, .80, 1.90), (.90, .80, 2.205), (1.2, .43, 1.75), (1.0, .80, 1.75)], .016))
    T.ajoute(k([(1.22, .82, 1.60), (1.725, .82, 1.84), (1.695, .82, 1.90), (.89, .82, 2.205), (.92, 1.26, 1.62), (1.30, 1.36, 1.84), (1.26, 1.36, 1.90), (.66, 1.12, 2.205), (.70, 1.22, 1.66), (.60, 1.1, 1.9)], .016))
    # blocs lateraux, inclines
    for f0, f1 in ((.62, .02), (0.0, -.72)): T.ajoute(k([(f, l, z) for f in (f0, f1) for l, z in ((1.20, 1.62), (1.41, 1.66), (1.475, 1.86), (1.445, 1.93), (1.13, 2.17), (1.05, 2.12))], .014))
    for f0, f1 in ((.62, .02), (0.0, -.72)):
        for f in (f0 - .08, f1 + .08):
            for l, z in ((1.448, 1.77), (1.31, 2.043)): bt((f, s * l, z), (0, s * 1, -.3 if z < 1.85 else 1.25), .017, .014)
        T.ajoute(barre([((-.52 if f0 < .1 else (f0 + f1) / 2) + a, s * (1.262 + b * .62), 2.082 + b * .78) for a, b in ((-.08, 0), (-.08, .05), (.08, .05), (.08, 0))], .010, 6), PEINT, 'levee')
    # coffres lateraux arriere
    T.ajoute(k([(f, l, z) for f in (-1.24, -2.0) for l, z in ((1.0, 1.66), (1.36, 1.66), (1.40, 1.70), (1.36, 2.04), (1.0, 2.10))], .012)); T.ajoute(k([(f, l, z) for f in (-1.225, -2.015) for l, z in ((1.0, 2.115), (1.375, 2.055), (1.378, 2.02), (1.0, 2.07))], .007))
    for f in (-1.42, -1.80): T.ajoute(boite((f, s * 1.388, 1.985), (.045, .02, .10), .004, R('f', s * 5)), METAL, 'loquet'); T.ajoute(boite((f, s * 1.40, 1.965), (.026, .014, .04), .003, R('f', s * 5)), METAL, 'loquet2')
    T.ajoute(k([(f, l, z) for f in (-1.34, -1.90) for l, z in ((1.375, 1.74), (1.390, 1.74), (1.378, 1.90), (1.363, 1.90))], .004))
    for f in (-1.30, -1.94):
        for z in (1.73, 1.92): bt((f, s * (1.395 if z < 1.8 else 1.372), z), (0, s, .1), .010, .008)
    T.ajoute(barre([(-1.50, s * 1.385, 1.82), (-1.50, s * 1.415, 1.82), (-1.74, s * 1.415, 1.82), (-1.74, s * 1.385, 1.82)], .009, 6), METAL, 'poigcof')
    # lance-fumigenes : 2 rangs de 3, tournes vers l'avant
    az, el = 34, 16
    T.ajoute(boite((-.98, s * 1.36, 1.90), (.20, .20, .30), .012, R('z', s * az)));
    for j in (1, 0):
        for i in (2, 1, 0):
            a = math.radians(az + (i - 1) * 9) * s; c = Vector((-.99 + i * -.085 * 0 + (i - 1) * -.070, s * (1.42 + (i - 1) * .078), 1.835 + j * .125)); d = Vector((math.cos(a) * math.cos(math.radians(el)), math.sin(a) * math.cos(math.radians(el)), math.sin(math.radians(el))))
            T.ajoute(revolution([(0, .042), (.20, .042), (.20, .034), (.12, .033, 1), (.12, 0, 1)], tuple(c), tuple(c + d), 10), cle='fumi', mats=[PEINT, NOIR])
T.ajoute(boite((.93, 0, bas + .004), (.56, .86, .016), 0))
# toit : tourelleau du chef, trappe du chargeur, viseurs
CH, CG, zt = (-.42, -.50), (-.36, .52), 2.218
T.ajoute(revolution([(0, .44), (.030, .42), (.035, .40), (.040, .295), (.028, .29), (.028, 0)], (*CH, zt - .004), (*CH, 3), 26)); T.ajoute(revolution([(0, .37), (.020, .36), (.026, .35), (.026, .285), (.018, .28), (.018, 0)], (*CG, zt - .004), (*CG, 3), 24))
for i in range(8): a = i * 45 + 22.5; episcope(T, (CH[0] + .345 * math.cos(math.radians(a)), CH[1] + .345 * math.sin(math.radians(a)), zt + .028), a, .15, .085)
episcope(T, (CG[0] + .40, CG[1], zt), 0); episcope(T, (CG[0] + .25, CG[1] + .36, zt), 60)
for f, l in (CH, CG):
    for k in range(12): a = 2 * math.pi * (k + .5) / 12; r = .425 if l < 0 else .355; bt((f + r * math.cos(a), l + r * math.sin(a), zt + (.018 if l < 0 else .014)), (0, 0, 1), .010, .009)
# viseur panoramique du chef
p = (.30, -.62)
T.ajoute(revolution([(0, .135), (.02, .135), (.03, .115), (.055, .115), (.055, .10)], (*p, zt - .004), (*p, 3), 18)); T.ajoute(solide([(p[0] + f, p[1] + l, z) for f, l, z in sym([(.125, .10, 2.265), (.135, .10, 2.385), (.10, .10, 2.398), (-.11, .10, 2.398), (-.13, .08, 2.37), (-.13, .08, 2.265), (0, .115, 2.30)])], .010))
T.ajoute(boite((p[0] + .132, p[1], 2.327), (.008, .145, .085), .003, R('l', 4)), VERRE); [T.ajoute(boite((p[0] + .134, p[1] + x, 2.327), (.016, .014, .11), .003, R('l', 4)), PEINT, 'cadv') for x in (-.08, .08)]
# viseur du tireur, porte blindee ouverte
p = (.66, -.62); T.ajoute(solide([(p[0] + f, p[1] + l, z) for f, l, z in sym([(.17, .19, 2.18), (.17, .19, 2.345), (.13, .17, 2.372), (-.22, .17, 2.352), (-.30, .15, 2.21)])], .012)); T.ajoute(boite((p[0] + .168, p[1], 2.275), (.012, .30, .105), .003), NOIR)
for x, w in ((-.072, .12), (.080, .10)): T.ajoute(boite((p[0] + .173, p[1] + x, 2.275), (.008, w, .082), .003), VERRE)
for x in (-1, 1): T.ajoute(boite((p[0] + .24, p[1] + x * .195, 2.275), (.15, .014, .125), .004, R('z', x * 12)), PEINT, 'volet'); T.ajoute(cyl((p[0] + .168, p[1] + x * .188, 2.215), (p[0] + .168, p[1] + x * .188, 2.335), .012, 7, bout0=True), METAL, 'charv')
for f in (-.10, .06): bt((p[0] + f, p[1] + .10, 2.365), (0, 0, 1)); bt((p[0] + f, p[1] - .10, 2.365), (0, 0, 1))
# plaques du toit, events, trappes de decharge, aeration, sonde de vent
for i, l in enumerate((-.62, 0, .62)):
    T.ajoute(boite((-1.52, l, 2.222), (.66, .56, .020), .006, None, '-z'))
    for a in (-1, 0, 1):
        for b in (-1, 1): bt((-1.52 + a * .28, l + b * .245, 2.231), (0, 0, 1), .012, .010)
    T.ajoute(boite((-1.52, l, 2.236), (.36, .30, .012), .005, None, '-z')); T.ajoute(barre([(-1.40, l - .06, 2.24), (-1.40, l - .06, 2.268), (-1.40, l + .06, 2.268), (-1.40, l + .06, 2.24)], .008, 5), METAL, 'poigt')
T.ajoute(revolution([(0, .11), (.05, .11), (.055, .15), (.085, .145), (.100, .10), (.105, 0)], (.36, .22, zt - .01), (.36, .22, 3), 20)); T.ajoute(boite((.30, .74, 2.224), (.36, .40, .020), .006, None, '-z')); [bt((.30 + a * .15, .74 + b * .17, 2.233), (0, 0, 1), .011, .009) for a in (-1, 1) for b in (-1, 1)]
T.ajoute(boite((.30, .74, 2.243), (.20, .22, .028), .008, None, '-z')); T.ajoute(cyl((.02, 0, zt - .01), (.02, 0, 2.27), .07, 14, ch=.012)); T.ajoute(cyl((-1.05, .02, zt - .01), (-1.05, .02, 2.385), .022, 10, .016)); T.ajoute(revolution([(0, .03), (.006, .042), (.022, .042), (.028, .02), (.028, 0)], (-1.05, .02, 2.365), (-1.05, .02, 3), 12), METAL)
for f, l in ((.40, -.98), (.40, .98), (-1.95, .80), (-1.95, -.80)): T.ajoute(barre([(f + .055 * math.cos(a), l, 2.205 + .062 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))], .015, 5), PEINT, 'anneau')
for s in (1, -1): T.ajoute(soudure((.52, s * 1.005, 2.219), (-1.08, s * 1.045, 2.219), (0, s * .5, 1), .009), SOUD); T.ajoute(soudure((-1.12, s * 1.045, 2.219), (-2.04, s * .91, 2.209), (0, s * .5, 1), .009), SOUD)
T.ajoute(soudure((.66, -.41, 2.219), (.66, .41, 2.219), (0, 0, 1), .009), SOUD); T.ajoute(soudure((-1.12, -1.0, 2.219), (-1.12, 1.0, 2.219), (0, 0, 1), .010), SOUD)
# plaque anti-derapante, dite par une matiere : quatre patins
# antennes : base, ressort, brin souple (le brin plie dans le jeu : poids = hauteur)
ANT = [(-1.98, .62), (-1.98, -.62)]
for i, (f, l) in enumerate(ANT):
    T.ajoute(revolution([(0, .055), (.02, .055), (.03, .035), (.07, .032), (.08, .022)], (f, l, 2.20), (f, l, 3), 12), PEINT, 'antb'); T.ajoute(revolution([(0, .022), (.0, .026)] + [(q * .018, .026 if q % 2 else .018) for q in range(1, 6)] + [(.11, .010)], (f, l, 2.28), (f, l, 3), 8), CAOUT, 'antr')
    H = 1.95 if i == 0 else 1.45; T.ajoute(revolution([(q * H / 6, .008 - .005 * q / 6) for q in range(7)], (f, l, 2.385), (f - .10, l, 3.385), 5, bout1=True), NOIR)
# panier arriere : barres, fond, sacs, bache, filet, bidons
fb, lb, z0, z1 = -2.62, 1.16, 1.64, 2.08
for z in (z0, (z0 + z1) / 2, z1):
    T.ajoute(barre([(-2.02, lb, z), (fb + .12, lb, z), (fb, lb - .12, z), (fb, -lb + .12, z), (fb + .12, -lb, z), (-2.02, -lb, z)], .015, 6), PEINT, 'rail')
for f, l in [(-2.12, s * lb) for s in (1, -1)] + [(-2.44, s * lb) for s in (1, -1)] + [(fb, x) for x in np.linspace(-.98, .98, 8)]: T.ajoute(barre([(f, l, z0), (f, l, z1)], .012, 5), PEINT, 'montant')
for x in np.linspace(-1.05, 1.05, 9): T.ajoute(barre([(-2.05, x, z0), (fb, x, z0)], .010, 4), PEINT, 'fondp')
for f in (-2.2, -2.42): T.ajoute(barre([(f, -lb, z0), (f, lb, z0)], .010, 4), PEINT, 'fondt')
T.ajoute(rouleau((-2.30, -1.02, 2.13), (-2.30, .16, 2.12), .115, 1, 14, 12), TOILE)                          # bache roulee
for x in (-.82, -.42, -.04): T.ajoute(barre([(-2.30 + .128 * math.cos(a), x, 2.125 + .128 * math.sin(a)) for a in (2 * math.pi * k / 12 for k in range(12))], .013, 4, True, plat=.4), CABLE, 'sangler')
T.ajoute(rouleau((-2.33, .22, 2.09), (-2.31, 1.06, 2.07), .15, 3, 14, 10, .30), FILET)                       # filet
T.ajoute(sac((-2.33, -.72, 1.84), (.44, .60, .38), R('z', 4), 2), TOILE); T.ajoute(sac((-2.34, -.08, 1.83), (.42, .56, .36), R('z', -6), 5), TOILE); T.ajoute(sac((-2.33, .46, 1.81), (.40, .46, .32), R('z', 9), 8), TOILE)
T.ajoute(sac((-2.33, .92, 1.82), (.42, .38, .34), R('z', 3), 11), TOILE)
for s in (1, -1): bidon(T, (-2.725, s * .72, 1.87), None)
for s in (1, -1):
    c = s * .72
    for z in (1.655, 1.98): T.ajoute(barre([(fb - .01, c - .19, z), (-2.82, c - .19, z), (-2.82, c + .19, z), (fb - .01, c + .19, z)], .010, 5, plat=.7), PEINT, 'suppb')
    T.ajoute(boite((-2.725, c, 1.648), (.19, .38, .012), .003), PEINT, 'fondb')
# sac et coffret accroches au cote, corde
T.ajoute(boite((-2.0, 0, 2.02), (.02, 1.5, .02), .004))
# mitrailleuse du chargeur sur circulaire
m0 = (-.36 + .37, .52, 2.36); mg = Matrix.Translation(V(*m0)) @ R('z', -9) @ R('l', 4)
def mit(bm, mat=PEINT, cle=None, mats=None): tourne(bm, mg); T.ajoute(bm, mat, cle, mats)
T.ajoute(cyl((m0[0], m0[1], 2.21), (m0[0], m0[1], 2.33), .030, 10, .022)); mit(solide(sym([(.06, .045, -.05), (-.10, .045, -.05), (.06, .045, .0), (-.10, .045, .0)]), .006), PEINT)
mit(boite((-.06, 0, .055), (.46, .085, .115), .010), METAL); mit(boite((-.10, 0, .118), (.30, .07, .022), .006), METAL); mit(cyl((.17, 0, .065), (.50, 0, .065), .030, 12), METAL); mit(cyl((.50, 0, .065), (.98, 0, .065), .0135, 8), METAL); mit(revolution([(0, .0135), (.0, .021), (.085, .021), (.085, .012), (.03, .008, 1), (.03, 0, 1)], (.97, 0, .065), (2, 0, .065), 8), mats=[METAL, NOIR])
for q in range(4):
    for a in range(0, 3): t = a * math.pi / 2 - .3; mit(cyl((.215 + q * .075, .024 * math.cos(t), .065 + .024 * math.sin(t)), (.215 + q * .075, .0315 * math.cos(t), .065 + .0315 * math.sin(t)), .010, 5), NOIR, 'troumg')
mit(boite((-.02, .135, .03), (.24, .15, .17), .010), BIDON); mit(boite((-.02, .135, .12), (.245, .156, .016), .004), BIDON); mit(boite((-.02, .055, .10), (.09, .05, .025), .004), METAL)
for s in (1, -1): mit(barre([(-.29, 0, .06), (-.33, s * .06, .06), (-.36, s * .075, .02), (-.36, s * .075, -.05)], .012, 6), CAOUT, 'poigmg' + str(s))
mit(boite((.30, 0, .118), (.012, .010, .04), 0), METAL)

# trappes : meme forme pour les deux, pivot a la charniere
H = Piece('trappe', (CG[0] - .30, CG[1], zt + .030), 'B'); c = (*CG, zt + .020)
H.ajoute(revolution([(0, .275), (.028, .275), (.036, .265), (.036, .235), (.030, .23), (.030, .13), (.050, .12), (.050, 0)], c, (c[0], c[1], 5), 24)); H.ajoute(barre([(c[0] + .15, c[1] - .07, zt + .05), (c[0] + .15, c[1] - .07, zt + .088), (c[0] + .15, c[1] + .07, zt + .088), (c[0] + .15, c[1] + .07, zt + .05)], .009, 6), METAL)
H.ajoute(boite((c[0] - .26, c[1], zt + .045), (.14, .17, .036), .008)); H.ajoute(cyl((c[0] - .31, c[1] - .12, zt + .045), (c[0] - .31, c[1] + .12, zt + .045), .020, 9, bout0=True), METAL)
for k in range(6): a = 2 * math.pi * k / 6 + .3; bl((c[0] + .20 * math.cos(a), c[1] + .20 * math.sin(a), zt + .049), (0, 0, 1), .010, .008, H)
H.ajoute(revolution([(0, .20), (.0, 0)], (c[0], c[1], zt + .019), (c[0], c[1], 0), 20), TOILE)

# ==================== CANON : masque (monte et descend) et tube (recule) ====================
M = Piece('masque', PIV_C, 'B'); zc = PIV_C[2]; bm_ = lambda c, n, r=.013, h=.012: bl(c, n, r, h, M)
M.ajoute(revolution([(-.385, 0), (-.385, .28), (-.37, .295), (.37, .295), (.385, .28), (.385, 0)], (PIV_C[0], 0, zc), (PIV_C[0], 1, zc), 22))
M.ajoute(solide(sym([(1.05, .385, zc + .27), (1.05, .385, zc - .27), (1.52, .36, zc + .21), (1.50, .36, zc - .24), (1.74, .27, zc + .125), (1.72, .27, zc - .15)]), .016)); M.ajoute(revolution([(0, .215), (.06, .215), (.075, .20), (.16, .185), (.165, .165)], (1.70, 0, zc), (3, 0, zc), 20))
for s in (1, -1):
    for z in (.16, -.18): bm_((1.30, s * .374, zc + z), (0, s, 0), .017, .014)
    for f in (1.14, 1.42): bm_((f, s * .25, zc + .27 - (f - 1.05) * .128 - .003), (0, 0, 1), .015, .012)
for k in range(8): a = 2 * math.pi * (k + .5) / 8; bm_((1.772, .195 * math.cos(a), zc + .195 * math.sin(a)), (1, 0, 0), .010, .010)
M.ajoute(revolution([(0, .036), (.05, .034), (.05, .022), (.01, .02, 1), (.01, 0, 1)], (1.70, -.225, zc + .055), (3, -.225, zc + .055), 12), mats=[METAL, NOIR])   # mitrailleuse coaxiale
M.ajoute(revolution([(0, .036), (.03, .034), (.03, .026), (.012, .025, 1), (.012, 0, 1)], (1.70, .225, zc + .055), (3, .225, zc + .055), 12), mats=[PEINT, VERRE])
B = Piece('tube', PIV_C, 'B')
def an(f, r, w=.030, e=.008): return [(f - .002, r), (f + w * .3, r + e), (f + w, r)]
pr = [(0, .150), (.62, .150), (.64, .143)] + an(.72, .143) + [(1.36, .137)] + an(1.38, .137) + [(1.98, .131)] + an(2.0, .131) + [(2.10, .130), (2.13, .122), (2.16, .122), (2.20, .150), (2.27, .172), (2.72, .172), (2.80, .150), (2.84, .120)] + an(2.96, .119) + [(3.60, .113)] + an(3.62, .113) + [(4.24, .107)] + an(4.26, .107) + [(4.40, .106), (4.42, .088), (4.66, .086), (4.67, .098), (4.80, .098), (4.81, .092), (4.90, .090), (4.90, .066), (4.88, .061, 1), (4.30, .061, 1), (4.30, 0, 1)]
B.ajoute(revolution(pr, (BOUCHE - 4.90, 0, zc), (BOUCHE, 0, zc), 20), mats=[PEINT, NOIR])
B.ajoute(boite((BOUCHE - .34, 0, zc + .103), (.12, .05, .045), .008)); B.ajoute(boite((BOUCHE - .402, 0, zc + .106), (.004, .032, .026), 0), VERRE)
x0 = BOUCHE - 4.90
for f in (.735, 1.395, 2.015, 2.975, 3.635, 4.275):
    r = {.735: .150, 1.395: .144, 2.015: .138, 2.975: .126, 3.635: .120, 4.275: .114}[f]
    B.ajoute(boite((x0 + f, 0, zc - r - .008), (.036, .040, .026), .004), METAL, 'colson')
for k in range(8): a = 2 * math.pi * k / 8; bl((x0 + 2.33, .172 * math.cos(a), zc + .172 * math.sin(a)), (0, math.cos(a), math.sin(a)), .009, .006, B)
B.ajoute(soudure((x0 + .80, 0, zc + .1415), (x0 + 1.36, 0, zc + .1375), (0, 0, 1), .006), SOUD); B.ajoute(soudure((x0 + 3.02, 0, zc + .1185), (x0 + 3.6, 0, zc + .113), (0, 0, 1), .005), SOUD)

# ==================== TRAIN (axe le long de l'axe, cote exterieur = +l) ====================
W = Piece('roue', (0, 0, 0), 'C'); PAIRE = ((-.225, -.055), (.055, .225))
NG = 40
# disque interieur (simple) puis disque exterieur (detaille) ; caoutchouc sur les deux
# les grands cercles (bandage, jante, creux) ont NG cotes, le moyeu 24 : rond a l'oeil a 1 m
W.ajoute(revolution([(-.225, RR), (-.055, RR), (-.055, .15)], (0, 0, 0), (0, 1, 0), 24), mats=[CAOUT])
W.ajoute(revolution([(.055, .15), (.055, RR - .004)], (0, 0, 0), (0, 1, 0), 8), mats=[CAOUT])
W.ajoute(revolution([(.055, RR, 1), (.212, RR, 1), (.225, .306, 1), (.225, .285), (.204, .262), (.130, .212)], (0, 0, 0), (0, 1, 0), NG), mats=[PEINT, CAOUT])
W.ajoute(revolution([(.1295, .219), (.1295, .138), (.172, .108), (.182, .078), (.236, .070), (.250, .052), (.250, 0)], (0, 0, 0), (0, 1, 0), 22))
def tourne_l(bm, a): tourne(bm, Matrix.Rotation(a, 4, 'X')); return bm      # tourner la meme forme : les copies gardent alors le meme depliage
for k in range(6): a = 2 * math.pi * k / 6 + .2; W.ajoute(boulon((.180 * math.cos(a), .128, .180 * math.sin(a)), (0, 1, 0), .0175, .022), METAL, 'bw')
for k in range(5): W.ajoute(tourne_l(solide([(r, l, q) for q in (-.010, .010) for r, l in ((.140, .13), (.225, .13), (.238, .190), (.225, .182), (.140, .140))], 0), 2 * math.pi * (k + .5) / 5), PEINT, 'nerw')
P_ = Piece('poulie', (0, 0, 0), 'C')
P_.ajoute(revolution([(-.222, RP), (-.058, RP), (-.055, .12)], (0, 0, 0), (0, 1, 0), 24))
P_.ajoute(revolution([(.055, .12), (.058, RP), (.215, RP), (.225, RP - .010), (.225, .262), (.185, .245), (.165, .12)], (0, 0, 0), (0, 1, 0), NG))
P_.ajoute(revolution([(.12, .1), (.21, .1), (.235, .085), (.245, .05), (.245, 0)], (0, 0, 0), (0, 1, 0), 24))
for k in range(8):
    a = 2 * math.pi * k / 8; P_.ajoute(tourne_l(solide([(r, l, q) for q in (-.012, .012) for r, l in ((.09, .160), (.252, .178), (.250, .190), (.09, .215))], 0), a), PEINT, 'nerp'); P_.ajoute(boulon((.072 * math.cos(a), .236, .072 * math.sin(a)), (0, 1, 0), .009, .009), METAL, 'bp')
Q = Piece('barbotin', (0, 0, 0), 'C')
for l0 in (-.245, .185):          # deux couronnes dentees, hors des patins de roue
    bm = bmesh.new(); ND = RB_DENTS; pts = []
    for k in range(ND):
        for q, r in ((-.30, RB - .052), (-.17, RB + .008), (-.08, RB + .032), (.08, RB + .032), (.17, RB + .008), (.30, RB - .052)): a = 2 * math.pi * (k + .5 + q) / ND; pts.append((r * math.cos(a), r * math.sin(a)))
    for z in (0, 1):
        r = [bm.verts.new(V(x, l0 + z * .06, y)) for x, y in pts]; c = [bm.verts.new(V(.20 * math.cos(2 * math.pi * k / 24), l0 + z * .06, .20 * math.sin(2 * math.pi * k / 24))) for k in range(24)]
        if z == 0: r0, c0 = r, c
    N = len(r)
    for k in range(N): bm.faces.new([r0[k], r0[(k + 1) % N], r[(k + 1) % N], r[k]])
    for (rr, cc) in ((r0, c0), (r, c)):
        for k in range(12): b6 = rr[k * 6:k * 6 + 6]; nx = rr[(k * 6 + 6) % N]; a, b_, e = cc[2 * k], cc[(2 * k + 1) % 24], cc[(2 * k + 2) % 24]; bm.faces.new([b6[1], b6[2], b6[3], b6[4]]); bm.faces.new([b6[0], b6[1], b6[4], b6[5]]); bm.faces.new([a, b6[0], b6[5], b_]); bm.faces.new([b_, b6[5], nx, e])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.x * (1 if l0 < 0 else -1) > .9], context='FACES'); Q.ajoute(bm, METAL)
Q.ajoute(revolution([(-.245, 0), (-.245, .21), (.20, .21)], (0, 0, 0), (0, 1, 0), 18)); Q.ajoute(revolution([(.245, .205), (.258, .20), (.258, .165), (.235, .155), (.235, .115), (.268, .105), (.280, .085), (.280, 0)], (0, 0, 0), (0, 1, 0), 30))
for k in range(12): a = 2 * math.pi * k / 12; Q.ajoute(boulon((.183 * math.cos(a), .258, .183 * math.sin(a)), (0, 1, 0), .012, .013), METAL, 'bq')
for k in range(6): a = 2 * math.pi * k / 6; Q.ajoute(boulon((.086 * math.cos(a), .275, .086 * math.sin(a)), (0, 1, 0), .010, .012), METAL, 'bq2')
G = Piece('rouleau', (0, 0, 0), 'C')
G.ajoute(revolution([(-.17, RT), (-.06, RT)], (0, 0, 0), (0, 1, 0), 12), CAOUT); G.ajoute(revolution([(-.06, .05), (.06, .05)], (0, 0, 0), (0, 1, 0), 6), CAOUT); G.ajoute(revolution([(.06, RT), (.17, RT), (.17, 0)], (0, 0, 0), (0, 1, 0), 12), CAOUT)
# maillon : axe avant a f = +PAS/2, axe arriere a -PAS/2, z = 0 dans le plan des axes ; exterieur vers -z
K = Piece('maillon', (0, 0, 0), 'C'); p2 = PAS / 2; w = LARG / 2
for s in (1, -1):
    bm = solide([(f, s * l, z) for l in (.042, .248 if s > 0 else w) for f, z in ((p2 - .014, -.004), (.052, EP_INT), (-.052, EP_INT), (-p2 + .014, -.004), (-.054, -.034), (.054, -.034))], 0); bmesh.ops.delete(bm, geom=[f for f in bm.faces if s > 0 and f.normal.x > .9], context='FACES'); K.ajoute(bm, CHENILLE, 'corps' + str(s))
    bm = solide([(f, s * l, z) for l, e in ((.055, 0), (.238, 0)) for f, z in ((.054, -.033), (-.054, -.033), (.046, -EP_EXT), (-.046, -EP_EXT))], 0); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > .9], context='FACES'); K.ajoute(bm, CAOUT, 'patin' + str(s))
    if s < 0: continue      # bout interieur : ferme par le corps
    pb = ((p2 + .022, .004), (p2 - .004, -.030), (-p2 + .046, -.030), (-p2 + .026, .014), (p2 - .006, .026)); ch = .009 if s > 0 else 0   # l'embout vu de dehors a un biseau
    def rentre(f, z): d = math.hypot(f - .020, z + .003); k = 1 - ch * 1.25 / d; return .020 + (f - .020) * k, -.003 + (z + .003) * min(1, k * .78)
    bm = solide([(f, s * l, z) for l in (.250, w - ch) for f, z in pb] + ([(rentre(f, z)[0], s * w, rentre(f, z)[1]) for f, z in pb] if ch else []), 0); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.x * s < -.9], context='FACES'); K.ajoute(bm, CHENILLE, 'bout' + str(s))
K.ajoute(revolution([(0, .0165), (.5, .0165)], (p2, -.25, 0), (p2, .25, 0), 5), METAL)
bm = solide([(f, l, z) for f, l, z in [(p2 - .02, .040, -.02), (p2 - .02, -.040, -.02), (-p2 + .02, .040, -.02), (-p2 + .02, -.040, -.02), (.036, .012, .098), (.036, -.012, .098), (-.026, .012, .098), (-.026, -.012, .098)]], 0); K.ajoute(bm, CHENILLE)

pieces = [C, T, M, B, H, W, P_, Q, G, K]; stats = {}
for p in pieces:
    print(p.nom, 'faces cachees retirees :', elague(p) if p.atlas != 'C' else 0, flush=True); o = p.objet(); o.data.calc_loop_triangles(); stats[p.nom] = len(o.data.loop_triangles)
rep = dict(pas=PAS, l=L_CH, rr=RR, rp=RP, rb=RB, dents=RB_DENTS, rt=RT, ep_int=EP_INT, ep_ext=EP_EXT, roues=ROUES, poulie=POULIE, barbotin=BARB, rouleaux=ROUL, piv_t=PIV_T, piv_c=PIV_C, bouche=(BOUCHE, 0, PIV_C[2]), recul=RECUL, trappe=(CG[0] - .30, CG[1], zt + .030), trappe2=(CH[0] - .30, CH[1], zt + .042), echappement=[(arr(1.2) - .1, s * .66, 1.2) for s in (1, -1)], antennes=ANT, triangles=stats)
json.dump(rep, open(f'{S}/reperes.json', 'w'), indent=1)
from jamaisvu import jamais_vu; jamais_vu(S, rep); json.dump(rep, open(f'{S}/reperes.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=f'{S}/tank.blend'); print(stats)
json.dump({p.nom: {v: k for k, v in p.cles.items()} for p in pieces}, open(f'{S}/cles.json', 'w'))
