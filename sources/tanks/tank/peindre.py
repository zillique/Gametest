"""Peint le tank : couleur, creux + rugosite + metal, relief. python peindre.py <dossier> <dossier des matieres ambientCG> [atlas ...]
Tout part de la position reelle de chaque pixel sur le tank : boue en bas, poussiere dessus, usure sur les aretes qui frottent, coulures sous les bords."""
import sys, os, json, math; import numpy as np; from PIL import Image, ImageDraw, ImageFont; from scipy import ndimage as nd
S, MAT = sys.argv[1], sys.argv[2]; quels = sys.argv[3:] or ['A', 'B', 'C']; INF = json.load(open(f'{S}/cartes/infos.json')); os.makedirs(f'{S}/images', exist_ok=True)
PEINT, METAL, CAOUT, TOILE, VERRE, BOIS, NOIR, PHARE, ROUGE, BIDON, CABLE, FILET, CHENILLE, INOX, SOUD = range(15)
lin = lambda c: np.where(np.asarray(c, np.float32) <= .04045, np.asarray(c, np.float32) / 12.92, ((np.asarray(c, np.float32) + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
C255 = lambda r, g, b: lin(np.array([r, g, b]) / 255.).astype(np.float32)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * (t[:, None] if np.ndim(t) == 1 and 3 in (np.shape(a)[-1:] + np.shape(b)[-1:]) else t)   # t : un poids par pixel ; a, b : couleurs ou valeurs
R = np.random.default_rng(11); GR = [R.random((32, 32, 32)).astype(np.float32) for _ in range(4)]
def bruit(p, f, oct=3, g=0):
    """bruit doux, 0 a 1, de frequence f par metre"""
    t = 0; a = 1; s = 0
    for o in range(oct): t = t + a * nd.map_coordinates(GR[(g + o) % 4], (p * f * 2 ** o + 3.7 * o + g * 5.1).T, order=1, mode='grid-wrap'); s += a; a *= .5
    return np.clip((t / s - .5) * 1.7 + .5, 0, 1)
_c = {}
def photo(nom, carte, ppm, metres):
    """matiere photographiee, ramenee a la finesse de l'image du tank"""
    k = (nom, carte, round(ppm), metres)
    if k not in _c:
        d = [d for d in os.listdir(MAT) if os.path.isdir(f'{MAT}/{d}/{nom}')][0]; im = Image.open(f'{MAT}/{d}/{nom}/1K-JPG/{nom}_1K-JPG_{carte}.jpg').convert('RGB'); n = max(32, min(1024, int(ppm * metres))); a = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255; _c[k] = a if carte != 'Color' else lin(a)
    return _c[k]
def tri(p, n, nom, carte, ppm, metres):
    """projection sur trois plans selon l'orientation de la surface"""
    a = photo(nom, carte, ppm, metres); w = np.abs(n) ** 5; w /= w.sum(1, keepdims=True) + 1e-9; out = 0
    for i, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        m = len(a); x = np.floor(p[:, u] / metres * m).astype(int) % m; y = np.floor(-p[:, v] / metres * m).astype(int) % m; out = out + a[y, x] * w[:, i:i + 1]
    return out
POLICE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def pochoir(txt, t=220):
    """texte au pochoir, avec les petits ponts"""
    f = ImageFont.truetype(POLICE, t); b = f.getbbox(txt); im = Image.new('L', (b[2] - b[0] + 20, b[3] - b[1] + 20)); d = ImageDraw.Draw(im); d.text((10 - b[0], 10 - b[1]), txt, font=f, fill=255); x = 10
    for ch in txt: w = f.getlength(ch); d.rectangle([x + w / 2 - t * .017, 0, x + w / 2 + t * .017, 9999], fill=0) if ch.isalnum() and t > 100 else None; x += w
    return np.asarray(im, np.float32) / 255
def decal(p, n, im, c, u, v, haut, prof=.12):
    """projette une image : c centre, u vers la droite, v vers le haut (reperes f, l, z)"""
    c, u, v = (np.asarray(q, float) for q in (c, u, v)); u /= np.linalg.norm(u); v /= np.linalg.norm(v); w = np.cross(u, v); q = p - c; h, L = im.shape; larg = haut * L / h; x = (q @ u) / larg + .5; y = .5 - (q @ v) / haut
    ok = (x > 0) & (x < 1) & (y > 0) & (y < 1) & (np.abs(q @ w) < prof) & (n @ w > .5); o = np.zeros(len(p), np.float32); o[ok] = nd.map_coordinates(im, (y[ok] * h - .5, x[ok] * L - .5), order=1, mode='nearest'); return o
KAKI, KAKI_CLAIR, KAKI_SOMBRE = C255(99, 98, 66), C255(134, 129, 92), C255(58, 58, 40)
BOUE, BOUE2, POUSS, ROUILLE, ROUILLE2, ACIER, APPRET = C255(104, 84, 62), C255(72, 56, 41), C255(150, 135, 108), C255(112, 62, 34), C255(74, 40, 26), C255(128, 124, 118), C255(78, 54, 44)
for A in quels:
    T, ppm = INF[A]['taille'], INF[A]['px_par_metre']; ch = lambda n: np.load(f'{S}/cartes/{n}_{A}.npy').astype(np.float32); pos4, tag4, nor4, cr4, tan4 = (ch(k) for k in ('pos', 'tag', 'nor', 'creux', 'tan')); masque = pos4[..., 3] > .5; I = np.nonzero(masque)
    q = pos4[I]; p = np.stack([-q[:, 1], q[:, 0], q[:, 2]], 1); q = nor4[I][:, :3] * 2 - 1; n = np.stack([-q[:, 1], q[:, 0], q[:, 2]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
    m = np.rint(tag4[I][:, 0] * 16).astype(int); alea, forme = tag4[I][:, 1], tag4[I][:, 2]; ao, ar, cav = cr4[I][:, 0], cr4[I][:, 1], cr4[I][:, 2]
    # lissage leger des creux et des aretes (grain du calcul)
    def flou(v, s): a = np.zeros((T, T), np.float32); a[I] = v; b = nd.gaussian_filter(a, s) / np.maximum(nd.gaussian_filter(masque.astype(np.float32), s), 1e-3); return b[I]
    ao, cav, arete = flou(ao, 1.6), flou(cav, .8), flou(1 - ar, .55)
    haut = sm(.55, .92, n[:, 2]); mur = 1 - np.abs(n[:, 2]); f, l, z = p.T
    b1, b2, b3, b4 = bruit(p, 1.1, 3), bruit(p, 5, 3, 1), bruit(p, 22, 3, 2), bruit(p, 70, 2, 3)
    N = len(p); col = np.zeros((N, 3), np.float32); rug = np.full(N, .6, np.float32); met = np.zeros(N, np.float32); h = np.zeros(N, np.float32)   # h : relief en metres
    EST = lambda *k: np.isin(m, k)
    roues = A == 'C'; rayon = np.hypot(f, z) if roues else None
    # --- peinture ---
    c = np.broadcast_to(KAKI, (N, 3)).copy(); c *= (1 + (alea - .5) * .16)[:, None]; c = mix(c, KAKI_CLAIR, .28 * sm(.45, .8, b1) + .20 * haut * b2); c = mix(c, KAKI_SOMBRE, .22 * sm(.5, .85, 1 - b1) + .10 * b3)
    ph = tri(p, n, 'PaintedMetal012', 'Roughness', ppm, 1.3)[:, 0]; ph2 = tri(p, n, 'SurfaceImperfections003', 'Color', ppm, 1.6)[:, 0]
    ph = (ph - ph.mean()) / (ph.std() + 1e-4); ph2 = (ph2 - ph2.mean()) / (ph2.std() + 1e-4)
    c *= np.clip(1 + .035 * ph + .05 * ph2, .75, 1.25)[:, None]; r = np.clip(.56 + .05 * ph + .06 * ph2 + .10 * (b2 - .5), .36, .8)
    h += (b2 - .5) * .0012 + (b1 - .5) * .003
    if not roues: h += np.where(EST(PEINT) & (haut > .5) & (z > 1.4), (b4 - .5) * .0006, 0)
    # marques inventees, peintes au pochoir et usees
    if A == 'A':
        blanc = decal(p, n, pochoir('27'), (3.02, -.80, 1.02), (0, -1, 0), (-.96, 0, .28), .13) + sum(decal(p, n, pochoir('27'), (-2.18 if s > 0 else -1.05, s * 1.79, 1.03), (-s, 0, 0), (0, 0, 1), .23) for s in (1, -1)) + decal(p, n, pochoir('27'), (-3.24, 0, 1.22), (0, 1, 0), (0, 0, 1), .13, .2)
        blanc += sum(decal(p, n, pochoir(t, 60), c_, u, v, hh) for t, c_, u, v, hh in (('GAZOLE', (-2.55, 1.10, 1.49), (0, -1, 0), (1, 0, 0), .06), ('GAZOLE', (-2.55, -1.10, 1.49), (0, -1, 0), (1, 0, 0), .06), ('NE PAS MONTER', (-1.98, 0, 1.50), (0, -1, 0), (1, 0, 0), .06), ('60 T', (1.50, .62, 1.42), (0, -1, 0), (1, 0, 0), .06), ('24 V', (-3.27, .36, 1.40), (0, -1, 0), (0, 0, 1), .06)))
        for s in (1, -1): blanc = np.maximum(blanc, (np.abs(np.abs(l) - 1.69) < .035) * (f > 3.02) * (f < 3.36) * (n[:, 2] > .2) * (l * s > 0) * EST(PEINT))
    elif A == 'B':
        blanc = sum(decal(p, n, pochoir('27'), (-.19, s * 1.30, 2.055), (-s, 0, 0), (0, -s * .5, .7), .15) + decal(p, n, pochoir('LEVAGE', 60), (.30, s * 1.03, 2.216), (-s, 0, 0), (0, -s, 0), .06) for s in (1, -1)) + decal(p, n, pochoir('NE PAS MARCHER', 60), (-1.52, 0, 2.243), (0, -1, 0), (1, 0, 0), .06)
        t = .95 * (np.abs(f - 5.42) < .015) * (np.hypot(l, z - 1.9) < .13); blanc = np.maximum(blanc, t * EST(PEINT))
    else: blanc = np.zeros(N, np.float32)
    blanc = np.clip(blanc, 0, 1) * EST(PEINT) * sm(.28, .45, b3 * .6 + b4 * .4 + .12); c = mix(c, C255(196, 192, 176), blanc * .85)
    # --- usure des aretes : la ou l'on marche, la ou l'on saisit, la ou ca frotte ---
    if A == 'A': zone = .30 + .55 * sm(.95, .62, z) * (np.abs(l) > 1.70) + .35 * haut * sm(1.1, 1.6, f) * sm(1.0, .6, np.abs(l)) + .35 * (f > 2.9) + .30 * (f < -3.05) + .25 * haut * (f < -1.4)
    elif A == 'B': zone = .34 + .35 * haut * (z > 2.15) + .30 * (f < -2.05) + .20 * (f > 5.0)
    else: zone = np.full(N, .62, np.float32)
    arete0 = arete; arete = np.clip((arete - .85 * flou(arete, .022 * ppm)) * 1.5, 0, 1)   # une tole mince n'est usee que sur son bord
    e = arete * (.55 + .9 * zone); wear = sm(.30, .46, e * .85 + (b3 - .5) * .30 + (b4 - .5) * .22 - .06); appr = sm(.22, .34, e * .85 + (b3 - .5) * .34 + (b4 - .5) * .24)
    eclats = sm(.80, .84, b3 * .55 + b4 * .45 + .10 * (zone - .5) + .05 * haut) * (zone > .3); appr = np.maximum(appr, eclats * .9)
    c = mix(c, KAKI_CLAIR, .55 * sm(.10, .35, arete) * (1 - wear)); c = mix(c, APPRET, appr * .8); c = mix(c, ACIER, wear); r = mix(r, .62, appr); r = mix(r, .43 + .15 * b4, wear); mt = wear * .95; h -= appr * .0005
    # coulures de pluie et de rouille sous les bords, sur les parois
    hx = np.where(np.abs(n[:, 0]) > np.abs(n[:, 1]), l, f); pc = np.stack([hx * 34, forme * 40, z * 1.6], 1); coul = sm(.62, .85, bruit(pc, 1, 2, 1)) * sm(.35, .8, mur); pc2 = np.stack([hx * 60 + 9, forme * 40, z * 1.1], 1); fin = sm(.66, .86, bruit(pc2, 1, 2, 3)) * sm(.35, .8, mur)
    if not roues: c = mix(c, KAKI_SOMBRE * .8, .42 * coul); r = r - .14 * coul; c = mix(c, POUSS, .20 * fin); c = mix(c, ROUILLE, .45 * coul * fin + .30 * sm(.62, .9, coul * b2 + .3 * appr))
    c = mix(c, BOUE2 * .7, .62 * sm(.80, .42, cav) * EST(PEINT)); ok = EST(PEINT, SOUD); col[ok], rug[ok], met[ok] = c[ok], r[ok], mt[ok]
    # soudures : cordon en ecailles
    g = EST(SOUD); s_ = (f * .8 + l + z * .6); h += np.where(g, .0022 * np.abs(np.sin(s_ * math.pi / .012)) + .001 * b4, 0); col[g] = mix(col[g], KAKI_SOMBRE, np.full(g.sum(), .25, np.float32))
    # joints et boulons peints en relief sur le blindage avant et la gaine du canon
    if A == 'B':
        av = (f > .60) & (np.abs(l) > .425) & (np.abs(l) < 1.37) & (z > 1.60) & (z < 2.20) & EST(PEINT) & (np.hypot(l, z - 1.9) > .3); la = np.abs(l); tr = lambda v, w: sm(w, w * .5, np.abs(v))
        j = np.maximum(tr(z - 2.075, .005), tr(z - 1.735, .005)) * av * sm(.80, .84, la) + tr(z - 1.735, .005) * av * (la < .80); bo = sum(sm(.016, .013, np.hypot(la - x, z - y)) for x in (.50, .73, .90, 1.05) for y in (2.115, 1.775, 1.695)) * av
        tb = (f > 1.89) & (f < 5.4) & (np.hypot(l, z - 1.9) < .2) & EST(PEINT); j = np.maximum(j, np.maximum(tr(l, .005) * (np.abs(n[:, 2]) > .5), tr(z - 1.9, .005) * (np.abs(n[:, 1]) > .5)) * tb)
        h += -.004 * j + .005 * np.clip(bo, 0, 1); col = mix(col, KAKI_SOMBRE * .45, .75 * j); col = mix(col, KAKI_CLAIR, .35 * np.clip(bo, 0, 1)); g = np.zeros((T, T), bool); g[I] = (j + bo) > .3; np.save(f'{S}/cartes/peint_B.npy', g)
    # --- autres matieres ---
    def pose(k, c_, r_, m_=0., ph_=None):
        g = EST(k)
        if g.any(): col[g] = (np.broadcast_to(c_, (N, 3)))[g]; rug[g] = np.broadcast_to(r_, N)[g]; met[g] = np.broadcast_to(np.float32(m_), N)[g]
        return g
    rl = tri(p, n, 'Rust004', 'Color', ppm, .9); rr = sm(.45, .75, b2 * .6 + b3 * .4 + .30 * (1 - cav)); mc = C255(118, 114, 110) * (.8 + .4 * b3)[:, None]
    pose(METAL, mix(mix(mc, rl, .75 * rr), ACIER, .8 * sm(.25, .55, arete)), .38 + .35 * rr + .08 * b4 - .1 * sm(.25, .55, arete), 1 - .85 * rr)
    pose(CAOUT, (C255(38, 37, 36) * (.75 + .5 * b3)[:, None]) * (1 + .5 * sm(.2, .5, arete))[:, None], .80 + .10 * b3)
    tn = tri(p, n, 'Fabric028', 'Color', ppm, .5); tl = tn.mean(1); tl = tl / tl.mean(); tc = np.where(((forme * 97).astype(int) % 3)[:, None] == 0, C255(112, 98, 68), np.where(((forme * 97).astype(int) % 3)[:, None] == 1, C255(88, 86, 58), C255(124, 110, 82))); g = pose(TOILE, tc * np.clip(tl, .5, 1.5)[:, None] * (.75 + .35 * b2 + .2 * alea)[:, None], .93); h += np.where(g, (b2 - .5) * .016 + (b3 - .5) * .006, 0)
    fl = np.abs(np.sin(f * 70 + 6 * b2)) * np.abs(np.sin((l + z) * 70 + 6 * b1)); g = pose(FILET, mix(np.where((b3 > .52)[:, None], C255(74, 82, 44), C255(96, 84, 54)), C255(18, 18, 12), sm(.45, .12, fl) * .85), .95); h += np.where(g, fl * .010 + b3 * .02, 0)
    pose(VERRE, C255(14, 26, 30), .05 + .10 * sm(.6, .9, b2)); pose(BOIS, mix(C255(134, 98, 60), C255(84, 60, 38), b3) * (.8 + .4 * np.abs(np.sin(l * 900 + z * 700 + 5 * b2)))[:, None], .72)
    pose(NOIR, C255(15, 15, 15), .75); pose(PHARE, C255(150, 152, 150) * (.7 + .3 * np.abs(np.sin(l * 260)))[:, None], .12, .85); pose(ROUGE, C255(120, 10, 8), .16)
    g = EST(BIDON); cb = mix(np.broadcast_to(C255(74, 82, 56), (N, 3)), ACIER, wear); cb = mix(cb, ROUILLE, appr * .5); pose(BIDON, cb, mix(r, .4, wear), mt)
    pose(CABLE, mix(C255(92, 88, 82) * (.6 + .8 * b4)[:, None], rl, .55 * rr), .50 + .2 * rr, .8 - .5 * rr); pose(INOX, mix(C255(64, 52, 44) * (.7 + .6 * b3)[:, None], C255(16, 14, 13), sm(.3, .8, b2)), .62, .45)
    ce = np.where(arete > .3, 1., 0.) * 0
    # maillons : fer noirci et rouille, poli la ou les roues passent et sur les bouts qui touchent le sol
    if roues:
        poli = (sm(.022, .030, z) * (np.abs(l) < .25) * (n[:, 2] > .7) + sm(.03, .07, z) * (np.abs(l) < .05) * .8 + sm(-.022, -.030, z) * (np.abs(l) > .245) * .7 + sm(.25, .5, arete) * .7); poli = np.clip(poli * (.6 + .7 * b3), 0, 1)
        fer = mix(C255(66, 60, 55) * (.7 + .6 * b3)[:, None], rl, .55 * sm(.4, .7, b2)); pose(CHENILLE, mix(fer, ACIER * 1.1, poli), mix(.68 + .1 * b4, .28 + .12 * b4, poli), mix(.45 * np.ones(N, np.float32), 1., poli))
        g = EST(METAL) & (rayon > .27); u = np.clip(sm(.285, .33, rayon) * (.5 + .8 * b3), 0, 1) * g; col[:] = mix(col, ACIER * 1.1, u); rug[:] = mix(rug, .28, u); met[:] = mix(met, 1., u)   # flancs de dents polis
        for k in range(8): a = 2 * math.pi * k / 8; h += np.where((l > .235) & (l < .262) & (rayon < .056) & EST(PEINT), .006 * sm(.0085, .0065, np.hypot(f - .034 * math.cos(a), z - .034 * math.sin(a))), 0)
    # --- poussiere sur le dessus, boue en bas ---
    lisse_ = EST(VERRE, PHARE, ROUGE, NOIR); garde = 1 - .75 * lisse_
    gph = tri(p, n, 'Ground006', 'Color', ppm, 1.1); gl_ = gph.mean(1); gl_ = np.clip(gl_ / gl_.mean(), .6, 1.4); gd = tri(p, n, 'Ground015', 'Displacement', ppm, 1.2)[:, 0]
    if not roues:
        pou = np.clip(haut * (.16 + .55 * sm(.35, .8, b2 * .6 + b1 * .4)) + .55 * haut * sm(.95, .55, cav) + .10 * sm(-.2, .4, n[:, 2]), 0, .85) * garde * (.8 if A == 'A' else .62)
        col = mix(col, POUSS * gl_[:, None], pou * .72); rug = mix(rug, .90, pou * .8); met = met * (1 - pou * .8); h += pou * .0006 * b4
    if A == 'A':
        ht = 1.02 + .34 * (b1 - .5) + .12 * np.cos((f - .2) * 1.1) - .10; bas_ = sm(ht, ht - .62, z) * (.65 + .7 * b2); arriere = sm(-2.9, -3.2, f) * sm(1.5, .7, z); av = sm(2.95, 3.3, f) * sm(1.35, .9, z); q = np.clip(np.maximum(np.maximum(bas_, .85 * arriere), .75 * av), 0, 1)
        ecl = sm(.70, .76, bruit(p * np.array([1, 1, .55]), 15, 2, 0) + .18 * sm(1.35, .7, z) - .06) * sm(1.45, 1.0, z) * (np.abs(l) > 1.0)
    elif A == 'C':
        k = np.clip(rayon / .32, 0, 1); q = np.where(EST(CHENILLE), .55 * sm(.95, .55, cav) + .25 * b2, np.where(EST(CAOUT), .45 * b2 + .1, np.clip(.25 + .75 * sm(.30, .95, k * .8 + (b2 - .5) * .8) * (l < .21) + .35 * sm(.9, .5, cav), 0, 1))); q = np.where(EST(METAL) & (rayon > .30), q * .3, q); ecl = sm(.66, .72, b3 * .6 + b4 * .4) * .8 * ~EST(CHENILLE)
    else: q = np.zeros(N, np.float32); ecl = sm(.86, .88, b3 * .5 + b4 * .5) * sm(2.1, 1.6, z) * .5 * (f < 2)
    boue = np.maximum(sm(.38, .62, q * .8 + (gd - .5) * .35 + (b3 - .5) * .30 + .10 * (1 - cav)), ecl) * garde; voile = np.clip(q * .75, 0, .7) * garde
    cb = mix(BOUE, BOUE2, np.clip(sm(.35, .75, b2) * .7 + .35 * sm(.8, .4, z), 0, 1) if A == 'A' else .25 + .5 * b2) * gl_[:, None] * (.85 + .3 * gd)[:, None]
    col = mix(col, cb, voile * .60); rug = mix(rug, .88, voile * .7); met = met * (1 - voile * .75); humide = sm(.62, .8, b1 * .5 + b2 * .5) * .5; col = mix(col, cb * (1 - .35 * humide)[:, None], boue * .94); rug = mix(rug, .94 - .35 * humide, boue); met = met * (1 - boue); h += boue * (.0022 + .0035 * gd)
    col *= (1 - .35 * (1 - ao) * ~lisse_)[:, None]
    # --- relief -> normale ---
    H = np.zeros((T, T), np.float32); H[I] = h; idx = nd.distance_transform_edt(~masque, return_distances=False, return_indices=True); H = H[tuple(idx)]; H = nd.gaussian_filter(H, .5); gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * ppm / 2; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * ppm / 2
    t = tan4[I][:, :3] * 2 - 1; t[:, 0] = t[:, 0] - np.clip(gx[I], -.9, .9); t[:, 1] = t[:, 1] - np.clip(gy[I], -.9, .9); t[:, 2] = np.maximum(t[:, 2], .15); t /= np.linalg.norm(t, axis=1, keepdims=True)
    assert np.isfinite(col).all() and np.isfinite(met).all() and np.isfinite(rug).all(), 'valeur impossible dans ' + A
    def ecrit(nom, v):
        a = np.zeros((T, T, 3), np.float32); a[I] = v; a = a[tuple(idx)]; Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(f'{S}/images/{nom}_{A}.png')
    ecrit('couleur', srgb(np.clip(col, 0, 1))); ecrit('orm', np.stack([np.clip(ao ** 1.15, 0, 1), np.clip(rug, .04, 1), np.clip(met, 0, 1)], 1)); ecrit('normale', t * .5 + .5)
    print(A, 'rempli', round(masque.mean(), 3), 'metal', round(float(met.mean()), 3), 'boue', round(float(boue.mean()), 3), 'usure', round(float(wear.mean()), 4), flush=True)
