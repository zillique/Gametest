"""Dessine l'image de la rue des neons : enseignes, affiches dechirees, emballages, rayon du fond, grille de climatiseur. python affiches.py <dossier mat>
Tout est dessine ici, noms inventes, rien de telecharge."""
import sys, os, math, json, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
O = sys.argv[1]; W = 1024; K = 3; R = np.random.default_rng(12); at = np.full((W, W, 4), 110.); at[..., 3] = 0; zones = {}; P = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../maquette/plan.json'))
FO = lambda t, b='DejaVuSans-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{b}.ttf', max(6, int(t)))
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); mel = lambda a, b, u: tuple(int(p + (q - p) * u) for p, q in zip(a, b))
def bru(w, h, a, b): return np.asarray(Image.fromarray((R.random((a, b)) * 255).astype(np.uint8)).resize((w, h), 3), float) / 255 - .5
def pose(n, im, x, y, w, h, sale=.12, coins=False):
    a = np.asarray(im.convert('RGBA').resize((w, h), Image.LANCZOS), float).copy(); s = 1 + sale * (bru(w, h, 5, 4) * 1.1 + bru(w, h, max(4, h // 5), max(4, w // 5)) * .9 + bru(w, h, 3, max(4, w // 3)) * .8); a[..., :3] *= s[..., None]
    m = a[..., 3:] / 255; f = np.asarray(Image.fromarray((a[..., :3] * m).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), float); g = np.asarray(Image.fromarray((m[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), float)[..., None] / 255; a[..., :3] = np.where((m > .6) | coins, a[..., :3], np.where(g > .02, f / np.maximum(g, .02), a[..., :3]))
    at[y:y + h, x:x + w] = a.clip(0, 255); zones[n] = [(x + 1) / W, (y + h - 1) / W, (x + w - 1) / W, (y + 1) / W]
def neuf(w, h, c): im = Image.new('RGBA', (w * K, h * K), (*c, 255)); return im, ImageDraw.Draw(im)
def texte(d, xy, s, t, c, larg=None, b='DejaVuSans-Bold', anchor='mm', **o):
    while larg and d.textlength(s, FO(t, b)) > larg and t > 8: t -= 1
    d.text(xy, s, font=FO(t, b), fill=(*c, 255), anchor=anchor, **o)
# ---------------------------------------------------------------- caissons lumineux : plaque de plastique, lettres pleines, jointures, vis
ES = [e for e in P['enseignes'] if e['immeuble'] == 'N1']; PLACE = {'bandeau': (0, 0, 1000, 116), 'MIKADA': (0, 120, 160, 566), 'BOLS': (164, 120, 160, 421)}
for e in ES:
    dr = e['type'] == 'drapeau'; x, y, w, h = PLACE[e['texte'] if dr else 'bandeau']; f, c = rgb(e['fond']), rgb(e['couleur']); im, d = neuf(w, h, f)
    if not dr: f2 = mel(f, (255, 255, 255), .14); [d.rectangle([0, i, w * K, i], fill=(*mel(f2, f, i / h / K), 255)) for i in range(h * K)]
    else: [d.rectangle([0, i, w * K, i], fill=(*mel(mel(f, c, .22), f, abs(i / h / K * 2 - 1) ** 1.5), 255)) for i in range(h * K)]
    n = 5 if not dr else 0
    for i in range(1, n): X_ = i * w * K // n; d.line([X_, 0, X_, h * K], fill=(*mel(f, (0, 0, 0), .45), 255), width=3); d.line([X_ + 3, 0, X_ + 3, h * K], fill=(*mel(f, (255, 255, 255), .35), 255), width=2)
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(gl); L = []
    if dr:
        s = e['texte']; t = min(w * .74, (h - 4 * w * .08) / len(s) / .98) * K; haut = len(s) * t * .98; y0 = (h * K - haut) / 2
        for i, q in enumerate(s): L.append((w * K / 2, y0 + (i + .5) * t * .98, q, t))
    else: L.append((w * K / 2, h * K * .5, e['texte'], h * K * .62))
    for X_, Y_, q, t in L: texte(g, (X_, Y_), q, t, c, w * K * (.8 if not dr else .9))
    # place de chaque lettre dans la plaque (centre, demi-largeur, bas, haut, de 0 a 1) : les tubes de n1.py suivent les lettres peintes
    li = []
    for X_, Y_, q, t in L:
        while d.textlength(q, FO(t)) > w * K * (.8 if not dr else .9): t -= 1
        o = FO(t); lo = d.textlength(q, o); x0 = X_ - lo / 2; ca = d.textbbox((0, 0), 'E', font=o, anchor='lm')
        for i, s in enumerate(q):
            if s != ' ': bb = d.textbbox((x0 + d.textlength(q[:i], o), Y_), s, font=o, anchor='lm'); bm = d.textbbox((X_, Y_), q, font=o, anchor='mm'); de = d.textbbox((x0, Y_), q, font=o, anchor='lm'); dy = bm[1] - de[1]; li.append([s, (bb[0] + bb[2]) / 2 / w / K, (bb[2] - bb[0]) / 2 / w / K, 1 - (Y_ + dy + ca[3]) / h / K, 1 - (Y_ + dy + ca[1]) / h / K, t * .2 / w / K, t * .2 / h / K])
    zones['lettres_' + (e['texte'].split()[0] if dr else 'LUNO')] = li
    # lettres et filet allumes : coeur presque blanc, bord colore, halo dans le plastique ; la transparence de l'image dit combien chaque point eclaire
    hc = c if dr else rgb('#6ffbe6'); ma = Image.new('L', im.size, 0); g = ImageDraw.Draw(ma)
    for X_, Y_, q, t in L:
        while d.textlength(q, FO(t)) > w * K * (.8 if not dr else .9): t -= 1
        g.text((X_, Y_), q, font=FO(t), fill=255, anchor='mm')
    e_ = .07 / e['l'] * w * K; g.rounded_rectangle([e_ * .62, e_ * .62, w * K - e_ * .62, h * K - e_ * .62], e_ * 1.3, outline=255, width=int(e_ * .62))
    fl = lambda r: np.asarray(ma.filter(ImageFilter.GaussianBlur(r)), float)[..., None] / 255; m_ = np.asarray(ma, float)[..., None] / 255; T_ = L[0][3]
    coeur = np.clip((fl(T_ * .035) - .55) / .4, 0, 1) * m_; halo = np.clip(fl(T_ * .07) * .75 + fl(T_ * .22) * .9, 0, 1); a = np.asarray(im, float)[..., :3]; a = a + (np.array(hc) - a) * halo * .8; bord = np.array(c if dr else (190, 255, 244)); a = a + (bord + (255 - bord) * (.12 + .76 * coeur) - a) * m_
    im = Image.fromarray(np.dstack([a, np.maximum(m_, .1 + .42 * halo)[..., 0] * 255]).clip(0, 255).astype(np.uint8), 'RGBA'); pose('ens_' + (e['texte'].split()[0] if dr else 'LUNO'), im, x, y, w, h, .05, True)
# ---------------------------------------------------------------- affiches dechirees et collees les unes sur les autres
def affiche(n, x, y, w, h, fond, fab, dech):
    im, d = neuf(w, h, fond); fab(d, w * K, h * K); a = np.asarray(im, float).copy(); hh, ww = a.shape[:2]; n1, n2 = bru(ww, hh, 9, 7), bru(ww, hh, 46, 34); v, u = np.mgrid[0:hh, 0:ww]; v, u = v / hh, u / ww
    bord = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * 6 + n1 * .5 + n2 * .22 - .16; bord = np.where(bord > .3, 9, bord); D = np.minimum(bord, (dech(u, v) + n1 * .5 + n2 * .2) * 3); pli = 1 + .5 * bru(ww, hh, 4, 14) * .5 + (np.abs(n2) < .012) * .2; a[..., :3] *= pli[..., None]
    blanc = (D < .22)[..., None]; a[..., :3] = np.where(blanc, np.array([214, 206, 190]) * (.9 + .4 * n2[..., None]), a[..., :3]); a[..., 3] = np.where(D > 0, 255, 0); pose(n, Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA'), x, y, w, h, .22)
def concert(d, w, h): [d.pieslice([w / 2 - r, h * .42 - r, w / 2 + r, h * .42 + r], a, a + 15, fill=(255, 214, 70, 255)) for r in (w * .8,) for a in range(0, 360, 30)]; d.ellipse([w * .22, h * .22, w * .78, h * .62], fill=(232, 40, 90, 255)); d.ellipse([w * .4, h * .35, w * .6, h * .49], fill=(20, 16, 40, 255)); texte(d, (w / 2, h * .11), 'NUIT ROSE', h * .13, (20, 16, 40), w * .86); texte(d, (w / 2, h * .74), 'CONCERT', h * .13, (20, 16, 40), w * .8); texte(d, (w / 2, h * .87), 'samedi 21 h  quai 4', h * .06, (20, 16, 40), w * .8)
def soupe(d, w, h): d.rectangle([0, h * .62, w, h], fill=(214, 40, 36, 255)); d.pieslice([w * .12, h * .2, w * .88, h * .84], 0, 180, fill=(250, 244, 230, 255)); d.ellipse([w * .12, h * .44, w * .88, h * .6], fill=(238, 160, 52, 255)); [d.arc([w * (.2 + i * .1), h * .46, w * (.42 + i * .1), h * .58], 180, 350, fill=(255, 226, 140, 255), width=8) for i in range(5)]; texte(d, (w / 2, h * .14), 'BOLS', h * .2, (214, 40, 36), w * .8); texte(d, (w / 2, h * .28), 'bien chauds', h * .08, (60, 30, 20), w * .7); texte(d, (w / 2, h * .91), '6,50', h * .13, (255, 240, 120))
def coupe(d, w, h): [d.polygon([(w * .5, h * .5), (w * (.5 + math.cos(a) * 2), h * (.5 + math.sin(a) * 2)), (w * (.5 + math.cos(a + .2) * 2), h * (.5 + math.sin(a + .2) * 2))], fill=(40, 190, 200, 255)) for a in np.arange(0, 6.28, .4)]; texte(d, (w / 2, h * .3), 'GRANDE', h * .15, (255, 255, 255), w * .84, stroke_width=8, stroke_fill=(20, 40, 90, 255)); texte(d, (w / 2, h * .48), 'BRADERIE', h * .17, (255, 236, 80), w * .88, stroke_width=8, stroke_fill=(20, 40, 90, 255)); texte(d, (w / 2, h * .7), 'moins 30', h * .15, (255, 90, 120), w * .8, stroke_width=8, stroke_fill=(255, 255, 255, 255))
def chat(d, w, h): texte(d, (w / 2, h * .13), 'PERDU', h * .16, (30, 30, 34), w * .8); d.ellipse([w * .26, h * .32, w * .74, h * .68], fill=(70, 62, 60, 255)); [d.polygon([(w * (.5 + s * .22), h * .42), (w * (.5 + s * .2), h * .24), (w * (.5 + s * .05), h * .34)], fill=(70, 62, 60, 255)) for s in (-1, 1)]; [d.ellipse([w * (.5 + s * .1) - 16, h * .45, w * (.5 + s * .1) + 16, h * .5], fill=(236, 210, 80, 255)) for s in (-1, 1)]; texte(d, (w / 2, h * .8), 'chat gris, tache blanche', h * .055, (30, 30, 34), w * .8); texte(d, (w / 2, h * .88), 'merci de prévenir la supérette', h * .05, (30, 30, 34), w * .84)
AF = [('affiche0', (247, 120, 170), concert, lambda u, v: 1.1 - (u > .55) * (v > .6) * 1.4 * (u + v - 1.1)), ('affiche1', (250, 212, 90), soupe, lambda u, v: 1.2 * np.hypot(u - 1, v) - .12), ('affiche2', (22, 120, 150), coupe, lambda u, v: .9 - 2.4 * (v < .2) * (.5 - u)), ('affiche3', (238, 234, 222), chat, lambda u, v: 1.3 * np.hypot(u, v - 1) - .2)]
for i, (n, fo, fa, de) in enumerate(AF): affiche(n, 328 + i * 172, 120, 168, 236, fo, fa, de)
# ---------------------------------------------------------------- emballages : 12 faces avant (rang du haut : sachets et boites, rang du bas : bouteilles et canettes)
PAL = [('#e5342c', '#ffd23a', 'CROQ'), ('#2f7ad8', '#ffffff', 'MARIN'), ('#ffb52a', '#c4281c', 'MIEL'), ('#3cae5a', '#fff3a0', 'VERDI'), ('#ff6fb0', '#ffffff', 'BONBI'), ('#7a4ad0', '#ffd23a', 'NOCTA'), ('#fff3dc', '#e5342c', 'RIZ'), ('#1fb0a8', '#fff3dc', 'MENTO'), ('#ff7a2a', '#ffffff', 'ORANJ'), ('#22283a', '#ff4fa3', 'KOLA'), ('#c9e34a', '#1f6a3a', 'CITRO'), ('#e8e4f4', '#5a4ad0', 'LAIT')]
faces = []
for i, (a, b, s) in enumerate(PAL):
    w, h = 80, 104; im, d = neuf(w, h, rgb(a)); w3, h3 = w * K, h * K; b_ = rgb(b); k = i % 4
    if k == 0: d.ellipse([w3 * .1, h3 * .36, w3 * .9, h3 * .92], fill=(*b_, 255)); d.ellipse([w3 * .24, h3 * .48, w3 * .76, h3 * .82], fill=(*rgb(a), 255))
    elif k == 1: [d.polygon([(0, h3 * (.5 + j * .16)), (w3, h3 * (.38 + j * .16)), (w3, h3 * (.46 + j * .16)), (0, h3 * (.58 + j * .16))], fill=(*b_, 255)) for j in range(3)]
    elif k == 2: [d.ellipse([w3 * (.16 + .24 * (j % 3)), h3 * (.44 + .2 * (j // 3)), w3 * (.34 + .24 * (j % 3)), h3 * (.58 + .2 * (j // 3))], fill=(*b_, 255)) for j in range(6)]
    else: d.rectangle([w3 * .1, h3 * .42, w3 * .9, h3 * .9], fill=(*b_, 255)); d.polygon([(w3 * .5, h3 * .48), (w3 * .8, h3 * .84), (w3 * .2, h3 * .84)], fill=(*rgb(a), 255))
    d.rounded_rectangle([w3 * .06, h3 * .1, w3 * .94, h3 * .34], 16, fill=(*mel(rgb(a), (0, 0, 0), .35), 255)); texte(d, (w3 / 2, h3 * .22), s, h3 * .2, (255, 255, 255) if i != 6 else (255, 236, 120), w3 * .8); d.rectangle([0, 0, w3, h3 * .05], fill=(*mel(rgb(a), (255, 255, 255), .5), 255)); d.rectangle([0, 0, w3 * .04, h3], fill=(*mel(rgb(a), (255, 255, 255), .3), 255)); d.rectangle([w3 * .95, 0, w3, h3], fill=(*mel(rgb(a), (0, 0, 0), .3), 255)); faces.append(im); pose(f'pack{i}', im, 328 + (i % 8) * 84, 362 + (i // 8) * 108, w, h, .06)
# rayon du fond de la boutique : quatre etageres pleines, etiquettes de prix, ombre sous chaque planche
w, h = 340, 210; im, d = neuf(w, h, (70, 60, 66)); eh = h * K // 4
for j in range(4):
    y1 = (j + 1) * eh - 16; x = 4
    while x < w * K - 20:
        q = int(R.integers(12)); l = int(R.uniform(34, 62)); hh = int(eh * R.uniform(.55, .82)); n = int(R.integers(1, 5))
        for _ in range(n): im.paste(Image.eval(faces[q].resize((l, hh)).convert('RGB'), lambda v: int(v * .95)), (x, y1 - hh)); x += l + 2
        x += int(R.uniform(2, 12))
    d.rectangle([0, y1, w * K, y1 + 16], fill=(222, 226, 226, 255)); [d.rectangle([X_, y1 + 2, X_ + 26, y1 + 14], fill=(255, 236, 90, 255) if R.random() < .4 else (255, 255, 255, 255)) for X_ in range(20, w * K, 74)]; g = np.asarray(im, float).copy(); g[j * eh:j * eh + 60, :, :3] *= np.linspace(.35, 1, 60)[:, None, None]; im = Image.fromarray(g.astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
pose('rayon', im, 328, 580, w, h, .05)
# grille ronde de climatiseur : pales sombres derriere des cercles de fil
s = 128 * 4; v, u = np.mgrid[0:s, 0:s] / s * 2 - 1; r = np.hypot(u, v); a = np.arctan2(v, u); pal = (np.sin(a * 3 + r * 2.6) > -.15) * (r > .22) * (r < .9); c = np.full((s, s, 3), 24.); c += pal[..., None] * np.array([52, 54, 58]) * (.7 + .5 * np.sin(a * 3 + r * 2.6))[..., None]; fil = (np.abs((r * 13) % 1 - .5) > .36) | (np.abs(np.sin(a * 4)) * r < .018); c = np.where(fil[..., None], np.array([196, 196, 188]) * (.8 - .25 * v[..., None]), c); c = np.where((r < .16)[..., None], np.array([188, 188, 180.]) * (.9 - .3 * v[..., None]), c); c = np.where((r > .95)[..., None], np.array([206, 203, 190.]), c); pose('grille', Image.fromarray(np.dstack([c, np.full((s, s), 255.)]).clip(0, 255).astype(np.uint8), 'RGBA'), 672, 580, 128, 128)
# flanc de climatiseur : fentes ; plaque ; petits panneaux
im, d = neuf(128, 80, (205, 201, 188)); [d.rectangle([24, 20 + i * 18, 360, 27 + i * 18], fill=(96, 94, 90, 255)) for i in range(11)]; pose('fentes', im, 672, 712, 128, 80)
im, d = neuf(150, 60, (240, 236, 220)); d.rounded_rectangle([10, 10, 440, 170], 20, outline=(228, 50, 70, 255), width=10); texte(d, (225, 92), 'OUVERT', 76, (228, 50, 70), 390); pose('ouvert', im, 804, 580, 150, 60)
im, d = neuf(100, 100, (255, 210, 40)); d.polygon([(150, 30), (276, 250), (24, 250)], fill=(20, 20, 22, 255)); d.polygon([(150, 74), (236, 230), (64, 230)], fill=(255, 210, 40, 255)); d.polygon([(158, 96), (118, 168), (146, 168), (134, 218), (184, 146), (154, 146)], fill=(20, 20, 22, 255)); pose('danger', im, 804, 644, 100, 100)
im, d = neuf(150, 40, (22, 60, 140)); texte(d, (225, 60), 'RUE DES NÉONS', 60, (255, 255, 255), 410); pose('rue', im, 804, 748, 150, 40)
# ---------------------------------------------------------------- avenue des tours : grand ecran, bandeau de la banque, guichet, numero, vitres felees
def pose_lum(n, im, x, y, w, h, al): b_ = np.dstack([np.asarray(im.convert('RGB'), float), np.full((im.size[1], im.size[0]), 1.) * al * 255]).clip(0, 255).astype(np.uint8); pose(n, Image.fromarray(b_, 'RGBA'), x, y, w, h, .02, True)
es = [e for e in P['enseignes'] if e['immeuble'] == 'A1']; ec, bd = next(e for e in es if e['type'] == 'ecran'), next(e for e in es if e['type'] != 'ecran')
im, d = neuf(264, 320, rgb(ec['fond'])); w, h = im.size; g = np.asarray(im, float).copy(); g[..., :3] *= np.linspace(1.12, .9, h)[:, None, None]; im = Image.fromarray(g.clip(0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
for r_, co in ((.3, '#ffe27a'), (.24, '#ff7a4a')): m = min(w, h); d.ellipse([w / 2 - m * r_, h / 2 - m * r_, w / 2 + m * r_, h / 2 + m * r_], fill=(*rgb(co), 255))
for i in range(6): d.polygon([(0, h)] + [(x / 40 * w, h * (.62 + i * .07) + math.sin(x * .45 + i * 2) * h * .025) for x in range(41)] + [(w, h)], fill=(*rgb(('#0f4f86', '#1a78a8', '#2fa8b8')[i % 3]), 255))
pose_lum('ecran_soleil', im, 0, 700, 264, 320, .36)
im, d = neuf(620, 83, rgb(bd['fond'])); w, h = im.size; ma = Image.new('L', im.size, 0); g = ImageDraw.Draw(ma); t = h * .66
while g.textlength(bd['texte'], FO(t)) > w * .74: t -= 1
g.text((w * .55, h * .5), bd['texte'], font=FO(t), fill=255, anchor='mm'); cx = w * .55 - g.textlength(bd['texte'], FO(t)) / 2 - h * .5
for a_ in range(3): k_ = h * (.1 + .13 * a_); [g.line([(cx + math.cos(q) * k_ * .4, h / 2 + math.sin(q) * k_ * .4), (cx + math.cos(q) * k_, h / 2 + math.sin(q) * k_)], fill=255, width=9) for q in np.arange(a_ * .5, 6.28, 2.094)]
m_ = np.asarray(ma, float)[..., None] / 255; ha = np.asarray(ma.filter(ImageFilter.GaussianBlur(h * .09)), float)[..., None] / 255; a = np.asarray(im, float)[..., :3]; a = a + (np.array(rgb(bd['couleur'])) - a) * np.maximum(m_, ha * .4); pose_lum('orion', Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGB'), 328, 800, 620, 83, np.maximum(m_[..., 0] * .72, .22 + .2 * ha[..., 0]))
im, d = neuf(120, 90, (24, 92, 104)); d.rectangle([20, 20, 340, 64], fill=(255, 242, 220, 255)); texte(d, (180, 43), 'BANQUE ORION', 34, (31, 95, 104), 300); [d.rounded_rectangle([24 + (i % 2) * 164, 92 + i // 2 * 56, 172 + (i % 2) * 164, 136 + i // 2 * 56], 8, fill=(255, 178, 60, 255) if i == 0 else (60, 160, 168, 255)) for i in range(4)]; texte(d, (98, 114), 'RETRAIT', 26, (40, 30, 20), 130); texte(d, (262, 114), 'SOLDE', 26, (255, 255, 255), 130); texte(d, (180, 236), 'insérez votre carte', 26, (255, 255, 255), 300); pose_lum('guichet', im, 328, 890, 120, 90, .4)
im, d = neuf(80, 52, (232, 182, 74)); d.rectangle([8, 8, 232, 148], outline=(60, 44, 16, 255), width=5); texte(d, (120, 80), '13', 110, (50, 38, 18)); pose('numero', im, 456, 890, 80, 52, .06)
for i_ in range(2):   # fissures : point de choc, rayons brises, cercles incomplets
    im = Image.new('RGBA', (128 * K, 130 * K), (236, 246, 246, 0)); d = ImageDraw.Draw(im); q = np.random.default_rng(40 + i_); X_, Y_ = 128 * K * (.38 + .3 * i_), 130 * K * (.62 - .3 * i_); ra = []
    for a_ in np.sort(q.uniform(0, 6.28, 13)):
        p_ = [(X_, Y_)]; an_ = a_; lo_ = q.uniform(60, 260)
        while math.dist(p_[-1], (X_, Y_)) < lo_: an_ = a_ + q.normal(0, .22); p_.append((p_[-1][0] + math.cos(an_) * 26, p_[-1][1] + math.sin(an_) * 26))
        ra.append(p_); [d.line(p_[j:j + 2], fill=(236, 246, 246, 255), width=max(3, 7 - j)) for j in range(len(p_) - 1)]
    for k_ in (1, 2, 4):
        for a_, b_ in zip(ra, ra[1:] + ra[:1]):
            if q.random() < .7 and len(a_) > k_ and len(b_) > k_: d.line([a_[k_], b_[k_]], fill=(236, 246, 246, 255), width=4)
    d.ellipse([X_ - 9, Y_ - 9, X_ + 9, Y_ + 9], fill=(250, 252, 252, 255)); pose(f'fele{i_}', im, 540 + 136 * i_, 890, 128, 130, .02)
at[960:1024, 960:1024] = 255; zones['plein'] = [970 / W, 1014 / W, 1014 / W, 970 / W]
im = Image.fromarray(at.astype(np.uint8), 'RGBA'); im.save(f'{O}/affiches_c.png'); json.dump(zones, open(f'{O}/affiches.json', 'w')); im.convert('RGB').save(f'{O}/../f.png')
