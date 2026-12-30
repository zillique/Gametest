"""Allege le ciel pour le telechargement : python ciel_leger.py <dossier>   lit ciel_vu.hdr et ciel_lumiere.hdr, ecrit livre/ciel_vu.webp et livre/ciel_doux.webp
Chaque point est range en racine carree, divise par le maximum M du ciel (note dans livre/ciel.json) ; la page refait la lumiere au chargement."""
import sys, os, json, re, numpy as np; from PIL import Image; from scipy.ndimage import zoom
S = sys.argv[1]; os.makedirs(f'{S}/livre', exist_ok=True)
def lit(f):   # image .hdr (Radiance), lignes compressees ou non
    b = open(f, 'rb').read(); m = re.search(rb'-Y (\d+) \+X (\d+)\n', b); h, w = int(m[1]), int(m[2]); d = np.frombuffer(b, np.uint8, offset=m.end()); o = np.empty((h, w, 4), np.uint8); p = 0
    if not (d[0] == 2 and d[1] == 2): o = d[: h * w * 4].reshape(h, w, 4)
    else:
        for y in range(h):
            p += 4
            for c in range(4):
                x = 0
                while x < w:
                    n = int(d[p])
                    if n > 128: o[y, x:x + n - 128, c] = d[p + 1]; x += n - 128; p += 2
                    else: o[y, x:x + n, c] = d[p + 1:p + 1 + n]; x += n; p += 1 + n
    return o[..., :3] * np.exp2(o[..., 3:].astype(float) - 136)
J = {}
for n, src, w, q in (('ciel_vu', 'ciel_vu', 2048, 96), ('ciel_doux', 'ciel_lumiere', 512, 90)):
    a = lit(f'{S}/{src}.hdr'); k = a.shape[1] // w; a = a[: a.shape[0] // k * k].reshape(a.shape[0] // k, k, w, k, 3).mean((1, 3)) if k > 1 else a; M = float(np.percentile(a, 99.99)); e = np.sqrt(np.clip(a / M, 0, 1)) * 255
    e = e + np.random.default_rng(1).uniform(-.5, .5, e.shape[:2])[..., None]; Image.fromarray((e + .5).clip(0, 255).astype(np.uint8)).save(f'{S}/livre/{n}.webp', quality=q, method=6); J[n] = round(M, 4)
    b = (np.asarray(Image.open(f'{S}/livre/{n}.webp').convert('RGB'), float) / 255) ** 2 * M; print(n, a.shape, 'max', round(a.max(), 2), 'M', J[n], os.path.getsize(f'{S}/livre/{n}.webp') / 1e6, 'Mo ; ecart moyen', round(float(np.abs(b - a).mean() / a.mean()) * 100, 2), '%')
json.dump(J, open(f'{S}/livre/ciel.json', 'w'))
