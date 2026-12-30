"""Dessine l'image de la zone detruite : 9 papiers peints (un par piece, couleurs de plan.json), tableaux, enseigne, tapis, couvre-lits, affiches, eclats d'impact. python ruines.py <dossier mat>
Tout est dessine ici. Cases de 256 points, 4 x 4 ; les papiers (cases 0 a 8) couvrent 53 cm et se raccordent."""
import sys, os, math, json, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
O = sys.argv[1]; W, C, K = 1024, 256, 4; R = np.random.default_rng(31); at = np.zeros((W, W, 4)); at[..., 3] = 255; zones = {}; P = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../maquette/plan.json')); B = next(b for b in P['immeubles'] if b['id'] == 'R1')
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); mel = lambda a, b, u: tuple(int(p + (q - p) * u) for p, q in zip(a, b)); BL, NO = (255, 250, 236), (60, 40, 34)
FO = lambda t, b='DejaVuSerif-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{b}.ttf', max(6, int(t)))
def bru(w, h, a, b): return np.asarray(Image.fromarray((R.random((a, b)) * 255).astype(np.uint8)).resize((w, h), 3), float) / 255 - .5
# ---------------------------------------------------------------- papiers peints : dessin repete sur les 9 cases voisines pour se raccorder
S = C * K
class Pap:
    def __init__(s, c): s.im = Image.new('RGB', (S, S), c); s.d = ImageDraw.Draw(s.im)
    def poly(s, p, c): [s.d.polygon([(x + a * S, y + b * S) for x, y in p], fill=c) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    def rond(s, x, y, r, c, sy=1.): s.poly([(x + r * math.cos(t), y + r * sy * math.sin(t)) for t in np.linspace(0, 6.283, 26)], c)
    def trait(s, p, c, l): [s.d.line([(x + a * S, y + b * S) for x, y in p], fill=c, width=int(l), joint='curve') for a in (-1, 0, 1) for b in (-1, 0, 1)]
def feuille(q, x, y, a, l, c, g=.34): u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); q.poly([tuple(np.array([x, y]) + u * l * t + v * l * g * s * math.sin(t * 3.14159) ** .8) for s, ts in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for t in ts], c)
def fleur(q, x, y, r, c, co, n=6, a0=0.): [feuille(q, x, y, a0 + i * 6.283 / n, r, c if i % 2 else mel(c, BL, .15), .5) for i in range(n)]; q.rond(x, y, r * .24, co)
def ogive(q, c, f, o):
    for x, y in ((S / 2, S / 4), (0, S * 3 / 4)):
        for k, co in ((1, c), (.84, f), (.72, o)): q.poly([(x + s * S * .235 * k * math.sin(t * 3.14159) ** 1.2, y - S * .27 * k + S * .54 * k * t) for s, ts in ((1, np.linspace(0, 1, 15)), (-1, np.linspace(1, 0, 15))) for t in ts], co)
        for a in (-1.57, -1.0, -2.14, -.45, -2.69): feuille(q, x, y + S * .1, a, S * (.2 if a == -1.57 else .15), f)
        q.rond(x, y + S * .12, S * .03, c); feuille(q, x, y + S * .1, 1.57, S * .09, f)
def rayures(q, c, f, o):
    for i in range(8): x = S * i / 8; q.d.rectangle([x, 0, x + S / 16, S], fill=o); q.d.rectangle([x + S * .076, 0, x + S * .080, S], fill=f)
    for i in range(4):
        for j in range(3): x, y = S * (i + .398) / 4 , S * (j + .5 * (i % 2)) / 3; q.trait([(x, y + S * .05), (x, y)], (110, 130, 70), 7); feuille(q, x, y + S * .03, -.6, S * .035, (120, 140, 80)); feuille(q, x, y + S * .04, 3.7, S * .035, (120, 140, 80)); fleur(q, x, y, S * .026, (206, 92, 60), BL, 5)
