"""Debris de la zone detruite : quelques morceaux communs (brique, pan de mur, dalle), poses exactement aux places, tailles et inclinaisons des debris de la maquette, ceux que la conduite rend solides ou ecrasables."""
import math, os, json, numpy as np
from forge import T, RX, RY, RZ, X, lin, norme, modele, aire, lisse
I4 = np.eye(4); TAILLES = {'S': (.22, .095, .16), 'M': (.42, .18, .30), 'L': (.78, .33, .56)}
def coupe(F_, n, d):   # polyedre coupe par le plan n.x = d ; F_ : liste de faces (points)
    out = []; bord = []
    for p in F_:
        s = p @ n - d; q = []
        for i in range(len(p)):
            j = (i + 1) % len(p)
            if s[i] <= 0: q.append(p[i])
            if s[i] * s[j] < 0: k = s[i] / (s[i] - s[j]); m = p[i] + (p[j] - p[i]) * k; q.append(m); bord.append(m)
        if len(q) > 2: out.append(np.array(q))
    if len(bord) > 2:
        b = np.array(bord); c = b.mean(0); u = norme(np.cross(n, [.3, .5, .81])); v = np.cross(n, u); a = np.arctan2((b - c) @ v, (b - c) @ u); b = b[np.argsort(a)]; b = b[np.r_[True, np.linalg.norm(np.diff(b, axis=0), axis=1) > 1e-6]]; len(b) > 2 and out.append(b)
    return out
def cube(): return [np.array([[(-.5, .5)[i], (-.5, .5)[j], (-.5, .5)[k]] for i, j, k in f], float) for f in ([(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)])]
def morceau(taille, mat, graine, coupes, dens, garde, sec=None):
    """garde : niveaux ou le morceau est dessine ; sec : matiere du dessus (enduit reste colle sur la brique)"""
    E = np.array(TAILLES[taille])
    def fab(f):
        q = np.random.default_rng(graine); F_ = cube(); L = []
        for i in range(coupes): n = norme(q.normal(0, 1, 3) * [1, .8, 1]); n = norme(np.sign(n) * np.maximum(abs(n), .25)); L.append((n, abs(n).sum() * .5 * q.uniform(.60, .82)))
        for n, d in L: F_ = coupe(F_, n, d)
        simple = cube()
        for n, d in L[:1 if taille == 'L' and f.niv < 2 else 0]: simple = coupe(simple, n, d)
        def plan_(p):
            p = np.asarray(p); c = p.mean(0); n = norme(np.cross(p[1] - p[0], p[2] - p[0]) + 1e-12); n = n if n @ c > 0 else -n; u = norme(p[1] - p[0]); return c, n, u, np.cross(n, u)
        def habit(n):   # pan de mur : l'enduit garde la couleur de la piece ou de la facade, la brique cassee dessous reste rouge
            if sec: return (sec + '*', np.ones(3)) if n[1] > .5 or n[1] < -.8 or n[2] > .75 else (mat, lin('#c6b18e'))   # platras : deux faces peintes, le reste en mortier clair
            return mat + '*', np.ones(3) * (.82 if n[1] < -.5 else 1)
        def photo(P, n): ax = int(abs(n).argmax()); return (P * E)[:, {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]] + [graine * .37, graine * .71]
        faces = []
        for p in F_:
            c, n, u, v = plan_(p); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, v, n, c; co = np.stack([(p - c) @ u, (p - c) @ v], 1); m, k = habit(n); ca = f.facette(m, M, co, 0, k, dens, uv=lambda t: photo(c + np.outer(t[:, 0], u) + np.outer(t[:, 1], v), n), seul=(0,), tol=(0, 0, 0)); faces.append((n, c, u, v, co.min(0), co.max(0), ca))
        if f.niv and f.niv in garde:   # de loin : la meme pierre moins taillee ; elle lit la lumiere des faces voisines
            for p in simple:
                c, n, u, v = plan_(p)
                if n[1] < -.8: continue
                g = max(faces, key=lambda q: q[0] @ n); ca = f.cartes[g[6]]; L = np.clip(np.stack([(p - g[1]) @ g[2], (p - g[1]) @ g[3]], 1), g[4], g[5]); L = (L - g[4]) / np.maximum(g[5] - g[4], 1e-6) * [ca.w - 1, ca.h - 1] + .5; m, k = habit(n); f.pousse(m, p, np.broadcast_to(n, p.shape).copy(), photo(p, n), [[0, i, i + 1] for i in range(1, len(p) - 1)], k, L, g[6])
    return fab
