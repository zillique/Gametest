"""Transforme la lumiere calculee en images pour la page. python habille.py <dossier> [lots]
lum_<lot>_a.png : lumiere qui rebondit et ciel (racine carree, divisee par le maximum note dans lum.json)
                  transparence = melange des deux prises de l'enduit
lum_<lot>_b.png : rouge = part de soleil, vert = salissure, bleu = mousse, ecailles et eau, transparence = ton des murs et des toits"""
import sys, json, os, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from PIL import Image; from scipy.ndimage import gaussian_filter, map_coordinates
S = sys.argv[1]; D = np.load(f'{S}/scene.npz', allow_pickle=True); f = f'{S}/lum.json'; J = json.load(open(f)) if os.path.exists(f) else {}
G = gaussian_filter(np.random.default_rng(5).random((512, 512)), 1.6, mode='wrap'); G = (G - G.mean()) / G.std()
br = lambda a, b: map_coordinates(G, [(a * 4) % 512, (b * 4) % 512], order=1, mode='grid-wrap')
fbm = lambda a, b: br(a * .5, b * .5) * .65 + br(a * 1.3 + 9, b * 1.3) * .35
def bruit(p):   # le bruit doux qui se calculait en jeu, note ici une fois pour toutes
    h = lambda q: (lambda t: (t[..., 0] * t[..., 1] * t[..., 2] * t.sum(-1)) % 1)(((q * .3183099 + .1) % 1) * 17); i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f); s = 0
    for c in range(8): o = np.array([c & 1, c >> 1 & 1, c >> 2]); s = s + h(i + o) * np.where(o, f, 1 - f).prod(-1)
    return s
MAXN = 8.   # idem pour les neons (LUMIERE.neons dans matiere.js)
MAX = 3.2   # plus forte lumiere notee, la meme pour toute la ville : les cartes de plusieurs immeubles tiennent dans une seule image
from rue import FLAQUES; import ruelle, demi
def pied(lot):   # ombre de contact : un point de sol tous les 8 cm ne suffit pas au pied des blocs, et les points caches dessous se remplissaient de la lumiere d'a cote
    P, N, x, y = (D[f'{lot}_{c}'] for c in 'PNxy'); W, H = D[f'{lot}_t']; f_ = np.ones((H, W)); v = np.ones(len(P)); s = N[:, 1] > .6; I = np.nonzero(s)[0]; Q = P[I]
    for q in json.load(open(f'{S}/morceaux_rue.json')):
        c, d = np.array(q[:3]), np.array(q[3:6]) / 2; r = np.linalg.norm(d) + .3; k = np.nonzero((np.abs(Q[:, 0] - c[0]) < r) & (np.abs(Q[:, 2] - c[2]) < r) & (np.abs(Q[:, 1] - c[1]) < r + .2))[0]
        if not len(k): continue
        R = np.array(q[9:25]).reshape(4, 4).T[:3, :3] if len(q) > 9 else np.eye(3); l = np.abs((Q[k] - c) @ R) - d; e = np.linalg.norm(np.maximum(l, 0), axis=1); po = .05 + .35 * min(2 * d[1], .5); v[I[k]] = np.minimum(v[I[k]], 1 - .62 * np.exp(-(e / po) ** 1.3))
    f_[y, x] = v; return f_
