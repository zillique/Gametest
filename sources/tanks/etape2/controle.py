"""Verifie les seuils de tous les lots d'un dossier, sans liste a tenir a la main : les immeubles viennent de lots.json. Sort en erreur si un seuil n'est pas tenu ou si une mesure manque.
python controle.py <dossier> [image finie de la place] [image maquette de la place]
Avant : formes.mjs + formes.py, tour.cjs, axe.cjs, appels.cjs, comme dans NOTICE-FABRICANT.md. Les modeles deja acceptes (V1, N1, A1, R1) gardent leurs ecarts connus, affiches « accepte »."""
import sys, json, os, glob, zlib, colorsys, numpy as np; from PIL import Image; from scipy.ndimage import median_filter; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from limites import *; from visible import Visible
S = sys.argv[1]; D = np.load(f'{S}/scene.npz', allow_pickle=True); L = f'{S}/livre'; G = json.load(open(f'{S}/lots.json')); LOTS = G['lots']; p = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../maquette/plan.json'))); Q = {b['id']: b['quartier'] for b in p['immeubles']}; faux = []
def ok(b, quoi, lot=''):
    if b: return 'oui'
    if lot in MODELES: return 'NON, accepte avant ce controle'
    faux.append(f'{lot} {quoi}'.strip()); return 'NON'
def lis(f, d=None): return json.load(open(f)) if os.path.exists(f) else d
def surf(q): n = np.cross(q[1:, :-1] - q[:-1, :-1], q[:-1, 1:] - q[:-1, :-1]); return np.linalg.norm(n, axis=2)
def vus(lot, C, k, P, N, n):   # parmi ces morceaux, ceux qui se voient d'une chaussee : les autres peuvent rester grossiers (visible.py)
    o = np.zeros(n, bool); b = next((q for q in p['immeubles'] if q['id'] == lot), None)
    if b is None: o[C] = True; return o
    q = b['orientation'] % 180 != 0; w, d = (b['profondeur'], b['largeur']) if q else (b['largeur'], b['profondeur']); r = .35; V = Visible(lot).corps([] if b.get('profil') else [(b['x'] - w / 2 + r, 0, b['z'] - d / 2 + r, b['x'] + w / 2 - r, hauteur(b)[0] - .3, b['z'] + d / 2 - r)]); t = np.argsort(k, kind='stable'); deb = np.searchsorted(k[t], np.arange(n + 1))
    for c in C: j = t[deb[c]:deb[c + 1]]; o[c] = V(P[j][None], N[j][None])
    return o
print('lots controles :', ', '.join(LOTS)); absents = [n for n in LOTS if n not in Q and not n.startswith(('sol', 'debris'))]; ok(not absents, f'lots inconnus du plan : {absents}')
for lot in LOTS:
    if f'{lot}_P' not in D: print(lot, 'absent de scene.npz', ok(False, 'absent de scene.npz', lot)); continue
    mini = MINI.get(Q.get(lot), 12); P, x, y, k = (D[f'{lot}_{c}'] for c in 'Pxyk'); W, H = D[f'{lot}_t']; g = np.full((H, W, 3), np.nan); g[y, x] = P; b = np.full((H, W), -1); b[y, x] = k; meme = b[:, 1:] == b[:, :-1]; n = np.bincount(k); gr = np.isin(b, np.where(n > 1500)[0]); e2 = np.linalg.norm(g[:, 1:] - g[:, :-1], axis=2)[meme & gr[:, 1:]]; hy = g[:, 1:, 1][meme & gr[:, 1:]]
    for nom, m_, mi in (('sous 15 m', hy < 15, mini), ('au-dessus', hy >= 15, 4)):
        if m_.sum() > 500: v = 1 / np.median(e2[m_]); print(lot, 'points par metre, grandes surfaces,', nom, round(v, 1), 'au moins', mi, ok(v >= mi - .3, 'lumiere trop grossiere ' + nom, lot))
    # finesse morceau par morceau : surface dont la carte a moins de points que la regle. Le nombre de points d'un cote est arrondi, d'ou les 8 % de tolerance
    m = (b[1:, 1:] == b[:-1, :-1]) & (b[1:, :-1] == b[:-1, 1:]) & (b[1:, 1:] == b[1:, :-1]) & (b[1:, 1:] >= 0); c_ = b[1:, 1:][m]
    if len(c_): s_ = np.nan_to_num(surf(g))[m]; du = np.nan_to_num(np.linalg.norm(g[:-1, 1:] - g[:-1, :-1], axis=2))[m]; dv = np.nan_to_num(np.linalg.norm(g[1:, :-1] - g[:-1, :-1], axis=2))[m]; ai = np.bincount(c_, s_); nb = np.maximum(np.bincount(c_), 1); ec = np.maximum(np.bincount(c_, du), np.bincount(c_, dv)) / nb; y_ = np.bincount(c_, g[1:, 1:, 1][m]) / nb; f_ = ec > 1.08 / np.where(y_ < 15, mini, 4); f_ &= vus(lot, np.where(f_)[0], k, P, D[f'{lot}_N'], len(f_)); v = ai[f_].sum() / ai.sum(); print(lot, 'surface visible sous la regle de finesse :', round(v * 100, 2), '% de', round(ai.sum()), 'm2 ;', int(f_.sum()), 'morceaux sur', int((ai > 0).sum()), ok(v < .005, 'finesse', lot))
    f = f'{S}/lum_{lot}_a.png'
    if os.path.exists(f): a = np.asarray(Image.open(f).convert('L'), float); s = np.abs(a - median_filter(a, 3))[gr if gr.any() else b >= 0]; print(lot, 'grain de la lumiere : ecart moyen', round(s.mean(), 2), 'sur 255 ; points qui sautent de plus de 25 :', round((s > 25).mean() * 100, 2), '%')
    else: print(lot, 'lumiere', ok(False, 'lumiere pas calculee', lot))
    t = LOTS[lot]['triangles']; lim = TRIANGLES.get(Q.get(lot), (30000, 6000, 1500)); lim = DEJA.get(lot, lim); print(lot, 'triangles par niveau', t, 'limite', list(lim[:len(t)]), ok(all(a <= b for a, b in zip(t, lim)), 'triangles', lot)); lot in Q and lot not in AU_CENTRE and print(lot, 'distance au bord', LOTS[lot].get('bord'), ok('bord' in LOTS[lot], 'pas de distance au bord', lot))
