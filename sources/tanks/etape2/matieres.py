"""Prepare les matieres photographiees (ambientCG, CC0) : 2 images chacune, et les images calculees d'avance qui remplacent tout calcul de motif en jeu.
nom_c.png : couleur ramenee a un gris clair (la teinte vient de l'immeuble), creux deja assombris. enduit_c : la transparence porte le dessin des bords ecailles.
tons_c.png : le ton de chaque pave, sur 4 x 4 fois la photo des paves (6,2 m). fer_c.png : fer noirci et rouille (rouge = metal, vert = eclat de la rouille, bleu = part de rouille).
nom_n.png : rouge et vert = relief, bleu = rugosite.   python matieres.py <dossier src> <dossier sortie> [taille]"""
import sys, os, json, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter, label, distance_transform_edt
S, O = sys.argv[1:3]; TA = int(sys.argv[3]) if len(sys.argv) > 3 else 1024; SAT_PAVES = 1.16; os.makedirs(O, exist_ok=True)
# nom : (depot, matiere, metres couverts, nuances gardees, contraste, force du relief)
M = {'enduit': ('painted-plaster', 'PaintedPlaster015', 2.4, 1.0, 1.0, 1.0), 'bois': ('painted-wood', 'PaintedWood008C', 1.3, .8, 1.15, 1.3),
     'boispeint': ('painted-wood', 'PaintedWood009C', 1.0, .7, 1.1, 1.0), 'tuiles': ('roofing-tiles', 'RoofingTiles012B', 3.25, 1.0, 1.0, 1.0),
     'pierre': ('bricks', 'Bricks024', 2.0, .8, 1.0, 1.0), 'brique': ('bricks', 'Bricks026', 1.15, 1.0, 1.0, 1.0),
     'paves': ('paving-stones', 'PavingStones018', 1.55, .45, 1.15, 1.7), 'dalles': ('paving-stones', 'PavingStones017', 2.2, 1.0, 1.2, 1.0),
     'tole': ('painted-metal', 'PaintedMetal010', 1.9, .5, 1.0, .8), 'carreaux': ('tiles', 'Tiles020', 1.6, .22, 1.15, 1.0),
     'boue': ('ground', 'Ground022', 2.4, .75, 1.1, 1.3)}
info = {}
def bruit(f, g, n=None):   # bruit doux qui se raccorde : f cases par image
    n = n or TA; q = np.random.default_rng(g).random((f, f)); t = np.arange(n) / n * f; i = t.astype(int); u = t - i; u = u * u * (3 - 2 * u); a = q[i][:, i] * (1 - u)[None] + q[i][:, (i + 1) % f] * u[None]; b = q[(i + 1) % f][:, i] * (1 - u)[None] + q[(i + 1) % f][:, (i + 1) % f] * u[None]; return a * (1 - u)[:, None] + b * u[:, None]