def roses(q, c, f, o):
    for x, y, r in ((.28, .3, .15), (.74, .76, .16), (.8, .22, .085), (.24, .8, .09)):
        for i in range(5): feuille(q, x * S, y * S, i * 1.3 + x * 9, r * S * 1.55, (104, 140, 92) if i % 2 else (136, 164, 110), .28)
        fo, cl = mel(c, (150, 24, 56), .7), mel(c, BL, .5); q.rond(x * S, y * S, r * S, fo)   # rose : petales qui se recouvrent en spirale, jamais un rond blanc avec un point (on dirait un oeil)
        for k, (n, ra, de) in enumerate(((6, .5, .58), (5, .42, .36), (3, .32, .17))):
            for i in range(n): a = i * 6.283 / n + k * .7 + x * 5; [q.rond((x + r * (de + e) * math.cos(a)) * S, (y + r * (de + e) * math.sin(a)) * S, r * ra * m * S, co) for e, m, co in ((0, 1, fo), (.03, .88, mel(cl, c, .15 + .28 * k)))]
        q.rond(x * S, y * S, r * .13 * S, fo)
def bateaux(q, c, f, o):
    for i in range(3):
        for j in range(4): x, y = S * (i + .5 * (j % 2) + .2) / 3, S * (j + .45) / 4; q.trait([(x + S * .13 * (t - .5), y + S * .055 + 9 * math.sin(t * 12)) for t in np.linspace(0, 1, 12)], o, 9); q.poly([(x - S * .05, y + S * .02), (x + S * .05, y + S * .02), (x + S * .034, y + S * .045), (x - S * .034, y + S * .045)], (196, 70, 56) if (i + j) % 2 else (236, 178, 70)); q.poly([(x - .002 * S, y + S * .012), (x - .002 * S, y - S * .065), (x - S * .04, y + S * .012)], BL); q.poly([(x + S * .006, y + S * .012), (x + S * .006, y - S * .05), (x + S * .034, y + S * .012)], mel(BL, c, .25))
def branches(q, c, f, o):
    for x0 in (.25, .75):
        L = [((x0 + .07 * math.sin(t * 6.283)) * S, t * S) for t in np.linspace(-.1, 1.1, 40)]; q.trait(L, f, 12)
        for i in range(12): t = i / 12; x = (x0 + .07 * math.sin(t * 6.283)) * S; s = 1 if i % 2 else -1; feuille(q, x, t * S, (.5 if s > 0 else 2.64) - .3, S * .17, [f, mel(c, (40, 90, 50), .5), o][i % 3]); (i % 4 == 0) and [q.rond(x - s * S * (.05 + .02 * k), t * S + k * 14, 15, (206, 84, 62)) for k in range(3)]
def cercles(q, c, f, o):
    for x, y in ((.25, .25), (.75, .75), (.75, .25), (.25, .75)):
        for k, co in enumerate([f, BL, mel(c, (120, 50, 20), .55), o, (110, 60, 40)] if x == y else [o, mel(c, (120, 50, 20), .5), BL, f, c]): q.rond(x * S, y * S, S * (.235 - k * .047), co)
def eventails(q, c, f, o):
    for j in range(7, -2, -1):
        for i in range(-1, 5):
            x, y = S * (i + .5 * (j % 2)) / 4, S * (j + 1) / 6
            for k in range(5): q.rond(x, y, S * (.125 - k * .024), [f, mel(c, BL, .35), o, mel(c, BL, .35), (214, 176, 96)][k], 1.3)
def jouy(q, c, f, o):
    t = (150, 78, 62)
    for x, y in ((.25, .28), (.75, .78)):
        fleur(q, x * S, y * S, S * .07, (206, 130, 104), t, 7); [q.trait([(x * S + math.cos(a) * S * .06, y * S + math.sin(a) * S * .06), (x * S + math.cos(a + .3) * S * .15, y * S + math.sin(a + .3) * S * .15), (x * S + math.cos(a + .75) * S * .18, y * S + math.sin(a + .75) * S * .18)], t, 7) for a in np.arange(0, 6.2, 1.05)]; [feuille(q, x * S + math.cos(a + .3) * S * .14, y * S + math.sin(a + .3) * S * .14, a + 1.3, S * .06, (134, 146, 98)) for a in np.arange(0, 6.2, 1.05)]
    for x, y in ((.75, .28), (.25, .78)): [fleur(q, (x + .06 * math.cos(a)) * S, (y + .06 * math.sin(a)) * S, S * .03, (186, 100, 84), BL, 5) for a in (0, 2.1, 4.2)]
