"""Lumiere reduite APRES le calcul : le calcul reste fin, on range moins de points. python demi.py <dossier> [lots, tous par defaut] [regle] [seuil]
Sans regle : le reglage accepte, REDUCTION et SERRE dans limites.py. Une regle differente sert aux essais seulement, controle.py la refuse.
Chaque morceau (carte seule, ou exemplaire entier) est refait plus petit par moindres carres : l'image relue par la carte graphique, melange de 4 points voisins, colle au mieux a la lumiere fine.
regle 'simple' : moitie au-dessus de 15 m et sur les faces peu vues. 'mesure' : la plus petite taille dont l'ecart reste sous un seuil (racine de la moyenne des carres, sur 255). 'mixte' : les deux, la plus petite gagne. Ecrit choix_<lot>.npz ; puis scene.py (option 'fin' : lumiere entiere), habille.py <dossier> pages, compresse.mjs"""
import sys, os, json, math, numpy as np; from PIL import Image
C_ = {}
def lit(n, m, bloc):   # matrice : m points gardes -> n points fins, avec le melange de la carte graphique
    k = (n, m, bloc)
    if k not in C_:
        x = (np.arange(n) + .5) * m / n - .5 if bloc else np.arange(n) * (m - 1) / max(n - 1, 1); x = np.clip(x, 0, m - 1); i = np.minimum(np.floor(x).astype(int), max(m - 2, 0)); f = x - i; A = np.zeros((n, m)); A[np.arange(n), i] += 1 - f; A[np.arange(n), np.minimum(i + 1, m - 1)] += f; C_[k] = A
    return C_[k]
I_ = {}
deux = lambda A, Q, B: np.einsum('bj,ajk->abk', B, np.tensordot(A, Q, 1), optimize=True)   # un sens puis l'autre
def petit(Q, V, w, h, bloc):   # Q : lignes x colonnes x valeurs ; V : points qui servent
    H, W = Q.shape[:2]; Ay, Ax = lit(H, h, bloc), lit(W, w, bloc)
    if not bloc or V.all():
        for A, k in ((Ay, (H, h, bloc)), (Ax, (W, w, bloc))):
            if k not in I_: I_[k] = np.linalg.solve(A.T @ A + 1e-4 * np.eye(A.shape[1]), A.T)
        q = deux(I_[H, h, bloc], Q, I_[W, w, bloc])
    else:
        k = (H, W, h, w, V.tobytes())
        if k not in I_: M = np.kron(Ay, Ax)[V.ravel()]; I_[k] = np.linalg.solve(M.T @ M + 1e-3 * np.eye(h * w), M.T)
        q = (I_[k] @ (Q[V] - Q[V].mean(0)) + Q[V].mean(0)).reshape(h, w, -1)
    q = np.clip(q, 0, 255); return q, deux(Ay, q, Ax)
def ouvre(S, n): return np.dstack([np.asarray(Image.open(f'{S}/lum_{n}_{k}.png').convert('RGBA'), float) for k in 'abn'])
def vue(A): return np.dstack([255 * np.sqrt(((A[..., c] / 255) ** 2 * 3.2 + A[..., 4] / 255 * s) / (3.2 + s)) for c, s in ((0, 2.2), (1, 2.), (2, 1.7))])   # a peu pres ce que voit l'oeil : lumiere qui rebondit plus soleil
def range_(S, n, k):   # image reduite d'un lot, une fois les tailles choisies
    z = np.load(f'{S}/reduit_{n}.npz'); A = np.asarray(Image.open(f'{S}/lum_{n}_{k}.png').convert('RGBA'), float); bl = np.load(f'{S}/lum_{n}.npz')['bloc'] >= 0; O = np.zeros((int(z['H']), A.shape[1], 4)); O[:] = dict(a=(128, 128, 128, 128), b=(0, 40, 0, 128), n=(0, 0, 0, 255))[k]
    for x, y, w, h, b, x2, y2, w2, h2 in z['r'].astype(int):
        Q = A[y:y + h, x:x + w]; q = Q if (w, h) == (w2, h2) else petit(Q, bl[y:y + h, x:x + w], w2, h2, b)[0]
        if b: O[y2:y2 + h2, x2:x2 + w2] = q
        else: O[y2 - 1:y2 + h2 + 1, x2 - 1:x2 + w2 + 1] = np.pad(q, ((1, 1), (1, 1), (0, 0)), 'edge')
    return Image.fromarray((O + .5).clip(0, 255).astype(np.uint8))