pas = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for lot in [] if sys.argv[2:] == ['pages'] else sys.argv[2:] or [str(q) for q in D['lots']]:   # 'pages' : ne refait que le rangement
    L = np.load(f'{S}/lum_{lot}.npz'); ig, so, va, bl = L['ig'].copy(), L['soleil'].copy(), L['valide'], L['bloc']; H, W = va.shape; A = np.dstack([ig, so, L['neon'] if 'neon' in L else np.zeros_like(ig)]); plein = va.copy(); b2 = bl.copy(); VO = ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))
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
    A[..., :3] = A[..., :3] * .62 + (A[..., :3] @ [.2126, .7152, .0722])[..., None] * .38; A[..., :3] *= [.86, .99, 1.24]   # l'ombre tire vers le bleu, comme sous un ciel d'apres la pluie ; commun a toute la ville
    # creux : un point plus sombre que ses voisins de la meme piece l'est un peu plus encore (avant-toits, stores, volets, appuis)
    li = A[..., :3].sum(2) + .01; fl = li.copy()
    for k_ in range(15):
        su, nb = fl * 1., np.ones((H, W))
        for dy, dx in VO[:4]: m = np.roll(bl, (dy, dx), (0, 1)) == bl; su += np.roll(fl, (dy, dx), (0, 1)) * m; nb += m
        fl = su / nb
        if k_ == 0: li = fl.copy()
    A[..., :3] *= (np.clip(li / fl, .3, 1.15) ** .7)[..., None]
    if len(D[f'{lot}_u']): l_ = A[..., :3] @ [.2126, .7152, .0722]; A[..., :3] *= np.minimum(np.sqrt(l_ ** 2 + .20 ** 2) / np.maximum(l_, .02), 5)[..., None]   # maison ouverte : l'oeil s'habitue au fond des pieces, leurs papiers doivent se lire depuis la rue
    if lot in ('R1', 'sol_ouest'): A *= pied(lot)[..., None]
    NE = A[..., 4:]; NE = NE * 0 if lot[0] == 'R' or lot == 'sol_ouest' or lot.startswith('debris') else NE   # rue des ruines : les neons de l'autre bout de la place y valent en moyenne 0,5 % de la lumiere du jour (mesure a 400 passages) ; leur image ne pesait que du grain, 0,9 Mo ; R2 a R6 : 0,1 a 1,2 % de la lumiere qui rebondit (01/01/2027)
    ig, so = np.maximum(A[..., :3], 0), np.clip(A[..., 3], 0, 1); mx = MAX; Image.fromarray((np.dstack([np.sqrt(np.clip(NE / MAXN, 0, 1)), np.ones((H, W))]) * 255 + .5).astype(np.uint8)).save(f'{S}/lum_{lot}_n.png')
    P, N, x, y = D[f'{lot}_P'], D[f'{lot}_N'], D[f'{lot}_x'], D[f'{lot}_y']; h = P[:, 0] * 1. + P[:, 2] * 1.; mur = np.abs(N[:, 1]) < .4; sale = np.zeros(len(P)); mou = np.zeros(len(P))
    vert = P[:, 1]; n1, n2 = fbm(h, vert), fbm(h * .3 + 3, vert * .3)
    sale += np.where(mur, .13 + .08 * n1 + .1 * n2, .16 + .1 * fbm(P[:, 0], P[:, 2])); sale += mur * (pas(1.25, .15, vert + .28 * n2 + .1 * n1) * .5 + pas(.35, .0, vert + .05 * n1) * .25) * (vert < 3); mou += mur * pas(.55, .0, vert + .1 * n1) * .5 * (N[:, 2] < .3)
    for c in D[f'{lot}_c']:
        a, b, n, lon, fo = c[:3], c[3:6], c[6:9], c[9], c[10]; d = b - a; l = np.linalg.norm(d); d /= l; q = P - a; t = q @ d; q[:, 1] *= 1 if lon > 0 else -1; lon = abs(lon);   # longueur negative : suie qui monte
        k = (t > -.05) & (t < l + .05) & (np.abs(q @ n) < .25) & (q[:, 1] < .02) & (q[:, 1] > -lon * 2.5) & (N @ n > .3); t, v = t[k], -q[k, 1]; r = br(t * 5.5 + a[2] * 3, np.full(len(t), a[1])) * .5 + br(t * 9, v * .15 + a[1]) * .5; sale[k] += fo * np.clip(.22 + .8 * r, 0, 1.5) * np.exp(-v / lon * (1.2 + .5 * br(t * 7, t * 0 + 3)).clip(.5, 3))
    # ecailles et taches de l'enduit, uniques, de quelques centimetres a un metre
    ec = pas(.75, 1.9, fbm(h * .45 + 7, vert * .45) + .35 * br(h * 1.7, vert * 1.7) + .3 * pas(.5, 1.5, -fbm(h * .16, vert * .16 + 4))); mou = np.where(mur & (vert > 3.25), ec * .9, mou)
    toit = (N[:, 1] > .45) & (vert > 4); mou += toit * (pas(.3, 1.5, fbm(P[:, 0] * .8, P[:, 2] * .8 + vert)) * .5) * np.where(N[:, 2] > .2, .35, 1.); sale += toit * .25 * (n1 + 1)
    if len(D[f'{lot}_u']):   # maison eventree : la ou l'enduit et le papier sont tombes ; taches choisies une a une, plus quelques-unes au hasard
        mou = np.where(mur, .08 + ec * .6, 0.)
        for u in D[f'{lot}_u']: d_ = np.linalg.norm(P - u[:3], axis=1) / u[3]; k = d_ < 1.8; mou[k] = np.maximum(mou[k], u[4] * np.clip(1.45 - d_[k] + .4 * fbm(h[k] * 1.3 + u[0], vert[k] * 1.3), 0, 1.15))
        mou = np.where(mur, mou, 0)
    if lot == 'sol_ouest' or lot.startswith('debris'):   # terre et goudron : passages de chenilles le long de la rue, trous pleins d'eau
        pl = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../maquette/plan.json')); X_, Z_ = P[:, 0], P[:, 2]; e = fbm(X_ * .5, Z_ * .5); e2 = fbm(X_ * 1.6, Z_ * 1.6); plat = N[:, 1] > .6; route = (D[f'{lot}_k'] == 0) & (lot == 'sol_ouest')
        tr = sum(np.exp(-((Z_ - s * 1.55 - .25 * np.sin(X_ * .22) - .1 * np.sin(X_ * .7)) / .36) ** 2) for s in (-1, 1)); sale = np.where(route, .1 + .14 * np.clip(e2 + .5, 0, 2) + tr * (.34 + .12 * e2), .2 + .16 * np.clip(e + e2 * .5 + .6, 0, 2)); ea = ruelle.eau(pl, X_, Z_) * 100; mou = np.where(route, np.clip((np.maximum(-5.6 + .5 * np.clip(e + e2, 0, 2) + tr * 1.1, np.where(ea > -8, ea * 1.1 - .2 + .5 * e2, -6)) + 6) / 10, 0, 1), np.where(plat, np.clip(.1 + .06 * e, 0, .25), 0))
    elif lot.startswith('sol'):   # traces des chenilles, humidite, et quelques flaques dans les creux
        import rue, rue_neons; est = lot == 'sol_est'; pl = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../maquette/plan.json')); X_, Z_ = P[:, 0], P[:, 2]; ax = rue_neons.axe(X_) if est else rue.axe(pl)(Z_); lo, tv = (X_, Z_) if est else (Z_, X_); e = fbm(X_ * .5, Z_ * .5); e2 = fbm(X_ * 1.6, Z_ * 1.6); route = D[f'{lot}_k'] == 0
        tr = sum(np.exp(-((tv - ax - s * 1.55 - .12 * np.sin(lo * .35)) / .34) ** 2) for s in (-1, 1)); sale = np.where(route, .1 + .1 * np.clip(e2 + .6, 0, 2) + tr * (.42 + .12 * e2), .18 + .13 * np.clip(e + e2 * .5 + .6, 0, 2)); ni = np.full(len(P), -6.) + .5 * np.clip(e + e2, 0, 2) + tr * .8   # niveau de l'eau en centimetres au-dessus des tetes de paves ; -2,2 : fond des joints
        for fx, fz, rx, rz in rue_neons.FLAQUES if est else FLAQUES:   # creux de la chaussee : contour irregulier donne par les bosses, puis par la hauteur de chaque pave dans matiere.js
            wx, wz = X_ + .5 * fbm(X_ * .9 + 5, Z_ * .9), Z_ + .5 * fbm(X_ * .9, Z_ * .9 + 8); d_ = (1 - np.hypot((wx - fx) / rx, (wz - fz) / rz)) * math.sqrt(rx * rz); ni = np.maximum(ni, np.where(d_ > 0, 4. * (1 - np.exp(-d_ / .3)), d_ * 9.5) + (.9 * e2 + .5 * br(X_ * 3.1, Z_ * 3.1)) * np.exp(-np.abs(d_) / .6))
        mou = np.where(route, np.clip((ni + 6) / 10, 0, 1), np.clip(.1 + .06 * e, 0, .25))   # range de -6 a +4 cm
    te = np.where((toit & (vert > 4))[:, None], P * [1.1, 2.6, 1.1], P * [1.3, .9, 1.3] + 5); B = np.zeros((H, W, 5)); B[..., 0] = so; B[y, x, 3] = bruit(te); B[y, x, 4] = pas(.35, .65, bruit(P * 1.7 + 3)); B[y, x, 1] = np.clip(sale, 0, 1); B[y, x, 2] = np.clip(mou, 0, 1)
    ho = bl < 0
    for _ in range(2):
        for dy, dx in VO[:4]: q = np.roll(ho, (dy, dx), (0, 1)); m = ho & ~q; B[m, 1:] = np.roll(B, (dy, dx), (0, 1))[m, 1:]; ho = ho & ~m
    Image.fromarray((np.dstack([np.sqrt(np.clip(ig / mx, 0, 1)), np.clip(B[..., 4], 0, 1)]) * 255 + .5).astype(np.uint8)).save(f'{S}/lum_{lot}_a.png'); Image.fromarray((np.clip(B[..., :4], 0, 1) * 255 + .5).astype(np.uint8)).save(f'{S}/lum_{lot}_b.png'); J[lot] = dict(max=round(mx, 4), taille=[W, H]); print(lot, J[lot], 'moyenne', ig[va].mean(0).round(2), 'soleil', round(float(so[va].mean()), 2))
