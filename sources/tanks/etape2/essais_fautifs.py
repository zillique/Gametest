"""Preuve que chaque controle refuse un exemple volontairement fautif, et accepte le meme sans la faute. python essais_fautifs.py <dossier de A1 et sol_sud, lumiere calculee> <dossier de travail> [une seule famille : formes, controle, budget]
Avant : TROIS=<paquet three> node formes.mjs <dossier de travail> V2,N2"""
import sys, os, json, zlib, copy, subprocess, shutil, numpy as np; ici = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ici); import formes; from formes import *; PRIS, W = sys.argv[1:3]; SEUL = sys.argv[3] if len(sys.argv) > 3 else ''; rates = 0
def dit(nom, fautif, refuse): global rates; bon = fautif == refuse; rates += not bon; print('fautif' if fautif else 'sain  ', '|', nom, '|', 'refuse' if refuse else 'accepte', '|', 'oui' if bon else 'NON', flush=True)
def pave(x0, y0, z0, x1, y1, z1):   # boite pleine, en triangles, dans le repere de l'immeuble
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float); return np.array([c[list(t)] for a, b, d, e in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)) for t in ((a, b, d), (a, d, e))])
if SEUL in ('', 'formes'):
    for n in ('V2', 'N2'):
        b = next(q for q in PLAN['immeubles'] if q['id'] == n); M = local(b, points(np.fromfile(f'{W}/formes/{n}.bin', '<f4').reshape(-1, 3, 3).astype(float))); d, w = b['profondeur'] / 2, b['largeur'] / 2; H = limites.hauteur(b)[0]; plus = lambda *q: np.r_[M, points(pave(*q))]; av = M[(abs(M[:, 0]) < w) & (M[:, 1] > 4) & (M[:, 1] < 4.5), 2].max()
        for nom, P, f in (('maquette comparee a elle-meme', M, 0), ('relief de 6 cm entre 0,40 et 1,60 m', plus(-w, .8, d, -w + .5, 1.2, d + .06), 0), ('relief de 12 cm entre 0,40 et 1,60 m, hors de tout relief', plus(-w + .02, .8, -d - .12, w - .02, 1.2, -d), 1), ('avancee de 1 m a 4 m de haut', plus(-.5, 4, d, .5, 4.5, av + 1), 1), ('tout deplace de 3 cm vers la rue', M + [0, 0, .03], 1), ('toit releve de 50 cm', M + (M[:, 1:2] > H + .05) * [0, .5, 0], 1), ('saillies de plus de 25 cm effacees', M[abs(M[:, 2]) < d + .25], 1)):
            F, _ = compare(b, P, M); dit(f'formes {n}, {nom}', f, len(F) > 0)
        formes.EXCEPTIONS[n] = [('essai', [-99, 3, -99, 99, 5, 99])]; q = plus(-.5, 4, d, .5, 4.5, av + 1); print('       exception ecrite :', len(q) - len(hors(q, n)), 'points ignores'); formes.EXCEPTIONS.pop(n)
