"""Dessine l'image des petites choses decoupees : fleurs, feuilles, rideaux, enseigne, pains. python divers.py <dossier mat>. Tout est dessine ici, rien de telecharge."""
import sys, math, json, numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
O = sys.argv[1]; K = 3; W = 1024; R = np.random.default_rng(4); at = Image.new('RGBA', (W, W), (0, 0, 0, 0)); zones = {}
def pose(n, im, x, y, w, h):
    im = im.resize((w, h), Image.LANCZOS); a = np.array(im).astype(float)   # couleur etendue sous le vide : pas de lisere sombre
    m = a[..., 3:] / 255; f = np.array(Image.fromarray((a[..., :3] * m).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float); g = np.array(Image.fromarray((m[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float)[..., None] / 255
    moy = (a[..., :3] * m).sum((0, 1)) / max(m.sum(), 1); b = np.where(g > .02, f / np.maximum(g, .02), moy); a[..., :3] = np.where(m > .6, a[..., :3], b); at.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (x, y)); zones[n] = [(x + 1) / W, (y + h - 1) / W, (x + w - 1) / W, (y + 1) / W]
def vide(w, h): im = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def teinte(c, m): return tuple(int(max(0, min(255, v * m))) for v in c) + (255,)
def pixels(n, fn, x, y, w=128, s=3):   # petite image calculee point par point ; fn(x, y) de -1 a 1 -> couleur 0..1, presence
    v, u = np.mgrid[0:w * s, 0:w * s] / (w * s) * 2 - 1; c, a = fn(u, -v); pose(n, Image.fromarray((np.dstack([c.clip(0, 1), a.clip(0, 1)]) * 255).astype(np.uint8), 'RGBA'), x, y, w, w)
G_ = Image.fromarray((R.random((96, 96)) * 255).astype(np.uint8)); grain = np.asarray(G_.resize((384, 384), 3), float) / 255 - .5
def petite_fleur(k):   # cinq petales inegaux, nervures fines, coeur pale
    def fn(x, y):
        c = np.ones((*x.shape, 3)); a = np.zeros(x.shape)
        for i in (0, 2, 4, 1, 3):
            t = i * 1.2566 + k * .7 + R.normal(0, .1); L = .93 * R.uniform(.82, 1.02); l = .4 * R.uniform(.85, 1.1); u = x * np.cos(t) + y * np.sin(t); v = -x * np.sin(t) + y * np.cos(t); q = u / L; b = l * np.sqrt(np.clip(np.sin(np.clip(q, 0, 1) ** 1.25 * 3.1416), 0, 1)) * (1 + .06 * np.sin(q * 23 + i)); m = (np.abs(v) < b) & (q > 0) & (q < 1 - .07 * np.exp(-(v / .07) ** 2)); bord = np.clip((b - np.abs(v)) / .09, 0, 1)
            s = (.62 + .42 * q) * (.72 + .28 * bord) * (1 - .13 * (np.sin(v / np.maximum(b, .05) * 11) > .8) * (q < .75)) * R.uniform(.88, 1.06) + grain * .1; g = np.dstack([s, s * (.97 - .1 * (1 - q)), s * (.97 - .06 * (1 - q))]); c[m] = g[m]; a[m] = 1
        r = np.hypot(x, y); m = r < .1; c[m] = np.array([.95, .9, .62]) * (.8 + .4 * grain[m][:, None]); return c, a
    return fn
def feuille_g(k):   # feuille de geranium : ronde, dentelee, echancree, anneau sombre et nervures
    vert_ = [(.40, .56, .19), (.34, .51, .18), (.48, .60, .20), (.54, .54, .19)][k]
    def fn(x, y):
        y = y + .28; r = np.hypot(x, y); t = np.arctan2(x, y); b = (1.1 - .1 * np.abs(t) ** 1.5 * .3) * (1 - .13 * np.abs(np.sin(t * 3.5 + .1 * k)) ** 3) * (1 + .025 * np.sin(t * 38 + k)); b = b * np.where(np.abs(t) > 2.75, .16, 1) * .86; q = r / b; m = q < 1
        ner = sum(np.exp(-((t - a) * r / .016) ** 2) for a in np.linspace(-2.3, 2.3, 7)) + .5 * sum(np.exp(-((((t - a) * r) - s * np.clip(r - .35, 0, 1) * .5) / .012) ** 2) for a in np.linspace(-2.3, 2.3, 7) for s in (-1, 1)) * (r > .35); an = np.exp(-((q - .6 - grain * .15) / .13) ** 2)
        s = .82 + .2 * np.cos(t * 7) * q * .5 + .3 * grain + .12 * q; c = np.array(vert_) * s[..., None]; c = c * (1 - .38 * an[..., None]) + np.array([.42, .5, .25]) * np.clip(ner, 0, 1)[..., None] * .3; c = c * np.where(q > .93, 1.25, 1)[..., None]
        if k == 3: c = c * (1 - (q > .75)[..., None] * .4) + np.array([.42, .24, .1]) * (q > .75)[..., None] * .4
        return c, m.astype(float)
    return fn
for k in range(4): pixels(f'fleur{k}', petite_fleur(k), k % 2 * 128, k // 2 * 128)
def feuille(d, x, y, r, a0, m, lobes=7, pro=.16, col=(110, 158, 62)):
    q = [(x + math.cos(a0 + t) * r * (1 - pro * abs(math.sin(t * lobes / 2 + 1.57)) - .35 * math.exp(-((t - math.pi) / .35) ** 2)), y + math.sin(a0 + t) * r * (1 - pro * abs(math.sin(t * lobes / 2 + 1.57)) - .35 * math.exp(-((t - math.pi) / .35) ** 2))) for t in np.linspace(0, 6.283, 90)]
    d.polygon([(px + r * .06, py + r * .08) for px, py in q], fill=teinte(col, m * .45)); d.polygon(q, fill=teinte(col, m)); b = (x - math.cos(a0) * r * .6, y - math.sin(a0) * r * .6)
    for t in np.linspace(-1.9, 1.9, 7): e = (x + math.cos(a0 + t) * r * .78, y + math.sin(a0 + t) * r * .78); d.line([b, e], fill=teinte((168, 196, 112), m), width=max(1, int(r * .035)))
c = 128 * K
for k in range(4): pixels(f'feuille{k}', feuille_g(k), 256 + k % 2 * 128, k // 2 * 128)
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
        for i in range(6): a = i * 1.047; d.ellipse([(x + 7 * math.cos(a) - 3.4) * K, (y + 7 * math.sin(a) - 3.4) * K, (x + 7 * math.cos(a) + 3.4) * K, (y + 7 * math.sin(a) + 3.4) * K], fill=(208, 199, 178, 255))
d.rectangle([0, 238 * K, 256 * K, 246 * K], fill=(196, 180, 150, 255)); pose('rideau', im, 512, 0, 256, 256)
im = Image.new('RGBA', (8, 8), (255, 255, 255, 255)); pose('blanc', im, 768, 0, 64, 64)
# feuillage en grappe et tete de geranium entiere, composes avec les dessins ci-dessus
def compose(n, fns, x, y, w=160, k=0):
    S_ = 480; im = Image.new('RGBA', (S_, S_)); q = np.random.default_rng(20 + k); v_, u_ = np.mgrid[0:384, 0:384] / 192 - 1; base = [Image.fromarray((np.dstack([c.clip(0, 1), a.clip(0, 1)]) * 255).astype(np.uint8), 'RGBA') for c, a in (fn(u_, -v_) for fn in fns)]; fe = n.startswith('grappe'); m = 9 if fe else 21
    for i in range(m):
        t = i * 2.4 + q.normal(0, .2); r = math.sqrt((m - 1 - i) / m) * (.62 if fe else .74); e = int(S_ * (.42 if fe else .27) * q.uniform(.85, 1.1)); b = base[i % len(base)].rotate(q.random() * 360, resample=3).resize((e, int(e * (1 - .3 * r))), 3); a = np.asarray(b, float).copy(); a[..., :3] *= ((.45 + .55 * i / m) if fe else (.72 + .3 * i / m)) * q.uniform(.92, 1.06); b = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
        im.paste(b, (int(S_ / 2 + r * math.cos(t) * S_ / 2 - e / 2), int(S_ / 2 + r * math.sin(t) * S_ / 2 - b.size[1] / 2)), b.getchannel('A').point(lambda z: 255 if z > 110 else 0))
    pose(n, im, x, y, w, w)
for k in range(2): compose(f'grappe{k}', [feuille_g(0), feuille_g(1), feuille_g(2)], 700 + k * 161, 512, k=k); compose(f'ombelle{k}', [petite_fleur(j) for j in range(4)], 700 + k * 161, 673, k=k)
# croute de pain : de haut en bas la longueur, de gauche a droite le tour
v, u = np.mgrid[0:512, 0:256]; v, u = v / 512, u / 256; n1, n2, n3 = (np.asarray(Image.fromarray((R.random((a, b)) * 255).astype(np.uint8)).resize((256, 512), 3), float) / 255 - .5 for a, b in ((14, 8), (60, 34), (240, 130))); dos = np.sin(u * 3.1416)
c = np.array([.72, .45, .19])[None, None] * (.62 + .5 * dos + .3 * n1 + .22 * n2 + .16 * n3)[..., None] * np.array([1, .97, .9]) ** (1 - dos)[..., None]; c *= (1 - .45 * np.exp(-np.minimum(v, 1 - v) / .05))[..., None]
for k in range(4): e = (v - .2 - k * .2 - (u - .5) * .3) + .012 * n1; o = np.clip((.33 - np.abs(u - .5 + .05 * n1)) / .1, 0, 1); o = o * o * (3 - 2 * o); f_ = np.exp(-(e / .03) ** 2) * o; c = c * (1 - f_[..., None] * .9) + np.array([.95, .78, .5]) * (.85 + .5 * n3[..., None]) * f_[..., None] * .9; c *= (1 - .55 * np.exp(-((e - .05) / .012) ** 2) * o)[..., None]
fa = np.clip(n1 + n2 * .9 + n3 * .8 - .12, 0, 1)[..., None] * 1.3 * dos[..., None]; c = c * (1 - fa) + np.array([.95, .9, .8]) * fa
im = Image.fromarray((np.dstack([c.clip(0, 1), np.ones(u.shape)]) * 255).astype(np.uint8), 'RGBA'); pose('pain', im, 832, 0, 128, 256)
# deux autres croutes : boule farinee fendue en croix, pain dore a longue fente
def lit_bruit(a, b, w=256, h=512): return np.asarray(Image.fromarray((R.random((a, b)) * 255).astype(np.uint8)).resize((w, h), 3), float) / 255 - .5
pas_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for nom, x_, base, mie in (('pain1', 768, (.60, .33, .13), (.93, .80, .58)), ('pain2', 896, (.82, .54, .21), (.98, .86, .60))):
    m1, m2, m3 = lit_bruit(13, 7), lit_bruit(56, 30), lit_bruit(230, 120); c = np.array(base)[None, None] * (.66 + .46 * dos + .34 * m1 + .2 * m2 + .16 * m3)[..., None]; c *= (1 - .4 * np.exp(-np.minimum(v, 1 - v) / .05))[..., None]
    if nom == 'pain1': fe = np.maximum(np.exp(-((u - .5 + .03 * m1) / .035) ** 2) * pas_(.12, .22, v) * pas_(.88, .78, v), np.exp(-((v - .5 + .03 * m1) / .022) ** 2) * pas_(.1, .24, u) * pas_(.9, .76, u)); fa = np.clip(m1 * .9 + m2 + m3 * .9 + .1, 0, 1)[..., None] * 1.5 * dos[..., None] * (1 - fe[..., None])
    else: fe = np.exp(-((u - .5 + .05 * np.sin(v * 9) + .04 * m1) / .06) ** 2) * pas_(.06, .16, v) * pas_(.94, .84, v); fa = np.clip(m2 + m3 - .28, 0, 1)[..., None] * dos[..., None]
    om_ = np.exp(-((np.abs(fe - .35)) / .12) ** 2) * .35; c = c * (1 - om_[..., None]); c = c * (1 - fe[..., None] * .9) + np.array(mie) * (.86 + .5 * m3 + .2 * m2)[..., None] * fe[..., None] * .9; fa = fa.clip(0, .8); c = c * (1 - fa) + np.array([.95, .91, .82]) * fa
    pose(nom, Image.fromarray((np.dstack([c.clip(0, 1), np.ones(u.shape)]) * 255).astype(np.uint8), 'RGBA'), x_, 256, 128, 256)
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
