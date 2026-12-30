"""Formes solides : l'immeuble fini compare a la vraie geometrie de la maquette (formes.mjs), jamais a saillies.json, qui est arrondi a 25 cm.
node formes.mjs <dossier> V2,V3   puis   python formes.py <dossier> V2,V3 [image]      Sort en erreur si une forme depasse. image : ecrit <dossier>/formes/<id>_<vue>.png (rouge : depasse, bleu : manque)
Chaque immeuble est regarde des 4 cotes et du dessus, par cases de 5 cm : dans chaque case, jusqu'ou la matiere avance.
Seuils de FICHE-VILLE.md : murs au sol 2 cm ; relief 8 cm entre 0,40 et 1,60 m, 20 cm ailleurs ; 30 cm sur les toits et au-dessus de 15 m ; balcon, auvent, enseigne de la maquette manquant ou deplace : 10 cm. Les avances se comptent depuis le mur de la maquette, etage en avancee compris."""
import sys, os, json, math, numpy as np; from scipy.ndimage import maximum_filter, minimum_filter, label; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from forge import lit_glb; import limites
PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../maquette/plan.json'))); CASE = .05; VIDE = -99.
# exceptions ecrites : {immeuble: [(nom, [x0, y0, z0, x1, y1, z1] dans le repere du monde)]}. Seulement apres avoir refait conduite/saillies.json et relance conduite/controles.mjs (poulie de V6, de M4)
EXCEPTIONS = {}
def fini(S, n):   # triangles du niveau 0 et de ses exemplaires, dans le monde
    out = [a['p'][a['i'].reshape(-1, 3)] for _, a, *_ in lit_glb(f'{S}/{n}_0.glb')]; G = json.load(open(f'{S}/lots.json'))['lots'][n]; D = np.fromfile(f'{S}/{n}.bin', '<f4').reshape(-1, 24); C = {}
    for m, a, *_ in lit_glb(f'{S}/communs.glb'):
        q, k, _ = m.split('.'); C.setdefault(q, []).append(a['p'][a['i'].reshape(-1, 3)]) if k == '0' else 0
    for m, (a, nb) in G['modeles'].items():
        for d in D[a:a + nb]:
            for t in C.get(m, []): t = t.copy(); t[..., 1] += d[19] * np.sin(np.clip(t[..., 0], 0, 1) * math.pi); out.append(t @ d[:12].reshape(4, 3)[:3] + d[9:12])
    return np.concatenate(out).astype(float)
def points(T, pas=CASE * .8):   # semis regulier sur chaque triangle, plus serre qu'une case
    m = np.ceil(np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1) / pas).clip(1).astype(int); out = []
    for k in np.unique(m):
        Q = T[m == k]
        if k > 60 and len(Q):   # grand triangle : coupe en 4
            a, b, c = Q[:, 0], Q[:, 1], Q[:, 2]; d, e, f = (a + b) / 2, (b + c) / 2, (c + a) / 2; out.append(points(np.concatenate([np.stack(t, 1) for t in ((a, d, f), (d, b, e), (f, e, c), (d, e, f))]), pas)); continue
        u, v = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); u, v = u[u + v <= k] / k, v[u + v <= k] / k; out.append((Q[:, None, 0] * (1 - u - v)[None, :, None] + Q[:, None, 1] * u[None, :, None] + Q[:, None, 2] * v[None, :, None]).reshape(-1, 3))
    return np.concatenate(out)
def carte(P, vue, W, H):   # vue 0 a 3 : devant (+z), droite (+x), derriere, gauche ; 4 : dessus. Rend l'avancee par case
    x, y, z = P.T; u, v, h = ((x, y, z), (-z, y, x), (-x, y, -z), (z, y, -x), (x, z, y))[vue]; i, j = np.floor(u / CASE).astype(int) + W // 2, np.floor(v / CASE).astype(int) + (W // 2 if vue == 4 else 0); ok = (i >= 0) & (i < W) & (j >= 0) & (j < (W if vue == 4 else H)); M = np.full((W if vue == 4 else H, W), VIDE); np.maximum.at(M, (j[ok], i[ok]), h[ok]); return M
def avance(v, plan, n):
    h, e = np.histogram(v, np.arange(plan - .3, plan + .305, .005)); g = np.convolve(h, np.ones(4), 'valid'); k = np.where(g > .1 * n)[0]; return e[k[-1] + 3] if len(k) else plan   # 4 pas : 2 cm d'epaisseur
