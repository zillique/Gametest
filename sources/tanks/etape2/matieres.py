"""Prepare les matieres photographiees (ambientCG, CC0) : 2 images chacune.
nom_c.png : couleur ramenee a un gris clair (la teinte vient de l'immeuble), creux deja assombris.
nom_n.png : rouge et vert = relief, bleu = rugosite.   python matieres.py <dossier src> <dossier sortie> [taille]"""
import sys, os, json, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter, label, distance_transform_edt
S, O = sys.argv[1:3]; TA = int(sys.argv[3]) if len(sys.argv) > 3 else 1024; os.makedirs(O, exist_ok=True)
# nom : (depot, matiere, metres couverts, nuances gardees, contraste, force du relief)
M = {'enduit': ('painted-plaster', 'PaintedPlaster015', 2.4, 1.0, 1.0, 1.0), 'bois': ('painted-wood', 'PaintedWood008C', 1.3, .8, 1.15, 1.3),
     'boispeint': ('painted-wood', 'PaintedWood009C', 1.0, .7, 1.1, 1.0), 'tuiles': ('roofing-tiles', 'RoofingTiles012B', 3.25, 1.0, 1.0, 1.0),
     'pierre': ('bricks', 'Bricks024', 2.0, .8, 1.0, 1.0), 'brique': ('bricks', 'Bricks026', 1.15, 1.0, 1.0, 1.0),
     'paves': ('paving-stones', 'PavingStones018', 1.55, .45, 1.15, 1.7), 'dalles': ('paving-stones', 'PavingStones017', 2.2, 1.0, 1.2, 1.0)}
info = {}
def paves(p, r):
    """chaque pave a son numero, range dans la transparence : la page lui donne un ton a lui. 0,3 a 0,8 : pave entier ; 0,86 a 1 : pave coupe par le bord de l'image"""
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
    ao = lit('AmbientOcclusion', 'L') if os.path.exists(p + 'AmbientOcclusion.jpg') else np.ones((TA, TA), np.float32)
    if n == 'enduit': m_ = np.median(t.mean(2)); ao = np.ones_like(ao); t = t * (m_ + (t.mean(2) - m_) * np.where(t.mean(2) < m_, .4, 1))[..., None] / t.mean(2)[..., None]   # le creux des ecailles effacees part aussi
    t = t * ao[..., None] ** (2.2 if n == 'paves' else .9); t /= t.mean(); g = float(max(1.6, np.percentile(t, 99.3))); t = np.clip(t / g, 0, 1) ** (1 / 2.2)
    nn = lit('NormalGL', 'RGB') * 2 - 1; nn[..., :2] *= rel; nn /= np.linalg.norm(nn, axis=2, keepdims=True); r = lit('Roughness', 'L')
    if n == 'paves': t = np.dstack([t, paves(p, r)])
    if n == 'enduit': nn[..., :2] *= (1 - .8 * e[..., :1]); r = r * (1 - e[..., 0]) + np.median(r) * e[..., 0]
    Image.fromarray((t * 255 + .5).astype(np.uint8)).save(f'{O}/{n}_c.png'); Image.fromarray((np.dstack([nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, r]).clip(0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/{n}_n.png')
    info[n] = dict(gain=round(g, 3), metres=ech, source=m, licence='CC0 ambientCG'); print(n, info[n], 'rugosite', round(float(r.mean()), 2))
json.dump(info, open(f'{O}/matieres.json', 'w'), indent=1)