json.dump(J, open(f, 'w'))
# une seule image par page de 1024 : tous les lots de la page y ont leur bande
pl = json.load(open(f'{S}/lots.json')); T_ = pl['page']
AVEC = 0   # les dernieres pages sans aucun neon n'ont pas d'image de neons (4 Mo de moins sur la carte) ; leur nombre de pages AVEC est ecrit dans lots.json
for g in range(pl.get('pages', 1)):
    for k in 'abn':
        im = Image.new('RGBA', (T_, T_), dict(a=(128, 128, 128, 128), b=(0, 40, 0, 128), n=(0, 0, 0, 255))[k])
        for n, o in pl['lots'].items():
            for j, (pg, y, h) in enumerate(zip(o.get('pages', [o['page']]), o.get('ys', [o['y']]), o.get('hs', [o['h']]))):   # une tranche par page
                if pg == g: l_ = demi.range_(S, n, k) if os.path.exists(f'{S}/reduit_{n}.npz') else Image.open(f'{S}/lum_{n}_{k}.png'); im.paste(l_.crop((0, j * T_, l_.width, j * T_ + h)), (0, y))
        im.save(f'{S}/page_{g}_{k}.png')
        if k == 'n' and np.asarray(im)[..., :3].max() > 0: AVEC = g + 1
for g in range(AVEC, pl.get('pages', 1)): os.remove(f'{S}/page_{g}_n.png')
pl['neons'] = AVEC; json.dump(pl, open(f'{S}/lots.json', 'w')); print('pages de lumiere', pl.get('pages', 1), ', avec neons', AVEC)