def rond(r): r = round(r / CASE); a = np.arange(-r, r + 1); return a[:, None] ** 2 + a[None] ** 2 <= r * r + .5
def compare(b, A, B, exc=()):
    """A : points finis, B : points de la maquette, dans le repere de l'immeuble. Rend la liste des fautes"""
    d, w = b['profondeur'] / 2, b['largeur'] / 2; mur = limites.hauteur(b)[0]; W = 2 * int((max(w, d) + 6) / CASE); H = int((max(A[:, 1].max(), B[:, 1].max()) + 1) / CASE); F = []; K = {}
    for vue in range(5):
        a, m = carte(A, vue, W, H), carte(B, vue, W, H); y = (np.arange(len(a)) + .5)[:, None] * CASE * np.ones(W); plan = (d, w, d, w, 0)[vue]
        if vue < 4:   # murs au sol : le plan le plus en avant qui couvre un dixieme de la facade sous 2 m
            q = [c[(y > .1) & (y < 2) & (abs(c - plan) < .3)] for c in (a, m)]
            if min(len(v) for v in q) > 400: e = [avance(v, plan, (y[:, :1] * 0 + (y[:, :1] > .1) * (y[:, :1] < 2)).sum() * 2 * (w, d, w, d)[vue] / CASE) for v in q]; K[vue] = e[0] - e[1]; abs(K[vue]) > .0201 and F.append(('mur', vue, abs(K[vue]), 0, 0, 0))
        zone = (y > 15) | (y > mur - .3) if vue < 4 else np.ones_like(a, bool); dep = np.zeros_like(a, bool)
        for z, tol in ((zone, .3), (~zone & (y >= .4) & (y <= 1.6), .08), (~zone & ((y < .4) | (y > 1.6)), .2)):
            if z.any(): dep |= z & (a > maximum_filter(m, footprint=rond(max(tol, .1)), mode='constant', cval=VIDE) + tol + .005) & (a > (plan + tol if vue < 4 else mur - 1))
        M = minimum_filter(m, footprint=rond(.1), mode='constant', cval=VIDE); pres = maximum_filter(a, footprint=rond(.25 if vue < 4 else .3), mode='constant', cval=VIDE); man = (M > plan + .25) & (pres < M - .1 - .2 * zone) if vue < 4 else (M > mur - 1) & (pres < M - .3)
        for nom, q in (('depasse', dep), ('manque', man)):
            L, n = label(q, np.ones((3, 3)))
            for k in range(1, n + 1):
                j, i = np.where(L == k)
                if len(j) < (4 if nom == 'depasse' else 16): continue
                r = m[j, i] if nom == 'depasse' else pres[j, i]; e = (a[j, i] - np.maximum(r, plan if vue < 4 else 0)).max() if nom == 'depasse' else (M[j, i] - np.maximum(r, plan if vue < 4 else 0)).max(); F.append((nom, vue, e, len(j) * CASE ** 2, (i.mean() - W // 2) * CASE, (j.mean() - (W // 2 if vue == 4 else 0)) * CASE))
        K[f'c{vue}'] = (a, dep, man)
    return F, K
VUES = ('devant', 'droite', 'derriere', 'gauche', 'dessus')
def local(b, P): c, s = math.cos(math.radians(b['orientation'])), math.sin(math.radians(b['orientation'])); x, z = P[:, 0] - b['x'], P[:, 2] - b['z']; return np.stack([c * x - s * z, P[:, 1], s * x + c * z], 1)
def hors(P, n):   # retire les gravats du plan, dessines a part dans la maquette, et les exceptions ecrites
    for g in PLAN['gravats']:
        if g['immeuble'] == n: P = P[~((np.hypot(P[:, 0] - g['x'], P[:, 2] - g['z']) < g['r'] + .5) & (P[:, 1] < max(1.6, g['h'] * 1.5)))]
    for _, q in EXCEPTIONS.get(n, []): P = P[~((P >= q[:3]) & (P <= q[3:])).all(1)]
    return P
if __name__ == '__main__':
    S, L = sys.argv[1], sys.argv[2].split(','); p = PLAN; faux = 0; RES = f'{S}/formes/resultat.json'; J = json.load(open(RES)) if os.path.exists(RES) else {}; os.makedirs(f'{S}/formes', exist_ok=True)
    for n in L:
        b = next(q for q in p['immeubles'] if q['id'] == n); F, K = compare(b, local(b, hors(points(fini(S, n)), n)), local(b, points(np.fromfile(f'{S}/formes/{n}.bin', '<f4').reshape(-1, 3, 3).astype(float)))); faux += len(F); bas = int(sum(f[0] == 'mur' or f[1] < 4 and f[5] < 4 for f in F)); J[n] = dict(fautes=len(F), sous_4m=bas, exceptions=[q[0] for q in EXCEPTIONS.get(n, [])]); json.dump(J, open(RES, 'w'))
        print(n, 'murs au sol :', ', '.join(f'{VUES[v]} {K[v] * 100:+.1f} cm' for v in range(4) if v in K), '; exceptions', [q[0] for q in EXCEPTIONS.get(n, [])], ';', len(F), 'fautes, dont', bas, 'sous 4 m', 'NON' if F else 'oui')
        for f in sorted(F, key=lambda f: -f[3])[:30]: print('  ', f[0], 'vu de', VUES[f[1]], ':', round(f[2] * 100), 'cm sur', round(f[3], 2), 'm2, a', round(f[4], 2), 'm du milieu,', 'z' if f[1] == 4 else 'hauteur', round(f[5], 2))
        if 'image' in sys.argv:
            from PIL import Image
            for v in range(5): a, d, m = K[f'c{v}']; o = a > VIDE; g = np.where(o, 60 + 150 * np.clip((a - np.percentile(a[o], 2)) / max(np.ptp(np.percentile(a[o], (2, 99))), .1), 0, 1), 0); I = np.stack([np.where(d, 255, np.where(m, 0, g)), np.where(d | m, 0, g), np.where(m, 255, np.where(d, 0, g))], 2).astype('u1'); Image.fromarray(I if v == 4 else I[::-1]).save(f'{S}/formes/{n}_{VUES[v]}.png')
    sys.exit(1 if faux else 0)
