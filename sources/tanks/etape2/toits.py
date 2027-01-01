"""Jours dans les maisons : chaque immeuble est dessine sur un fond rose vif, comme dans le jeu : les dos ne comptent que si ville.js les dessine. Un point rose la ou il y a pourtant de la matiere est un jour : on voit le ciel a travers.
python toits.py <dossier> V1,V2,... [image]      8 directions, chacune a 3 hauteurs de regard (de la rue vers le haut, a plat, de dessus), niveaux de detail 0, 1 et 2. Sort en erreur au premier point rose
Trois exigences : 0 point rose a l'interieur du toit (entoure par la maison), de partout, cour comprise ; 0 point rose, meme au bord, sur ce qui se voit d'une chaussee (visible.py), auvents et bas de la maison compris ; et 0 trou franc de plus de 10 cm2 dans la couverture (rien du tout sur le rayon, tuiles ou bois tout autour). sans_dos : juge comme si ville.js ne dessinait pas les dos (la version du 31/12/2026 au matin). tout : liste aussi les vides normaux entre deux pieces.
image : ecrit <dossier>/formes/<id>_rose_<niveau>_<vue>.png pour les vues fautives. Le toit commence a 60 cm sous le haut du mur."""
import sys, os, json, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import formes, limites
from scipy.ndimage import label, binary_dilation, find_objects; from visible import Visible
PAS = (.006, .02, .05); HAUTS = (32, 8, -28); DEUX_FACES = (13, 14, 25, 26, 34, 36, 38)   # taille d'un point en metres, par niveau (moins d'un point d'ecran a 5, 29 et 72 m) ; regard en degres, positif : vers le haut ; familles dessinees des deux cotes (toile, divers, affiche, article, image, boutique : groupe « feuilles » de scene.py)
COUVERTURE = {'bois', 'tuiles', 'terre'}   # un trou entoure seulement de tuiles, de bardeaux ou de bois traverse le toit ; entre deux souches, une descente d'eau et le mur, c'est un vide normal
DOS = 'sans_dos' not in sys.argv and 'CULL_FACE' in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ville.js')).read()   # les dos des vieilles maisons et des exemplaires sont dessines
def couvre(T, W, H, jeu=.08):
    """T : triangles (n, 3, 2) en points d'image. Rend l'image des points couverts ; jeu : bord elargi de 8 centiemes de point, pour que deux faces voisines se touchent"""
    a = T[:, 1] - T[:, 0]; b = T[:, 2] - T[:, 0]; s = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; T = T[abs(s) > 1e-9]; s = s[abs(s) > 1e-9]; T = np.where(s[:, None, None] < 0, T[:, ::-1], T); lo = np.floor(T.min(1) - jeu - .5).astype(int).clip(0); hi = np.ceil(T.max(1) + jeu - .5).astype(int); hi = np.minimum(hi, [W - 1, H - 1]); t = hi - lo + 1; ok = (t > 0).all(1); T, lo, t = T[ok], lo[ok], t[ok]
    e = np.roll(T, -1, 1) - T; l = np.maximum(np.linalg.norm(e, axis=2), 1e-9); n = np.stack([-e[..., 1], e[..., 0]], -1) / l[..., None]; c = (n * T).sum(2) - jeu   # dedans : n . p >= c pour les trois bords
    h = t[:, 1]; k = np.repeat(np.arange(len(T)), h); y = np.arange(h.sum()) - np.repeat(np.cumsum(h) - h, h) + lo[k, 1]; a = lo[k, 0].astype(float); b = a + t[k, 0] - 1; ok = np.ones(len(k), bool)   # ligne par ligne : de la colonne a a la colonne b
    for v in range(3):
        nx, r = n[k, v, 0], c[k, v] - n[k, v, 1] * (y + .5); plat = abs(nx) < 1e-9; ok &= ~plat | (r <= 0); q = r / np.where(plat, 1, nx) - .5; a = np.where(nx > 1e-9, np.maximum(a, np.ceil(q)), a); b = np.where(nx < -1e-9, np.minimum(b, np.floor(q)), b)
    ok &= b >= a; D = np.bincount(y[ok] * (W + 1) + a[ok].astype(int), minlength=(W + 1) * H) - np.bincount(y[ok] * (W + 1) + b[ok].astype(int) + 1, minlength=(W + 1) * H); return np.cumsum(D.reshape(H, W + 1), 1)[:, :W] > 0