if SEUL in ('', 'controle'):   # A1 (le modele qui tient la regle de finesse) et une rue, A1 rebaptise A2 pour ne pas profiter du statut de modele accepte
    B = f'{W}/controle'; shutil.rmtree(B, ignore_errors=True); os.makedirs(f'{B}/sauts'); os.makedirs(f'{B}/formes'); D = np.load(f'{PRIS}/scene.npz', allow_pickle=True); np.savez(f'{B}/scene.npz', **{k.replace('A1_', 'A2_'): D[k] for k in D if k.startswith(('A1_', 'sol_sud_')) and k.rsplit('_', 1)[1] in ('P', 'N', 'x', 'y', 'k', 't')})
    for a in ('A1', 'sol_sud'): os.symlink(os.path.abspath(f'{PRIS}/lum_{a}_a.png'), f"{B}/lum_{a.replace('A1', 'A2')}_a.png")
    os.symlink(os.path.abspath(f'{PRIS}/livre'), f'{B}/livre'); G = json.load(open(f'{PRIS}/lots.json')); G['lots'] = dict(A2=G['lots']['A1'], sol_sud=G['lots']['sol_sud']); G['lots']['A2'].update(triangles=[16000, 6000, 1500], bord=[0, 0, 9, 9]); V = G['lots']['A2']; FIN = (V.get('pages', [V['page']])[-1], V.get('ys', [V['y']])[-1] + V.get('hs', [V['h']])[-1]); m = lambda v: dict(mesures=[dict(angle=0, plus8=v, plus16=v / 2)])
    SAIN = {'lots.json': G, 'sauts/tour.json': {'A2_31': m(1.11), 'A2_76': m(.3)}, 'sauts/axe.json': {'rues': ['nord'], 'de la place (rue nord)': [dict(x=3, plus8=1.0)], 'apparition': {'A2 niveau 0': dict(plus_proche=26.)}}, 'sauts/reduction.json': {'A2': dict(plus8=7.8, vue='A2_6m')}, 'sauts/appels.json': dict(limite=150, pire=dict(ville=150)), 'formes/resultat.json': {'A2': dict(fautes=0, sous_4m=0, exceptions=[])}}
    def choix(**k): np.savez(f'{B}/choix_A2.npz', **{**dict(regle='mixte', seuil=3., points=[100, 46], lumiere=zlib.crc32(open(f'{B}/lum_A2_a.png', 'rb').read())), **k})
    open(f'{B}/reduit_A2.npz', 'w').close(); choix()
    def lance(J):
        for f, j in J.items(): json.dump(j, open(f'{B}/{f}', 'w')) if j is not None else os.path.exists(f'{B}/{f}') and os.remove(f'{B}/{f}')
        r = subprocess.run([sys.executable, '-B', f'{ici}/controle.py', B], capture_output=True, text=True); return r.returncode != 0, (r.stdout.strip().split('\n') or [''])[-1] + r.stderr[-300:]
    def essai(nom, f, change):
        J = copy.deepcopy(SAIN); change(J); r, mot = lance(J); dit('controle, ' + nom, f, r); print('        ', mot)
    essai('tout en ordre', 0, lambda J: None)
    essai('16 001 triangles de pres', 1, lambda J: J['lots.json']['lots']['A2'].update(triangles=[16001, 6000, 1500])); essai('pas de distance au bord', 1, lambda J: J['lots.json']['lots']['A2'].pop('bord')); essai('deux bandes de lumiere l une sur l autre', 1, lambda J: J['lots.json']['lots']['sol_sud'].update(page=FIN[0], y=FIN[1] - 4))
    essai('changement de detail 1,12 %', 1, lambda J: J['sauts/tour.json'].update(A2_31=m(1.12))); essai('changement de detail pas mesure a 76 m', 1, lambda J: J['sauts/tour.json'].pop('A2_76')); essai('axe 1,2 %', 1, lambda J: J['sauts/axe.json'].update({'de la place (rue nord)': [dict(x=3, plus8=1.2)]})); essai('axe de la rue pas mesure', 1, lambda J: J['sauts/axe.json'].pop('rues')); essai('morceau qui apparait a 20 m', 1, lambda J: J['sauts/axe.json']['apparition'].update({'A2 niveau 0': dict(plus_proche=20.)}))
    essai('151 appels', 1, lambda J: J['sauts/appels.json']['pire'].update(ville=151)); essai('formes pas mesurees', 1, lambda J: J['formes/resultat.json'].pop('A2')); essai('une faute de forme', 1, lambda J: J['formes/resultat.json']['A2'].update(fautes=1)); essai('immeuble inconnu du plan', 1, lambda J: J['lots.json']['lots'].update(ZZ9=J['lots.json']['lots']['A2']))
    essai('7,9 % de points changes a 6 m par la reduction', 1, lambda J: J['sauts/reduction.json']['A2'].update(plus8=7.9)); essai('reduction pas regardee a 6 m', 1, lambda J: J['sauts/reduction.json'].pop('A2'))
    for nom, k in (('reduction plus forte, seuil 5', dict(seuil=5.)), ('lumiere refaite depuis la reduction', dict(lumiere=1))): choix(**k); essai(nom, 1, lambda J: None)
    choix()
    # exception de la question 29 : V2 a V7 seulement, 11,04 % au plus. On lit la ligne du lot, dans le vrai rapport du controle
    for n, v, f in (('V4', 11.04, 0), ('V4', 11.1, 1), ('V8', 7.8, 0), ('V8', 7.9, 1), ('V1', 7.9, 1)):
        J = copy.deepcopy(SAIN); J['lots.json']['lots'][n] = J['lots.json']['lots']['A2']; J['sauts/reduction.json'][n] = dict(plus8=v, vue=f'{n}_6m'); json_ = lambda: [json.dump(j, open(f'{B}/{k}', 'w')) for k, j in J.items()]; json_()
        for q in ('choix', 'reduit'): shutil.copy(f'{B}/{q}_A2.npz', f'{B}/{q}_{n}.npz')
        l = [l for l in subprocess.run([sys.executable, '-B', f'{ici}/controle.py', B], capture_output=True, text=True).stdout.split('\n') if l.startswith(f'{n} lumiere reduite')]; dit(f'controle, image a 6 m, {n} a {v} %', f, not l or l[0].split(') ')[-1].split('%')[-1].strip() != 'oui' and not l[0].endswith(' oui'))
    # premier affichage : un livre plus lourd, puis un livre sans ses petites images de lumiere
    os.remove(f'{B}/livre'); os.makedirs(f'{B}/livre'); LV = os.path.abspath(f'{PRIS}/livre'); [os.symlink(f'{LV}/{x}', f'{B}/livre/{x}') for x in os.listdir(LV)]; P_ = f'{B}/livre/ciel_doux.webp'; os.remove(P_); open(P_, 'wb').write(os.urandom(4000000)); essai('4 Mo de plus avant de jouer', 1, lambda J: None); os.remove(P_); os.symlink(f'{LV}/ciel_doux.webp', P_); os.remove(f'{B}/livre/page_0_a_512.ktx2'); essai('petite image de lumiere absente', 1, lambda J: None); shutil.rmtree(f'{B}/livre'); os.symlink(LV, f'{B}/livre')
    choix(); os.remove(f'{B}/choix_A2.npz'); essai('lumiere pas reduite', 1, lambda J: None); choix()
    Z = dict(np.load(f'{B}/scene.npz')); Z['A2_P'] = Z['A2_P'] * 1.5; np.savez(f'{B}/scene.npz', **Z); essai('lumiere de 8 points par metre', 1, lambda J: None)
if SEUL in ('', 'budget'):
    for nom, a, f in (('limites par quartier', [], 0), ('30 000 triangles partout', ['uniforme=1'], 1), ('ennemi de 90 000 triangles', ['ennemi=90000'], 1)): dit('budget, ' + nom, f, subprocess.run([sys.executable, '-B', f'{ici}/budget.py', *a], capture_output=True).returncode != 0)
print('essais rates :', rates); sys.exit(1 if rates else 0)
