"""Verifie les seuils de l'etape 2 (V1). python controle.py <dossier> <image finie de la place> <image maquette de la place>"""
import sys, json, os, struct, colorsys, numpy as np; from PIL import Image; from scipy.ndimage import median_filter
S, IA, IM = sys.argv[1:4]; D = np.load(f'{S}/scene.npz', allow_pickle=True); ok = lambda b: 'oui' if b else 'NON'; L = f'{S}/livre'
DEBRIS = [f'debris_{i}' for i in range(4)]
for lot, mini in (('V1', 12), ('N1', 16), ('A1', 12), ('sol_sud', 12), ('R1', 12), ('sol_ouest', 12), *((n, 12) for n in DEBRIS)):
    P, x, y, k = (D[f'{lot}_{c}'] for c in 'Pxyk'); W, H = D[f'{lot}_t']; g = np.full((H, W, 3), np.nan); g[y, x] = P; b = np.full((H, W), -1); b[y, x] = k; e = np.linalg.norm(g[:, 1:] - g[:, :-1], axis=2)[b[:, 1:] == b[:, :-1]]; e = e[np.isfinite(e) & (e > 0)]; n = np.bincount(k); gr = np.isin(b, np.where(n > 1500)[0]); e2 = np.linalg.norm(g[:, 1:] - g[:, :-1], axis=2)[(b[:, 1:] == b[:, :-1]) & gr[:, 1:]]; hy = g[:, 1:, 1][(b[:, 1:] == b[:, :-1]) & gr[:, 1:]]
    for nom, m_, mi in (('sous 15 m', hy < 15, mini), ('au-dessus', hy >= 15, 4)):
        if m_.sum() > 500: print(lot, 'points par metre, grandes surfaces,', nom, round(1 / np.median(e2[m_]), 1), 'au moins', mi, ok(1 / np.median(e2[m_]) >= mi - .3))
    a = np.asarray(Image.open(f'{S}/lum_{lot}_a.png').convert('L'), float); m = median_filter(a, 3); s = np.abs(a - m)[gr if gr.any() else b >= 0]; print(lot, 'grain de la lumiere : ecart moyen', round(s.mean(), 2), 'sur 255 ; points qui sautent de plus de 25 :', round((s > 25).mean() * 100, 2), '%')
# finesse de la lumiere, morceau par morceau : surface dont la carte a moins de points que la regle (12 par metre sous 15 m, 4 au-dessus). Le nombre de points d'un cote est arrondi, d'ou les 8 % de tolerance
def surf(q): n = np.cross(q[1:, :-1] - q[:-1, :-1], q[:-1, 1:] - q[:-1, :-1]); return np.linalg.norm(n, axis=2)
for lot in ('R1', 'sol_ouest', *DEBRIS):
    P, x, y, k = (D[f'{lot}_{c}'] for c in 'Pxyk'); W, H = D[f'{lot}_t']; g = np.full((H, W, 3), np.nan); g[y, x] = P; b = np.full((H, W), -1); b[y, x] = k; m = (b[1:, 1:] == b[:-1, :-1]) & (b[1:, :-1] == b[:-1, 1:]) & (b[1:, 1:] == b[1:, :-1]) & (b[1:, 1:] >= 0); s_ = np.nan_to_num(surf(g)) * m; c_ = b[1:, 1:][m]; du = np.nan_to_num(np.linalg.norm(g[:-1, 1:] - g[:-1, :-1], axis=2))[m]; dv = np.nan_to_num(np.linalg.norm(g[1:, :-1] - g[:-1, :-1], axis=2))[m]; ai = np.bincount(c_, s_[m]); nb = np.maximum(np.bincount(c_), 1); ec = np.maximum(np.bincount(c_, du), np.bincount(c_, dv)) / nb; y_ = np.bincount(c_, g[1:, 1:, 1][m]) / nb; re = np.where(y_ < 15, 12, 4); f_ = ec > 1.08 / re; print(lot, 'surface sous la regle de finesse :', round(ai[f_].sum() / ai.sum() * 100, 2), '% de', round(ai.sum()), 'm2 ;', int(f_.sum()), 'morceaux sur', int((ai > 0).sum()), ok(ai[f_].sum() / ai.sum() < .005))
