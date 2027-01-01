"""Lot 2, les ruines R2 a R6 : leur lumiere est a faire, avec celle du sol et des debris de la rue ouest ; toutes les autres lumieres finales (vieille ville, N1, A1, R1) sont deja dans le paquet et ne sont PAS recalculees.
A lancer dans le dossier ou paquet.tgz a ete ouvert : CARTE=egl python tout.py [passages, 1600] [etapes separees par des virgules]
Sans carte (essai) : SANS_CARTE=1 ; petites images : TAILLE=640,360 ; film court : FILM=0,3. Chaque etape est independante : une etape en echec n'arrete pas les autres. Le dessin passe toujours par egl (Vulkan perd la carte). L'etape serre n'existe plus : ses reglages sont deja dans SERRE de limites.py."""
import subprocess, sys, os, time, shutil, glob, json
ICI = os.path.dirname(os.path.abspath(__file__)); P = f'{ICI}/paquet'; E, D, N, O = f'{P}/etape2', f'{P}/don', f'{P}/npm', f'{P}/sortie'; os.makedirs(O, exist_ok=True); PASSES = sys.argv[1] if len(sys.argv) > 1 else '1600'; CHOIX = sys.argv[2].split(',') if len(sys.argv) > 2 else None
SANS = 'SANS_CARTE' in os.environ; PY = sys.executable; pl = os.environ.get('PLAYWRIGHT_MODULES', f'{ICI}/n/node_modules'); FAUTES = []; LA, HA = os.environ.get('TAILLE', '1920,1080').split(',')
MAISONS = [f'R{i}' for i in range(2, 7)]; SOLS = ['sol_ouest'] + [f'debris_{i}' for i in range(4)]; CHANGES = MAISONS + SOLS; TOUS = 'V1,V2,V3,V4,V5,V6,V7,V8,N1,A1,R1,' + ','.join(MAISONS)
env = dict(os.environ, TROIS=f'{N}/node_modules/three', NODE_PATH=pl, PYTHONDONTWRITEBYTECODE='1')
if not SANS: env.update(CARTE=os.environ.get('CARTE', 'egl'), LD_LIBRARY_PATH='/usr/lib64-nvidia', VK_ICD_FILENAMES='/usr/share/vulkan/icd.d/nvidia_icd.json')
def note(*a):
    t = ' '.join(str(x) for x in a); print(t, flush=True); open(f'{O}/journal.txt', 'a').write(t + '\n')
def fait(nom, *c, sec=5400):
    if CHOIX and nom not in CHOIX and nom[:5] not in CHOIX: return True
    t = time.time(); note('=====', nom)
    try: q = subprocess.run([str(x) for x in c], capture_output=True, text=True, timeout=sec, env=env, cwd=E); s, k = q.stdout + q.stderr, q.returncode
    except subprocess.TimeoutExpired as e: s, k = str(e.stdout or '')[-3000:] + ' TROP LONG', 99
    except Exception as e: s, k = repr(e), 98
    open(f'{O}/{nom}.txt', 'w').write(s); note(s[-2500:]); note(nom, 'code', k, round(time.time() - t), 's'); k and FAUTES.append(nom); return k == 0
# vues : a hauteur de la camera du jeu (2,6 m). x du milieu de la rue, puis pour chaque immeuble : de face, son rez-de-chaussee, a l'aller, au retour, et a 6 m
plan = json.load(open(f'{P}/maquette/plan.json')); AXE = next(r for r in plan['rues'] if r['id'] == 'ouest')['axe']; B = {b['id']: b for b in plan['immeubles']}
def lat(x):   # z du milieu de la rue ouest a l'abscisse x
    for (x0, z0), (x1, z1) in zip(AXE, AXE[1:]):
        if x >= x1: return z0 + (z1 - z0) * min(1, max(0, (x - x0) / (x1 - x0)))
    return AXE[-1][1]
QUATRE, SIX = [], []
v = lambda n, c, t, f: f'{n}=' + ','.join(f'{q:.2f}' for q in c) + '/' + ','.join(f'{q:.2f}' for q in t) + f'/{f}'
for n in MAISONS:
    b = B[n]; g = -1 if b['orientation'] % 360 == 180 else 1; f = b['z'] + g * b['profondeur'] / 2; x = b['x']   # g : vers la rue ; f : la facade
    QUATRE += [v(f'{n}_face', (x, 2.6, f + g * 9), (x, 6.0, f), 78), v(f'{n}_rdc', (x + 1, 2.0, f + g * 5), (x, 1.8, f), 62), v(f'{n}_aller', (x + 10, 2.6, lat(x + 10) + g * -.8), (x, 5.6, f), 62), v(f'{n}_retour', (x - 10, 2.6, lat(x - 10) + g * -.8), (x, 5.6, f), 62)]
    SIX.append(v(f'{n}_6m', (x, 2.6, f + g * 6), (x, 4.4, f), 62))
for n in [f'V{i}' for i in range(2, 9)]:   # vieille ville, inchangee : memes vues que le lot 1b, pour que controle.py ait toutes ses mesures
    b = B[n]; g = 1 if b['cote'] == 'est' else -1; f = b['x'] - g * b['profondeur'] / 2; SIX.append(v(f'{n}_6m', (f - g * 6, 2.6, b['z']), (f, 4.4, b['z']), 60))