ASSISES = [0, 66, 135, 202, 269, 337, 406, 475, 544, 616, 685, 754, 822, 889, 955, 1022]; PAS = 1.15 / 1024; JOINTS = []   # lignes de mortier de la photo de brique, puis joints debout de chaque assise
def lit_photo(fichier):
    from PIL import Image
    a = np.asarray(Image.open(fichier).convert('RGB'), float); a = a[..., 1] - a[..., 0]
    for h, b in zip(ASSISES, ASSISES[1:]): m = a[h + 16:b - 14].mean(0); s = np.percentile(m, 60) + 14; k = [i for i in range(1024) if m[i] > s and m[i] == m[np.arange(i - 40, i + 41) % 1024].max()]; JOINTS.append(np.array(k) * PAS)
def bloc(taille, graine, dens, garde, peint=False, couches=1, fin=False):
    """pan de mur tombe a plat : le bord suit les vraies assises de la photo, et s'arrete aux joints (brique entiere) ou au milieu d'une brique (brique coupee) ; peint : l'enduit de la piece reste colle dessus, ebreche"""
    E = np.array(TAILLES[taille]); lx, lz = E[0], E[2]; tl = (0, .3 if taille == 'M' else .17, .4)
    def fab(f):
        q = np.random.default_rng(graine); a0 = int(q.integers(0, 15)); U0 = q.uniform(0, .9); haut = [-ASSISES[a0] * PAS]; k = a0; mi = .03 if fin else .05
        while haut[0] - haut[-1] < lz - mi: haut.append(haut[-1] - (ASSISES[k % 15 + 1] - ASSISES[k % 15]) * PAS); k += 1
        haut = np.array(haut); V0 = haut[0]; h = (haut - V0) / (V0 - haut[-1]) + .5; n = len(h) - 1; ech = (V0 - haut[-1]) / lz
        def bord():   # bords gauche et droit de chaque assise, en metres
            L = []; i = 0; c = 0
            while i < n:   # une a trois assises tiennent ensemble, puis le bord saute
                g = 1 if fin else 2 if taille == 'M' else int(q.integers(1, 4)); c = np.array([[u * lx for u in (q.uniform(0, .26), q.uniform(.74, 1))]] * g)
                for j in range(min(g, n - i)):
                    jo = np.concatenate([JOINTS[(a0 + i + j) % 15] + d for d in (-1.15, 0, 1.15)]) - U0; ab = []
                    for v, s in zip(c[0], (1, -1)):
                        w = jo[np.abs(jo - v).argmin()] if fin or j == 0 else v; w = w if q.random() < .72 else w + s * .045   # la plupart des briques sont entieres, quelques-unes coupees
                        ab.append(min(lx, max(0, w)))
                    if not fin and j: ab = L[-1]
                    L.append(ab)
                i += g
            return np.array(L)
        # deux epaisseurs de briques cassees a des endroits differents, pour les blocs vus de pres
        for e in range(couches):
            B = bord() / lx - .5; y1 = .5 - e / couches - (.045 if peint and e == 0 else 0); y0 = .5 - (e + 1) / couches
            d = np.array([p for i in range(n) for p in ((B[i, 1], h[i]), (B[i, 1], h[i + 1]))]); g = np.array([p for i in range(n)[::-1] for p in ((B[i, 0], h[i + 1]), (B[i, 0], h[i]))]); co = np.vstack([d, g]); co = co[np.r_[True, np.abs(np.diff(co, axis=0)).sum(1) > 1e-6]]
            co = co[[not (np.allclose(co[i - 1, 0], co[i, 0]) and np.allclose(co[i, 0], co[(i + 1) % len(co), 0])) for i in range(len(co))]]; co = co if aire(co) > 0 else co[::-1]
            M = X(T(0, y1, 0), RX(-math.pi / 2)); br = np.ones(3) if not peint else lin('#b4603f'); mt = 'brique*' if not peint else 'brique'; ph = lambda t: np.stack([(t[:, 0] + .5) * lx + U0, V0 + (t[:, 1] - .5) * lz * ech], 1)
            f.facette(mt, M, co, 0, br, dens, uv=ph, seul=garde if not peint else garde[:2], tol=tl)
            li = np.vstack([co, co[:1]]); m = len(li) - 1; de = np.diff(li, axis=0); no = np.stack([de[:, 1], -de[:, 0]], 1) / np.linalg.norm(de, axis=1)[:, None]; p = np.stack([li[:-1], li[1:]], 1).reshape(-1, 2); P = np.array([np.c_[p, np.full(2 * m, z)] for z in (y0 - y1, 0)]); N = np.broadcast_to(np.c_[np.repeat(no, 2, 0), np.zeros(2 * m)], P.shape); qv = ph(p); U = np.zeros((2, 2 * m, 2))
            for i in range(m):   # bouts de briques : l'assise continue ; dessus et dessous : l'epaisseur du mur, assises a la meme echelle
                s = slice(2 * i, 2 * i + 2)
                for z, ep in ((0, (y1 - y0) * E[1]), (1, 0)): U[z, s] = np.stack([qv[s, 0] + (ep if abs(no[i, 0]) > .5 else 0), qv[s, 1] + (0 if abs(no[i, 0]) > .5 else ep)], 1)
            def cols(t): w = lisse(li, t); return sorted({2 * a for a in w[:-1]} | {2 * b - 1 for b in w[1:]})
            f.nappe(mt, M, P, N, U, br * .9, dens, lod=(([0, 1], list(range(2 * m)), None), ([0, 1], cols(tl[1]), None), ([0, 1], cols(tl[2]), None)), seul=garde, mini=(0, 0, 0))
            if peint and e == 0:   # enduit ebreche : il manque aux coins et le long des cassures
                a = np.linspace(0, 2 * math.pi, 15 if fin or taille == 'L' else 8)[:-1]; k = np.array([q.uniform(.74, .97) for _ in a]); c = np.stack([np.cos(a), np.sin(a)], 1); c /= np.abs(c).max(1)[:, None] ** .8; c *= k[:, None] * .5; bx = np.array([(B[min(n - 1, max(0, int((.5 - v) * n)))][0] + .01, B[min(n - 1, max(0, int((.5 - v) * n)))][1] - .01) for v in c[:, 1]]); c[:, 0] = np.clip(c[:, 0], bx[:, 0], bx[:, 1])
                Mp = X(T(0, .5, 0), RX(-math.pi / 2)); sal = q.uniform(.62, 1.05, len(c)); f.facette('enduit*', Mp, c, 0, lambda t: np.array([sal[np.abs(c - p).sum(1).argmin()] * np.array([1, .97, .92]) for p in t]), dens, uv=lambda t: t * [lx, lz] + graine, seul=garde, tol=tl)
                if fin or taille == 'L': f.tranche('enduit', Mp, c, -.045, 0, lin('#cbb594'), dens, seul=(0,), ferme=True, tol=(0, 0, 0))
    return fab
