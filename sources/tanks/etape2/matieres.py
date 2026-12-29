"""Prepare les matieres photographiees (ambientCG, CC0) : 2 images chacune.
nom_c.png : couleur ramenee a un gris clair (la teinte vient de l'immeuble), creux deja assombris.
nom_n.png : rouge et vert = relief, bleu = rugosite.   python matieres.py <dossier src> <dossier sortie> [taille]"""
import sys, os, json, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
S, O = sys.argv[1:3]; TA = int(sys.argv[3]) if len(sys.argv) > 3 else 1024; os.makedirs(O, exist_ok=True)
# nom : (depot, matiere, metres couverts, nuances gardees, contraste, force du relief)
M = {'enduit': ('painted-plaster', 'PaintedPlaster015', 2.4, 1.0, 1.0, 1.0), 'bois': ('painted-wood', 'PaintedWood008C', 1.3, .8, 1.15, 1.3),
     'boispeint': ('painted-wood', 'PaintedWood009C', 1.0, .7, 1.1, 1.0), 'tuiles': ('roofing-tiles', 'RoofingTiles012B', 3.25, 1.0, 1.0, 1.0),
     'pierre': ('bricks', 'Bricks024', 2.0, .8, 1.0, 1.0), 'brique': ('bricks', 'Bricks026', 1.15, 1.0, 1.0, 1.0),
     'paves': ('paving-stones', 'PavingStones018', 1.55, 1.3, 1.1, 1.0), 'dalles': ('paving-stones', 'PavingStones017', 2.2, 1.0, 1.2, 1.0)}
info = {}
for n, (d, m, ech, nu, ct, rel) in M.items():
    p = f'{S}/{d}/{m}/1K-JPG/{m}_1K-JPG_'; lit = lambda k, c: np.asarray(Image.open(p + k + '.jpg').convert(c).resize((TA, TA), 3), np.float32) / 255
    c = lit('Color', 'RGB') ** 2.2; moy = c.mean((0, 1)); l = c @ np.array([.2126, .7152, .0722], np.float32); ml = l.mean()
    t = c / moy * ml; t = l[..., None] + (t - l[..., None]) * nu; t = (t / ml); t = np.clip(t, 1e-3, None) ** ct
    if n == 'enduit':   # la peinture ecaillee reste, mais discrete : sinon les taches se repetent
        l2 = t.mean(2); fl = np.stack([np.median(t[..., k]) + gaussian_filter(t[..., k] - np.median(t[..., k]), 40, mode='wrap') * .3 for k in range(3)], 2); e = np.clip((np.median(l2) - l2 - .12) / .2, 0, 1); e = np.clip(gaussian_filter(e, 1.2, mode='wrap') * 1.6, 0, 1)[..., None] * .82; t = t * (1 - e) + fl * e
    if n == 'tuiles': l2 = t.mean(2, keepdims=True); t = t / l2 * np.where(l2 > 1, 1 + (l2 - 1) * .4, l2) ; t = t.mean(2, keepdims=True) + (t - t.mean(2, keepdims=True)) * .8
    ao = lit('AmbientOcclusion', 'L') if os.path.exists(p + 'AmbientOcclusion.jpg') else np.ones((TA, TA), np.float32)
    t = t * ao[..., None] ** .9; t /= t.mean(); g = float(max(1.6, np.percentile(t, 99.3))); t = np.clip(t / g, 0, 1) ** (1 / 2.2)
    nn = lit('NormalGL', 'RGB') * 2 - 1; nn[..., :2] *= rel; nn /= np.linalg.norm(nn, axis=2, keepdims=True); r = lit('Roughness', 'L')
    Image.fromarray((t * 255 + .5).astype(np.uint8)).save(f'{O}/{n}_c.png'); Image.fromarray((np.dstack([nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, r]).clip(0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/{n}_n.png')
    info[n] = dict(gain=round(g, 3), metres=ech, source=m, licence='CC0 ambientCG'); print(n, info[n], 'rugosite', round(float(r.mean()), 2))
json.dump(info, open(f'{O}/matieres.json', 'w'), indent=1)
