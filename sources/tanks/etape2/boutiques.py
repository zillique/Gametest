"""Dessine l'image des boutiques de la vieille ville : sept enseignes, cadran, livres, bouquets, glycine, violon, coq, ardoise du cafe. python boutiques.py <dossier mat>. Tout est dessine ici, rien de telecharge."""
import sys, math, json, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
O = sys.argv[1]; K = 3; W = 1024; R = np.random.default_rng(41); at = Image.new('RGBA', (W, W), (90, 90, 90, 0)); zones = {}
F = lambda t, b='DejaVuSerif-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{b}.ttf', int(t)); rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)); fonce = lambda c, m: tuple(int(max(0, min(255, v * m))) for v in c[:3]) + (255,)
def vide(w, h, c=(0, 0, 0, 0)): im = Image.new('RGBA', (w * K, h * K), c); return im, ImageDraw.Draw(im)
def pose(n, im, x, y, w, h):   # couleur etendue sous le vide : pas de lisere sombre
    im = im.resize((w, h), Image.LANCZOS); a = np.array(im).astype(float); m = a[..., 3:] / 255
    if m.min() < 1:
        f = np.array(Image.fromarray((a[..., :3] * m).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float); g = np.array(Image.fromarray((m[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float)[..., None] / 255; moy = (a[..., :3] * m).sum((0, 1)) / max(m.sum(), 1); a[..., :3] = np.where(m > .6, a[..., :3], np.where(g > .02, f / np.maximum(g, .02), moy))
    at.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (x, y)); zones[n] = [(x + 1) / W, (y + h - 1) / W, (x + w - 1) / W, (y + 1) / W]
bp, en = (np.asarray(Image.open(f'{O}/{n}_c.png').convert('RGB').resize((1024, 1024)), float) / 255 for n in ('boispeint', 'enduit'))
def use(im, k=6, bois=(122, 92, 66)):   # bois peint use : le fil se voit, la peinture a saute par endroits
    a = np.array(im).astype(float); h, w = a.shape[:2]; j = R.integers(0, 200, 2); s = np.asarray(Image.fromarray((bp * 255).astype(np.uint8)).resize((1024 * K // 2,) * 2))[j[0]:j[0] + h, j[1]:j[1] + w].astype(float) / 255; e = np.asarray(Image.fromarray((en * 255).astype(np.uint8)).resize((1024 * K // 2,) * 2))[j[1]:j[1] + h, j[0]:j[0] + w].mean(2) / 255
    a[..., :3] *= .6 + .62 * s; g = (e < np.percentile(e, k))[..., None]; a[..., :3] = np.where(g, np.array(bois) * (.5 + .6 * s), a[..., :3]); return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
def texte(d, x, y, t, taille, col, large, police='DejaVuSerif-Bold', ombre=(0, 0, 0)):
    while d.textlength(t, F(taille, police)) > large: taille -= 2
    d.text((x + taille * .03, y + taille * .04), t, font=F(taille, police), fill=(*ombre, 255), anchor='mm'); d.text((x, y), t, font=F(taille, police), fill=col, anchor='mm'); return taille
def contour(w, h, forme):   # bord de la plaque, en points ; la meme liste sert au cadre de fer (maisons.py)
    a = []
    if forme == 'chapeau': a = [(0, .2)] + [(.5 + .5 * math.sin(t), .2 - .2 * math.cos(t)) for t in np.linspace(-1.571, 1.571, 15)][1:-1] + [(1, .2), (1, 1), (0, 1)]
    if forme == 'octogone': a = [(.12, 0), (.88, 0), (1, .15), (1, .85), (.88, 1), (.12, 1), (0, .85), (0, .15)]
    if forme == 'livre': a = [(0, .05), (.25, 0), (.5, .06), (.75, 0), (1, .05), (1, .95), (.75, .9), (.5, .96), (.25, .9), (0, .95)]
    if forme == 'echancre': r = .13; a = [p for cx, cy, t0 in ((0, 0, 1.571), (1, 0, 3.1416), (1, 1, 4.712), (0, 1, 6.283)) for p in [(cx + r * math.cos(t0 - t) * h / w, cy + r * math.sin(t0 - t)) for t in np.linspace(0, 1.571, 6)]]; 
    if forme == 'panse': a = [(0, .12), (.04, .04), (.12, 0), (.88, 0), (.96, .04), (1, .12), (1, .78), (.93, .9), (.8, .97), (.5, 1), (.2, .97), (.07, .9), (0, .78)]
    if forme == 'rond': a = [(.5 + .5 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .45, .5 + .5 * np.sign(math.sin(t)) * abs(math.sin(t)) ** .45) for t in np.linspace(0, 6.283, 33)[:-1]]
    if forme == 'ecu': a = [(0, 0), (.5, .06), (1, 0), (1, .7), (.9, .86), (.72, .95), (.5, 1), (.28, .95), (.1, .86), (0, .7)]
    return [(x * w, y * h) for x, y in a]
FORMES = {}
def enseigne(n, w, h, fond, col, forme, motif, *lignes):
    im, d = vide(w, h); A, B = w * K, h * K; FORMES[n] = [[round(float(x) / A, 4), round(1 - float(y) / B, 4)] for x, y in contour(A, B, forme)]; co, fo = rgb(col) + (255,), rgb(fond); cx, cy = A / 2, B / 2
    masque = Image.new('L', im.size, 0); ImageDraw.Draw(masque).polygon(contour(A, B, forme), fill=255); corps = Image.new('RGBA', im.size, fo + (255,)); d = ImageDraw.Draw(corps); q = lambda e: [(cx + (x - cx) * (1 - e * 2 * K * 10 / A), cy + (y - cy) * (1 - e * 2 * K * 10 / B)) for x, y in contour(A, B, forme)]
    p = q(1.1); d.line(p + p[:2], fill=co, width=int(4.5 * K), joint='curve'); p = q(1.9); d.line(p + p[:2], fill=fonce(co, .72), width=int(1.6 * K), joint='curve'); motif(d, A, B, co)
    for y, t, s, l in lignes: texte(d, cx, B * y, t, s * K, co if s > 26 else fonce(co, .95), A * l, 'DejaVuSerif-Bold' if s > 26 else 'DejaVuSerif', fonce(fo, .4)[:3])
    im = use(corps, 5); a = np.array(im); a[..., 3] = np.array(masque); return Image.fromarray(a)
def coq(d, x, y, s, c, oeil=None):   # coq de profil, tourne a droite ; s : hauteur
    P = lambda l: [(x + u * s, y - v * s) for u, v in l]
    d.polygon(P([(-.10, .30), (.02, .24), (.16, .28), (.24, .42), (.22, .60), (.24, .74), (.33, .73), (.26, .79), (.22, .86), (.13, .85), (.09, .76), (.05, .62), (-.06, .52), (-.18, .50)]), fill=c)
    for i, (a, l) in enumerate(((2.75, .42), (2.45, .5), (2.15, .52), (1.9, .46), (3.05, .33))): e = [(-.1, .42)]; e += [(-.1 + l * t * math.cos(a - .9 * t * t), .42 + l * t * math.sin(a - .9 * t * t) * 1.05 + .035 * math.sin(t * 3.1)) for t in np.linspace(.1, 1, 9)]; e += [(-.1 + l * t * math.cos(a - .9 * t * t - .02) + .02, .42 + l * t * math.sin(a - .9 * t * t) * 1.05 - .05 * math.sin(t * 3.1)) for t in np.linspace(1, .1, 9)]; d.polygon(P(e), fill=c)
    for u, v in ((.10, .88), (.155, .905), (.21, .885)): d.ellipse([x + (u - .035) * s, y - (v + .04) * s, x + (u + .035) * s, y - (v - .035) * s], fill=c)
    d.ellipse([x + .21 * s, y - .72 * s, x + .27 * s, y - .62 * s], fill=c)
    for u in (0, .1): d.line(P([(u, .28), (u + .02, .12), (u - .02, .02)]), fill=c, width=int(s * .035)); d.line(P([(u - .08, .02), (u + .08, .02)]), fill=c, width=int(s * .03))
    if oeil: d.ellipse([x + .165 * s, y - .815 * s, x + .195 * s, y - .785 * s], fill=oeil)
def m_coq(d, A, B, c): coq(d, A * .47, B * .60, B * .47, c, (30, 60, 40, 255))
def m_fleur(d, A, B, c):
    for k, (x, y, r, q) in enumerate(((.5, .27, .135, '#f7c0cf'), (.33, .31, .095, '#ffd86a'), (.67, .31, .095, '#ff9a6a'))):
        for i in range(8): a = i * .785 + k; X_, Y_ = A * x + math.cos(a) * B * r * .62, B * y + math.sin(a) * B * r * .62; e = B * r * .42; d.ellipse([X_ - e, Y_ - e, X_ + e, Y_ + e], fill=rgb(q) + (255,), outline=fonce(rgb(q), .75), width=2)
        e = B * r * .34; d.ellipse([A * x - e, B * y - e, A * x + e, B * y + e], fill=(120, 60, 30, 255))
def m_livre(d, A, B, c):
    x, y, w, h = A / 2, B * .28, A * .2, B * .15
    for s in (-1, 1): d.polygon([(x, y - h * .75), (x + s * w * .5, y - h), (x + s * w, y - h * .8), (x + s * w, y + h * .8), (x + s * w * .5, y + h * .62), (x, y + h)], fill=(246, 236, 210, 255), outline=c); [d.line([(x + s * w * .15, y - h * .45 + k * h * .28), (x + s * w * .85, y - h * .6 + k * h * .28)], fill=(150, 130, 100, 255), width=4) for k in range(5)]
def m_tasse(d, A, B, c):
    x, y, s = A / 2, B * .33, B * .15; d.pieslice([x - s, y - s, x + s, y + s], 0, 180, fill=c); d.arc([x + s * .7, y - s * .1, x + s * 1.5, y + s * .62], -90, 120, fill=c, width=int(s * .16)); d.rounded_rectangle([x - s * 1.35, y + s * 1.05, x + s * 1.35, y + s * 1.2], 8, fill=c)
    for i in (-1, 0, 1): d.line([(x + i * s * .5 + math.sin(t * 5) * s * .1, y - s * .15 - t * s * .85) for t in np.linspace(0, 1, 12)], fill=c, width=int(s * .1))
def m_pot(d, A, B, c):
    x, y, s = A / 2, B * .33, B * .23; pr = [(.42, -.82), (.34, -.72), (.3, -.6), (.62, -.25), (.74, .1), (.62, .5), (.4, .8)]; d.polygon([(x - a * s, y + b * s) for a, b in pr] + [(x + a * s, y + b * s) for a, b in pr[::-1]], fill=(216, 146, 84, 255), outline=c)
    for v in (-.1, .16, .4): d.line([(x + s * u * .68, y + s * (v + .05 * math.sin(u * 14))) for u in np.linspace(-1, 1, 40)], fill=c, width=5)
    for g in (-1, 1): d.arc([x + g * s * .66 - s * .3, y - s * .55, x + g * s * .66 + s * .3, y + s * .15], *((90, 290) if g < 0 else (-110, 90)), fill=c, width=9)
def cadran(d, x, y, r, fond, c, h=(10, 9), rom=True):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fonce(rgb('#c9962e'), 1)); d.ellipse([x - r * .95, y - r * .95, x + r * .95, y + r * .95], fill=fonce(rgb('#7a5418'), 1)); d.ellipse([x - r * .91, y - r * .91, x + r * .91, y + r * .91], fill=fond); d.ellipse([x - r * .56, y - r * .56, x + r * .56, y + r * .56], outline=c, width=max(1, int(r * .012)))
    for i in range(60): a = i * .10472; k = .84 if i % 5 else .81; d.line([(x + math.sin(a) * r * k, y - math.cos(a) * r * k), (x + math.sin(a) * r * .885, y - math.cos(a) * r * .885)], fill=c, width=max(1, int(r * (.012 if i % 5 else .028))))
    if rom:
        for i, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
            q = Image.new('RGBA', (int(r * .5),) * 2); ImageDraw.Draw(q).text((r * .25, r * .25), t, font=F(r * .19), fill=c, anchor='mm'); q = q.rotate(-i * 30, resample=3); d._image.paste(q, (int(x + math.sin(i * .5236) * r * .69 - r * .25), int(y - math.cos(i * .5236) * r * .69 - r * .25)), q)
    for v, l, e in ((h[0] / 12 + h[1] / 720, .46, .055), (h[1] / 60, .74, .035)): a = v * 6.2832; u, w = math.sin(a), -math.cos(a); d.polygon([(x - u * r * .14, y - w * r * .14), (x - w * r * e, y + u * r * e), (x + u * r * l, y + w * r * l), (x + w * r * e, y - u * r * e)], fill=c)
    d.ellipse([x - r * .05, y - r * .05, x + r * .05, y + r * .05], fill=fonce(rgb('#c9962e'), 1))
def m_horloge(d, A, B, c): cadran(d, A / 2, B * .36, B * .24, (250, 240, 214, 255), (40, 28, 20, 255), (10, 9), False)
def violon(d, x, y, s, haut, corps, filet):   # vu de face, debout ; s : hauteur
    pr = [(0, .50), (.10, .495), (.155, .455), (.158, .41), (.13, .375), (.098, .345), (.092, .30), (.105, .262), (.16, .235), (.195, .19), (.198, .13), (.165, .06), (.09, .012), (0, 0)]; P = [(x + a * s, y - b * s) for a, b in pr] + [(x - a * s, y - b * s) for a, b in pr[::-1]]
    d.polygon(P, fill=corps, outline=fonce(corps, .45)); d.line([(x + (a - x) * .9, (b - (y - s * .25)) * .94 + y - s * .25) for a, b in P], fill=fonce(corps, .5), width=max(1, int(s * .006)))
    d.polygon([(x - .022 * s, y - .93 * s), (x + .022 * s, y - .93 * s), (x + .032 * s, y - .27 * s), (x - .032 * s, y - .27 * s)], fill=haut); d.ellipse([x - .035 * s, y - s, x + .035 * s, y - .925 * s], fill=fonce(corps, .7))
    for k, v in enumerate((.90, .87, .84, .81)): g = 1 if k % 2 else -1; d.line([(x, y - v * s), (x + g * .07 * s, y - v * s)], fill=haut, width=int(s * .016))
    d.polygon([(x - .03 * s, y - .17 * s), (x + .03 * s, y - .17 * s), (x + .012 * s, y - .02 * s), (x - .012 * s, y - .02 * s)], fill=haut); d.rectangle([x - .045 * s, y - .235 * s, x + .045 * s, y - .222 * s], fill=filet)
    for g in (-1, 1): d.line([(x + g * (.075 + .018 * math.sin(t * 6.28)) * s, y - (.18 + .13 * t) * s) for t in np.linspace(0, 1, 14)], fill=fonce(corps, .22), width=int(s * .011))
    for g in (-.012, -.004, .004, .012): d.line([(x + g * s, y - .92 * s), (x + g * 1.4 * s, y - .17 * s)], fill=(214, 206, 190, 255), width=max(1, int(s * .003)))
def m_violon(d, A, B, c):
    violon(d, A * .5, B * .60, B * .52, (34, 20, 26, 255), (206, 122, 48, 255), (240, 220, 170, 255))
    for g in (-1, 1): d.line([(A * (.5 + g * (.13 + .24 * t)), B * (.36 + .05 * math.sin(t * 6.3))) for t in np.linspace(0, 1, 24)], fill=c, width=8); d.ellipse([A * (.5 + g * .37) - 14, B * .30 - 14, A * (.5 + g * .37) + 14, B * .30 + 14], fill=c)
pose('e_V2', enseigne('e_V2', 340, 295, '#2f6d4a', '#fff2dc', 'ecu', m_coq, (.72, 'AU COQ VERT', 60, .72), (.87, 'auberge', 24, .5)), 0, 0, 340, 295)
pose('e_V4', enseigne('e_V4', 340, 267, '#24507a', '#ffd83a', 'livre', m_livre, (.60, 'LIVRES', 66, .74), (.78, 'neufs et anciens', 24, .6)), 342, 0, 340, 267)
pose('e_V5', enseigne('e_V5', 340, 255, '#1f6a5e', '#fff2dc', 'chapeau', m_tasse, (.66, 'CAFÉ DU PUITS', 56, .82), (.83, 'terrasse et arcades', 22, .6)), 684, 0, 340, 255)
pose('e_V6', enseigne('e_V6', 340, 267, '#a8401f', '#fff2dc', 'panse', m_pot, (.70, 'POTIER', 64, .7), (.86, 'terres cuites', 24, .5)), 0, 297, 340, 267)
pose('e_V7', enseigne('e_V7', 340, 267, '#3a2a20', '#ffd83a', 'octogone', m_horloge, (.73, 'HORLOGER', 58, .74), (.87, 'montres et pendules', 22, .58)), 342, 297, 340, 267)
pose('e_V8', enseigne('e_V8', 340, 267, '#6a2f5a', '#fff2dc', 'rond', m_violon, (.73, 'LUTHIER', 60, .7), (.87, 'violons, altos', 22, .46)), 684, 297, 340, 267)
pose('e_V3', enseigne('e_V3', 340, 243, '#b8324a', '#fff2dc', 'echancre', m_fleur, (.65, 'FLEURS', 64, .74), (.84, 'bouquets du jour', 24, .6)), 0, 566, 340, 243)
im, d = vide(210, 210); d._image = im; cadran(d, 105 * K, 105 * K, 104 * K, (247, 238, 214, 255), (34, 26, 24, 255), (10, 9)); pose('cadran', im, 342, 566, 210, 210)
im, d = vide(100, 100); d._image = im; cadran(d, 50 * K, 50 * K, 49 * K, (250, 246, 232, 255), (30, 26, 30, 255), (10, 9), False); pose('montre', im, 554, 566, 100, 100)
im, d = vide(100, 230); violon(d, 50 * K, 226 * K, 222 * K, (30, 20, 18, 255), (178, 84, 30, 255), (226, 204, 160, 255)); a = np.array(im).astype(float); yy = np.linspace(0, 1, a.shape[0])[:, None]; a[..., :3] *= (.86 + .2 * np.sin(np.arange(a.shape[1])[None] * .16 + 2 * np.sin(yy * 9)) * .5 + .12)[..., None]; pose('violon', Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA'), 924, 566, 100, 230)
im, d = vide(150, 160); coq(d, 84 * K, 155 * K, 150 * K, (255, 255, 255, 255)); pose('coq', im, 656, 566, 150, 160)
# dos de livres : une rangee ou aucun livre ne se suit
im, d = vide(340, 100, (26, 18, 14, 255)); x = 0; TON = ['#7a2430', '#24507a', '#2f5a3a', '#8a5a2a', '#c9a45a', '#3a2f4a', '#a8402a', '#e0cfa6', '#1f3a3a', '#6a2f5a', '#44403c', '#b88a3a']
while x < 340 * K:
    w = R.integers(12, 30) * K // 2; h = int((62 + 36 * R.random()) * K); c = rgb(TON[R.integers(len(TON))]); c = tuple(int(min(255, v * R.uniform(.8, 1.25))) for v in c); y = 100 * K - h
    for i in range(w): m = .62 + .55 * math.sin((i + .5) / w * 3.14); d.line([(x + i, y), (x + i, 100 * K)], fill=fonce(c, m))
    o = fonce(rgb('#e8c870'), 1) if sum(c) < 420 else (90, 50, 30, 255)
    for v in ((.12, .16) if R.random() < .5 else (.1, .8, .86)): d.rectangle([x + 2, y + h * v, x + w - 3, y + h * v + 4], fill=o)
    if w > 24: d.rectangle([x + w * .3, y + h * .28, x + w * .7, y + h * (.5 + .15 * R.random())], fill=o)
    x += w + int(R.random() < .08) * 9
pose('livres', im, 0, 811, 340, 100)
im, d = vide(340, 100); x = 4 * K   # couvertures de face, sur la table
for k in range(6):
    w, h = 50 * K, int((74 + 18 * R.random()) * K); y = 99 * K - h; c = rgb(TON[(k * 5 + 1) % 12]); d.rectangle([x, y, x + w, 99 * K], fill=c + (255,)); d.rectangle([x, y, x + 5 * K, 99 * K], fill=fonce(c, .6)); o = (250, 236, 200, 255)
    if k % 3 == 0: d.ellipse([x + 14 * K, y + 14 * K, x + 42 * K, y + 42 * K], fill=fonce(rgb(TON[(k + 4) % 12]), 1.3))
    elif k % 3 == 1: [d.rectangle([x + 11 * K, y + (14 + i * 8) * K, x + (44 - i * 5) * K, y + (18 + i * 8) * K], fill=o) for i in range(4)]
    else: d.polygon([(x + 28 * K, y + 12 * K), (x + 45 * K, y + 44 * K), (x + 11 * K, y + 44 * K)], fill=fonce(rgb('#e9c25a'), 1))
    d.rectangle([x + 11 * K, 99 * K - 20 * K, x + 45 * K, 99 * K - 16 * K], fill=o); x += w + 6 * K
pose('couvertures', im, 0, 913, 340, 100)
# bouquets : tiges, feuilles, fleurs
def feuille(d, x, y, a, l, w, c): P = [(x + math.cos(a) * l * t - math.sin(a) * w * math.sin(t * 3.14) * s, y - math.sin(a) * l * t - math.cos(a) * w * math.sin(t * 3.14) * s) for s, T_ in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for t in T_]; d.polygon(P, fill=c); d.line([(x, y), (x + math.cos(a) * l * .9, y - math.sin(a) * l * .9)], fill=fonce(c, 1.35), width=2)
def bouquet(n, x0, y0, genre, w=150, h=150):
    im, d = vide(w, h); bx, by = w * K / 2, h * K - 4
    for i in range(46): a = 1.571 + R.normal(0, .62); v = R.uniform(.55, 1.15); feuille(d, bx + R.normal(0, 14 * K), by, a, h * K * .72 * v * R.uniform(.7, 1), R.uniform(3, 7) * K, fonce((74, 122, 48), R.uniform(.5, 1.2)))
    T_ = []
    for i in range(30 if genre != 'tournesol' else 13): a = 1.571 + (R.random() - .5) * 2.0; l = h * K * R.uniform(.42, .88); T_.append((bx + math.cos(a) * l * .72, by - math.sin(a) * l, i))
    for x, y, i in sorted(T_, key=lambda t: t[1]):
        m = R.uniform(.78, 1.08)
        if genre == 'tulipe':
            c = fonce(rgb(['#e23a4a', '#f7b52a', '#f58fb0', '#fff0dc', '#c22a6a'][i % 5]), m); r = 9 * K
            for s, k in ((-1, .82), (1, .9), (0, 1.08)): d.ellipse([x + s * r * .38 - r * .5, y - r, x + s * r * .38 + r * .5, y + r * .85], fill=fonce(c, k), outline=fonce(c, k * .8))
        elif genre == 'rose':
            c = fonce(rgb(['#f2dfe0', '#e8587a', '#fff2d8', '#d8304a'][i % 4]), m); r = 10 * K
            for q in range(6): e = r * (1 - q * .15); u, v = R.normal(0, r * .06, 2); d.ellipse([x - e + u, y - e * .92 + v, x + e + u, y + e * .92 + v], fill=fonce(c, .72 + q * .07), outline=fonce(c, .62 + q * .06), width=3)
        else:
            c = fonce(rgb('#f6bd2a' if i % 4 else '#fff6e0'), m); r = 17 * K
            for q in range(18): a = q * .349; d.polygon([(x + math.cos(a - .3) * r * .5, y + math.sin(a - .3) * r * .5), (x + math.cos(a - .12) * r * .95, y + math.sin(a - .12) * r * .9), (x + math.cos(a + .12) * r * .95, y + math.sin(a + .12) * r * .9), (x + math.cos(a + .3) * r * .5, y + math.sin(a + .3) * r * .5)], fill=fonce(c, .82 + .2 * (q % 2)), outline=fonce(c, .7))
            d.ellipse([x - r * .44, y - r * .42, x + r * .44, y + r * .42], fill=(92, 54, 26, 255)); d.ellipse([x - r * .26, y - r * .25, x + r * .26, y + r * .25], fill=(58, 34, 20, 255))
    pose(n, im, x0, y0, w, h)
bouquet('tulipes', 342, 778, 'tulipe'); bouquet('roses', 494, 778, 'rose'); bouquet('tournesols', 646, 778, 'tournesol')
# glycine : grappe qui pend, et rameau de feuilles
im, d = vide(80, 190); d.line([(40 * K, 0), (40 * K, 180 * K)], fill=(124, 150, 84, 255), width=2 * K)
for i in range(21):   # etages de fleurs, du haut (ouvertes, claires) a la pointe (boutons fonces)
    t = i / 20; la = min(1, .35 + t * 4.5) * (1 - t) ** .75 * 1.2; r = (31 * la + 2) * K; m = max(1, round(7 * la)); e = (8.2 - 3.6 * t) * K; c0 = np.array([214, 190, 250]) * (1 - t) + np.array([128, 88, 200]) * t
    for j in sorted(range(m), key=lambda j: -abs(j - (m - 1) / 2)): x = 40 * K + (0 if m == 1 else (j / (m - 1) * 2 - 1)) * r + R.normal(0, K); y = (9 + t * 168) * K + abs(x - 40 * K) * .16; c = fonce(c0, R.uniform(.86, 1.12)); d.ellipse([x - e, y - e * .95, x + e, y + e * .6], fill=c, outline=fonce(c, .74), width=2); d.ellipse([x - e * .55, y - e * .05, x + e * .55, y + e], fill=fonce(c, .72)); d.ellipse([x - e * .22, y - e * .5, x + e * .22, y - e * .05], fill=(250, 240, 190, 255))
pose('glycine', im, 798, 798, 80, 190)
im, d = vide(142, 142)
for k in range(4):   # quatre feuilles composees, folioles separees
    a = .8 + k * 1.571; x0, y0 = 71 * K, 71 * K; L = 50 * K; d.line([(x0, y0), (x0 + math.cos(a) * L, y0 - math.sin(a) * L)], fill=(150, 160, 86, 255), width=2 * K)
    for t in (.3, .62, .94):
        for s in (-1, 1): feuille(d, x0 + math.cos(a) * L * t, y0 - math.sin(a) * L * t, a + s * .95, 27 * K, 7.4 * K, fonce((136, 178, 74), R.uniform(.72, 1.2)))
    feuille(d, x0 + math.cos(a) * L, y0 - math.sin(a) * L, a, 25 * K, 7 * K, fonce((160, 196, 92), 1))
pose('rameau', im, 880, 798, 142, 142)
# plombs d'un vitrail en losanges ; ardoise du cafe
im, d = vide(80, 80)
for k in range(-6, 12):
    for g in (-1, 1): d.line([(0, k * 16 * K), (80 * K, (k * 16 + g * 80) * K)], fill=(62, 60, 64, 255), width=3 * K)
pose('plombs', im, 342, 932, 80, 80)
im, d = vide(110, 200, (112, 72, 40, 255)); d.rectangle([7 * K, 7 * K, 103 * K, 193 * K], fill=(38, 44, 42, 255)); d.text((55 * K, 26 * K), 'Café', font=F(24 * K, 'DejaVuSerif-Bold'), fill=(244, 238, 220, 255), anchor='mm')
for i, t in enumerate(('café crème', 'chocolat', 'tarte aux noix', 'limonade', 'soupe du jour', 'fromage')): d.text((14 * K, (56 + i * 21) * K), t, font=F(9.5 * K, 'DejaVuSerif'), fill=(236, 214, 160, 255) if i % 2 else (236, 236, 226, 255), anchor='lm')
pose('ardoise', im, 808, 566, 114, 200)
im = Image.new('RGBA', (8, 8), (255, 255, 255, 255)); pose('uni', im, 880, 944, 40, 40)
zones['formes'] = FORMES; at.save(f'{O}/boutiques_c.png'); json.dump(zones, open(f'{O}/boutiques.json', 'w')); print(*zones)