VARIANTES = 3
def prepare(photo):
    lit_photo(photo)
    D = 12   # points de lumiere par metre, comme tout ce qui est sous 15 m
    for g in range(2): modele(f'brique{g}', morceau('S', 'brique', 3 + g * 5, 2 + g, D, (0,)), D); modele(f'platrasS{g}', morceau('S', 'beton', 5 + g * 9, 2 + g, D, (0,), 'enduit'), D)
    for g in range(2): modele(f'dalleM{g}', morceau('M', 'beton', 11 + g * 7, 4, D, (0, 1) if g else (0,)), D); modele(f'platrasM{g}', morceau('M', 'beton', 14 + g * 9, 4, D, (0, 1) if g else (0,), 'enduit'), D); modele(f'platrasL{g}', morceau('L', 'beton', 31 + g * 5, 5, D, (0, 1, 2), 'enduit'), D)
    modele('dalleL', morceau('L', 'beton', 29, 6, D, (0, 1, 2)), D)
    for nom, pe in (('pan', False), ('mur', True)):
        for g in range(2): modele(f'{nom}M{g}', bloc('M', 41 + g * 6 + 3 * pe, D, (0, 1) if g else (0,), pe), D)
        for g in range(2): modele(f'{nom}L{g}', bloc('L', 61 + g * 8 + 3 * pe, D, (0, 1, 2), pe), D)
        modele(f'{nom}X', bloc('L', 97 + 3 * pe, D, (0, 1, 2), pe, 2, True), D)