pas = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def image(n, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/{n}_c.png')
def paves(p, r):
    """chaque pave a son numero, qui lui donne son ton dans tons_c.png. 0,3 a 0,8 : pave entier ; 0,86 a 1 : pave coupe par le bord de l'image"""
    h = np.asarray(Image.open(p + 'Displacement.jpg').convert('L').resize((TA, TA), 3), float); a = np.asarray(Image.open(p + 'AmbientOcclusion.jpg').convert('L').resize((TA, TA), 3), float) / 255
    k = h - gaussian_filter(h, 34, mode='wrap'); m = (gaussian_filter(k, 2.5, mode='wrap') > -2) & (gaussian_filter(a, 2, mode='wrap') > .86); m = gaussian_filter(m.astype(float), 5, mode='wrap') > .8; g = np.tile(m, (3, 3)); lb, nb = label(g); tl = np.bincount(lb.ravel()); lb = np.where(tl[lb] > 300, lb, 0); i = distance_transform_edt(lb == 0, return_distances=False, return_indices=True); lb = lb[i[0], i[1]]
    c = lb[TA:2 * TA, TA:2 * TA]; bord = set(np.unique(np.r_[c[0], c[-1], c[:, 0], c[:, -1]])); q = np.random.default_rng(2); v = np.zeros(lb.max() + 1); print('paves', len(np.unique(c)), 'dont coupes', len(bord))
    # un pave coupe garde le meme numero des deux cotes : on l'identifie par la place de son centre, ramenee dans l'image
    for z in np.unique(c):
        if z in bord: y, x = np.nonzero(lb == z); cy, cx = int(round(y.mean() % TA)) // 24, int(round(x.mean() % TA)) // 24; v[z] = .86 + .14 * (np.sin(cy * 12.9898 + cx * 78.233) * 43758.5453 % 1)
        else: v[z] = .3 + .5 * q.random()
    return v[c]
for n, (d, m, ech, nu, ct, rel) in M.items():
    p = f'{S}/{d}/{m}/1K-JPG/{m}_1K-JPG_'; lit = lambda k, c: np.asarray(Image.open(p + k + '.jpg').convert(c).resize((TA, TA), 3), np.float32) / 255
    c = lit('Color', 'RGB') ** 2.2; moy = c.mean((0, 1)); l = c @ np.array([.2126, .7152, .0722], np.float32); ml = l.mean()
    t = c / moy * ml; t = l[..., None] + (t - l[..., None]) * nu; t = (t / ml); t = np.clip(t, 1e-3, None) ** ct
    if n == 'enduit':   # les ecailles de la photo sont effacees : elles se repetent. Les vraies, uniques, sont placees par habille.py
        l2 = t.mean(2); fl = np.stack([np.median(t[..., k]) + gaussian_filter(t[..., k] - np.median(t[..., k]), 40, mode='wrap') * .3 for k in range(3)], 2); e = np.clip((np.median(l2) - l2 - .07) / .1, 0, 1); e = np.clip(gaussian_filter(e, 2.2, mode='wrap') * 2.4, 0, 1)[..., None]; t = t * (1 - e) + fl * e
    if n == 'tuiles': l2 = t.mean(2, keepdims=True); t = t / l2 * np.where(l2 > 1, 1 + (l2 - 1) * .4, l2) ; t = t.mean(2, keepdims=True) + (t - t.mean(2, keepdims=True)) * .8
    if n == 'tole':   # tole peinte : la transparence dit ou la peinture a saute ; la rouille est ramenee a un gris, sa couleur vient de matiere.js
        ro_ = np.clip((c[..., 0] - c[..., 2] * 1.35 - .02) / .05, 0, 1); ro_ = gaussian_filter(ro_, .8, mode='wrap'); pe = ro_ < .5; lr = t.mean(2); t = np.where(pe[..., None], t / np.median(lr[pe]), (lr / np.median(lr[~pe]))[..., None] ** .5)
    ao = lit('AmbientOcclusion', 'L') if os.path.exists(p + 'AmbientOcclusion.jpg') else np.ones((TA, TA), np.float32)
    if n == 'enduit': m_ = np.median(t.mean(2)); ao = np.ones_like(ao); t = t * (m_ + (t.mean(2) - m_) * np.where(t.mean(2) < m_, .4, 1))[..., None] / t.mean(2)[..., None]   # le creux des ecailles effacees part aussi
    t = t * ao[..., None] ** (2.2 if n == 'paves' else .9); t /= t.mean(); g = float(max(1.6, np.percentile(t, 99.3))); t = np.clip(t / g, 0, 1) ** (1 / 2.2)
    nn = lit('NormalGL', 'RGB') * 2 - 1; nn[..., :2] *= rel; nn /= np.linalg.norm(nn, axis=2, keepdims=True); r = lit('Roughness', 'L')
    if n == 'paves':   # tons : ocres et bruns surtout, un peu de rose et de gris, ranges sur 4 x 4 fois la photo
        num = paves(p, r)[2::4, 2::4]; T = np.array([(.200, .118, .058), (.108, .068, .042), (.228, .148, .070), (.150, .092, .052), (.178, .108, .064), (.215, .132, .062), (.118, .092, .070), (.094, .070, .050)]) * [1.12, 1.01, .82]; K_ = np.random.default_rng(3).random((4, 4)); lig = []
        for y in range(4): f = [np.where(num < .83, ((num - .3) * 2 + K_[y, x]) % 1, (num - .86) / .14).clip(0, .9999) for x in range(4)]; lig.append(np.hstack([T[(g * 8).astype(int)] * (.78 + .44 * ((g * 7.3 + .2) % 1))[..., None] for g in f]))
        T = np.vstack(lig); T = np.stack([gaussian_filter(T[..., k], .6, mode='wrap') for k in range(3)], 2); lu = T @ [.2126, .7152, .0722]; T = lu[..., None] + (T - lu[..., None]) * SAT_PAVES; image('tons', (np.clip(T, 0, None) / .4) ** (1 / 2.2)); print('tons des paves, moyenne', T.mean((0, 1)).round(3))
    if n == 'enduit': nn[..., :2] *= (1 - .8 * e[..., :1]); r = r * (1 - e[..., 0]) + np.median(r) * e[..., 0]
    if n == 'enduit': t = np.dstack([t, .5 + ((bruit(22, 1) - .5) * .34 + (bruit(74, 2) - .5) * .13 + (bruit(264, 3) - .5) * .07) / .6])   # dessin des bords ecailles : de 3 mm a 10 cm
    if n in ('paves', 'boue'): hh = lit('Displacement', 'L'); a_, b_ = np.percentile(hh, [4, 90]); t = np.dstack([t, np.clip((hh - a_) / (b_ - a_), 0, 1)])   # transparence : hauteur du pave, 0 au fond du joint, 1 sur la tete ; l'eau s'en sert
    if n == 'tole': t = np.dstack([t, 1 - ro_]); print('part rouillee', round(float((~pe).mean()), 3))
    Image.fromarray((t * 255 + .5).astype(np.uint8)).save(f'{O}/{n}_c.png'); Image.fromarray((np.dstack([nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, r]).clip(0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/{n}_n.png')
    info[n] = dict(gain=round(g, 3), metres=ech, source=m, licence='CC0 ambientCG'); print(n, info[n], 'rugosite', round(float(r.mean()), 2))
# acier brosse, calcule ici : stries fines dans la longueur, traces de doigts et de pluie seches. 50 cm de cote
q = np.random.default_rng(21).random((TA, TA)); st = gaussian_filter(q, (90, .7), mode='wrap'); st = (st - st.mean()) / st.std(); s2 = gaussian_filter(q[::-1], (260, 2.4), mode='wrap'); s2 = (s2 - s2.mean()) / s2.std(); ta = bruit(5, 22) * .6 + bruit(17, 23) * .4 - .5; l_ = 1 + .035 * st + .03 * s2 + .10 * ta; g_ = 1.35; image('acier', np.dstack([np.clip(l_ / g_, 0, 1) ** (1 / 2.2)] * 3)); nx = np.clip(st * .035, -.2, .2)
Image.fromarray((np.dstack([nx * .5 + .5, np.full_like(nx, .5), np.clip(.42 + .035 * s2 + .22 * ta, .2, .8)]).clip(0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/acier_n.png'); info['acier'] = dict(gain=g_, metres=.5, source='calcule ici', licence='aucune photo')
ro = pas(.38, .68, bruit(14, 4) * .4 + bruit(55, 5) * .35 + bruit(170, 6) * .3) * .85; image('fer', np.dstack([(.7 + .6 * bruit(50, 7)) * (1 - ro) / 1.3, (.7 + 1.1 * bruit(120, 8)) * ro / 1.8, ro]) ** (1 / 2.2))   # 1 m de cote
json.dump(info, open(f'{O}/matieres.json', 'w'), indent=1)
