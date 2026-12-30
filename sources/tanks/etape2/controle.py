"""Verifie les seuils de l'etape 2 (V1). python controle.py <dossier> <image finie de la place> <image maquette de la place>"""
import sys, json, os, struct, colorsys, numpy as np; from PIL import Image; from scipy.ndimage import median_filter
S, IA, IM = sys.argv[1:4]; D = np.load(f'{S}/scene.npz', allow_pickle=True); ok = lambda b: 'oui' if b else 'NON'; L = f'{S}/livre'
for lot, mini in (('V1', 12), ('N1', 16), ('A1', 12), ('sol_sud', 12), ('R1', 12), ('sol_ouest', 12)):
    P, x, y, k = (D[f'{lot}_{c}'] for c in 'Pxyk'); W, H = D[f'{lot}_t']; g = np.full((H, W, 3), np.nan); g[y, x] = P; b = np.full((H, W), -1); b[y, x] = k; e = np.linalg.norm(g[:, 1:] - g[:, :-1], axis=2)[b[:, 1:] == b[:, :-1]]; e = e[np.isfinite(e) & (e > 0)]; n = np.bincount(k); gr = np.isin(b, np.where(n > 1500)[0]); e2 = np.linalg.norm(g[:, 1:] - g[:, :-1], axis=2)[(b[:, 1:] == b[:, :-1]) & gr[:, 1:]]; hy = g[:, 1:, 1][(b[:, 1:] == b[:, :-1]) & gr[:, 1:]]
    for nom, m_, mi in (('sous 15 m', hy < 15, mini), ('au-dessus', hy >= 15, 4)):
        if m_.sum() > 500: print(lot, 'points par metre, grandes surfaces,', nom, round(1 / np.median(e2[m_]), 1), 'au moins', mi, ok(1 / np.median(e2[m_]) >= mi - .3))
    a = np.asarray(Image.open(f'{S}/lum_{lot}_a.png').convert('L'), float); m = median_filter(a, 3); s = np.abs(a - m)[gr]; print(lot, 'grain de la lumiere : ecart moyen', round(s.mean(), 2), 'sur 255 ; points qui sautent de plus de 25 :', round((s > 25).mean() * 100, 2), '%')
po = lambda f: os.path.getsize(f'{L}/{f}') / 1e6; F = [f for f in os.listdir(L) if os.path.isfile(f'{L}/{f}')]; G = json.load(open(f'{S}/lots.json')); som = lambda *m: round(sum(po(f) for f in F if any(k in f for k in m)), 2)
print('poids en Mo : matieres 512', round(som('_512') - sum(po(f) for f in F if 'reflet_' in f and '_512' in f), 2), '; matieres 1024', som('_1024'), '; formes', som('.glb', '.bin'), '; lumiere', som('page_'), '; reflets', som('reflet_'), '; en tout', round(sum(map(po, F)), 2), '; premier affichage, photos 512 : avec les reflets 256', round(sum(map(po, F)) - som('_1024') - sum(po(f) for f in F if 'reflet_' in f and '_512' in f), 2), ', avec les reflets 512', round(sum(map(po, F)) - som('_1024') - sum(po(f) for f in F if 'reflet_' in f and '_256' in f), 2))
nk = len([f for f in F if '_1024' in f]); print('memoire images en Mo : matieres', round(nk * 1024 ** 2 * 4 / 3 / 1e6, 1), '; lumiere', round(len([f for f in F if f.startswith('page')]) * 1024 ** 2 / 1e6, 1), '; reflets', round(len(G['sondes']) * 1024 ** 2 * 4 / 3 / 1e6, 1))
for n, o in G['lots'].items(): print(n, 'triangles par niveau', o['triangles'], ok(all(a <= b for a, b in zip(o['triangles'], (30000, 6000, 1500)))))
print('matieres de rendu pour la ville : 3 (ville, feuilles, verre) ; photos', len(json.load(open(f'{L}/matieres.json'))), '+ 1 planche')
# changement de niveau, camera immobile : tour complet tous les 15 degres (tour.cjs) ; on garde le pire. Images du pire cote : <dossier>/sauts/<immeuble>_<distance>_<angle>_<niveau>.png
import glob
TOUR = json.load(open(f'{S}/sauts/tour.json'))
for lot in ('V1', 'N1', 'A1', 'R1'):
    for dist, k in ((31, 0), (76, 1)):
        R = []
        for f in glob.glob(f'{S}/sauts/{lot}_{dist}_*_{k}.png'): p, q = (np.asarray(Image.open(x).convert('RGB'), int) for x in (f, f'{f[:-5]}{k + 1}.png')); d = np.abs(p - q).max(2); R.append(((d > 8).mean() * 100, (d > 16).mean() * 100, f.split('_')[-2]))
        if R: w = max(R); print(lot, 'saut a', dist, 'm, pire de', len(R), 'cotes :', w[2], ': points modifies de plus de 8 sur 255 :', round(w[0], 2), '% ; de plus de 16 :', round(max(z[1] for z in R), 2), '%', ok(w[0] <= 1.11), '; tour complet :', len(TOUR[f'{lot}_{dist}']['mesures']), 'cotes, pire', max(m['plus8'] for m in TOUR[f'{lot}_{dist}']['mesures']), '%')
a, b = (Image.open(f).convert('RGB').resize((1280, 720)) for f in (IM, IA))
for n, z in dict(mur=(228, 205, 262, 250), bois=(140, 290, 345, 302), toit=(220, 90, 400, 130), pierre=(300, 455, 345, 475), volet=(258, 335, 274, 390)).items():
    p, q = (np.asarray(i.crop(z), float).mean((0, 1)) / 255 for i in (a, b)); h = [colorsys.rgb_to_hsv(*c) for c in (p, q)]; d = abs(h[0][0] - h[1][0]) * 360; d = min(d, 360 - d); print('couleur', n, 'maquette', (p * 255).astype(int), 'fini', (q * 255).astype(int), 'ecart de teinte', round(d), 'degres', ok(d < 15), '; saturation', round(h[0][1], 2), round(h[1][1], 2))