def poussiere(t): return lambda x, z: .11 + t['h'] * .62 * max(0, 1 - math.hypot(x - t['x'], z - t['z']) / t['r']) ** .8   # hauteur du tas de poussiere et de brique pilee sous les gravats d'un immeuble
def haut_(q): R = np.array(q[9:25], float).reshape(4, 4).T if len(q) > 9 else np.eye(4); return q[1] + (abs(R[1, :3]) * q[3:6]).sum() / 2
def decolle(tas, epars, tours=140, bouge=.32, sol=None):
    """ecarte les morceaux visibles qui s'encastrent (boites inclinees), de 32 cm au plus ; ce qui reste pris de plus de 4 cm dans plus gros que lui n'est pas dessine. tas : gravats d'un immeuble ; les listes sont corrigees sur place"""
    L = [q for t in tas for q in t['morceaux'] if haut_(q) > poussiere(t)(q[0], q[2]) + .02] + epars
    for q in L: q[3:6] = [v * .92 for v in q[3:6]]
    C = np.array([q[:3] for q in L]); C0 = C.copy(); E = np.array([q[3:6] for q in L]) / 2 * .95; R = np.array([np.array(q[9:25], float).reshape(4, 4).T[:3, :3] if len(q) > 9 else np.eye(3) for q in L]); ray = np.linalg.norm(E, axis=1); D = np.linalg.norm(C[:, None] - C[None], axis=2); i, j = np.nonzero(np.triu(D < ray[:, None] + ray[None] + 2 * bouge, 1)); vol = E.prod(1); w = (vol[j] / (vol[i] + vol[j]))[:, None]
    A = np.concatenate([R[i].transpose(0, 2, 1), R[j].transpose(0, 2, 1), np.cross(R[i].transpose(0, 2, 1)[:, :, None], R[j].transpose(0, 2, 1)[:, None]).reshape(-1, 9, 3)], 1); l = np.linalg.norm(A, axis=2); A = A / np.maximum(l, 1e-9)[..., None]; pr = lambda k: (np.abs(np.einsum('nak,nkm->nam', A, R[k])) * E[k][:, None]).sum(2); port = pr(i) + pr(j)
    def prise(): d = C[j] - C[i]; s = np.einsum('nak,nk->na', A, d); e = np.where(l > 1e-3, port - np.abs(s), 9.); m = e.argmin(1); n = np.arange(len(e)); return e[n, m], A[n, m] * np.where(s[n, m] < 0, -1, 1)[:, None]
    avant = prise()[0]
    for _ in range(tours):
        e, a = prise(); k = e > .004; v = a[k] * e[k, None] * .5; np.add.at(C, i[k], -v * w[k]); np.add.at(C, j[k], v * (1 - w[k])); m = C - C0; m[:, 1] = np.clip(m[:, 1], -.02, .14); n = np.linalg.norm(m, axis=1, keepdims=True); C = C0 + m * np.minimum(1, bouge / np.maximum(n, 1e-9))
    e, _ = prise(); ote = set()
    for a in np.argsort(-e):
        if e[a] < .04: break
        if i[a] not in ote and j[a] not in ote: ote.add(i[a] if vol[i[a]] < vol[j[a]] else j[a])
    if sol:   # plus rien ne flotte : un morceau sans appui descend jusqu'au sol ou jusqu'au morceau d'en dessous
        bas = np.array([abs(R[k][1] * E[k]).sum() / .95 for k in range(len(L))]); so = np.array([sol(c[0], c[2]) for c in C]); vit = np.array([k not in ote for k in range(len(L))]); ch = C[:, 1].copy()
        for _ in range(140):
            e, _a = prise(); g = (e > -.012) & vit[i] & vit[j] & (np.abs(_a[:, 1]) > .5)   # touche par le cote ne tient pas
            tenu = C[:, 1] - bas <= so + .004; haut = C[i, 1] > C[j, 1]; h_, b_ = np.where(haut, i, j)[g], np.where(haut, j, i)[g]; l_ = np.einsum('nkm,nk->nm', R[b_], C[h_] - C[b_]); des = (np.abs(l_[:, [0, 2]]) < E[b_][:, [0, 2]] * .65).all(1); np.logical_or.at(tenu, h_[des], True)
            nb = np.zeros(len(L), int); np.add.at(nb, h_, 1); mo = np.zeros((len(L), 2)); np.add.at(mo, h_, (C[b_] - C[h_])[:, [0, 2]]); tenu |= (nb > 1) & (np.linalg.norm(mo, axis=1) / np.maximum(nb, 1) < .6 * E.max(1))   # il tient si son milieu est au-dessus de l'appui, ou entre deux appuis
            m = vit & ~tenu
            if not m.any(): break
            C[m, 1] -= np.minimum(.01, C[m, 1] - bas[m] - so[m])
        for _ in range(60):   # ceux qui sont descendus a cote d'un autre s'en ecartent
            e, a = prise(); k = (e > .01) & vit[i] & vit[j]; v = a * [1, 0, 1]; n_ = np.linalg.norm(v, axis=1); k &= n_ > .3; v = v[k] / n_[k, None] * np.minimum(e[k], .03)[:, None] * .5; np.add.at(C, i[k], -v * w[k]); np.add.at(C, j[k], v * (1 - w[k]))
        e, _ = prise()
        for a in np.argsort(-e):
            if e[a] < .04: break
            if i[a] not in ote and j[a] not in ote: ote.add(i[a] if vol[i[a]] < vol[j[a]] else j[a])
        vit = np.array([k not in ote for k in range(len(L))]); e, _a = prise()   # un petit morceau en equilibre sur une dalle penchee n'est pas dessine
        for n in np.nonzero((e > -.03) & vit[i] & vit[j])[0]:
            u, d = (i[n], j[n]) if C[i[n], 1] > C[j[n], 1] else (j[n], i[n])
            if 2 * E[u, 2] / .95 < .2 and abs(R[d][1, 1]) < .93 and vol[d] > 4 * vol[u] and C[u, 1] - bas[u] > so[u] + .05: ote.add(u)
        print('morceaux qui flottaient et sont descendus de plus de 2 cm :', int((ch - C[:, 1] > .02).sum()), '; encore en l air', int(m.sum()))
    for k, q in enumerate(L): q[:3] = [float(v) for v in C[k]]; k in ote and q.__setitem__(1, -9.)
    g = np.array([a not in ote and b not in ote for a, b in zip(i, j)]); print('morceaux visibles encastres de plus de 4 cm : avant', int((avant > .04).sum()), 'paires, apres', int((e[g] > .04).sum()), '; retires', len(ote), 'sur', len(L), '; gros retires', sum(vol[k] > .02 for k in ote))
