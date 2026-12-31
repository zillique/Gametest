// Chaque controle doit refuser une faute mise expres. On copie les regles dans un dossier provisoire, on y met la faute, on lance le controle : la ligne visee doit dire NON TENU.
// node essais_fautifs_combat.mjs [mot] [dossier provisoire] ; sans mot : tout. Les fichiers du jeu ne sont jamais modifies.
import { cpSync, mkdirSync, readFileSync, writeFileSync, rmSync } from 'fs'; import { spawnSync } from 'child_process'; import { fileURLToPath } from 'url'; import { tmpdir } from 'os';
const ICI = fileURLToPath(new URL('..', import.meta.url)), [mot = '', base = tmpdir()] = process.argv.slice(2), D = base + '/fautifs-combat';
// nom, fichier, texte exact, faute, controle lance, ligne qui doit refuser
const F = [
  ['obus-traverse', 'combat/obus.js', "const q = A.M.rayon(a, d, l, { garde: arrete });", "const q = A.M.rayon(a, d, l, { garde: s => arrete(s) && (s.x ?? s.x0) > 0 });", 'tirs 5 200', 'murs traverses'],
  ['obus-au-hasard', 'combat/obus.js', 'o.v[1] - G * PAS, o.v[2]]', 'o.v[1] - G * PAS * (1 + 9 * Math.random()), o.v[2]]', 'tirs 5 200', 'ecart du point touche'],
  ['degats-arriere', 'combat/degats.js', 'arriere: 60', 'arriere: 40', 'faces 8 60', 'degats faux'],
  ['ricochet-25', 'combat/degats.js', 'RICOCHET = 20', 'RICOCHET = 25', 'faces 8 60', 'ricochets au-dessus'],
  ['ricochet-15', 'combat/degats.js', 'RICOCHET = 20', 'RICOCHET = 15', 'faces 8 60', 'ricochets au-dessus'],
  ['train-trop-haut', 'combat/monde.js', 'train: .66', 'train: .9', 'faces 8 60', 'face annoncee fausse'],
  ['sans-degagement', 'combat/chemins.js', '++bloque > 120', '++bloque > 1e9', 'parties normal 1001 4', 'ennemis coinces'],
  ['ennemi-endormi', 'combat/partie.js', 'bouge(e.t, e.commande(p.temps, PAS))', 'bouge(e.t, p.temps % 30 < 10 ? {} : e.commande(p.temps, PAS))', 'parties normal 1001 2', 'immobiles'],
  ['arrivee-devant-soi', 'combat/partie.js', "if (!bon(q) || !p.cache(q.x, q.z, cap)) return false;", 'if (!bon(q)) return false;', 'parties normal 1001 3', 'arrivees visibles'],
  ['epave-fantome', 'combat/monde.js', 'for (const e of A.epaves) yield* e.solides; ', '', 'parties normal 1001 3', 'enfoncement entre tanks'],
  ['mission-sans-fin', 'combat/partie.js', 'fait < MISSION && !p.mort', 'fait < MISSION - 1 && !p.mort', 'parties facile 1001 1 5', 'parties sans fin'],
  ['camera-dans-un-tank', 'combat/monde.js', 'mou: false, tank: t', 'mou: true, tank: t', 'camera', 'au plus pres'],
  ['ennemi-trop-fort', 'combat/partie.js', 'normal: { vie: 130', 'normal: { vie: 10', 'parties normal 1001 3', 'victoires'],
  ['ennemi-au-hasard', 'combat/partie.js', 'hasard: alea, niveau', 'hasard: Math.random, niveau', 'graine 204 1', 'jouees deux fois'],
  ['objets-jamais-remis', 'combat/partie.js', 'M.remet();', 'void 0;', 'graine 204 1', 'jouees deux fois'],
  ['objet-reste-solide', 'combat/partie.js', 'function casse(s, par, sens, t = null) { M.retire(s);', 'function casse(s, par, sens, t = null) {', 'casse', 'encore solide'],
  ['epave-trop-vite', 'combat/partie.js', 'k = POUSSE * PAS, dx', 'k = 2 * POUSSE * PAS, dx', 'epaves 3 12', 'poussees : vitesse'],
  ['epave-dans-le-mur', 'combat/partie.js', 'if (l.some(o => !o.bas && distanceA(o, x, z) < .02)) { ok = false; break; }', '', 'mur', 'epave dans le mur'],
  ['epave-clouee', 'combat/partie.js', 'if (!ok) continue; E.x = e.x', 'continue; E.x = e.x', 'mur', 'n avancent pas'],
  ['pas-trop-long', 'combat/partie.js', 'p.radar.maj(', 'if (n % 500 === 0) { const t = performance.now(); while (performance.now() - t < 15); } p.radar.maj(', 'temps normal 201 1', 'calcul par pas'],
];
let rate = 0, n = 0; for (const [nom, fic, avant, faute, cmd, ligne] of F.filter(f => f[0].includes(mot))) { n++; rmSync(D, { recursive: true, force: true }); mkdirSync(D, { recursive: true }); for (const d of ['combat', 'conduite', 'maquette']) cpSync(ICI + d, D + '/' + d, { recursive: true, filter: s => !/sons$|\.mp3$|\.ogg$/.test(s) }); for (const f of ['maquette/plan.json', 'maquette/commun.js', 'maquette/trajet.js', 'tank/livre/reperes.json']) cpSync(ICI + f, D + '/' + f);
  const t = readFileSync(D + '/' + fic, 'utf8'), k = t.split(avant).length - 1; if (k !== 1) { rate++; console.log(`A REFAIRE | ${nom} | texte trouve ${k} fois dans ${fic}`); continue; } writeFileSync(D + '/' + fic, t.replace(avant, () => faute));
  const r = spawnSync('node', ['controles-combat.mjs', ...cmd.split(' ')], { cwd: D + '/combat', encoding: 'utf8', timeout: 400000 }), l = (r.stdout || '').split('\n').find(l => l.includes(ligne)) || (r.stderr || '').slice(0, 300), ok = l.startsWith('NON TENU'); if (!ok) rate++; console.log(`${ok ? 'refusee  ' : 'ACCEPTEE '} | ${nom} | ${l.slice(0, 230)}`); }
rmSync(D, { recursive: true, force: true }); console.log(`${n - rate} fautes refusees sur ${n}`); process.exit(rate ? 1 : 0);
