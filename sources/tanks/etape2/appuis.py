"""Ce qui doit tenir a quelque chose, dans la rue des neons, mesure sur les triangles du niveau fin : python appuis.py <dossier> N2,N3,...   Sort en erreur a la premiere faute
1. volees : au bout de chaque volee de marches, un sol (palier ou toit) a hauteur de la derniere marche, et le bas de la volee pose sur un sol ;
2. appareils : climatiseurs, boitiers d'antenne et machines du toit enfonces de plus de 5 cm dans une autre piece ;
3. cables : chaque bout de cable ou de tuyau souple a moins de 5 cm d'un appui, ceux de l'immeuble et ceux tendus en travers de la rue (plan.json : cables, linge, fanions)."""
import sys, os, json, math, importlib, numpy as np; ici = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ici); from forge import *; import communs, outils_neons as O
JEU, MARCHE = .05, .32   # cable et enfoncement : 5 cm ; une marche fait 30 cm
def dist(p, T):   # distance d'un point a des triangles
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=1); ok = l > 1e-12; a, b, c, n = a[ok], b[ok], c[ok], n[ok] / l[ok][:, None]
    if not len(a): return 9.
    h = ((p - a) * n).sum(1); q = p - n * h[:, None]; dd = np.all([(np.cross(v - u, q - u) * n).sum(1) >= -1e-9 for u, v in ((a, b), (b, c), (c, a))], 0); e = np.min([np.linalg.norm(u + (v - u) * np.clip(((p - u) * (v - u)).sum(1) / np.maximum(((v - u) ** 2).sum(1), 1e-12), 0, 1)[:, None] - p, axis=1) for u, v in ((a, b), (b, c), (c, a))], 0); return float(np.where(dd, abs(h), e).min())
def touche(T, c, d):   # triangles qui entrent dans la boite (centre c, demi-tailles d), axes de l'immeuble
    T = T - c; ok = ((T.min(1) < d) & (T.max(1) > -d)).all(1); I = np.where(ok)[0]; T = T[I]
    if not len(I): return I
    E = np.roll(T, -1, 1) - T; A = [np.cross(E[:, 0], E[:, 1])[:, None]] + [np.cross(E, np.eye(3)[k]) for k in range(3)]; A = np.concatenate(A, 1); p = np.einsum('tka,tva->tkv', A, T); r = np.einsum('tka,a->tk', abs(A), d); return I[((p.min(2) < r - 1e-9) & (p.max(2) > -r + 1e-9) | (np.linalg.norm(A, axis=2) < 1e-9)).all(1)]
def sol(T, N, x, z, y0, y1):   # part d'une semelle de 50 cm x 50 cm, centree en (x, z), couverte par une surface tournee vers le haut entre y0 et y1
    H = T[(N[:, 1] > .8) & (T[..., 1].min(1) < y1) & (T[..., 1].max(1) > y0)]; n = 0
    for a in np.linspace(-.2, .2, 5):
        for b in np.linspace(-.2, .2, 5):
            q = np.array([x + a, z + b]); P = H[..., [0, 2]]; c = [(P[:, (k + 1) % 3, 0] - P[:, k, 0]) * (q[1] - P[:, k, 1]) - (P[:, (k + 1) % 3, 1] - P[:, k, 1]) * (q[0] - P[:, k, 0]) for k in range(3)]; n += bool((np.all([v >= 0 for v in c], 0) | np.all([v <= 0 for v in c], 0)).any())
    return n / 25
class Temoin(Forge):   # la forge ordinaire, qui note quelle piece de quel outil a dessine chaque triangle
    def __init__(s, *a): super().__init__(*a); s.qui = {}; s.fils = []; s.marches = []; s.boites = []
    def outil(s):
        f = sys._getframe(2); q = None
        while f: q = f.f_code.co_name if isinstance(f.f_locals.get('s'), O.Neon) and f.f_code.co_name not in ('__init__', 'construit', '_nappe') else q; f = f.f_back
        return q or 'construit'
    def pousse(s, *a, **o): super().pousse(*a, **o); s.qui[s.no] = s.outil()
    def tube(s, mat, M, pts, r, col, *a, **o):
        k = getattr(s, 'no', 0); super().tube(mat, M, pts, r, col, *a, **o); R_ = float(np.max(r)); k1 = getattr(s, 'no', 0)
        if mat == 'plastique' and R_ <= .025 and k1 > k: s.fils.append((s.outil(), k, k1, R_, [(M @ [*pts[i], 1])[:3] for i in (0, -1)]))
    def boite(s, mat, M, c, t, *a, **o):
        k = getattr(s, 'no', 0); super().boite(mat, M, c, t, *a, **o); k1 = getattr(s, 'no', 0); q = s.outil()
        if q == 'escalier' and .2 < t[0] < .4 and t[1] < .06 and t[2] > .6: s.marches.append((np.array(c, float), k, k1))
        if q in ('machines', 'antennes') and min(t) > .2: s.boites.append((q, M, np.array(c, float), np.array(t) / 2, k, k1))
