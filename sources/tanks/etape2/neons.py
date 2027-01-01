"""Dessine l'image des immeubles N2 a N11 : enseignes, ecrans de jeu, affiches de film, casiers, grillages, linge, cartes de menus. python neons.py <dossier mat>   Ecrit neons_c.png et neons.json
Tout est dessine ici, noms inventes, rien de telecharge. Transparence : pour les enseignes et les ecrans (famille caissonb), combien chaque point eclaire ; pour le reste (famille vignette), le decoupage."""
import sys, os, math, json, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
O = sys.argv[1]; W = 1024; K = 3; R = np.random.default_rng(29); at = np.full((W, W, 4), 110.); at[..., 3] = 0; zones = {}; P = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../maquette/plan.json'))
FO = lambda t, b='DejaVuSans-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{b}.ttf', max(6, int(t))); rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); mel = lambda a, b, u: tuple(int(p + (q - p) * u) for p, q in zip(a, b)); LISTE = []
def bru(w, h, a, b): return np.asarray(Image.fromarray((R.random((a, b)) * 255).astype(np.uint8)).resize((w, h), 3), float) / 255 - .5
def garde(n, im, w, h, sale=.1, plein=False): LISTE.append((n, im.convert('RGBA'), w, h, sale, plein))
def pose(n, im, x, y, w, h, sale, plein):   # couleur etendue sous le vide : pas de lisere
    a = np.asarray(im.resize((w, h), Image.LANCZOS), float).copy(); a[..., :3] *= (1 + sale * (bru(w, h, 5, 4) * 1.1 + bru(w, h, max(4, h // 5), max(4, w // 5)) * .9))[..., None]
    if not plein: m = a[..., 3:] / 255; f = np.asarray(Image.fromarray((a[..., :3] * m).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), float); g = np.asarray(Image.fromarray((m[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), float)[..., None] / 255; moy = (a[..., :3] * m).sum((0, 1)) / max(m.sum(), 1); a[..., :3] = np.where(m > .6, a[..., :3], np.where(g > .02, f / np.maximum(g, .02), moy))
    at[y:y + h, x:x + w] = a.clip(0, 255); zones[n] = [(x + 1) / W, (y + h - 1) / W, (x + w - 1) / W, (y + 1) / W]
def neuf(w, h, c=None): im = Image.new('RGBA', (w * K, h * K), (*c, 255) if c else (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def texte(d, xy, s, t, c, larg=None, b='DejaVuSans-Bold', anchor='mm', **o):
    while larg and d.textlength(s, FO(t, b)) > larg and t > 8: t -= 1
    d.text(xy, s, font=FO(t, b), fill=(*c, 255), anchor=anchor, **o)
# ---------------------------------------------------------------- enseignes : meme dessin que N1 (affiches.py), lettres et cadre allumes, place de chaque lettre notee pour les tubes
def enseigne(e):
    dr = e['type'] == 'drapeau'; l_ = FORMAT.get(e['texte'], (e['l'], e['h'])); pm = 55 if dr else 62; w, h = round(l_[0] * pm), round(l_[1] * pm); f, c = rgb(e['fond']), rgb(e['couleur']); im, d = neuf(w, h, f); som = sum(f) > sum(c)   # som : fond clair, lettres sombres : c'est le fond qui eclaire
    [d.rectangle([0, i, w * K, i], fill=(*(mel(mel(f, c, .2), f, abs(i / h / K * 2 - 1) ** 1.5) if dr else mel(mel(f, (255, 255, 255), .12), f, i / h / K)), 255)) for i in range(h * K)]; L = []
    for i in range(1, (round(l_[1] / 1.4) if dr else round(l_[0] / 1.2))): u = (i * h * K // round(l_[1] / 1.4)) if dr else i * w * K // round(l_[0] / 1.2); d.line([0, u, w * K, u] if dr else [u, 0, u, h * K], fill=(*mel(f, (0, 0, 0), .4), 255), width=3)
    if dr: s = e['texte']; t = min(w * .74, (h - 4 * w * .08) / len(s) / .98) * K; haut = len(s) * t * .98; y0 = (h * K - haut) / 2; L = [(w * K / 2, y0 + (i + .5) * t * .98, q, t) for i, q in enumerate(s) if q != ' ']
    else: L = [(w * K / 2, h * K * .5, e['texte'], h * K * .62)]
    la = w * K * (.8 if not dr else .9); G = []; li = []
    for X_, Y_, q, t in L:
        while d.textlength(q, FO(t)) > la: t -= 1
        G.append((X_, Y_, q, t)); o = FO(t); x0 = X_ - d.textlength(q, o) / 2; ca = d.textbbox((0, 0), 'E', font=o, anchor='lm'); dy = d.textbbox((X_, Y_), q, font=o, anchor='mm')[1] - d.textbbox((x0, Y_), q, font=o, anchor='lm')[1]
        for i, s in enumerate(q):
            if s != ' ': bb = d.textbbox((x0 + d.textlength(q[:i], o), Y_), s, font=o, anchor='lm'); li.append([s, round((bb[0] + bb[2]) / 2 / w / K, 5), round((bb[2] - bb[0]) / 2 / w / K, 5), round(1 - (Y_ + dy + ca[3]) / h / K, 5), round(1 - (Y_ + dy + ca[1]) / h / K, 5), round(t * .2 / w / K, 5), round(t * .2 / h / K, 5)])
    zones['lettres_' + e['texte']] = li; ma = Image.new('L', im.size, 0); g = ImageDraw.Draw(ma); [g.text((X_, Y_), q, font=FO(t), fill=255, anchor='mm') for X_, Y_, q, t in G]; e_ = .07 / l_[0] * w * K; g.rounded_rectangle([e_ * .62, e_ * .62, w * K - e_ * .62, h * K - e_ * .62], e_ * 1.3, outline=255, width=int(e_ * .62))
    fl = lambda r: np.asarray(ma.filter(ImageFilter.GaussianBlur(r)), float)[..., None] / 255; m_ = np.asarray(ma, float)[..., None] / 255; T_ = G[0][3]; a = np.asarray(im, float)[..., :3]
    if som: a = a + (np.array(c) - a) * m_; al = np.maximum((1 - m_) * .72, .05)
    else: coeur = np.clip((fl(T_ * .035) - .55) / .4, 0, 1) * m_; halo = np.clip(fl(T_ * .07) * .75 + fl(T_ * .22) * .9, 0, 1); cc = np.array(c, float); a = a + (cc - a) * halo * .8; a = a + (cc + (255 - cc) * (.12 + .7 * coeur) - a) * m_; al = np.maximum(m_, .1 + .42 * halo)
    garde('ens_' + e['texte'], Image.fromarray(np.dstack([a, al[..., 0] * 255]).clip(0, 255).astype(np.uint8), 'RGBA'), w, h, .05, True)
FORMAT = {'ORBITO': (1.1, 6.4), 'CAPSULE 24H': (4.8, .66), 'VIDÉO CLUB': (4.6, .66), 'MODULO': (1.15, 7.)}   # enseignes reduites : dans la maquette elles passent a travers les capsules
for e in P['enseignes']:
    if e['immeuble'] in [f'N{i}' for i in range(2, 12)]: enseigne(e)
def lumineux(n, w, h, fond, fab, al=.55): im, d = neuf(w, h, fond); fab(d, w * K, h * K); a = np.asarray(im).copy(); a[..., 3] = np.clip(a[..., :3].max(2) * al, 12, 250).astype(np.uint8); garde(n, Image.fromarray(a), w, h, .03, True)
def feuille(n, w, h, fond, fab, sale=.18): im, d = neuf(w, h, fond); fab(d, w * K, h * K); garde(n, im, w, h, sale)
bl, no = (250, 246, 236), (18, 16, 30)
# ecrans de jeu
def j_vaisseau(d, w, h): [d.point((R.integers(w), R.integers(h)), fill=(200, 200, 255, 255)) for _ in range(160)]; [d.rectangle([w * (.14 + i * .13), h * (.16 + j * .13), w * (.21 + i * .13), h * (.22 + j * .13)], fill=(*[(255, 80, 160), (80, 240, 220), (255, 220, 60)][j], 255)) for i in range(6) for j in range(3)]; d.polygon([(w * .5, h * .78), (w * .43, h * .9), (w * .57, h * .9)], fill=(120, 255, 120, 255)); d.line([w * .5, h * .74, w * .5, h * .6], fill=(255, 255, 255, 255), width=6)
def j_route(d, w, h): d.rectangle([0, 0, w, h * .45], fill=(255, 120, 90, 255)); d.ellipse([w * .36, h * .2, w * .64, h * .62], fill=(255, 226, 90, 255)); d.rectangle([0, h * .45, w, h], fill=(40, 120, 90, 255)); d.polygon([(w * .46, h * .45), (w * .54, h * .45), (w * 1.02, h), (w * -.02, h)], fill=(60, 60, 80, 255)); [d.polygon([(w * .5 - a * 6, h * (.45 + a * .5)), (w * .5 + a * 6, h * (.45 + a * .5)), (w * .5 + a * 9, h * (.5 + a * .5)), (w * .5 - a * 9, h * (.5 + a * .5))], fill=(255, 255, 255, 255)) for a in (.15, .4, .8)]; d.rounded_rectangle([w * .4, h * .74, w * .6, h * .9], 12, fill=(230, 40, 60, 255))
def j_laby(d, w, h): [d.rounded_rectangle([w * x0, h * y0, w * x1, h * y1], 10, outline=(70, 90, 255, 255), width=8) for x0, y0, x1, y1 in ((.05, .06, .95, .94), (.16, .2, .42, .44), (.58, .2, .84, .44), (.16, .58, .42, .8), (.58, .58, .84, .8))]; [d.ellipse([w * x - 6, h * .51 - 6, w * x + 6, h * .51 + 6], fill=(255, 226, 180, 255)) for x in np.linspace(.12, .9, 9)]; d.rounded_rectangle([w * .45, h * .43, w * .55, h * .59], 8, fill=(110, 255, 140, 255)); [d.rectangle([w * x - 5, h * .47, w * x + 5, h * .52], fill=(*no, 255)) for x in (.48, .52)]
def j_duel(d, w, h): d.rectangle([0, 0, w, h], fill=(110, 40, 150, 255)); d.rectangle([0, h * .74, w, h], fill=(70, 30, 60, 255)); [d.rectangle([w * a, h * .07, w * b, h * .14], fill=(*c, 255)) for a, b, c in ((.06, .44, (255, 220, 60)), (.56, .84, (255, 220, 60)), (.84, .94, (200, 30, 40)))]; [(d.ellipse([w * x - 22, h * .36, w * x + 22, h * .48], fill=(255, 210, 170, 255)), d.rectangle([w * x - 30, h * .47, w * x + 30, h * .7], fill=(*c, 255)), d.rectangle([w * x - 26, h * .7, w * x - 4, h * .88], fill=no), d.rectangle([w * x + 4, h * .7, w * x + 26, h * .88], fill=no), d.line([w * x, h * .54, w * (x + s * .15), h * .5], fill=(255, 210, 170, 255), width=16)) for x, s, c in ((.3, 1, (40, 120, 255)), (.7, -1, (240, 60, 60)))]
for i, (f, b) in enumerate(((j_vaisseau, (8, 8, 30)), (j_route, (0, 0, 0)), (j_laby, (6, 6, 24)), (j_duel, (0, 0, 0)))): lumineux(f'jeu{i}', 88, 72, b, f, .8)
for i, (t, f, c) in enumerate((('ORBITRON', '#2a1060', '#5cf0ff'), ('TURBO SUD', '#c01c50', '#ffe14a'), ('GOLEM 9', '#0c4038', '#8cff6a'))): lumineux(f'fronton{i}', 120, 34, rgb(f), lambda d, w, h: (d.rectangle([6, 6, w - 7, h - 7], outline=(*rgb(c), 255), width=6), texte(d, (w / 2, h * .52), t, h * .62, rgb(c), w * .88)), .8)
# mur de casiers, lu en entier (5 colonnes sur 4 rangs)
def casiers(d, w, h):
    for i in range(5):
        for j in range(4):
            x, y, a, b = w * i / 5, h * j / 4, w / 5, h / 4; c = [(70, 190, 190), (60, 170, 176), (236, 120, 178), (226, 236, 232)][[0, 1, 0, 1, 2, 0, 1, 3, 0, 1, 1, 0, 2, 0, 1, 0, 3, 1, 0, 0][i * 4 + j]]; d.rectangle([x, y, x + a, y + b], fill=(16, 40, 46, 255)); d.rounded_rectangle([x + 5, y + 5, x + a - 5, y + b - 5], 9, fill=(*c, 255)); d.rounded_rectangle([x + 10, y + 10, x + a - 10, y + b - 10], 7, outline=(*mel(c, (255, 255, 255), .35), 255), width=3); texte(d, (x + a * .3, y + b * .26), str(i * 4 + j + 11), b * .22, no); d.rectangle([x + a * .6, y + b * .18, x + a * .86, y + b * .32], fill=(20, 30, 30, 255)); d.rectangle([x + a * .64, y + b * .21, x + a * .82, y + b * .29], fill=((90, 255, 120, 255) if (i * 7 + j * 3) % 4 else (255, 70, 60, 255))); [d.line([x + a * .2, y + b * v, x + a * .8, y + b * v], fill=(*mel(c, (0, 0, 0), .45), 255), width=4) for v in (.78, .84, .9)]; d.rounded_rectangle([x + a * .7, y + b * .45, x + a * .8, y + b * .68], 4, fill=(230, 230, 236, 255))
lumineux('casiers', 190, 168, (16, 40, 46), casiers, .3)
lumineux('borne', 64, 60, (14, 30, 60), lambda d, w, h: (texte(d, (w / 2, h * .2), 'CASIERS', h * .17, (120, 255, 240), w * .9), texte(d, (w / 2, h * .42), 'libres : 7', h * .14, bl, w * .8), [d.rounded_rectangle([w * (.14 + i * .25), h * (.56 + j * .2), w * (.34 + i * .25), h * (.71 + j * .2)], 6, fill=(*[(255, 95, 176), (34, 230, 212)][(i + j) % 2], 255)) for i in range(3) for j in range(2)]), .7)
# affiches de film du video club, puis carte du karaoke, du bar, de la soupe, du glacier, du theatre, des epices
def film(t, c0, c1, m):
    def f(d, w, h):
        [d.rectangle([0, i, w, i], fill=(*mel(c0, c1, i / h), 255)) for i in range(h)]
        if m == 0: [d.polygon([(w * x, h * .78), (w * (x + .03), h * y), (w * (x + .13), h * y), (w * (x + .16), h * .78)], fill=(*no, 255)) for x, y in ((0, .5), (.17, .36), (.35, .56), (.5, .3), (.68, .46), (.84, .4))]; d.ellipse([w * .55, h * .1, w * .9, h * .33], fill=(255, 236, 170, 255))
        if m == 1: d.ellipse([w * .2, h * .2, w * .8, h * .66], fill=(40, 170, 120, 255)); [d.ellipse([w * x - 16, h * .32, w * x + 16, h * .42], fill=(255, 255, 255, 255)) for x in (.36, .64)]; [d.ellipse([w * x - 7, h * .35, w * x + 7, h * .4], fill=(*no, 255)) for x in (.36, .64)]; [d.polygon([(w * (.3 + i * .1), h * .5), (w * (.35 + i * .1), h * .57), (w * (.4 + i * .1), h * .5)], fill=(255, 255, 255, 255)) for i in range(4)]
        if m == 2: [d.polygon([(w * .5, h * .45), (w * (.5 + math.cos(a) * .9), h * (.45 + math.sin(a) * .7)), (w * (.5 + math.cos(a + .22) * .9), h * (.45 + math.sin(a + .22) * .7))], fill=(255, 226, 80, 255)) for a in np.arange(0, 6.28, .449)]; d.rounded_rectangle([w * .22, h * .38, w * .78, h * .56], 14, fill=(214, 30, 60, 255)); [d.ellipse([w * x - 17, h * .52, w * x + 17, h * .61], fill=(*no, 255)) for x in (.34, .66)]
        if m == 3: d.ellipse([w * .3, h * .14, w * .7, h * .42], fill=(250, 214, 180, 255)); d.pieslice([w * .24, h * .1, w * .76, h * .44], 170, 370, fill=(60, 20, 30, 255)); d.polygon([(w * .14, h * .76), (w * .36, h * .42), (w * .64, h * .42), (w * .86, h * .76)], fill=(200, 30, 90, 255))
        d.rectangle([0, h * .77, w, h], fill=(*no, 255)); texte(d, (w / 2, h * .86), t, h * .12, c1 if sum(c1) > 300 else bl, w * .88); texte(d, (w / 2, h * .95), 'en location', h * .05, bl, w * .6)
    return f
for i, a in enumerate((('NUIT SUR LE PORT', (40, 30, 90), (255, 130, 110), 0), ('LE MONSTRE DU LAC', (16, 50, 70), (150, 230, 190), 1), ('DERNIER VIRAGE', (20, 110, 170), (250, 240, 200), 2), ('ADIEU ROSALIE', (250, 200, 140), (255, 120, 150), 3))): feuille(f'film{i}', 72, 102, bl, film(*a))
def carte(titre, c, lignes, fond=(250, 244, 226)):
    def f(d, w, h):
        d.rectangle([0, 0, w, h * .2], fill=(*c, 255)); texte(d, (w / 2, h * .1), titre, h * .13, bl, w * .88)
        for i, (a, b) in enumerate(lignes): y = h * (.3 + i * .66 / len(lignes)); texte(d, (w * .08, y), a, h * .5 / len(lignes), (50, 30, 30), w * .5, anchor='lm'); texte(d, (w * .93, y), b, h * .5 / len(lignes), c, w * .3, anchor='rm')
    return fond, f
for n, a in dict(carte_soupe=carte('SOUPES', (200, 40, 50), [('miso', '5,00'), ('oignon', '4,50'), ('nouilles', '6,50'), ('piment', '6,00'), ('du jour', '5,50')]), carte_glace=carte('GLACES', (255, 95, 168), [('fraise', '2,50'), ('citron', '2,50'), ('melon', '3,00'), ('vanille', '2,50')]), carte_bar=carte('CE SOIR', (80, 30, 120), [('limonade', '3'), ('sirop', '2'), ('sans alcool', '4'), ('chanson', '1')]), carte_club=carte('CLUB', (110, 40, 190), [('lundi', 'jazz'), ('jeudi', 'rock'), ('samedi', 'bal')], (236, 226, 250)), carte_epice=carte('AU POIDS', (190, 80, 20), [('safran', '9,00'), ('curcuma', '2,00'), ('paprika', '2,50'), ('cumin', '3,00')])).items(): feuille(n, 78, 100, *a)
def masque_th(d, w, h): d.rectangle([8, 8, w - 9, h - 9], outline=(255, 210, 90, 255), width=8); d.ellipse([w * .26, h * .16, w * .74, h * .6], fill=(255, 246, 232, 255)); [d.arc([w * (.5 + s * .12) - 20, h * .32, w * (.5 + s * .12) + 20, h * .4], 180, 360, fill=(*no, 255), width=9) for s in (-1, 1)]; d.chord([w * .42, h * .44, w * .58, h * .54], 0, 180, fill=(200, 20, 40, 255)); texte(d, (w / 2, h * .74), 'LES DEUX LUNES', h * .1, (255, 210, 90), w * .84); texte(d, (w / 2, h * .87), 'tous les soirs 20 h', h * .06, bl, w * .8)
feuille('affiche_theatre', 84, 112, (130, 16, 30), masque_th)
def micro(d, w, h): [d.pieslice([-w * .3, h * .1, w * 1.3, h * 1.1], a, a + 12, fill=(255, 90, 170, 255)) for a in range(0, 360, 24)]; d.ellipse([w * .34, h * .2, w * .66, h * .44], fill=(214, 214, 226, 255), outline=no, width=6); d.polygon([(w * .4, h * .42), (w * .6, h * .42), (w * .55, h * .76), (w * .45, h * .76)], fill=(*no, 255)); texte(d, (w / 2, h * .1), 'CHANTEZ', h * .13, (255, 240, 90), w * .9, stroke_width=6, stroke_fill=(*no, 255)); texte(d, (w / 2, h * .88), '12 SALONS', h * .11, bl, w * .84, stroke_width=6, stroke_fill=(*no, 255))
feuille('affiche_micro', 84, 112, (110, 20, 110), micro)
# rideaux de toile des echoppes, avec fentes
def noren(t, c):
    def f(d, w, h): [(d.rectangle([w * i / 4 + 4, 0, w * (i + 1) / 4 - 5, h * (.97 - .03 * (i % 2))], fill=(*mel(c, (0, 0, 0), .06 * (i % 2)), 255))) for i in range(4)]; L = t; n = len(L); [texte(d, (w * (i + .5) / n, h * .5), q, h * .5, bl, w / n * .8) for i, q in enumerate(L)]; d.rectangle([0, 0, w, h * .07], fill=(*mel(c, (0, 0, 0), .3), 255))
    return f
feuille('noren0', 150, 84, None, noren('BOLS', (196, 34, 48)), .12); feuille('noren1', 150, 84, None, noren('MISO', (24, 60, 130)), .12)
# grande horloge, grille de cage, claustra, medaillon, linge
def horloge(d, w, h):
    c, r = w / 2, w / 2 - 6; d.ellipse([c - r, c - r, c + r, c + r], fill=(255, 250, 236, 255)); d.ellipse([c - r, c - r, c + r, c + r], outline=(40, 30, 40, 255), width=14)
    for i in range(12): a = i * .5236; d.line([(c + math.sin(a) * r * .78, c - math.cos(a) * r * .78), (c + math.sin(a) * r * .92, c - math.cos(a) * r * .92)], fill=(*no, 255), width=16 if i % 3 == 0 else 8)
    for a, l, e, q in ((5.43, .5, 20, no), (.52, .74, 13, no), (3.3, .8, 5, (226, 60, 40))): d.line([(c - math.sin(a) * r * .12, c + math.cos(a) * r * .12), (c + math.sin(a) * r * l, c - math.cos(a) * r * l)], fill=(*q, 255), width=e)
    d.ellipse([c - 16, c - 16, c + 16, c + 16], fill=(226, 60, 40, 255))
im, d = neuf(128, 128); horloge(d, 384, 384); m = np.asarray(im).copy(); m[..., 3] = np.where(m[..., 3] > 128, 150, 12); garde('horloge', Image.fromarray(m), 128, 128, .03, True)
def grillage(d, w, h): n = 8; [d.line([(w * (i - n) / n, h * (0 if s > 0 else 1)), (w * i / n, h * (1 if s > 0 else 0))], fill=(255, 255, 255, 255), width=int(K * 2.3)) for i in range(0, 2 * n + 1) for s in (-1, 1)]
feuille('grillage', 96, 96, None, grillage, .05)
def claustra(d, w, h):
    e = int(w * .03)
    for i in range(7): u = e / 2 + (w - e) * i / 6; d.line([u, 0, u, h], fill=(255, 255, 255, 255), width=e); d.line([0, u, w, u], fill=(255, 255, 255, 255), width=e)
    c = w / 2; d.polygon([(c, h * .16), (w * .84, c), (c, h * .84), (w * .16, c)], fill=(0, 0, 0, 0)); d.line([(c, h * .16), (w * .84, c), (c, h * .84), (w * .16, c), (c, h * .16)], fill=(255, 255, 255, 255), width=int(e * 1.5)); d.ellipse([w * .36, h * .36, w * .64, h * .64], outline=(255, 255, 255, 255), width=int(e * 1.4)); [d.line([(c + math.cos(a) * w * .14, c + math.sin(a) * h * .14), (c + math.cos(a) * w * .33, c + math.sin(a) * h * .33)], fill=(255, 255, 255, 255), width=e) for a in (0, 1.5708, 3.1416, 4.7124)]
feuille('claustra', 112, 112, None, claustra, .1)
def medaillon(d, w, h):
    c = w / 2; q = lambda r, **o: d.ellipse([c - r * c, c - r * c, c + r * c, c + r * c], **o); q(.98, fill=(226, 170, 60, 255)); q(.86, fill=(120, 78, 20, 255)); q(.8, fill=(206, 148, 46, 255))
    for i in range(12): a = i * .5236; d.ellipse([c + math.cos(a) * c * .58 - 17, c + math.sin(a) * c * .58 - 17, c + math.cos(a) * c * .58 + 17, c + math.sin(a) * c * .58 + 17], fill=(250, 208, 104, 255), outline=(110, 70, 18, 255), width=4)
    q(.36, fill=(250, 208, 104, 255), outline=(110, 70, 18, 255), width=6); [d.line([(c - c * .2, c + y * c), (c + c * .2, c + y * c)], fill=(120, 76, 20, 255), width=9) for y in (-.14, 0, .14)]; d.line([(c, c - c * .22), (c, c + c * .22)], fill=(120, 76, 20, 255), width=9)
feuille('medaillon', 88, 88, None, medaillon, .1)
def vet(k, c):
    def f(d, w, h):
        q = (*c, 255); o = (*mel(c, (0, 0, 0), .25), 255)
        if k == 0: d.polygon([(w * .3, 0), (w * .7, 0), (w, h * .22), (w * .86, h * .38), (w * .76, h * .3), (w * .76, h * .98), (w * .24, h * .98), (w * .24, h * .3), (w * .14, h * .38), (0, h * .22)], fill=q); d.pieslice([w * .38, -h * .08, w * .62, h * .1], 0, 180, fill=o); d.ellipse([w * .36, h * .36, w * .64, h * .6], fill=(255, 255, 255, 255))
        if k == 1: d.polygon([(w * .16, 0), (w * .84, 0), (w * .94, h), (w * .6, h), (w * .5, h * .3), (w * .4, h), (w * .06, h)], fill=q); d.line([w * .5, 0, w * .5, h * .3], fill=o, width=5)
        if k == 2: d.rectangle([w * .04, 0, w * .96, h * .99], fill=q); [d.rectangle([w * .04, h * v, w * .96, h * (v + .06)], fill=(255, 255, 255, 255)) for v in (.14, .74, .86)]
        if k == 3: d.polygon([(w * .34, 0), (w * .66, 0), (w * .72, h * .36), (w, h * .96), (w * .5, h), (0, h * .96), (w * .28, h * .36)], fill=q); [d.ellipse([w * x - 7, h * y - 7, w * x + 7, h * y + 7], fill=(255, 255, 255, 255)) for x, y in R.uniform((.25, .45), (.75, .95), (12, 2))]
        if k == 4: [d.polygon([(w * x, 0), (w * (x + .2), 0), (w * (x + .2), h * .6), (w * (x + .32), h * .78), (w * (x + .2), h * .92), (w * x, h * .7)], fill=q) for x in (.04, .52)]
    return f
for k, c in enumerate(((232, 74, 110), (60, 90, 160), (90, 200, 210), (255, 196, 70), (240, 236, 226))): feuille(f'linge{k}', 52, 68, None, vet(k, c), .1)
# etageres : cassettes video, jeux en boite, disques
def etagere(pal, pas, t):
    def f(d, w, h):
        for j in range(3):
            x = 4; y0, y1 = h * j / 3, h * (j + 1) / 3
            while x < w - pas * 1.4:
                e = int(pas * R.uniform(.8, 1.3)); c = pal[R.integers(len(pal))]; a = y0 + h * .05 + h * .04 * R.random(); d.rectangle([x, a, min(x + e - 2, w - 4), y1 - h * .035], fill=(*c, 255)); d.rectangle([x + e * .2, a + h * .03, min(x + e * .8, w - 4), a + h * (.13 if t else .07)], fill=(*pal[R.integers(len(pal))], 255)); x += e
            d.rectangle([0, y1 - h * .035, w, y1], fill=(90, 70, 80, 255))
    return f
PA = [(230, 60, 80), (250, 200, 60), (60, 160, 220), (240, 240, 232), (110, 60, 170), (40, 180, 140), (30, 30, 46), (255, 130, 60)]
for n, pas, t in (('cassettes', 22, 0), ('jeux', 62, 1), ('disques', 84, 1)): feuille(n, 150, 110, (34, 26, 40), etagere(PA, pas, t), .06)
lumineux('bar', 150, 100, (40, 16, 60), lambda d, w, h: ([(d.rectangle([0, h * y, w, h * (y + .03)], fill=(250, 190, 120, 255)), [d.rounded_rectangle([w * (i + .3) / 14, h * (y - R.uniform(.16, .26)), w * (i + .75) / 14, h * y], 5, fill=(*PA[R.integers(8)], 255)) for i in range(14)]) for y in (.32, .64, .96)]), .35)
garde('uni', Image.new('RGBA', (48, 48), (255, 255, 255, 150)), 16, 16, 0, True)
# range du plus haut au plus bas, chacun a la place la plus haute ou il tient (bord note colonne par colonne)
bo = np.zeros(W + 1, int)
for n, im, w, h, s, pl in sorted(LISTE, key=lambda q: -max(q[2], q[3])):
    c = [(int(bo[x:x + w + 2].max()), x) for x in range(0, W - w + 1, 2)]; y, x = min(c); assert y + h <= W, f'image pleine : {n}'
    pose(n, im, x, y, w, h, s, pl); bo[x:x + w + 2] = y + h + 2
print('image des neons, remplie jusqu a', bo.max(), 'sur', W, ';', len(LISTE), 'dessins'); Image.fromarray(at.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{O}/neons_c.png'); json.dump(zones, open(f'{O}/neons.json', 'w'))
