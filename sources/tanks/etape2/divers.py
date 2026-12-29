"""Dessine l'image des petites choses decoupees : fleurs, feuilles, rideaux, enseigne, pains. python divers.py <dossier mat>. Tout est dessine ici, rien de telecharge."""
import sys, math, json, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
O = sys.argv[1]; K = 3; W = 1024; R = np.random.default_rng(4); at = Image.new('RGBA', (W, W), (0, 0, 0, 0)); zones = {}
def pose(n, im, x, y, w, h):
    im = im.resize((w, h), Image.LANCZOS); a = np.array(im).astype(float)   # couleur etendue sous le vide : pas de lisere sombre
    m = a[..., 3:] / 255; f = np.array(Image.fromarray((a[..., :3] * m).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float); g = np.array(Image.fromarray((m[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float)[..., None] / 255
    moy = (a[..., :3] * m).sum((0, 1)) / max(m.sum(), 1); b = np.where(g > .02, f / np.maximum(g, .02), moy); a[..., :3] = np.where(m > .6, a[..., :3], b); at.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (x, y)); zones[n] = [(x + 1) / W, (y + h - 1) / W, (x + w - 1) / W, (y + 1) / W]
def vide(w, h): im = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def teinte(c, m): return tuple(int(max(0, min(255, v * m))) for v in c) + (255,)
def fleur(d, x, y, r, a0, m):
    for i in range(5):
        a = a0 + i * 1.257; px, py = x + math.cos(a) * r * .55, y + math.sin(a) * r * .55; e = r * .5; q = m * (.88 + .2 * R.random()); d.ellipse([px - e, py - e, px + e, py + e], fill=teinte((228, 222, 222), q)); d.ellipse([px - e * .6, py - e * .75, px + e * .55, py + e * .3], fill=teinte((250, 246, 244), min(1.04, q * 1.06)))
        d.line([x, y, px + math.cos(a) * e * .5, py + math.sin(a) * e * .5], fill=teinte((175, 150, 158), q), width=max(1, int(r * .06)))
    d.ellipse([x - r * .13, y - r * .13, x + r * .13, y + r * .13], fill=(236, 214, 130, 255))
im, d = vide(256, 256); c = 128 * K
for r0, n, m in ((92, 26, .55), (78, 22, .75), (55, 14, .9), (24, 6, 1.0)):
    for i in range(n): a = i / n * 6.283 + R.random() * .4; r = r0 * (.75 + .35 * R.random()) * K; fleur(d, c + math.cos(a) * r, c + math.sin(a) * r * .86, (20 + 7 * R.random()) * K, R.random() * 6, m * (1.06 - .22 * (math.sin(a) > 0)))
pose('fleur', im, 0, 0, 256, 256)
def feuille(d, x, y, r, a0, m, lobes=7, pro=.16, col=(110, 158, 62)):
    q = [(x + math.cos(a0 + t) * r * (1 - pro * abs(math.sin(t * lobes / 2 + 1.57)) - .35 * math.exp(-((t - math.pi) / .35) ** 2)), y + math.sin(a0 + t) * r * (1 - pro * abs(math.sin(t * lobes / 2 + 1.57)) - .35 * math.exp(-((t - math.pi) / .35) ** 2))) for t in np.linspace(0, 6.283, 90)]
    d.polygon([(px + r * .06, py + r * .08) for px, py in q], fill=teinte(col, m * .45)); d.polygon(q, fill=teinte(col, m)); b = (x - math.cos(a0) * r * .6, y - math.sin(a0) * r * .6)
    for t in np.linspace(-1.9, 1.9, 7): e = (x + math.cos(a0 + t) * r * .78, y + math.sin(a0 + t) * r * .78); d.line([b, e], fill=teinte((168, 196, 112), m), width=max(1, int(r * .035)))
im, d = vide(256, 256)
for m, n, r0 in ((.45, 26, 100), (.7, 22, 88), (.95, 18, 70), (1.12, 9, 40)):
    for i in range(n): a = R.random() * 6.283; r = r0 * R.random() ** .5 * K; feuille(d, c + math.cos(a) * r, c + math.sin(a) * r, (24 + 14 * R.random()) * K, R.random() * 6, m * (.85 + .3 * R.random()))
pose('geranium', im, 256, 0, 256, 256)
for k, col in enumerate([(92, 140, 54), (112, 152, 58), (150, 122, 52)]):
    im, d = vide(256, 256)
    for i in range(6): x0, y0 = (40 + 176 * R.random()) * K, 250 * K; d.line([(x0, y0), (x0 + 50 * K * (R.random() - .5), 120 * K), (x0 + 90 * K * (R.random() - .5), 12 * K)], fill=(92, 66, 44, 255), width=3 * K)
    for m, n in ((.42, 30), (.68, 28), (.95, 24), (1.15, 12)):
        for i in range(n): a = R.random() * 6.283; r = 104 * R.random() ** .5 * K; feuille(d, c + math.cos(a) * r, c + math.sin(a) * r, (17 + 11 * R.random()) * K, 1.57 + (R.random() - .5) * 1.8, m * (.8 + .4 * R.random()), 5, .34, col if R.random() > .12 else (168, 92, 44))
    pose(f'lierre{k}', im, k * 256, 256, 256, 256)
# rideau : voile creme a jours, plis dessines par la forme
im = Image.new('RGBA', (256 * K, 256 * K), (236, 228, 208, 255)); d = ImageDraw.Draw(im)
for y in range(0, 256, 4): d.line([0, y * K, 256 * K, y * K], fill=(222, 212, 190, 255), width=1)
for x in range(16, 256, 32):
    for y in range(24, 256, 40):
        for i in range(6): a = i * 1.047; d.ellipse([(x + 7 * math.cos(a) - 3.4) * K, (y + 7 * math.sin(a) - 3.4) * K, (x + 7 * math.cos(a) + 3.4) * K, (y + 7 * math.sin(a) + 3.4) * K], fill=(178, 166, 142, 255))
d.rectangle([0, 238 * K, 256 * K, 246 * K], fill=(196, 180, 150, 255)); pose('rideau', im, 512, 0, 256, 256)
im = Image.new('RGBA', (8, 8), (255, 255, 255, 255)); pose('blanc', im, 768, 0, 64, 64)
# croute de pain
n = R.random((64, 64)); n = np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((256, 256), 3)).astype(float) / 255; g = np.array([[[226, 158, 78]]]) * (.72 + .45 * n[..., None]); im = Image.fromarray(np.dstack([g.clip(0, 255), np.full((256, 256), 255)]).astype(np.uint8)); d = ImageDraw.Draw(im)
for x in range(20, 256, 50): d.line([x, 60, x + 34, 196], fill=(246, 214, 150, 255), width=13); d.line([x + 8, 60, x + 42, 196], fill=(150, 88, 38, 255), width=3)
pose('pain', im.filter(ImageFilter.GaussianBlur(1)), 832, 0, 128, 256)
# enseigne : bois peint use, lettres dorees, epi
w, h = 698, 512; im = Image.new('RGBA', (w * 2, h * 2), (86, 42, 26, 255)); d = ImageDraw.Draw(im); OR = (246, 202, 62, 255); F = lambda t, b='DejaVuSerif-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{b}.ttf', t)
d.rounded_rectangle([44, 44, w * 2 - 44, h * 2 - 44], 70, outline=OR, width=16); d.rounded_rectangle([74, 74, w * 2 - 74, h * 2 - 74], 50, outline=(196, 130, 48, 255), width=6)
t = 200
while d.textlength('BOULANGERIE', F(t)) > w * 2 - 230: t -= 2
d.text((w + 5, h + 6), 'BOULANGERIE', font=F(t), fill=(42, 18, 10, 255), anchor='mm'); d.text((w, h), 'BOULANGERIE', font=F(t), fill=OR, anchor='mm')
for s in (-1, 1):
    for i in range(9): u = i / 8; x = w + s * (60 + 250 * u); y = h - 220 - 70 * u; [d.polygon([(x, y), (x + s * 34, y + q * 30 - 14), (x + s * 58, y + q * 14 - 16)], fill=OR) for q in (-1, 1)]
    d.line([w + s * 30, h - 212, w + s * 330, h - 296], fill=OR, width=7)
d.text((w, h + 230), 'pains au levain', font=F(84, 'DejaVuSerif'), fill=(240, 224, 186, 255), anchor='mm')
a = np.array(im.resize((w, h), Image.LANCZOS)).astype(float); src = np.asarray(Image.open(f'{O}/boispeint_c.png').resize((w, w)))[:h].astype(float) / 255; us = np.asarray(Image.open(f'{O}/enduit_c.png').resize((w, w)))[:h].astype(float).mean(2) / 255
a[..., :3] *= (.55 + .6 * src); eg = (us < np.percentile(us, 6))[..., None]; a[..., :3] = np.where(eg, np.array([122, 92, 66]) * (.5 + .6 * src), a[..., :3]); pose('enseigne', Image.fromarray(a.clip(0, 255).astype(np.uint8)), 0, 512, w, h)
at.save(f'{O}/divers_c.png'); json.dump(zones, open(f'{O}/divers.json', 'w'))