SIX += 'A1_6m=-4.8,2.6,-17/-11,4.4,-16/60 N1_6m=16,2.6,.5/16,4.4,-5.5/60 N1_6m_coin=7,2.6,-2/11.2,4.2,-6/60 R1_6m=-25.5,2.6,-1/-25.2,4.4,-8/62 R1_6m_tas=-24,2.2,-1/-26.6,.4,-6.4/50 V1_6m=-1,2.6,19.6/5,4.4,19.6/60 debris_0_6m=-34.5,2.6,0/-40,0,0/60 debris_1_6m=-26.6,2.6,0/-32,0,0/60 debris_2_6m=-17.5,2.6,0/-23,0,0/60 debris_3_6m=-9.5,2.6,0/-15,0,0/60 sol_ouest_6m=-17,2.6,1/-22.3,0,-.5/60 sol_ouest_6m_bord=-26,2.6,2/-30,0,-2/60 sol_sud_6m=1,2.6,17/1,0,22.4/60'.split()
QUATRE += ['R6_mur_ouest=-56,3,2/-45,7,11/70', 'R3_mur_ouest=-54,3,0/-43,6,-10/66']
RUES = ['place=-1.5,3.5,3.9/1.5,6.2,30/58', 'rue_aller_1=-8,2.6,-1.2/-28,4.6,1/62', 'rue_aller_2=-22,2.6,0/-42,4.6,0/62', 'rue_retour_1=-51,2.6,0/-31,4.6,1/62', 'rue_retour_2=-34,2.6,1.4/-14,4.6,-1/62']
if os.environ.get('VUES'): QUATRE, SIX, RUES = [l[:int(os.environ['VUES'])] for l in (QUATRE, SIX, RUES)]   # essai : seulement les premieres
if __name__ == '__main__':
    G = [] if SANS else ['GPU']; pr = f'proc={len(os.sched_getaffinity(0))}'; F = f'{O}/film'; vues = lambda nom, dos, l, q='-': fait(nom, 'node', 'prises.cjs', D, f'{O}/{dos}', LA, HA, q, *l); livre = lambda nom: fait(nom, 'node', 'compresse.mjs', D, N)
    fait('lumiere', PY, 'lumiere.py', D, PASSES, *G, 'lots=' + ','.join(CHANGES), pr)
    # lumiere entiere d'abord : elle sert a juger la reduction
    (CHOIX or glob.glob(f'{D}/choix_*.npz')) and fait('scene_entiere', PY, 'scene.py', D, TOUS, 'fin'); fait('habille', PY, 'habille.py', D); fait('ciel', PY, 'ciel_leger.py', D); livre('livre1'); fait('reflets', 'node', 'prises.cjs', D, O, 960, 540, 'cuire'); livre('livre2'); vues('avant', 'avant', SIX)
    # reduction : seulement les lots recalcules ; celle des autres est deja faite (choix_finis), verifiee identique
    if not CHOIX or 'reduit' in CHOIX: [shutil.copy(f, D) for f in glob.glob(f'{P}/choix_finis/choix_*.npz')]
    fait('reduit', PY, 'demi.py', D, ','.join(CHANGES)); fait('scene_reduite', PY, 'scene.py', D, TOUS); fait('pages', PY, 'habille.py', D, 'pages'); livre('livre3'); vues('apres', 'apres', SIX); fait('ecart', PY, 'ecart.py', f'{O}/avant', f'{O}/apres', D)
    vues('images', 'images', RUES + QUATRE); vues('telephone', 'telephone', QUATRE, 'taille=512')
    fait('tour', 'node', 'tour.cjs', D, os.environ.get('TOUR', ','.join(CHANGES + ['R1']))); fait('axe', 'node', 'axe.cjs', D, os.environ.get('AXE', 'ouest,sud,est,nord')); fait('fondu', 'node', 'fondu.cjs', D, os.environ.get('FONDU', ','.join(MAISONS) + ',R1')); fait('appels', 'node', 'appels.cjs', D, 150)
    fait('film', 'node', 'film.cjs', D, F, *os.environ.get('FILM', '0,600').split(','), 'ouest'); fait('film_mp4', 'ffmpeg', '-y', '-framerate', 30, '-pattern_type', 'glob', '-i', f'{F}/*.jpg', '-c:v', 'libx264', '-crf', 20, '-pix_fmt', 'yuv420p', f'{O}/film_rue_ouest.mp4')
    fait('controle', PY, 'controle.py', D, f'{O}/images/place.png', f'{D}/maq/place.png')
    for n in CHANGES:   # dit si la lumiere des lots changes n'a pas ete refaite
        q = f'{D}/lum_{n}.npz'; (not os.path.exists(q) or os.path.getmtime(q) <= os.path.getmtime(f'{P}/date_essai')) and note(n, ': lumiere PAS refaite : ne rien livrer')
    for m in ('lum_*.npz', 'lum*.json', 'reflet_*.rgba', 'page_*.png', 'choix_*.npz', 'reduit_*.npz', 'lots.json'):
        for f in glob.glob(f'{D}/{m}'): shutil.copy(f, O)
    for d in ('livre', 'sauts', 'ktx'): os.path.isdir(f'{D}/{d}') and shutil.copytree(f'{D}/{d}', f'{O}/{d}', dirs_exist_ok=True)
    note('FINI ; etapes en echec :', FAUTES or 'aucune'); subprocess.run(['tar', 'czf', f'{ICI}/sortie.tgz', '--exclude=sortie/film', '-C', P, 'sortie'])
