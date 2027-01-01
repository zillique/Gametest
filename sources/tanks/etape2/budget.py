"""Ce que coutera la ville entiere : triangles, appels de dessin, memoire, points de lumiere, comptes sur le plan. python budget.py [plan.json] [ennemi=30000]
Chaque immeuble est compte a la limite de son quartier (limites.py), avec la distance que le jeu utilise vraiment : au bord, marge comprise. Vues tous les 4 m sur les deux trajets, 24 directions, image large de 108 degres (le plus large que donne conduite/camera.js).
Sort en erreur si la pire vue passe 600 000 triangles. ennemi : triangles de l'ennemi de pres (60 000 : le modele accepte)."""
import json, math, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from limites import *
OPT = dict(a.split('=') for a in sys.argv[1:] if '=' in a); FIC = [a for a in sys.argv[1:] if '=' not in a]; p = json.load(open(FIC[0] if FIC else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../maquette/plan.json')))
GR = math.radians; VUE = 108; ENNEMI = int(OPT.get('ennemi', 60000)); UNIFORME = 'uniforme' in OPT   # uniforme=1 : 30 000 partout, pour mesurer ce que rapportent les limites par quartier
SOL, DIVERS, JOUEUR, OMBRE, EAU = 40000, 25000, 60000, 30000, 15000   # sol et trottoirs ; fanions, enseignes, cables, linge ; tank du joueur ; ombre des deux tanks et reflet dans la flaque, dessines avec la version de 15 000
FIXE = SOL + DIVERS + JOUEUR + OMBRE + EAU
R_ = {r['type']: r for r in p['reperes']}; c, a, v, w, f, t, g = (R_[k] for k in ('clocher', 'anneau-neon', 'viaduc', 'rempart', 'pont-routier', 'portique', 'chantier')); boite = lambda n, q, x0, z0, x1, z1, h, tri: (dict(id=n, quartier=q), ((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, 0), h, tri)
OUVRAGES = [boite('clocher', 'vieille-ville', c['x'] - c['l'] / 2, c['z'] - c['l'] / 2, c['x'] + c['l'] / 2, c['z'] + c['l'] / 2, c['h'] + c['fleche'], TRIANGLES['vieille-ville']), boite('anneau', 'neons', *(a['immeuble'][k] for k in ('x0', 'z0', 'x1', 'z1')), a['immeuble']['h'], TRIANGLES['neons']), boite('viaduc', 'detruite', v['x'] - 2.5, v['z0'], v['x'] + 2.5, v['z1'], 0, (12000, 3000, 800)), boite('rempart', 'vieille-ville', w['x0'], w['z'], w['x1'], w['z'] + w['ep'], w['h'], (12000, 3000, 800)), boite('pont', 'tours', f['x0'], f['z'] - f['l'] / 2, f['x1'], f['z'] + f['l'] / 2, 0, (6000, 1500, 500)), boite('portique', 'neons', t['x'] - 1, -t['l'] / 2, t['x'] + 1, t['l'] / 2, 0, (4000, 1000, 300)), boite('chantier', 'tours', g['x0'], g['z0'], g['x1'], g['z1'], 0, (8000, 3000, 1500))]   # hauteur 0 : ajoure, ne cache rien ; limites proposees, a tenir
def coupe(px, pz, dx, dz, B):   # distance d'un rayon a une boite tournee
    x, z, w, d, a = B; c, s = math.cos(a), math.sin(a); ox, oz = px - x, pz - z; ox, oz = c * ox - s * oz, s * ox + c * oz; ux, uz = c * dx - s * dz, s * dx + c * dz; t0, t1 = -1e9, 1e9
    for o, u, h in ((ox, ux, w), (oz, uz, d)):
        if abs(u) < 1e-9:
            if abs(o) > h: return None
            continue
        a_, b_ = sorted(((-h - o) / u, (h - o) / u)); t0, t1 = max(t0, a_), min(t1, b_)
    return t0 if t1 > max(t0, 0) and t0 > 0 else None
def place(b): r = b.get('orientation', 0); w, d = b['largeur'] / 2, b['profondeur'] / 2; return b['x'], b['z'], w, d, GR(r)
IM = p['immeubles']; tout = [(b, place(b), hauteur(b)[1], (30000, 6000, 1500) if UNIFORME else DEJA.get(b['id'], TRIANGLES[b['quartier']])) for b in IM] + OUVRAGES + [(b, place(b), hauteur(b)[1], (1500,) * 3) for b in p['coeurs_ilot']] + [(b, place(b), hauteur(b)[1], (800,) * 3) for b in p['lointains']]; NB = len(IM)
def distance(i, x, z):   # celle de ville.js
    b, B, h, tri = tout[i]; co, si = abs(math.cos(B[4])), abs(math.sin(B[4])); ex, ez = B[2] * co + B[3] * si, B[2] * si + B[3] * co
    if b['id'] in AU_CENTRE: y = h / 2 if b['id'] == 'N1' else 2.6; return math.hypot(math.dist((x, z), B[:2]), y - 2.6)
    if i >= NB: return loin((B[0] - ex, B[1] - ez, B[0] + ex, B[1] + ez), x, z)
    return loin(bord(b['id'], b['quartier'], B[0] - ex, B[1] - ez, B[0] + ex, B[1] + ez), x, z)
pts = []
for tr in p['trajets'].values():
    for a, b in zip(tr, tr[1:] + tr[:1]): n = max(1, round(math.dist(a[:2], b[:2]) / 4)); pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
OB = [(k, n, (o['x'], o['z'])) for k, n in (('arbres', (6000, 1500, 300)), ('lampadaires', (900, 250, 80)), ('vehicules', (9000, 2000, 400)), ('etals', (4000, 900, 150)), ('scooters', (4000, 900, 100)), ('distributeurs', (2000, 500, 60))) for o in p[k] if 'x' in o]
R = []
for x, z in pts:
    vus = {}; D = [distance(i, x, z) for i in range(len(tout))]
    for g in range(0, 360, 2):   # liste des immeubles visibles, calculee d'avance : un immeuble cache derriere un plus haut n'est pas dessine
        dx, dz = math.cos(GR(g)), math.sin(GR(g)); h = sorted((t, i) for i, q in enumerate(tout) if (t := coupe(x, z, dx, dz, q[1])) is not None); m = -9
        for t, i in h:
            H = tout[i][2]; e = ((H or 13) - 2.2) / t
            if e > m + .01: vus.setdefault(i, set()).add(g); m = e if H else m
    for cap in range(0, 360, 15):
        T = [0, 0, 0]; N = [0, 0, 0]; lo = 0; Q = [set(), set(), set()]
        for i, V in vus.items():
            if not any(abs((g - cap + 180) % 360 - 180) < VUE / 2 for g in V): continue
            q = tout[i]
            if i >= NB + len(OUVRAGES): lo += q[3][0]; continue
            SE = seuils(q[0].get('id', '')); k = 0 if D[i] < SE[0][1] else 1 if D[i] < SE[1][1] else 2; T[k] += q[3][k]; N[k] += 1; Q[k].add(q[0]['quartier'])
        ob = 0; types = set()
        for k_, n, q in OB:
            d = math.dist((x, z), q); k = 0 if d < 20 else 1 if d < 50 else 2
            if abs((math.degrees(math.atan2(q[1] - z, q[0] - x)) - cap + 180) % 360 - 180) < VUE / 2 + 5: ob += n[k]; types.add((k_, k))
        R.append((sum(T) + lo + ob, sum(T), lo, ob, tuple(N), (round(x), round(z), cap), len(types), tuple(len(q) for q in Q)))
R.sort(reverse=True); M = R[0]; T_ = FIXE + ENNEMI; faux = M[0] + T_ > 600000
print('points de vue', len(R), '; largeur', VUE, 'degres ; ennemi de pres', ENNEMI, '; part fixe', T_); print('pire vue', M[5], ': immeubles', M[1], '; lointain', M[2], '; objets', M[3], '; de pres, moyens, loin', M[4], '-> total', M[0] + T_, 'pour 600000', 'NON' if faux else 'oui')
print('vue du milieu', R[len(R) // 2][0] + T_, '; au 95e centile', R[len(R) // 20][0] + T_, '; vues au-dessus de 600 000 :', round(sum(r[0] + T_ > 600000 for r in R) * 100 / len(R), 2), '%'); print('immeubles visibles au plus : de pres', max(r[4][0] for r in R), ', moyens', max(r[4][1] for r in R), ', loin', max(r[4][2] for r in R), ', ensemble', max(sum(r[4]) for r in R))
# appels de dessin, vue par vue. Mesure sur la page (appels.cjs) : 2 par immeuble (ville, feuilles), 1 par vitre, 1 par modele d'exemplaire et par niveau, 16 pour le ciel et les passes de fin d'image. Exemplaires d'un quartier : comptes sur les quatre immeubles finis
EX = {'vieille-ville': 15, 'neons': 5, 'tours': 1, 'detruite': 18}; NEUFS = 2   # NEUFS : modeles d'exemplaires nouveaux par immeuble, au moins
SOLS, DIV, TANK, FEU, PASSES = 4, 4, 10, 3, 16
def appels(r, mode):
    N, q = r[4], r[7]; n = sum(N); tanks = 2 * TANK + (2 * TANK if mode == 0 else 2) + (TANK if mode == 0 else 1)   # corps ; ombre ; reflet. Modes 1 et 2 : ombre et reflet avec la version legere reunie en un seul maillage
    ex = q[0] * 10 + q[1] * 10 + (N[0] + N[1]) * NEUFS; fixe = SOLS + DIV + FEU + PASSES + tanks + r[6]
    return (3 * n + ex, 2 * N[0] + 2 * N[1] + 2 * q[2] + 4 + q[0] * 10 + N[0] * NEUFS, 3 * 2 + 3)[mode] + fixe   # 0 : comme aujourd'hui ; 1 : vitres par rue, loin par quartier, exemplaires dans la version moyenne ; 2 : tout ce qui est fixe en lots « multi-dessin », un par matiere et par niveau
for i, n in enumerate(('comme aujourd hui', 'vitres et lointains reunis', 'dessins reunis par matiere (multi-dessin)')): w = max(R, key=lambda r: appels(r, i)); print('appels de dessin,', n, ':', appels(w, i), 'pour 150', 'oui' if appels(w, i) <= 150 else 'NON', '; vue', w[5], '; vue du milieu', sorted(appels(r, i) for r in R)[len(R) // 2], '; vues au-dessus de 150 :', round(sum(appels(r, i) > 150 for r in R) * 100 / len(R), 2), '%')
# surfaces et points de lumiere, avec la vraie hauteur des murs
sf = lambda b: 2 * (b['largeur'] + b['profondeur']) * hauteur(b)[0]; PT = {'tours': ('A1', 498053), 'neons': ('N1', 133334), 'vieille-ville': ('V1', 288528), 'detruite': ('R1', 488498)}; to = 0
for q, (m, n) in PT.items(): s = sum(sf(b) for b in IM if b['quartier'] == q); v = s / sf(next(b for b in IM if b['id'] == m)) * n; to += v; print('lumiere', q, ':', sum(b['quartier'] == q for b in IM), 'immeubles,', round(s), 'm2 de facade,', round(v / 1e6, 1), 'millions de points')
print('lumiere, immeubles :', round(to / 1e6, 1), 'millions de points, sols et debris 2,0 en plus ; pages de 540 000 points :', math.ceil((to + 2e6) / 540000))
# memoire des images, en millions d'octets : 1 octet par point (images compressees), un tiers en plus pour les tailles reduites, sauf la lumiere
mo = lambda c, n=1, m=4 / 3: n * c * c * m / 1e6; fl = sum(max(1, math.ceil(max(f['rx'], f['rz']) / 2.2)) for f in p['flaques']); VIT = 12; TANKS_IMAGES, CIEL, CIEL_LEGER = 36.1, 2048 * 1024 * 8 / 1e6, 2048 * 1024 * 4 / 1e6   # images du tank mesurees dans tank.glb, planche de feu comprise, communes aux deux tanks ; ciel : 8 octets par point aujourd'hui, 4 en RGB9_E5
for nom, pages, coul in (('sans reduction', 50, 10), ('lumiere reduite', 31, 10)):
    F_ = mo(1024, 39) + mo(1024, pages * 2, 1) + mo(1024, coul, 1) + TANKS_IMAGES + 3; T1, T2 = mo(512, fl + VIT), mo(512, 2 + VIT) + mo(256, fl); print('memoire', nom, ': photos', round(mo(1024, 39), 1), ', lumiere', round(mo(1024, pages * 2, 1), 1), ', neons', round(mo(1024, coul, 1), 1), ', tanks', TANKS_IMAGES, ', ciel', round(CIEL, 1), ', divers 3 ; reflets tous en 512', round(T1, 1), '-> total', round(F_ + CIEL + T1, 1), '; vitres et 2 flaques proches en 512, flaques en 256 :', round(T2, 1), '->', round(F_ + CIEL + T2, 1), '; et ciel leger ->', round(F_ + CIEL_LEGER + T2, 1), 'pour 200')
print('petites images de reflet : flaques', fl, ', vitres', VIT); sys.exit(1 if faux else 0)
