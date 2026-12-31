// Fabrique la page d'essai de la conduite : TROIS=<paquet three> node publie_conduite.cjs <dossier tanks> <dossier de sortie>
// Suit les « import » à partir de essai.js, ne copie que ce qui sert, et rend les adresses relatives (page servie sous un sous-dossier).
// Page de combat : ajouter « combat » à la fin de la commande.
const fs = require('fs'), path = require('path'), [src, out] = process.argv.slice(2, 4).map(x => path.resolve(x)), page = process.argv[4] || 'conduite', T = process.env.TROIS, vus = new Set();
const copie = (u, texte) => { const d = path.join(out, u); fs.mkdirSync(path.dirname(d), { recursive: true }); fs.writeFileSync(d, texte); };
const suit = u => { if (vus.has(u)) return; vus.add(u); const t3 = u.startsWith('three/'), f = t3 ? path.join(T, u.slice(6)) : path.join(src, u); let t = fs.readFileSync(f, 'utf8');
  for (const m of t.matchAll(/(?:^|[;\s}])(?:import|export)\s*(?:[\w*{}\s,$]+from\s*)?['"]([^'"]+)['"]|import\(\s*['"]([^'"]+)['"]\s*\)/g)) { const i = m[1] || m[2]; suit(i === 'three' ? 'three/build/three.module.js' : i.startsWith('three/addons/') ? 'three/examples/jsm/' + i.slice(13) : path.posix.join(path.posix.dirname(u), i)); }
  copie(u, t3 ? t : t.replaceAll("'/three/", "'../three/")); };
fs.mkdirSync(out, { recursive: true }); suit(page === 'combat' ? 'combat/jeu.js' : 'conduite/essai.js');
for (const u of ['maquette/plan.json', 'conduite/saillies.json', 'conduite/groupes.json', 'tank/CREDITS.md', ...fs.readdirSync(path.join(src, 'conduite/sons')).map(x => 'conduite/sons/' + x), ...fs.readdirSync(path.join(src, 'tank/livre')).map(x => 'tank/livre/' + x)]) copie(u, fs.readFileSync(path.join(src, u)));
for (const x of ['basis_transcoder.js', 'basis_transcoder.wasm']) copie('three/examples/jsm/libs/basis/' + x, fs.readFileSync(path.join(T, 'examples/jsm/libs/basis', x)));
copie('three/LICENSE', fs.readFileSync(path.join(T, 'LICENSE')));
copie('index.html', fs.readFileSync(path.join(src, page + '/index.html'), 'utf8').replace('<meta charset="utf-8">', '<meta charset="utf-8"><base href="' + page + '/"><meta name="robots" content="noindex">').replaceAll('"/three/', '"../three/').replace('<title>Conduite du tank</title>', '<title>Tanks : essai de conduite</title>').replace('<h1>Conduite du tank</h1>', '<h1>Tanks : essai de conduite</h1><p>Ville encore simplifiée, pour juger la conduite et la caméra.</p>'));
console.log(vus.size, 'modules');
