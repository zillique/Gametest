"""Ce que la page rue/ telecharge : avant « Jouer », puis en tout. Une seule regle, lue par controle.py et comparee aux vraies requetes par rue/controles.cjs.
python premier.py <dossier livre>   (affiche la liste en json)
Poids sur le reseau : GitHub Pages comprime js, json, html, wasm et glb ; pas les images, les sons ni les .bin."""
import json, os, sys, gzip
ICI = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(ICI); PREMIER, TELEPHONE, ORDINATEUR = 15, 90, 150
def reseau(f): return len(gzip.compress(open(f, 'rb').read(), 6)) if f.endswith(('.js', '.mjs', '.json', '.html', '.wasm', '.glb')) else os.path.getsize(f)
def compte(L, depart=None):
    D = depart or json.load(open(f'{T}/rue/depart.json')); G = json.load(open(f'{L}/lots.json')); lots = G['lots']; mat = json.load(open(f'{L}/matieres.json')); fins = D['fins']
    couleurs = sorted(f[:-11] for f in os.listdir(L) if f.endswith('_c_512.ktx2')); reliefs = [n for n in couleurs if n in mat]; pages = [f'page_{p}_{k}' for p in range(G.get('pages', 1)) for k in ('abn' if p < G.get('neons', 1000) else 'ab')]; sondes = [s['nom'] for s in G['sondes']]
    tard = [p for p in pages if int(p.split('_')[1]) in D.get('tard', [])]; neutres = [f'neutre_{k}_512.ktx2' for k in 'abn' if any(p.endswith(k) for p in tard)]   # lumiere des quartiers loin du depart : image unie d'abord, vraie image juste apres
    avant = ['lots.json', 'matieres.json', 'ciel.json', 'ciel_vu.webp', 'ciel_doux.webp', 'communs.glb'] + [f'{n}_c_512.ktx2' for n in couleurs] + [f'{n}_n_256.ktx2' for n in reliefs] + [f'{p}_512.ktx2' for p in pages if p not in tard] + neutres + [f'reflet_{s}_256.ktx2' for s in sondes]; formes = []
    for n, o in lots.items():
        k0 = min(0 if n in fins else 1, len(o['triangles']) - 1); avant.append(f'{n}.bin'); avant += [f'{n}_{k}.glb' for k in range(k0, len(o['triangles']))]; formes += [f'{n}_{k}.glb' for k in range(k0)]
    tel = formes + [f'{p}.ktx2' for p in pages] + [f'{n}_n_512.ktx2' for n in reliefs]; pc = formes + [f'{p}.ktx2' for p in pages] + [f'{n}_n_1024.ktx2' for n in reliefs] + [f'{n}_c_1024.ktx2' for n in couleurs] + [f'reflet_{s}_512.ktx2' for s in sondes]
    for l in (tel, pc): l += [f'{p}_512.ktx2' for p in tard]
    # le reste du site : la page, three.js, le tank, le plan. Tailles notees par « node rue/controles.cjs ecrit » ; celles du depot sont refaites ici
    fixes = {f: reseau(f'{T}/{f}') if os.path.exists(f'{T}/{f}') else v for f, v in D['fixes'].items()}; sons = f'{T}/conduite/sons'; so = sum(os.path.getsize(f'{sons}/{f}') for f in os.listdir(sons)) if os.path.isdir(sons) else 0
    absents = sorted({f for f in avant + tel + pc if not os.path.exists(f'{L}/{f}')}); po = lambda l: sum(reseau(f'{L}/{f}') for f in l if f not in absents); a = po(avant) + sum(fixes.values())
    return dict(avant=avant, fixes=fixes, absents=absents, vide=not fixes, mo=a / 1e6, telephone=(a + po(tel) + so) / 1e6, ordinateur=(a + po(pc) + so) / 1e6)
if __name__ == '__main__': print(json.dumps(compte(sys.argv[1])))