# lumiere reduite (demi.py) : reglage accepte, points gardes, et images a 6 m avant et apres (ecart.py)
E_ = lis(f'{S}/sauts/reduction.json', {})
for n in LOTS:
    c = np.load(f'{S}/choix_{n}.npz') if os.path.exists(f'{S}/choix_{n}.npz') and os.path.exists(f'{S}/reduit_{n}.npz') else None
    if c is None or 'points' not in c: print(n, 'lumiere reduite : pas faite', ok(False, 'lumiere pas reduite', n)); continue
    a, b = c['points']; juste = str(c['regle']) == REDUCTION[0] and float(c['seuil']) <= REDUCTION[1]; frais = os.path.exists(f'{S}/lum_{n}_a.png') and int(c['lumiere']) == zlib.crc32(open(f'{S}/lum_{n}_a.png', 'rb').read()); m = E_.get(n)
    print(n, 'lumiere reduite :', round(b / a * 100), '% des points gardes ; reglage', c['regle'], float(c['seuil']), ok(juste, 'reduction plus forte que le reglage accepte'), '; faite sur cette lumiere', ok(frais, 'reduction faite sur une ancienne lumiere'), '; points changes de plus de 8 a 6 m :', 'pas mesure' if m is None else f"{m['plus8']} % ({m['vue']})", ok(m is not None and round(m['plus8'], 1) <= ECART_6M, 'image a 6 m trop changee par la reduction' if m else 'reduction pas regardee a 6 m'))
# places de lumiere : aucune bande sur une autre, aucune hors de la page
B_ = {}
for n, o in LOTS.items():
    for pg, y, h in zip(o.get('pages', [o['page']]), o.get('ys', [o['y']]), o.get('hs', [o['h']])): B_.setdefault(pg, []).append((y, y + h, n))