def losanges(q, c, f, o):
    for x, y in ((.25, .25), (.75, .25), (.25, .75), (.75, .75), (0, 0), (.5, 0), (0, .5), (.5, .5)): k = S * .25; q.poly([(x * S, y * S - k), (x * S + k, y * S), (x * S, y * S + k), (x * S - k, y * S)], f if (x * 4) % 2 else mel(c, BL, .18)); q.poly([(x * S, y * S - k * .8), (x * S + k * .8, y * S), (x * S, y * S + k * .8), (x * S - k * .8, y * S)], c if (x * 4) % 2 else mel(c, f, .4)); fleur(q, x * S, y * S, S * .055, BL, (226, 176, 70), 4, .78)
for i, (h, fab) in enumerate(zip(B['papiers'], (ogive, rayures, roses, bateaux, branches, cercles, eventails, jouy, losanges))):
    c = rgb(h); q = Pap(c); fab(q, c, mel(c, NO, .30), mel(c, BL, .42)); a = np.asarray(q.im.resize((C, C), Image.LANCZOS), float); g = R.random((C, C, 1)); a = a * (.955 + .09 * g); at[i // 4 * C:i // 4 * C + C, i % 4 * C:i % 4 * C + C, :3] = a
# ---------------------------------------------------------------- le reste
def pose(n, im, x, y, w, h, sale=.12):
    a = np.asarray(im.convert('RGBA').resize((w, h), Image.LANCZOS), float).copy(); s = 1 + sale * (bru(w, h, 5, 4) * 1.4 + bru(w, h, max(4, h // 6), max(4, w // 6)) * 1.1); a[..., :3] *= s[..., None]; at[y:y + h, x:x + w] = a.clip(0, 255); zones[n] = [(x + 1) / W, (y + h - 1) / W, (x + w - 1) / W, (y + 1) / W]
def neuf(w, h, c): im = Image.new('RGBA', (w * 3, h * 3), (*c, 255)); return im, ImageDraw.Draw(im), w * 3, h * 3
# enseigne emaillee du tailleur : meme texte et memes couleurs que le plan, eclats d'email rouilles
e = next(q for q in P['enseignes'] if q['immeuble'] == 'R1'); im, d, w, h = neuf(508, 126, rgb(e['fond'])); j = rgb(e['couleur']); d.rounded_rectangle([22, 22, w - 22, h - 22], 30, outline=(*j, 255), width=12); t = h * .5
while d.textlength(e['texte'], FO(t)) > w * .68: t -= 2
d.text((w * .54, h * .5), e['texte'], font=FO(t), fill=(*j, 255), anchor='mm')
x, y = w * .115, h * .5; [d.line([(x - 60 * s, y - 70), (x + 46 * s, y + 66)], fill=(*BL, 255), width=16) for s in (-1, 1)]; [d.ellipse([x + 46 * s - 34, y + 40, x + 46 * s + 34, y + 108], outline=(*BL, 255), width=14) for s in (-1, 1)]   # ciseaux
a = np.asarray(im, float).copy(); hh, ww = a.shape[:2]; n = bru(ww, hh, 5, 14) + bru(ww, hh, 22, 70) * .55 + bru(ww, hh, 60, 200) * .25; v, u = np.mgrid[0:hh, 0:ww]; bo = np.minimum(np.minimum(u, ww - u), np.minimum(v, hh - v)) / 60.; n = n + np.clip(1 - bo, 0, 1) * .35; ec = n > .47; tour = (n > .43) & ~ec; a[tour, :3] = (24, 22, 26); a[ec, :3] = np.array([126, 66, 34]) * (1 + bru(ww, hh, 80, 260)[ec][:, None]); pose('tailleur', Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA'), C + 2, 2 * C + 2, 508, 126, .14)
# tableaux : tous differents
def mer(d, w, h): [d.rectangle([0, i, w, i], fill=(*mel((236, 190, 130), (120, 170, 190), i / h), 255)) for i in range(h)]; d.rectangle([0, h * .58, w, h], fill=(44, 92, 116, 255)); [d.line([(0, h * (.62 + k * .06)), (w, h * (.6 + k * .065))], fill=(96, 144, 158, 255), width=6) for k in range(6)]; d.polygon([(w * .5, h * .15), (w * .5, h * .6), (w * .24, h * .6)], fill=(248, 238, 214, 255)); d.polygon([(w * .53, h * .24), (w * .53, h * .6), (w * .72, h * .6)], fill=(226, 206, 170, 255)); d.polygon([(w * .24, h * .62), (w * .76, h * .62), (w * .66, h * .74), (w * .32, h * .74)], fill=(120, 54, 36, 255))
def dame(d, w, h): d.rectangle([0, 0, w, h], fill=(74, 58, 44, 255)); d.ellipse([w * .2, h * .62, w * .8, h * 1.3], fill=(140, 40, 48, 255)); d.rectangle([w * .43, h * .5, w * .57, h * .72], fill=(214, 160, 124, 255)); d.ellipse([w * .3, h * .14, w * .7, h * .62], fill=(52, 34, 26, 255)); d.ellipse([w * .36, h * .22, w * .64, h * .6], fill=(226, 176, 140, 255)); d.arc([w * .43, h * .44, w * .57, h * .54], 20, 160, fill=(170, 70, 60, 255), width=6); [d.ellipse([w * x - 6, h * .37, w * x + 6, h * .4], fill=(40, 30, 26, 255)) for x in (.44, .56)]; d.ellipse([w * .28, h * .08, w * .72, h * .26], fill=(60, 96, 104, 255))
def pommes(d, w, h): d.rectangle([0, 0, w, h], fill=(96, 110, 92, 255)); d.rectangle([0, h * .62, w, h], fill=(176, 126, 76, 255)); d.ellipse([w * .16, h * .56, w * .84, h * .82], fill=(226, 218, 200, 255)); [d.ellipse([w * x - 58, h * y - 54, w * x + 58, h * y + 54], fill=(*c, 255)) for x, y, c in ((.34, .56, (196, 50, 40)), (.52, .52, (224, 164, 50)), (.68, .57, (170, 176, 60)), (.44, .4, (206, 70, 44)), (.6, .38, (226, 120, 40)))]
def monts(d, w, h): [d.rectangle([0, i, w, i], fill=(*mel((94, 146, 186), (238, 220, 190), i / h), 255)) for i in range(h)]; [d.polygon(p, fill=(*c, 255)) for p, c in (([(0, h * .7), (w * .34, h * .22), (w * .7, h * .7)], (120, 130, 150)), ([(w * .4, h * .72), (w * .74, h * .32), (w, h * .72)], (98, 112, 130)), ([(w * .26, h * .34), (w * .34, h * .22), (w * .43, h * .34), (w * .34, h * .3)], (250, 248, 240)), ([(0, h * .66), (w * .5, h * .6), (w, h * .72), (w, h), (0, h)], (104, 140, 76)), ([(w * .36, h), (w * .47, h * .66), (w * .53, h * .66), (w * .66, h)], (214, 186, 134)))]
def bouquet(d, w, h):
    d.rectangle([0, 0, w, h], fill=(48, 56, 66, 255)); d.polygon([(w * .36, h * .6), (w * .64, h * .6), (w * .58, h * .94), (w * .42, h * .94)], fill=(86, 142, 156, 255)); q = np.random.default_rng(3)
    for _ in range(26): x, y, r = w * q.normal(.5, .16), h * q.normal(.36, .11), q.uniform(18, 40); d.ellipse([x - r, y - r, x + r, y + r], fill=(*[(226, 94, 70), (240, 190, 80), (236, 226, 208), (200, 110, 150), (90, 130, 80)][int(q.random() * 5)], 255))
def photo(d, w, h): d.rectangle([0, 0, w, h], fill=(214, 196, 164, 255)); d.rectangle([w * .08, h * .08, w * .92, h * .92], fill=(150, 124, 92, 255)); [(d.ellipse([w * (x - s * .42), h * (y - s), w * (x + s * .42), h * (y - s * .3)], fill=(206, 178, 140, 255)), d.polygon([(w * (x - s * .5), h * .9), (w * (x - s * .36), h * (y - s * .2)), (w * (x + s * .36), h * (y - s * .2)), (w * (x + s * .5), h * .9)], fill=(*c, 255))) for x, y, s, c in ((.34, .54, .3, (60, 46, 36)), (.62, .58, .28, (190, 164, 128)), (.8, .74, .2, (90, 70, 52)))]
def oiseau(d, w, h): d.rectangle([0, 0, w, h], fill=(232, 220, 188, 255)); d.line([(0, h * .72), (w, h * .6)], fill=(110, 74, 46, 255), width=18); d.ellipse([w * .3, h * .34, w * .68, h * .68], fill=(60, 126, 160, 255)); d.ellipse([w * .54, h * .2, w * .78, h * .44], fill=(60, 126, 160, 255)); d.polygon([(w * .77, h * .3), (w * .9, h * .34), (w * .77, h * .37)], fill=(230, 160, 50, 255)); d.polygon([(w * .36, h * .5), (w * .08, h * .74), (w * .4, h * .66)], fill=(40, 86, 120, 255)); d.ellipse([w * .4, h * .46, w * .64, h * .68], fill=(228, 130, 70, 255)); d.ellipse([w * .67, h * .27, w * .71, h * .31], fill=(20, 20, 24, 255))
def carre(d, w, h): d.rectangle([0, 0, w, h], fill=(238, 230, 210, 255)); [d.rectangle([w * a, h * b, w * c, h * e_], fill=(*f, 255)) for a, b, c, e_, f in ((.08, .08, .5, .6, (204, 62, 44)), (.55, .08, .92, .3, (44, 84, 140)), (.55, .35, .92, .92, (236, 184, 60)), (.08, .66, .5, .92, (34, 34, 40)))]
for i, fa in enumerate((mer, dame, pommes, monts, bouquet, photo, oiseau, carre)):
    im, d, w, h = neuf(126, 126, (200, 190, 170)); fa(d, w, h); pose(f'tableau{i}', im, C + 2 + (i % 4) * 128, 2 * C + 130 + (0 if i < 4 else 128), 124, 124, .16)
# tissus : couvre-lit en carres cousus, tapis, tissu du tailleur
im, d, w, h = neuf(252, 252, (190, 90, 80)); q = np.random.default_rng(8); PC = [(198, 84, 74), (232, 190, 104), (92, 142, 150), (236, 222, 196), (150, 92, 120), (112, 142, 92)]
for i in range(6):
    for j_ in range(6): c = PC[int(q.random() * 6)]; x, y = i * w / 6, j_ * h / 6; d.rectangle([x, y, x + w / 6, y + h / 6], fill=(*c, 255)); d.polygon([(x + w / 12, y + 14), (x + w / 6 - 14, y + h / 12), (x + w / 12, y + h / 6 - 14), (x + 14, y + h / 12)], fill=(*mel(c, BL, .4), 255)); d.rectangle([x, y, x + w / 6, y + h / 6], outline=(*mel(c, NO, .5), 255), width=4)
pose('couvrelit', im, 2, 3 * C + 2, 252, 124, .16)
e_ = R.bit_generator.state; im, d, w, h = neuf(252, 380, (150, 46, 44)); [d.rectangle([k * 26, k * 26, w - k * 26, h - k * 26], fill=(*c, 255)) for k, c in enumerate(((206, 168, 110), (60, 60, 84), (206, 168, 110), (150, 46, 44)))]
for y, c in ((.26, (60, 70, 96)), (.5, (214, 170, 96)), (.74, (60, 70, 96))): [d.polygon([(w * .5, h * (y - .1 * e)), (w * (.5 + .27 * e), h * y), (w * .5, h * (y + .1 * e)), (w * (.5 - .27 * e), h * y)], fill=(*f_, 255)) for e, f_ in ((1.12, mel(c, NO, .45)), (1, c), (.5, mel(c, (206, 168, 110), .55)))]
a = np.asarray(im, float).copy(); hh, ww = a.shape[:2]; v, u = np.mgrid[0:hh, 0:ww]; a[..., :3] *= (1 + .07 * np.sin(v * 2.1) * np.sin(u * 2.1) + .05 * bru(ww, hh, 90, 120))[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')   # points noues, bords nets : 230 points par metre
pose('tapis', im, 3 * C + 2, 2 * C + 130, 252, 380, .14); R.bit_generator.state = e_; bru(252, 124, 5, 4); bru(252, 124, 20, 42)   # la suite des tirages ne bouge pas
# affiches de la rue, collees au mur
def cirque(d, w, h): [d.pieslice([-w, -h * .6, w * 2, h * 1.6], a, a + 12, fill=(222, 60, 44, 255)) for a in range(0, 360, 24)]; d.ellipse([w * .2, h * .3, w * .8, h * .72], fill=(255, 236, 190, 255)); d.polygon([(w * .28, h * .66), (w * .5, h * .36), (w * .72, h * .66)], fill=(40, 90, 130, 255)); d.text((w / 2, h * .16), 'CIRQUE', font=FO(h * .15), fill=(40, 30, 40, 255), anchor='mm'); d.text((w / 2, h * .85), 'PALMA', font=FO(h * .14), fill=(40, 30, 40, 255), anchor='mm')
im, d, w, h = neuf(124, 124, (246, 206, 110)); cirque(d, w, h); a = np.asarray(im, float).copy(); hh, ww = a.shape[:2]; v, u = np.mgrid[0:hh, 0:ww] / hh; D_ = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * 6 + bru(ww, hh, 9, 7) * .5 + bru(ww, hh, 40, 40) * .3 + .02; D_ = np.minimum(D_, (np.hypot(u - 1.05, v - 1.05) - .55 + bru(ww, hh, 9, 9) * .3) * 4); a[..., :3] = np.where((D_ < .3)[..., None], (222, 214, 196), a[..., :3]); a[..., 3] = np.where(D_ > .08, 255, 0); pose('cirque', Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA'), 3 * C + 2, 2 * C + 2, 124, 124, .2)
# impacts d'eclats dans l'enduit : trou sombre, bord clair, brique au fond
for i in range(4):
    s = 180; v, u = np.mgrid[0:s, 0:s] / s * 2 - 1; r = np.hypot(u, v); a_ = np.arctan2(v, u); q = np.random.default_rng(60 + i); b1 = .5 + sum(q.uniform(.04, .1) * np.sin(a_ * k + q.uniform(0, 6)) for k in (2, 3, 5, 8, 13)); b2 = b1 * .6; c = np.zeros((s, s, 4)); c[..., :3] = np.where((r < b2)[..., None], np.array([124, 66, 44]) * (.55 + .5 * v[..., None] + .3 * bru(s, s, 20, 20)[..., None]), np.array([206, 186, 160]) * (.9 - .25 * v[..., None])); c[..., 3] = (r < b1) * 255; f = 60; pose(f'impact{i}', Image.fromarray(c.clip(0, 255).astype(np.uint8), 'RGBA'), 3 * C + 130 + (i % 2) * 62, 2 * C + 2 + i // 2 * 62, f, f, .1)
im = Image.fromarray(at.clip(0, 255).astype(np.uint8), 'RGBA'); im.save(f'{O}/ruines_c.png'); json.dump(zones, open(f'{O}/ruines.json', 'w')); im.convert('RGB').save(f'{O}/../r.png'); print(zones.keys())
