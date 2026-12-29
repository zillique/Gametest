"""Transforme la lumiere calculee en images pour la page. python habille.py <dossier> [lots]
lum_<lot>_a.png : lumiere qui rebondit et ciel (racine carree, divisee par le maximum note dans lum.json)
lum_<lot>_b.png : rouge = part de soleil, vert = salissure, bleu = mousse et eau"""
import sys, json, os, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter, map_coordinates
S = sys.argv[1]; D = np.load(f'{S}/scene.npz', allow_pickle=True); f = f'{S}/lum.json'; J = json.load(open(f)) if os.path.exists(f) else {}
G = gaussian_filter(np.random.default_rng(5).random((512, 512)), 1.6, mode='wrap'); G = (G - G.mean()) / G.std()
br = lambda a, b: map_coordinates(G, [(a * 4) % 512, (b * 4) % 512], order=1, mode='grid-wrap')
fbm = lambda a, b: br(a * .5, b * .5) * .65 + br(a * 1.3 + 9, b * 1.3) * .35
pas = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for lot in sys.argv[2:] or [str(q) for q in D['lots']]:
    L = np.load(f'{S}/lum_{lot}.npz'); ig, so, va, bl = L['ig'].copy(), L['soleil'].copy(), L['valide'], L['bloc']; H, W = va.shape; A = np.dstack([ig, so]); plein = va.copy(); b2 = bl.copy(); VO = ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))
    # remplit les points caches avec leurs voisins de la meme piece, puis la marge
    for tour in range(400):
        su, nb = np.zeros_like(A), np.zeros((H, W)); marge = tour > 330; cb = b2.copy()
        for dy, dx in VO:
            q = np.roll(plein, (dy, dx), (0, 1)); m = q & ~plein & ((np.roll(b2, (dy, dx), (0, 1)) == b2) if not marge else True); su += np.roll(A, (dy, dx), (0, 1)) * m[..., None]; nb += m
        n = nb > 0
        if not n.any() and marge: break
        A[n] = su[n] / nb[n][:, None]; plein |= n
    # adoucit le grain du calcul a l'interieur de chaque piece seulement
    for _ in range(2):
        su, nb = A * 4., np.full((H, W), 4.)
        for dy, dx in VO:
            q = np.roll(A, (dy, dx), (0, 1)); m = (np.roll(bl, (dy, dx), (0, 1)) == bl) & (np.abs(np.log((q[..., :3].sum(2) + .02) / (A[..., :3].sum(2) + .02))) < .45); w = m * (1. if dy == 0 or dx == 0 else .7); su += q * w[..., None]; nb += w
        s4 = A[..., 3].copy(); A = su / nb[..., None]; A[..., 3] = s4 * .6 + A[..., 3] * .4
    A[..., :3] = A[..., :3] * .5 + (A[..., :3] @ [.2126, .7152, .0722])[..., None] * [1.06, 1., .9] * .5   # rebond un peu moins colore : une surface claire a l'ombre garde sa couleur
    ig, so = np.maximum(A[..., :3], 0), np.clip(A[..., 3], 0, 1); mx = float(np.percentile(ig[va], 99.7)) * 1.05
    P, N, x, y = D[f'{lot}_P'], D[f'{lot}_N'], D[f'{lot}_x'], D[f'{lot}_y']; h = P[:, 0] * 1. + P[:, 2] * 1.; mur = np.abs(N[:, 1]) < .4; sale = np.zeros(len(P)); mou = np.zeros(len(P))
    vert = P[:, 1]; n1, n2 = fbm(h, vert), fbm(h * .3 + 3, vert * .3)
    sale += np.where(mur, .13 + .05 * n1 + .05 * n2, .12 + .06 * fbm(P[:, 0], P[:, 2])); sale += mur * pas(.9, .05, vert + .1 * n1) * .42; mou += mur * pas(.55, .0, vert + .1 * n1) * .5 * (N[:, 2] < .3)
    for c in D[f'{lot}_c']:
        a, b, n, lon, fo = c[:3], c[3:6], c[6:9], c[9], c[10]; d = b - a; l = np.linalg.norm(d); d /= l; q = P - a; t = q @ d; k = (t > -.05) & (t < l + .05) & (np.abs(q @ n) < .25) & (q[:, 1] < .02) & (q[:, 1] > -lon * 2.5) & (N @ n > .3); t, v = t[k], -q[k, 1]; r = br(t * 5.5 + a[2] * 3, np.full(len(t), a[1])) * .5 + br(t * 9, v * .15 + a[1]) * .5; sale[k] += fo * .34 * np.clip(.45 + .5 * r, 0, 1.4) * np.exp(-v / lon * (1.2 + .5 * br(t * 7, t * 0 + 3)).clip(.5, 3))
    toit = (N[:, 1] > .45) & (vert > 4); mou += toit * (pas(.3, 1.5, fbm(P[:, 0] * .8, P[:, 2] * .8 + vert)) * .5) * np.where(N[:, 2] > .2, .35, 1.); sale += toit * .25 * (n1 + 1)
    if lot.startswith('sol'): e = fbm(P[:, 0] * .22, P[:, 2] * .22); mou = pas(1.05, 2.4, e + .35 * fbm(P[:, 0], P[:, 2])) * .95
    B = np.zeros((H, W, 3)); B[..., 0] = so; B[y, x, 1] = np.clip(sale, 0, 1); B[y, x, 2] = np.clip(mou, 0, 1)
    ho = bl < 0
    for _ in range(2):
        for dy, dx in VO[:4]: q = np.roll(ho, (dy, dx), (0, 1)); m = ho & ~q; B[m, 1:] = np.roll(B, (dy, dx), (0, 1))[m, 1:]; ho = ho & ~m
    Image.fromarray((np.sqrt(np.clip(ig / mx, 0, 1)) * 255 + .5).astype(np.uint8)).save(f'{S}/lum_{lot}_a.png'); Image.fromarray((np.clip(B, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{S}/lum_{lot}_b.png'); J[lot] = dict(max=round(mx, 4), taille=[W, H]); print(lot, J[lot], 'moyenne', ig[va].mean(0).round(2), 'soleil', round(float(so[va].mean()), 2))
json.dump(J, open(f, 'w'))