po = lambda f: os.path.getsize(f'{L}/{f}') / 1e6; F = [f for f in os.listdir(L) if os.path.isfile(f'{L}/{f}')]; G = json.load(open(f'{S}/lots.json')); som = lambda *m: round(sum(po(f) for f in F if any(k in f for k in m)), 2)
r_ = lambda f: 'reflet_' in f; base = lambda f: not any(k in f for k in ('_1024', '_512', '_256')); som2 = lambda g: sum(po(f) for f in F if g(f)); AUTRE = .75   # three.js et la page
debut = som2(base) + som2(lambda f: '_c_512' in f) + som2(lambda f: '_n_256' in f) + som2(lambda f: r_(f) and '_256' in f); suite = som2(lambda f: '_1024' in f or r_(f) and '_512' in f); tel = som2(base) + som2(lambda f: '_512' in f and not r_(f)) + som2(lambda f: r_(f) and '_256' in f)
print('poids en Mo : formes', som('.glb', '.bin'), '; lumiere', som('page_'), '; premier affichage, three.js compris', round(debut + AUTRE, 2), ok(debut + AUTRE <= 15), '; grandes images en cours de jeu', round(suite, 2), '; telecharge en tout sur ordinateur', round(debut + suite + AUTRE, 2), ok(debut + suite + AUTRE <= 35), ', sur telephone', round(tel + AUTRE, 2))
nk = len([f for f in F if '_1024' in f]); print('memoire images en Mo : matieres', round(nk * 1024 ** 2 * 4 / 3 / 1e6, 1), '; lumiere', round(len([f for f in F if f.startswith('page')]) * 1024 ** 2 / 1e6, 1), '; reflets', round(len(G['sondes']) * 1024 ** 2 * 4 / 3 / 1e6, 1))
for n, o in G['lots'].items(): print(n, 'triangles par niveau', o['triangles'], ok(all(a <= b for a, b in zip(o['triangles'], (30000, 6000, 1500)))))
print('matieres de rendu pour la ville : 3 (ville, feuilles, verre) ; photos', len(json.load(open(f'{L}/matieres.json'))), '+ 1 planche')
# changement de niveau, camera immobile : tour complet tous les 15 degres (tour.cjs) ; on garde le pire. Images du pire cote : <dossier>/sauts/<immeuble>_<distance>_<angle>_<niveau>.png
import glob
AXE = json.load(open(f'{S}/sauts/axe.json')) if os.path.exists(f'{S}/sauts/axe.json') else {}
for sens in [q for q in AXE if q not in ('limites', 'apparition')]: w = max(AXE[sens], key=lambda q: q['plus8']); print('rue des ruines dans l axe, en venant', sens, ': pire saut', w['plus8'], '% a x', w['x'], ok(w['plus8'] <= 1.11))
for n, q in AXE.get('apparition', {}).items(): print('morceaux qui apparaissent,', n, ': le plus proche a', q['plus_proche'], 'm', ok(q['plus_proche'] >= 25))
TOUR = json.load(open(f'{S}/sauts/tour.json'))
for lot in ('V1', 'N1', 'A1', 'R1', 'sol_ouest', *DEBRIS):
    for dist, k in ((31, 0), (76, 1)):
        R = []
        for f in glob.glob(f'{S}/sauts/{lot}_{dist}_*_{k}.png'): p, q = (np.asarray(Image.open(x).convert('RGB'), int) for x in (f, f'{f[:-5]}{k + 1}.png')); d = np.abs(p - q).max(2); R.append(((d > 8).mean() * 100, (d > 16).mean() * 100, f.split('_')[-2]))
        if R: w = max(R); print(lot, 'saut a', dist, 'm, pire de', len(R), 'cotes :', w[2], ': points modifies de plus de 8 sur 255 :', round(w[0], 2), '% ; de plus de 16 :', round(max(z[1] for z in R), 2), '%', ok(w[0] <= 1.11), '; tour complet :', len(TOUR[f'{lot}_{dist}']['mesures']), 'cotes, pire', max(m['plus8'] for m in TOUR[f'{lot}_{dist}']['mesures']), '%')
a, b = (Image.open(f).convert('RGB').resize((1280, 720)) for f in (IM, IA))
for n, z in dict(mur=(228, 205, 262, 250), bois=(140, 290, 345, 302), toit=(220, 90, 400, 130), pierre=(300, 455, 345, 475), volet=(258, 335, 274, 390)).items():
    p, q = (np.asarray(i.crop(z), float).mean((0, 1)) / 255 for i in (a, b)); h = [colorsys.rgb_to_hsv(*c) for c in (p, q)]; d = abs(h[0][0] - h[1][0]) * 360; d = min(d, 360 - d); print('couleur', n, 'maquette', (p * 255).astype(int), 'fini', (q * 255).astype(int), 'ecart de teinte', round(d), 'degres', ok(d < 15), '; saturation', round(h[0][1], 2), round(h[1][1], 2))