def juge(n, f, b, plan, autres):
    faux = []; F = next(q for q in f.reperes); inv = np.linalg.inv(F); loc = lambda P: np.asarray(P) @ inv[:3, :3].T + inv[:3, 3]; T, K = [], []
    for a in f.m.values():
        for p, i, o, d in zip(a['p'], a['i'], a['o'], np.cumsum([0] + [len(p) for p in a['p']])): T.append(p[i - d]); K.append(np.full(len(i), o))
    for j, q in enumerate(f.poses):
        for a in MODELES[q['nom']]['niveaux'][0].values(): i = a['i'].reshape(-1, 3); T.append(a['p'][i] @ q['M'][:3, :3].T + q['M'][:3, 3]); K.append(np.full(len(i), -1 - j))
    T, K = np.concatenate(T), np.concatenate(K); L = loc(T); N = np.cross(L[:, 1] - L[:, 0], L[:, 2] - L[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; nom = lambda k: f.qui[k] if k > 0 else f.poses[-1 - k]['nom']
    # 1. volees : marches qui montent d'une meme hauteur, les unes apres les autres
    V = []; d2 = b['profondeur'] / 2
    for c, k, k1 in f.marches: (V[-1].append((c, k, k1)) if V and abs(c[1] - V[-1][-1][0][1]) < MARCHE and len(V[-1]) < 99 and c[1] > V[-1][-1][0][1] and .05 < abs(c[0] - V[-1][-1][0][0]) < .6 else V.append([(c, k, k1)]))
    for v in V:
        a, e = v[0][0], v[-1][0]; sens = np.sign(e[0] - a[0]); mar = np.zeros(len(K), bool)
        for c, k, k1 in v: mar |= (K > k) & (K <= k1)
        bas, haut = sol(L[~mar], N[~mar], a[0] - sens * .35, d2 + a[2], a[1] - MARCHE, a[1] + .05), sol(L[~mar], N[~mar], e[0] + sens * .42, d2 + e[2], e[1] - .05, e[1] + MARCHE)
        if haut < .9: faux.append(f'volee qui part de {a[1]:.2f} m : rien a son arrivee ({e[0]:.2f} ; {e[1]:.2f} m), sol present a {haut * 100:.0f} %')
        if bas < .5: faux.append(f'volee qui part de {a[1]:.2f} m : rien a son depart, sol present a {bas * 100:.0f} %')
    # 2. appareils
    A = [('climatiseur', q['M'], np.array([0, 0, .19]), np.array([.39, .27, .15]), K == -1 - j, ('clims',)) for j, q in enumerate(f.poses) if q['nom'] == 'clim'] + [(q, M, c, t, (K > k) & (K <= k1), ()) for q, M, c, t, k, k1 in f.boites]
    for q, M, c, t, soi, sien in A:
        m = np.linalg.inv(M); i = np.where(~soi)[0]; i = i[touche(T[i] @ m[:3, :3].T + m[:3, 3], c, t - JEU)]; i = [k for k in i if nom(K[k]) not in sien]
        if i: p = loc((M @ [*c, 1])[:3]); faux.append(f'{q} en ({p[0]:.2f} ; {p[1]:.2f} ; {p[2]:.2f}) enfonce de plus de 5 cm dans : {", ".join(sorted({nom(K[k]) for k in i}))}')
    # 3. cables
    nc = 0
    for q, k, k1, r, bouts in f.fils:
        ap = T[(K <= k) | (K > k1)]
        for p in bouts:
            nc += 1; pr = ap[((ap.min(1) < p + .3) & (ap.max(1) > p - .3)).all(1)]; d = dist(p, pr)
            if d > JEU + r: l = loc(p); faux.append(f'{q} : bout de cable en ({l[0]:.2f} ; {l[1]:.2f} ; {l[2]:.2f}) a {min(d, .3) * 100:.0f} cm ou plus de tout appui')
    w = b['largeur'] / 2; rue = 0
    for g in ('cables', 'linge', 'fanions'):
        for c in plan[g]:
            for p in (c['de'], c['a']):
                l = loc(p)
                if abs(l[0]) <= w and abs(l[2] - d2) < .6: rue += 1; pr = T[((T.min(1) < np.array(p) + .5) & (T.max(1) > np.array(p) - .5)).all(1)]; d = dist(np.array(p, float), pr); autres.append((g, p, n, d)); d > JEU and faux.append(f'{g} de la rue : bout en {p} a {d * 100:.0f} cm de la facade')
    print(f'{n} : {len(V)} volees, {len(A)} appareils, {nc} bouts de cable, {rue} bouts de cable de la rue ; {len(faux)} faute(s)'); [print('    ', q) for q in faux]; return len(faux)
if __name__ == '__main__':
    S, L = sys.argv[1], sys.argv[2].split(','); p = json.load(open(ici + '/../maquette/plan.json')); Z = {}; [Z.update(json.load(open(f'{S}/mat/{q}.json'))) for q in ('divers', 'affiches', 'ruines', 'boutiques', 'neons')]; communs.prepare(Z); n_ = 0; rue = []; ini = O.Neon.__init__
    def note(s, f, *a): ini(s, f, *a); f.reperes = [s.F]; f.regle = None   # la lumiere n'est pas jugee ici
    O.Neon.__init__ = note
    for n in L: b = next(q for q in p['immeubles'] if q['id'] == n); f = Temoin(3, 0); importlib.import_module(n.lower()).construit(f, b, Z, [q for q in p['enseignes'] if q['immeuble'] == n]); n_ += juge(n, f, b, p, rue)
    est = [(g, q) for g in ('cables', 'linge', 'fanions') for c in p[g] for q in (c['de'], c['a']) if 10 < c['de'][0] < 45 and abs(c['de'][2]) < 7]; vus = [(g, q) for g, q, _, _ in rue]; print('cables de la rue :', len(est), 'bouts,', len(vus), 'mesures ; pires ecarts', sorted((round(d * 100, 1), n) for _, _, n, d in rue)[-3:]); [print('      hors des immeubles demandes', q) for q in est if q not in vus]; print('FAUX' if n_ else 'juste', n_); sys.exit(1 if n_ else 0)