mal = [(pg, a, b) for pg, l in B_.items() for a, b in zip(sorted(l), sorted(l)[1:] + [(G['page'], 0, 'fin de page')]) if a[1] > b[0]]; print('pages de lumiere', len(B_), '; bandes', sum(len(l) for l in B_.values()), '; bandes l une sur l autre', mal, ok(not mal, 'bandes de lumiere l une sur l autre'))
# formes solides (formes.py)
F = lis(f'{S}/formes/resultat.json', {})
for n in [n for n in LOTS if n in Q]: r = F.get(n); print(n, 'formes solides :', 'pas mesurees' if r is None else f"{r['fautes']} fautes, dont {r['sous_4m']} sous 4 m ; exceptions {r['exceptions']}", ok(r is not None and r['fautes'] == 0, 'formes solides', n))
# vieilles maisons : faces confondues, stores, lampes (formes.py) et jours dans les toits (toits.py)
JO = {k: v for f in sorted(glob.glob(f'{S}/formes/jours_*.json'), key=os.path.getmtime) for k, v in json.load(open(f)).items()}
for n in [n for n in LOTS if n[0] == 'V']: r = F.get(n, {}); q = [r.get('faces'), r.get('plaques'), r.get('stores'), r.get('lampes')]; j = [JO.get(f'{n}_{k}') for k in range(3)]; print(n, 'faces confondues par niveau, murs devant les poutres, stores perces, lampes pas unies :', q, '; jours dans les toits par niveau :', j, ok(q == [[0, 0, 0], [0, 0, 0], 0, 0] and all(v is not None and sum(v) == 0 for v in j), f'finitions de {n}'))
# poids et memoire
if os.path.isdir(L):
    FI = [f for f in os.listdir(L) if os.path.isfile(f'{L}/{f}')]; po = lambda f: os.path.getsize(f'{L}/{f}') / 1e6; som = lambda *m: round(sum(po(f) for f in FI if any(k in f for k in m)), 2); r_ = lambda f: 'reflet_' in f; base = lambda f: not any(k in f for k in ('_1024', '_512', '_256')); som2 = lambda g: sum(po(f) for f in FI if g(f)); AUTRE = .75   # three.js et la page
    debut = som2(base) + som2(lambda f: '_c_512' in f) + som2(lambda f: '_n_256' in f) + som2(lambda f: r_(f) and '_256' in f); suite = som2(lambda f: '_1024' in f or r_(f) and '_512' in f); tel = som2(base) + som2(lambda f: '_512' in f and not r_(f)) + som2(lambda f: r_(f) and '_256' in f)
    print('poids en Mo : formes', som('.glb', '.bin'), '; lumiere', som('page_'), '; premier affichage, three.js compris', round(debut + AUTRE, 2), ok(debut + AUTRE <= 15, 'premier affichage'), '; grandes images en cours de jeu', round(suite, 2), '; telecharge en tout sur ordinateur', round(debut + suite + AUTRE, 2), ok(debut + suite + AUTRE <= 150, 'poids ordinateur'), ', sur telephone', round(tel + AUTRE, 2), ok(tel + AUTRE <= 90, 'poids telephone'))
    print('memoire images en Mo : matieres', round(len([f for f in FI if '_1024' in f]) * 1024 ** 2 * 4 / 3 / 1e6, 1), '; lumiere', round(len([f for f in FI if f.startswith('page')]) * 1024 ** 2 / 1e6, 1), '; reflets en 512', round(len(G['sondes']) * 512 ** 2 * 4 / 3 / 1e6, 1)); print('matieres de rendu pour la ville : 3 (ville, feuilles, verre) ; photos', len(lis(f'{L}/matieres.json', [])), '+ 1 planche')
else: print('livre absent : poids', ok(False, 'livre absent'))
# changement de niveau, camera immobile : tour complet tous les 15 degres (tour.cjs) ; on garde le pire
T = lis(f'{S}/sauts/tour.json', {})
for lot, o in LOTS.items():
    for dist in (31, 76)[:len(o['triangles']) - 1]:
        m = T.get(f'{lot}_{dist}', {}).get('mesures')
        if not m: print(lot, 'changement de detail a', dist, 'm : pas mesure', ok(False, f'changement de detail a {dist} m pas mesure', lot)); continue
        w = max(m, key=lambda q: q['plus8']); print(lot, 'changement de detail a', dist, 'm :', len(m), 'cotes, pire', w['plus8'], '% a', w['angle'], 'degres ; de plus de 16 :', max(q['plus16'] for q in m), '%', ok(w['plus8'] <= 1.11, f'{lot} changement de detail a {dist} m'))
# dans l'axe de chaque rue qui a un immeuble fini (axe.cjs)
A = lis(f'{S}/sauts/axe.json', {}); RUES = {b['rue'] for b in p['immeubles'] if b['id'] in LOTS and b.get('role') == 'rue'}
for sens in [q for q in A if q not in ('limites', 'apparition', 'rues')]: w = max(A[sens], key=lambda q: q['plus8'], default=None); w and print('dans l axe, en venant', sens, ': pire saut', w['plus8'], '% a', w['x'], 'm', ok(w['plus8'] <= 1.11, 'axe, en venant ' + sens))
for r in sorted(RUES): print('rue', r, ': axe', ok(r in A.get('rues', []), f'axe de la rue {r} pas mesure'))
for n, q in A.get('apparition', {}).items(): print('morceaux qui apparaissent,', n, ': le plus proche a', q['plus_proche'], 'm', ok(q['plus_proche'] >= 25, 'apparition ' + n))
a = lis(f'{S}/sauts/appels.json'); print('appels de dessin de la ville, pire vue :', a and a['pire']['ville'], ok(a and a['pire']['ville'] <= a['limite'], 'appels de dessin'))
if len(sys.argv) > 3:
    a, b = (Image.open(f).convert('RGB').resize((1280, 720)) for f in (sys.argv[3], sys.argv[2]))
    for n, z in dict(mur=(228, 205, 262, 250), bois=(140, 290, 345, 302), toit=(220, 90, 400, 130), pierre=(300, 455, 345, 475), volet=(258, 335, 274, 390)).items():
        p_, q = (np.asarray(i.crop(z), float).mean((0, 1)) / 255 for i in (a, b)); h = [colorsys.rgb_to_hsv(*c) for c in (p_, q)]; d = abs(h[0][0] - h[1][0]) * 360; d = min(d, 360 - d); print('couleur de V1,', n, 'maquette', (p_ * 255).astype(int), 'fini', (q * 255).astype(int), 'ecart de teinte', round(d), 'degres', ok(d < 15, 'couleur ' + n), '; saturation', round(h[0][1], 2), round(h[1][1], 2))
print(len(faux), 'fautes', faux if faux else ''); sys.exit(1 if faux else 0)
