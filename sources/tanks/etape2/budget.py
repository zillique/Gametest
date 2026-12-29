"""Ce que coutera la ville entiere : triangles, dessins, images, Mo, memoire, comptes sur le plan. python budget.py [plan.json]
Hypothese : chaque immeuble tient les trois niveaux de V1 (30 000, 6 000, 1 500 triangles). Vue de 100 degres (telephone couche : large), tous les 4 m sur les deux trajets, 24 directions."""
import json, math, sys, os; p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../maquette/plan.json')))
NIV = (30000, 6000, 1500); GR = math.radians; VUE = 100
def boite(b): w, d = b['largeur'] / 2, b['profondeur'] / 2; return b['x'], b['z'], w, d, GR(b.get('orientation', 0))
def haut(b): return b['hauteur'] + b['toit'].get('h', 0) if 'hauteur' in b else b['h_rdc'] + (b['etages'] - 1) * b['h_etage'] + (b.get('toit') or {}).get('h', 0)
def coupe(px, pz, dx, dz, B):   # distance d'un rayon a une boite tournee
    x, z, w, d, a = B; c, s = math.cos(a), math.sin(a); ox, oz = px - x, pz - z; ox, oz = c * ox - s * oz, s * ox + c * oz; ux, uz = c * dx - s * dz, s * dx + c * dz; t0, t1 = -1e9, 1e9
    for o, u, h in ((ox, ux, w), (oz, uz, d)):
        if abs(u) < 1e-9:
            if abs(o) > h: return None
            continue
        a_, b_ = sorted(((-h - o) / u, (h - o) / u)); t0, t1 = max(t0, a_), min(t1, b_)
    return t0 if t1 > max(t0, 0) and t0 > 0 else None
IM = p['immeubles']; tout = [(b, boite(b), haut(b), i < len(IM)) for i, b in enumerate(IM + p['lointains'])]; pts = []
for tr in p['trajets'].values():
    for a, b in zip(tr, tr[1:] + tr[:1]): n = max(1, round(math.dist(a[:2], b[:2]) / 4)); pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
OB = [(k, n, (o['x'], o['z'])) for k, n in (('arbres', (6000, 1500, 300)), ('lampadaires', (900, 250, 80)), ('vehicules', (9000, 2000, 400)), ('etals', (4000, 900, 150)), ('scooters', (4000, 900, 100)), ('distributeurs', (2000, 500, 60))) for o in p[k] if 'x' in o]
R = []
for x, z in pts:
    vus = {}
    for g in range(0, 360, 2):   # liste des immeubles visibles, calculee d'avance : un immeuble cache derriere un plus haut n'est pas dessine
        dx, dz = math.cos(GR(g)), math.sin(GR(g)); h = sorted((t, i) for i, (_, B, _, _) in enumerate(tout) if (t := coupe(x, z, dx, dz, B)) is not None); m = -9
        for t, i in h:
            e = (tout[i][2] - 2.2) / t
            if e > m + .01: m = e; vus.setdefault(i, set()).add(g)
    dist = lambda q: math.dist((x, z), q)
    for cap in range(0, 360, 15):
        T = [0, 0, 0]; N = [0, 0, 0]; lo = 0; brut = 0
        for i, (b, B, _, vrai) in enumerate(tout):
            d = max(0, dist(B[:2]) - 0); k = 0 if d < 33 else 1 if d < 79 else 2; dans = abs((math.degrees(math.atan2(B[1] - z, B[0] - x)) - cap + 180) % 360 - 180) < VUE / 2 or d < 9
            if vrai and dans: brut += NIV[k]
            if i in vus and any(abs((g - cap + 180) % 360 - 180) < VUE / 2 for g in vus[i]):
                if vrai: T[k] += NIV[k]; N[k] += 1
                else: lo += 800
        ob = 0
        for _, n, q in OB:
            d = dist(q)
            if abs((math.degrees(math.atan2(q[1] - z, q[0] - x)) - cap + 180) % 360 - 180) < VUE / 2 + 5: ob += n[0 if d < 20 else 1 if d < 50 else 2]
        R.append((sum(T) + lo + ob, sum(T), lo, ob, tuple(N), brut, (round(x), round(z), cap)))
R.sort(reverse=True); M = R[0]; med = R[len(R) // 2]
SOL, DIVERS, TANKS, OMBRE, EAU = 40000, 25000, 75000, 30000, 15000   # sol et trottoirs ; fanions, enseignes, cables, linge ; tank joueur 60 000 et ennemi 15 000 ; ombre vive des tanks ; tank dans la flaque
fixe = SOL + DIVERS + TANKS + OMBRE + EAU
print('points de vue', len(R)); print('pire vue', M, '-> total avec sol, divers, tanks', M[0] + fixe); print('vue du milieu', med[0] + fixe); print('au 95e centile', R[len(R) // 20][0] + fixe); print('pire sans la liste des visibles', max(r[5] for r in R) + max(r[3] for r in R) + fixe)
for lim in (600000 - fixe,): print('vues au-dessus de 600 000 :', sum(r[0] > lim for r in R) * 100 / len(R), '%')
print('immeubles visibles au plus, de pres', max(r[4][0] for r in R), 'moyens', max(r[4][1] for r in R), 'loin', max(r[4][2] for r in R), 'ensemble', max(sum(r[4]) for r in R))
sf = lambda b: 2 * (b['largeur'] + b['profondeur']) * haut(b) + b['largeur'] * b['profondeur'] * 1.3; v1 = next(b for b in IM if b['id'] == 'V1'); s = sum(sf(b) for b in IM) / sf(v1); print('surface des 70 immeubles = V1 x', round(s, 1)); print('par quartier', {q: (sum(b['quartier'] == q for b in IM), round(sum(sf(b) for b in IM if b['quartier'] == q) / sf(v1), 1)) for q in {b['quartier'] for b in IM}})
print('sondes de flaques', sum(max(1, math.ceil(max(f['rx'], f['rz']) / 2.2)) for f in p['flaques']))
