// Fabrique la page d'essai de la conduite : TROIS=<paquet three> node publie_conduite.cjs <dossier tanks> <dossier de sortie>
// Suit les « import » à partir de essai.js, ne copie que ce qui sert, et rend les adresses relatives (page servie sous un sous-dossier).
// Page de combat : ajouter « combat » à la fin de la commande. Rue pilote : ajouter « rue », et au besoin LIVRE=<dossier livre> devant (sinon etape2/livre, qui doit avoir ses petites images : rue/demi.mjs).
const fs = require('fs'), path = require('path'), [src, out] = process.argv.slice(2, 4).map(x => path.resolve(x)), page = process.argv[4] || 'conduite', T = process.env.TROIS, vus = new Set();
const copie = (u, texte) => { const d = path.join(out, u); fs.mkdirSync(path.dirname(d), { recursive: true }); fs.writeFileSync(d, texte); };
const suit = u => { if (vus.has(u)) return; vus.add(u); const t3 = u.startsWith('three/'), f = t3 ? path.join(T, u.slice(6)) : path.join(src, u); let t = fs.readFileSync(f, 'utf8');
  for (const m of t.matchAll(/(?:^|[;\s}])(?:import|export)\s*(?:[\w*{}\s,$]+from\s*)?['"]([^'"]+)['"]|import\(\s*['"]([^'"]+)['"]\s*\)/g)) { const i = m[1] || m[2]; suit(i === 'three' ? 'three/build/three.module.js' : i.startsWith('three/addons/') ? 'three/examples/jsm/' + i.slice(13) : path.posix.join(path.posix.dirname(u), i)); }
  copie(u, t3 ? t : t.replaceAll("'/three/", "'../three/")); };
fs.mkdirSync(out, { recursive: true }); suit({ combat: 'combat/jeu.js', rue: 'rue/rue.js' }[page] || 'conduite/essai.js');
for (const u of ['maquette/plan.json', 'conduite/saillies.json', 'conduite/groupes.json', 'tank/CREDITS.md', ...fs.readdirSync(path.join(src, 'conduite/sons')).map(x => 'conduite/sons/' + x), ...fs.readdirSync(path.join(src, 'tank/livre')).map(x => 'tank/livre/' + x)]) copie(u, fs.readFileSync(path.join(src, u)));
if (page === 'combat') for (const u of ['combat/eau.webp', 'combat/chutes.json']) copie(u, fs.readFileSync(path.join(src, u)));   // carte de l'eau (combat/peins-eau.cjs) et chutes du lampadaire (combat/prepare-chutes.mjs)
if (page === 'rue') { suit('conduite/pilote.js');   // le pilote sert a outils/essai_carte_rue.py
  const L = path.resolve(process.env.LIVRE || path.join(src, 'etape2/livre')), l = fs.readdirSync(L).filter(x => /\.(json|glb|bin|webp|ktx2)$/.test(x)), G = JSON.parse(fs.readFileSync(path.join(L, 'lots.json'))); for (let p = 0; p < (G.pages ?? 1); p++) for (const k of p < (G.neons ?? 1e3) ? 'abn' : 'ab') if (!l.includes(`page_${p}_${k}_512.ktx2`)) throw new Error(`il manque page_${p}_${k}_512.ktx2 : lancer rue/demi.mjs`);
  for (const x of l) copie('etape2/livre/' + x, fs.readFileSync(path.join(L, x))); for (const u of ['rue/depart.json', 'rue/photos.json', 'rue/photos.webp', 'etape2/obstacles_rue.json']) copie(u, fs.readFileSync(path.join(src, u))); }
for (const x of ['basis_transcoder.js', 'basis_transcoder.wasm']) copie('three/examples/jsm/libs/basis/' + x, fs.readFileSync(path.join(T, 'examples/jsm/libs/basis', x)));
copie('three/LICENSE', fs.readFileSync(path.join(T, 'LICENSE')));
copie('index.html', fs.readFileSync(path.join(src, page + '/index.html'), 'utf8').replace('<meta charset="utf-8">', '<meta charset="utf-8"><base href="' + page + '/"><meta name="robots" content="noindex">').replaceAll('"/three/', '"../three/').replace('<title>Conduite du tank</title>', '<title>Tanks : essai de conduite</title>').replace('<h1>Conduite du tank</h1>', '<h1>Tanks : essai de conduite</h1><p>Ville encore simplifiée, pour juger la conduite et la caméra.</p>'));
console.log(vus.size, 'modules');