ROSE, TURQUOISE = lin('#dc8f94'), lin('#58afa6')
def vive(c):   # sous le soleil et la poussiere, les roses et les turquoise de la maquette palissent : on les ramene a leur enduit d'origine
    g = c @ [.3, .59, .11]; c = np.clip(g + (c - g) * 1.25, .02, 1); return c * .5 + TURQUOISE * .5 if max(c[1], c[2]) > c[0] * .96 else c * .4 + ROSE * .6 if c[2] > c[1] * .72 and c[0] > c[1] * 1.12 else c
def menus(f, t, q, nb=70):
    """petits morceaux poses sur la poussiere entre les gros, moins de 9 cm de haut : jamais solides, jamais dans un autre"""
    h = poussiere(t); pris = [(m[0], m[2], max(m[3], m[5]) * .55, haut_(m)) for m in t['morceaux'] if m[1] > -5 and haut_(m) > h(m[0], m[2]) + .02]; T_ = [lin(v) for v in ('#b05c3c', '#a5522f', '#d8c39a', '#d8979a', '#79aaa2', '#c9b38c')]
    for i in range(nb * 6):
        a, d = q.uniform(0, 6.2832), t['r'] * math.sqrt(q.uniform(.02, 1.02)); x, z = t['x'] + d * math.cos(a), t['z'] + d * math.sin(a); s = q.uniform(.09, .17)
        if nb == 0: break
        if z < (-6.95 if t['x'] < -20 else -9.8) or any(math.hypot(x - u, z - v) < w + s * .6 for u, v, w, _ in pris): continue
        k = int(q.integers(6)); gx, gz = (h(x + .1, z) - h(x - .1, z)) / .2, (h(x, z + .1) - h(x, z - .1)) / .2; n = norme(np.array([-gx, 1, -gz])); u = norme(np.cross([math.sin(a * 7), 0, math.cos(a * 7)], n)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, n, np.cross(u, n), np.array([x, h(x, z), z]) + n * s * .14; f.pose(f'brique{i % 2}' if k < 2 else f'platrasS{i % 2}', M @ np.diag([s * 1.3, s * .5, s, 1.]), T_[k] * q.uniform(.8, 1.1), uv=(*q.uniform(0, 3, 2), 1)); pris.append((x, z, s * .6, 0)); nb -= 1
CLAIRS = {153: '#58afa6', 236: '#dc8f94', 143: '#ead9b4', 252: '#6fb5ab', 192: '#ead9b4', 64: '#dc8f94'}   # gros blocs du tas de R1 qui gardent l'enduit de la maquette : creme, rose, turquoise
def pose(f, liste, r, tas=None, pres=None, garde=None, clairs={}):
    """liste : morceaux de contexte/morceaux.json, dont la conduite connait la place et la taille ; tas(x, z) : hauteur de la poussiere, un morceau enfoui n'est pas dessine ; pres : z de la chaussee, les blocs les plus proches sont tailles brique par brique"""
    vus = []; pous = lin('#a98a68')
    for i, q in enumerate(liste):
        x, y, z, sx, sy, sz, *c = q[:9]
        if y < -5 or (garde and not garde(x, z)): continue
        R = np.array(q[9:25], float).reshape(4, 4).T if len(q) > 9 else np.eye(4)
        if tas and haut_(q) < tas(x, z) + .02: continue
        vus.append([i, x, y, z, sx, sy, sz, np.array(c), R if R[1, 1] > 0 else X(R, RX(math.pi))])
    gros = sorted([v for v in vus if v[6] > .46], key=lambda v: -v[3]); fins = {v[0] for v in gros[:6]} if pres is not None else set(); ng = 0
    for i, x, y, z, sx, sy, sz, c, R in vus:
        s = sz; k = int(s > .32) if s >= .2 else i % 2; ro = c[0] / max(c[1], 1e-3) > 1.75 and c[2] < c[1] * .95; gris = c.min() / c.max() > .85; te = r()
        clair = not ro and (i * 7) % 8 != 0 if s < .2 else s <= .46 and not ro and (i * 5) % 9 < 6   # un tiers des morceaux garde l'enduit clair, rose ou turquoise de la maquette
        genre = 'platras' if clair else 'brique' if s < .2 else 'pan' if ro else 'dalle' if gris else 'mur'
        if genre == 'brique' and not ro: c = c * .5 + lin('#b06a48') * .5
        if genre in ('platras', 'mur', 'dalle'): c = vive(c); c = c * (.93 - .1 * te) + pous * (.07 + .1 * te)   # un voile de poussiere, sans perdre la couleur
        def met(nom, M, c): f.pose(nom, M, np.clip(c * 1.02, 0, 1), uv=((0, 0, 1) if nom[:3] in ('pan', 'mur') else (r() * 3, r() * 3, 1)))
        if s <= .46: met(('platrasS' if clair else 'brique') + str(k) if s < .2 else f'{genre}M{k}', X(T(x, y, z), R, np.diag([sx, sy, sz, 1.])), c); continue
        nom = f'{genre}X' if i in fins and genre in ('pan', 'mur') else 'dalleL' if genre == 'dalle' else f'{genre}L{i % 2}'; ng += 1
        if i in clairs:   # bloc de facade a l'enduit colore ; les tirages des autres ne bougent pas
            f.pose(f'platrasL{i % 2}', X(T(x, y, z), R, np.diag([sx, sy, sz, 1.])), lin(clairs[i]) * (.98 - .08 * te), uv=(i * .37 % 3, i * .71 % 3, 1)); [r() for _ in range(0 if genre == 'pan' or i in fins or ng % 2 else 2)]; continue
        if genre == 'pan' or i in fins or ng % 2: met(nom, X(T(x, y, z), R, np.diag([sx, sy, sz, 1.])), c); continue
        # un gros bloc sur deux s'est brise en tombant : un moyen et des petits, dans la meme place que le debris solide
        cote = 1 if te > .5 else -1; Q = X(T(x, y, z), R); met(f'{genre}M1', X(Q, T(-cote * sx * .2, 0, 0), RY(.12 * cote), np.diag([sx * .5, sy, sz * .92, 1.])), c)
        met(f'{genre}M0', X(Q, T(cote * sx * .3, -sy * .14, -sz * .22), RY(.3 * te), RZ(-cote * .14), np.diag([sx * .34, sy * .7, sz * .46, 1.])), c); met(f'brique{i // 2 % 2}', X(Q, T(cote * sx * .3, -sy * .26, sz * .3), RY(1.9 * te), np.diag([.2, .09, .11, 1.])), lin('#b0603e'))