def points_vus(n, P, N):   # points d'ecran par metre, au plus, depuis les chaussees et la place (1080 lignes, champ de 64 degres) ; 0 : jamais vu
    from visible import Visible
    v = Visible(n); out = []
    for p, no in zip(P, N):
        k = np.round((p + no * .4) / .4) * .4; d = v.yeux - k; ok = np.ones(len(d), bool); d = np.where(abs(d) < 1e-6, 1e-6, d); t0 = (v.B[None, :, :3] - k) / d[:, None]; t1 = (v.B[None, :, 3:] - k) / d[:, None]; ok = ~((np.minimum(t0, t1).max(2) < np.maximum(t0, t1).min(2)) & (np.maximum(t0, t1).min(2) > .004) & (np.minimum(t0, t1).max(2) < 1)).any(1); l = np.linalg.norm(d, axis=1); c = d @ no / l; ok &= c > .02; out.append((864 / np.maximum(l[ok], 6) * np.sqrt(c[ok])).max() if ok.any() else 0.)
    return np.array(out)
if __name__ == '__main__':
    from limites import REDUCTION, SERRE; import zlib
    S = sys.argv[1]; LOTS = sys.argv[2].split(',') if len(sys.argv) > 2 else [n for n in json.load(open(f'{S}/lots.json'))['lots'] if os.path.exists(f'{S}/lum_{n}_a.png')]; REGLE = sys.argv[3] if len(sys.argv) > 3 else REDUCTION[0]
    for n in LOTS:
        SEUIL = float(sys.argv[4]) if len(sys.argv) > 4 else SERRE.get(n, REDUCTION[1])
        u = np.load(f'{S}/unites_{n}.npz'); r = u['r'].astype(int); A = ouvre(S, n); V = np.load(f'{S}/lum_{n}.npz')['bloc'] >= 0; f = f'{S}/vus_{n}.npy'
        if not os.path.exists(f): np.save(f, points_vus(n, u['P'], u['N']))
        px = np.load(f); wh = []; er = []; al = []
        for (x, y, w, h, b), pv, bas in zip(r, px, u['bas']):
            Q = A[y:y + h, x:x + w]; v = V[y:y + h, x:x + w]; mi = 4 if b else 2; T = lambda t, s: max(min(mi, t), math.ceil(t * s) if b else math.ceil((t - 1) * s) + 1)
            if REGLE == 'simple': s = .5 if bas >= 15 or pv < 35 else 1.; c = (T(w, s), T(h, s))
            else:
                se = SEUIL * (1. if pv >= 60 else 1.6 if pv >= 20 else 3.); R = vue(Q)[v]; D = Q[v]; c = (w, h)
                def ecart(c): q, z = petit(Q, v, *c, b); e = np.abs(vue(z)[v] - R).max(1); g = np.abs(z[v] - D)[:, [5, 6]].max(1) * .5; n_ = np.abs(z[v] - D)[:, 8:11].max(1); return max(np.sqrt((e ** 2).mean()), np.quantile(e, .98) / 3, np.sqrt((g ** 2).mean()), np.quantile(g, .97) / 3, np.sqrt((n_ ** 2).mean()))
                for s in (.71, .5, .35, .25):   # les deux sens ensemble, puis chacun seul
                    if b and s < .35: break
                    t = (T(w, s), T(h, s))
                    if ecart(t) > se: break
                    c = t
                if not b:
                    for a in (0, 1):
                        for s in (.71, .5, .35, .25, .12, .06):
                            t = list(c); t[a] = min(c[a], T((w, h)[a], s))
                            if t[a] < c[a]:
                                if ecart(t) > se: break
                                c = tuple(t)
                if REGLE == 'mixte' and (bas >= 15 or pv < 35):
                    t = (min(c[0], T(w, .5)), min(c[1], T(h, .5))); c = t if t == c or ecart(t) <= 2.5 * se else c   # moitie, sauf si l'ecart devient vraiment fort
            wh.append(c)
        wh = np.array(wh); m = 2 * (1 - r[:, 4]); av = ((r[:, 2] + m) * (r[:, 3] + m)); ap = ((wh[:, 0] + m) * (wh[:, 1] + m)); np.savez(f'{S}/choix_{n}.npz', wh=wh, r=r, regle=REGLE, seuil=SEUIL, points=[av.sum(), ap.sum()], lumiere=zlib.crc32(open(f'{S}/lum_{n}_a.png', 'rb').read()))
        print(n, REGLE, 'points avant', av.sum(), 'apres', ap.sum(), f'{ap.sum() / av.sum() * 100:.0f} %', {k: (int(av[q].sum()), int(ap[q].sum())) for k, q in dict(exemplaires=r[:, 4] == 1, haut=(r[:, 4] == 0) & (u['bas'] >= 15), bas=(r[:, 4] == 0) & (u['bas'] < 15), peu_vues=px < 35).items()})