def jours(P, F, pas, sol, hauts=HAUTS):
    """rend, pour chaque vue, l'image des points roses. sol : les deux triangles du terrain sous la maison, pour ne pas regarder a travers le plancher depuis sous la terre"""
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); deux = np.isin(F, DEUX_FACES); out = []
    for a in range(8):
        for h in hauts:
            t, p = math.radians(a * 45 + 12), math.radians(h); d = np.array([math.sin(t) * math.cos(p), math.sin(p), math.cos(t) * math.cos(p)]); u = np.array([math.cos(t), 0, -math.sin(t)]); v = np.cross(d, u); v = v if v[1] > 0 else -v
            Q = np.stack([P @ u, P @ v], 2) / pas; o = Q.reshape(-1, 2).min(0) - 2; Q -= o; W, H = np.ceil(Q.reshape(-1, 2).max(0)).astype(int) + 3; bon = (N @ d < 0) | deux | DOS; J = ~(couvre(Q[bon], W, H) | couvre(np.stack([sol @ u, sol @ v], 2) / pas - o, W, H)); pl = J & couvre(Q[~bon], W, H, -.05); out.append((a, h, pl, J, (u, v, d, o)))
    return out
def ou(P, F, vue, j, i, pas, face=False):   # la piece vue de dos au milieu d'un jour : sa famille et sa place
    u, v, d, o = vue; q = (o + [i + .5, j + .5]) * pas; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); s = N @ d; k = np.where(abs(s) > 1e-12 if face else s > 1e-12)[0]; A = np.stack([P[k] @ u, P[k] @ v], 2); c = lambda a, b: (b[:, 0] - a[:, 0]) * (q[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (q[0] - a[:, 0]); g = np.stack([c(A[:, m], A[:, (m + 1) % 3]) for m in range(3)], 1); ok = (g >= -1e-7).all(1) | (g <= 1e-7).all(1); k = k[ok]
    if not len(k): return None
    t = ((P[k, 0] - (u * q[0] + v * q[1])) * N[k]).sum(1) / s[k]; m = t.argmin(); return int(F[k[m]]), u * q[0] + v * q[1] + d * t[m]
if __name__ == '__main__':
    S, L = sys.argv[1], sys.argv[2].split(','); faux = 0; FAM = json.load(open(f'{S}/lots.json'))['familles']; J_ = {}; os.makedirs(f'{S}/formes', exist_ok=True); im = 'image' in sys.argv
    for n in L:
        b = next(q for q in formes.PLAN['immeubles'] if q['id'] == n); mur = limites.hauteur(b)[0] - .6; r_ = .35; q = b['orientation'] % 180 != 0; w, d = (b['profondeur'], b['largeur']) if q else (b['largeur'], b['profondeur']); V = Visible(n).corps([(b['x'] - w / 2 + r_, 0, b['z'] - d / 2 + r_, b['x'] + w / 2 - r_, mur + .3, b['z'] + d / 2 - r_)])
        for k in range(3):
            P, F = formes.tout(S, n, k); O = P.reshape(-1, 3).mean(0) * [1, 0, 1]; q_ = math.radians(b['orientation']); w_, d_ = b['largeur'] / 2 + .6, b['profondeur'] / 2 + .6; sol = np.array([[b['x'] + math.cos(q_) * x + math.sin(q_) * z, 0, b['z'] - math.sin(q_) * x + math.cos(q_) * z] for x, z in ((-w_, -d_), (w_, -d_), (w_, d_), (-w_, -d_), (w_, d_), (-w_, d_))]).reshape(2, 3, 3); tot = [0, 0, 0]; pire = {}; trous = []
            for a, h, R, fond, vue in jours(P - O, F, PAS[k], sol - O):
                # trou franc : rien du tout sur le rayon, et de la matiere tout autour
                T_, nt = label(fond, np.ones((3, 3))); bo = np.unique(np.r_[T_[0], T_[-1], T_[:, 0], T_[:, -1]]); nu = np.bincount(T_.ravel(), minlength=nt + 1); vides = [g for g in range(1, nt + 1) if g not in bo]
                for g, sl in zip(vides, [find_objects(T_)[g - 1] for g in vides]):
                    sl = tuple(slice(max(0, q.start - 2), q.stop + 2) for q in sl); m = T_[sl] == g; an = np.argwhere(binary_dilation(m, np.ones((3, 3)), 2) & ~fond[sl]); an = an[np.linspace(0, len(an) - 1, min(60, len(an))).astype(int)]; w = [ou(P - O, F, vue, j + sl[0].start, i + sl[1].start, PAS[k], True) for j, i in an]; w = [q for q in w if q]
                    if not w or np.median([q[1][1] for q in w]) < mur: continue
                    larg = bool((m[1:, 1:] & m[:-1, 1:] & m[1:, :-1] & m[:-1, :-1]).any()); trous.append((round(float(nu[g] * PAS[k] ** 2 * 1e4), 1), k, a * 45 + 12, h, sorted({FAM[q[0]] for q in w}), formes.local(b, (np.median([q[1] for q in w], 0) + O)[None])[0].round(2).tolist(), larg))
                if not R.any(): continue
                G, nb = label(R, np.ones((3, 3))); te = np.bincount(G.ravel(), minlength=nb + 1)[1:]; ys, xs = np.nonzero(R); un, pr = np.unique(G[ys, xs], return_index=True); C, _ = label(fond & ~R); bord = np.unique(np.r_[C[0], C[-1], C[:, 0], C[:, -1]]); de = np.isin(C, bord[bord > 0]); touche = np.zeros(nb + 1, bool); touche[np.unique(G[binary_dilation(de, np.ones((3, 3))) & R])] = True; garde = np.zeros(nb + 1, bool)
                for g in np.argsort(-te):
                    w = ou(P - O, F, vue, ys[pr[g]], xs[pr[g]], PAS[k])
                    if w is None: continue
                    y = w[1][1]; toit = y >= mur; dedans = toit and not touche[g + 1]; e = V.libres(w[1] + O); rue = len(e) > 0 and (e @ -vue[2]).max() > .9
                    if not (dedans or rue): continue
                    garde[g + 1] = True; tot[0 if dedans else 1 if toit else 2] += te[g]; c = (FAM[w[0]], 'dans le toit' if dedans else 'au toit, vu de la rue' if toit else 'plus bas, vu de la rue'); q = pire.setdefault(c, [0, 0, None]); q[0] += te[g]; q[1] < te[g] and q.__setitem__(slice(1, 3), [te[g], ((formes.local(b, (w[1] + O)[None])[0]).round(2).tolist(), f'vue {a * 45 + 12} {h}')])
                R = garde[G]
                if im and R.any(): from PIL import Image; g = np.where(fond[..., None], 235, 90) * np.ones(3); g[R] = 255, 0, 170; Image.fromarray(g[::-1].astype('u1')).save(f'{S}/formes/{n}_rose_{k}_{a}_{h}.png')
            troues = [q for q in trous if q[0] > 10 and q[6] and set(q[4]) <= COUVERTURE]   # au moins 10 cm2, et deux points de large et de haut
            faux += sum(tot) > 0; J_[f'{n}_{k}'] = [int(t) for t in tot] + [len(troues)]; print(n, 'niveau', k, ': points roses dans le toit', tot[0], ', au bord du toit et vus de la rue', tot[1], ', plus bas et vus de la rue', tot[2], 'NON' if sum(tot) else 'oui', flush=True)
            faux += len(troues) > 0
            for q in sorted(troues, key=lambda q: -q[0])[:12]: print('      trou franc dans la couverture, cm2 :', q, 'NON')
            if 'tout' in sys.argv: [print('      vide entre deux pieces, cm2 :', q) for q in sorted(trous, key=lambda q: -q[0])[:12]]
            for c, q in sorted(pire.items(), key=lambda q: -q[1][0])[:14]: print('     ', *c, ':', q[0], 'points, le plus gros', q[1], 'a', *(q[2] or ()))
    f = f'{S}/formes/jours_{L[0]}.json'; json.dump(J_, open(f, 'w')); sys.exit(1 if faux else 0)
