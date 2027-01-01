// Une partie de combat, sans image. La page ne fait que trois choses : donner les commandes a chaque pas, lire l'etat, et dessiner les evenements.
//   const p = creePartie({ monde, plan, elevMin, graine: 1, niveau: 'normal' });          monde : creeMonde(...) de conduite/obstacles.js
// vagues: false : aucun ennemi n'arrive (controles).
//   p.pas({ avance, tourne, tir, point: [x, y, z], vue: { pos, dir } })                    un pas de 1/60 s ; vue : la camera, facultative, sert a ne rien faire apparaitre ni disparaitre a l'ecran
//   p.evenements()                                                                         rend et vide la liste : { type, t, ... }
//   p.photo()                                                                              etat complet en donnees simples ; deux parties de memes graines et memes commandes donnent les memes photos
//   Rejouer : creer une nouvelle partie avec le meme monde (il est remis en etat).
// Evenements :
//   arrivee { id, x, z }           tir { id, point, sens }              impact { id, point, sens, sur: 'mur' | 'sol' | 'epave' | 'tank', nom }
//   touche { id, de, point, normale, face, degats, vie }                ricochet { id, de, point, normale, face }
//   chenille { id, cote }          reparation { id, cote, duree }       reparee { id, cote }        abime { id }
//   destruction { id, joueur }     epave-retiree { id }                 casse { n, nom, x, z, sens: [x, z], par: 'tank' | 'obus', de: tank ou null, vite: m/s }
//   fin { gagne, temps, tirs, touches, detruits }
// Lecture directe : p.joueur, p.ennemis[].t, p.epaves (id, x, z, cap, y), p.obus (p, sortie, v), p.radar, p.repere() (ou tomberait l'obus), p.chenille(tank), p.fin.
// obus : numero de l'obus, dans tir, impact, touche et ricochet ; le meme que p.obus[].n.
// id : 0 pour le joueur, 1 a 5 pour les ennemis. cote : 0 gauche, 1 droite.
import { PAS } from '../conduite/physique.js'; import { parcours, aDistance } from '../maquette/trajet.js'; import { hasard } from '../maquette/commun.js';
import { creeArene, CAISSE, arrete } from './monde.js'; import { creeChemins } from './chemins.js'; import { creeObus, avance, prevois, corrige, normale } from './obus.js'; import { creeEnnemi, oeil } from './ennemi.js'; import { creeRadar } from './radar.js'; import { creeCassables, vaRenverser, SEUIL } from './cassables.js'; import { distanceA } from '../conduite/obstacles.js';
export const MISSION = 5, RECHARGE = 3;
// vie du joueur ; recharge de l'ennemi, en s ; visee : ecart au hasard, en degres ; debut : le meme, tant que le joueur n'a detruit aucun tank ; seul : un seul ennemi tire a la fois.
// Visee et recharge reglees pour les fourchettes de victoire du pilote moyen ; avec les valeurs de depart de la fiche (1,3 degre et 6 s en normal) il perdait 10 parties sur 10
export const NIVEAUX = { facile: { vie: 160, recharge: 8, visee: 5, seul: true }, normal: { vie: 130, recharge: 6, visee: 3.7, seul: true }, difficile: { vie: 100, recharge: 5.5, visee: 2.2, debut: 5, seul: false } };
const REPARE = 8, MONTRE = 1.1, PAUSE = 10, LENT = .3, RETOUR = 3, LOIN = 60, POUSSE = 5 / 3.6;

export function creePartie({ monde: M, plan, elevMin, graine = 1, niveau = 'normal', depart = null, vagues = true }) {
  M.remet(); const A = creeArene(M), casses = creeCassables(M), C = creeChemins(A, plan), N = NIVEAUX[niveau]; let tirage = 0; const h = hasard(graine), alea = () => { tirage++; return h(); };
  // commun.lourd : un seul gros calcul par pas (effacement d'un canon, detour, lieu d'arrivee, carte des passages)
  const D = depart || aDistance(parcours(plan.trajets.circuit), 6), L = [], commun = { tireur: null, premier: false, lourd: () => dernierPrevu !== n && (dernierPrevu = n, true) }, aMesurer = []; let lieux = []; let n = 0, prochain = 0, fait = 0, numero = 0, cherche = false, dernierPrevu = -1, vue = null;
  const dit = (type, o) => L.push({ type, t: p.temps, ...o });
  const p = { A, C, casses, ennemis: [], epaves: A.epaves, obus: [], radar: creeRadar(), fin: null, temps: 0, detruits: 0, tirs: 0, touches: 0, niveau, graine, cassees: [] };
  function equipe(t, V) { t.chen = null; t.repit = -99; t.vmax = V; t.immobile = 0; t.renverse = () => Math.abs(t.P.etat.v) > SEUIL; return t; }
  const j = p.joueur = equipe(A.tank(0, D, elevMin, { recharge: RECHARGE })); j.vie = j.vieMax = N.vie;
  // ce que la camera du joueur peut voir : la vraie, si la page la donne, et celle qui se tiendrait derriere le tank, a 10 et 14 m
  const yeux = () => { const s = j.P.etat, a = s.butT ?? s.tourelle, l = [oeil(s), [s.x, s.y + 4.3, s.z]]; for (const d of [10, 14]) l.push([s.x - Math.sin(a) * d, s.y + 4.6, s.z - Math.cos(a) * d]); if (vue) l.push(vue.pos); return l; };
  const points = (x, z, cap) => { const S = Math.sin(cap), K = Math.cos(cap), l = []; for (const [u, f] of [[1.8, 3.5], [-1.8, 3.5], [1.8, -3.5], [-1.8, -3.5], [0, 0], [0, 6.3], [1.8, 0], [-1.8, 0], [1.8, 1.75], [-1.8, 1.75], [1.8, -1.75], [-1.8, -1.75], [0, 3.5], [0, -3.5], [.9, 3.5], [-.9, 3.5], [.9, -3.5], [-.9, -3.5]]) for (const y of [.3, 1.4, 2.4]) l.push([x + u * K + f * S, y, z - u * S + f * K]); return l; };
  p.cache = (x, z, cap) => { const Y = yeux(); return points(x, z, cap).every(q => Y.every(o => !A.voit(o, q, [], true))); };
  // sur la ceinture, a 60 m au moins du joueur, cache a sa vue ; il entrera en roulant
  // un seul lieu essaye par pas : tout chercher d'un coup prenait 20 a 35 ms
  const anneau = parcours(plan.trajets.ceinture); function arrivee() { const s = j.P.etat, l = lieux, bon = q => Math.hypot(q.x - s.x, q.z - s.z) >= LOIN + 2 && A.tanks.every(t => Math.hypot(t.P.etat.x - q.x, t.P.etat.z - q.z) > 16) && A.epaves.every(o => Math.hypot(o.x - q.x, o.z - q.z) > 14);
    if (!l.length) for (let d = 0; d < anneau.longueur; d += 6) { const q = aDistance(anneau, d); if (bon(q)) l.push(q); }
    { if (!l.length) return false; const q = l.splice(alea() * l.length | 0, 1)[0], cap = q.cap + (alea() < .5 ? Math.PI : 0); if (!bon(q) || !p.cache(q.x, q.z, cap)) return false; const t = equipe(A.tank(++fait, { x: q.x, z: q.z, cap }, elevMin, { recharge: N.recharge })); if (!t.P.libre({})) { A.retire(t); fait--; return false; }
      const rang = p.ennemis.length && p.ennemis[0].rang === 1 ? 7 : 1; t.P.reglages.quand = s => { const k = n % 12, juste = k === rang || t.enRetard; if (!juste) return false; t.enRetard = !commun.lourd(); return !t.enRetard; };
      const e = creeEnnemi({ A, C, t, joueur: j, hasard: alea, niveau: N, commun }); e.rang = rang; p.ennemis.push(e); dit('arrivee', { id: t.id, x: q.x, z: q.z }); lieux = []; return true; } }
  // --- degats
  function blesse(t, c, o) { const s = t.P.etat; if (c.ricoche) { dit('ricochet', { id: t.id, de: o.de.id, obus: o.n, point: c.point, normale: c.normale, sens: c.sens, face: c.face }); return; } if (t !== j && o.de !== j) { dit('impact', { id: o.de.id, point: c.point, normale: c.normale, sens: c.sens, sur: 'tank', nom: 'tank', obus: o.n }); return; }   // pas de degats entre ennemis
    const v0 = t.vie, max = t === j ? N.vie : 100; t.vie = Math.max(0, t.vie - c.degats); if (o.de === j) p.touches++; dit('touche', { id: t.id, de: o.de.id, obus: o.n, point: c.point, normale: c.normale, sens: c.sens, face: c.face, degats: c.degats, vie: t.vie });
    if (c.face === 'train' && !t.chen && p.temps >= t.repit && t.vie > 0) { t.chen = { cote: c.cote, fin: p.temps + REPARE, montree: false }; dit('chenille', { id: t.id, cote: c.cote }); }
    if (v0 >= 50 && t.vie < 50 && t.vie > 0) dit('abime', { id: t.id }); if (v0 > 0 && !t.vie) detruit(t); }
  function detruit(t) { const s = t.P.etat; s.coupe = true; dit('destruction', { id: t.id, joueur: t === j }); if (t === j) { p.mort = p.temps; return; } p.detruits++; commun.tue = true; j.vie = Math.min(N.vie, j.vie + 50); if (commun.tireur === t.id) commun.tireur = null; prochain = p.temps + RETOUR;
    A.retire(t); p.ennemis = p.ennemis.filter(e => e.t !== t); const S = { ...t.solides[0], nom: 'epave', tank: null }; delete S.bas; const e = { id: t.id, x: s.x, z: s.z, y: s.y, cap: s.cap, etat: s, solides: [S], depuis: p.temps, poussable: false }; S.epave = e; A.epaves.push(e); }
  // epave : poussable si elle ne laisse pas 4,4 m pour passer. On cherche un detour entre l'avant et l'arriere, le long du trajet le plus proche
  function bouchee(e) { const q = C.pres(e.x, e.z), S = Math.sin(q.cap), K = Math.cos(q.cap), bout = g => { let m = null, b = 1e9; for (const o of C.G) if (o.trajet === q.trajet) { const f = (o.x - e.x) * S + (o.z - e.z) * K, d = Math.hypot(o.x - e.x, o.z - e.z); if (f * g > 0 && d > 7.5 && d < b) { b = d; m = o; } } return m; }, a = bout(-1), b = bout(1); return !!a && !!b && !C.detour(a, b, e.solides.concat(A.epaves.filter(o => o !== e).flatMap(o => o.solides)), 2.2); }
  // le tank qui pousse va a 5 km/h ; l'epave avance d'autant, glisse le long d'un mur, et s'arrete si rien ne passe
  // on relit le bord de l'epave tous les 35 cm, et, au juste, les objets ronds et les coins de mur, qui passeraient entre deux de ces points
  function pousse(t, cmd) { const s = t.P.etat; t.pousse = false; if (!cmd.avance) return; const g = Math.sign(cmd.avance); for (const e of A.epaves) { if (!e.poussable || Math.hypot(e.x - s.x, e.z - s.z) > 8.5) continue; const E = e.solides[0], d = POUSSE * PAS + .012, u = [Math.sin(s.cap) * g, Math.cos(s.cap) * g], bord = k => { let m = 9; for (const i of [-1.75, -.9, 0, .9, 1.75]) m = Math.min(m, distanceA(E, s.x + u[0] * (CAISSE.long + k) + u[1] * i, s.z + u[1] * (CAISSE.long + k) - u[0] * i)); return m; }; if (bord(0) > .25 && bord(.2) > .02) continue; t.pousse = true; if (Math.abs(s.v) > POUSSE) s.v = Math.sign(s.v) * POUSSE; if (bord(d) > 0) continue;
      for (const a of [0, .5, -.5, 1, -1]) { const c = Math.cos(a), n = Math.sin(a), k = POUSSE * PAS, dx = (u[0] * c + u[1] * n) * k, dz = (u[1] * c - u[0] * n) * k, l = A.M.autour(e.x + dx, e.z + dz, 4.2); let ok = true; const S = { ...E, x: E.x + dx, z: E.z + dz }; for (let i = -3.5; i < 3.6 && ok; i += .35) for (const w of [-1.8, 1.8]) for (const [f, b] of [[i, w], [w * 1.944, i * .514]]) { const x = S.x + E.ux * f - E.uz * b, z = S.z + E.uz * f + E.ux * b; if (l.some(o => !o.bas && distanceA(o, x, z) < .02)) { ok = false; break; } } if (ok) for (const o of l) if (!o.bas) { if (distanceA(S, o.x, o.z) < (o.type === 'disque' ? o.r + .005 : 0)) ok = false; else if (o.type === 'boite') for (const f of [-o.a, o.a]) for (const b of [-o.b, o.b]) if (distanceA(S, o.x + o.ux * f - o.uz * b, o.z + o.uz * f + o.ux * b) < 0) ok = false; } if (ok) for (const o of A.tanks) if (o !== t && Math.hypot(o.P.etat.x - S.x, o.P.etat.z - S.z) < 8.1 && !separe(S, o.solides[0])) ok = false; if (ok) for (const o of A.epaves) if (o !== e && !separe(S, o.solides[0])) ok = false; if (!ok) continue; E.x = e.x = S.x; E.z = e.z = S.z; e.y = A.hauteur(e.x, e.z); break; } } }
  const separe = (R, S) => { const dx = R.x - S.x, dz = R.z - S.z, c = Math.abs(R.ux * S.ux + R.uz * S.uz), e = Math.abs(R.ux * S.uz - R.uz * S.ux); return Math.abs(dx * S.ux + dz * S.uz) > S.a + R.a * c + R.b * e || Math.abs(dz * S.ux - dx * S.uz) > S.b + R.a * e + R.b * c || Math.abs(dx * R.ux + dz * R.uz) > R.a + S.a * c + S.b * e || Math.abs(dz * R.ux - dx * R.uz) > R.b + S.a * e + S.b * c; };
  function casse(s, par, sens, t = null) { M.retire(s); aMesurer.push(s); p.cassees.push(s.casse.n); dit('casse', { n: s.casse.n, nom: s.nom, x: s.x, z: s.z, sens, par, de: t ? t.id : null, vite: t ? Math.abs(t.P.etat.v) : 0 }); }
  function bouge(t, cmd) { t.cmd = cmd; const s = t.P.etat, G = t.P.reglages; let { avance = 0, tourne = 0 } = cmd; G.vmax = t.chen ? 12.5 * LENT : 12.5; G.varriere = 15 / 3.6 * (t.chen ? LENT : 1); if (t.chen) { const c = t.chen.cote ? -1 : 1, g = Math.sign(s.v) || Math.sign(avance); tourne = Math.max(-1, Math.min(1, tourne * .5 + c * g * .5)); }   // une seule chenille tire : le tank part de ce cote
    if (s.coupe) avance = tourne = 0; if (Math.abs(s.v) > SEUIL) for (const o of vaRenverser(t, PAS)) casse(o, 'tank', [Math.sin(s.cap) * Math.sign(s.v), Math.cos(s.cap) * Math.sign(s.v)], t);
    pousse(t, { avance }); if (t.pousse) G.vmax = Math.min(G.vmax, POUSSE); const x = s.x, z = s.z, tir = s.tir; A.pas(t, { ...cmd, avance, tourne }); t.immobile = Math.hypot(s.x - x, s.z - z) > .002 ? 0 : t.immobile + PAS;
    if (s.tir !== tir && s.tir > 0) { const o = creeObus(t); o.n = ++numero; p.obus.push(o); if (t === j) { p.tirs++; for (const e of p.ennemis) e.entend(s.x, s.z, p.temps); } dit('tir', { id: t.id, obus: o.n, point: o.sortie, sens: o.d }); }
    if (t.chen) { if (!t.chen.montree && p.temps >= t.chen.fin - MONTRE) { t.chen.montree = true; dit('reparation', { id: t.id, cote: t.chen.cote, duree: MONTRE }); } if (p.temps >= t.chen.fin) { dit('reparee', { id: t.id, cote: t.chen.cote }); t.chen = null; t.repit = p.temps + PAUSE; } } }
  p.bouchee = bouchee; p.epave = detruit; p.pas = (cmd = {}) => { if (p.fin) return; n++; p.temps = n * PAS; vue = cmd.vue || null; if (p.mort) cmd = {};
    if (p.temps >= prochain && vagues && p.ennemis.length < 2 && fait < MISSION && !p.mort) cherche = true;
    bouge(j, { ...cmd, vue: undefined, point: cmd.point ? corrige(cmd.point, j.P.etat) : undefined }); if (j.P.etat.prevu === j.P.etat.n) dernierPrevu = n;
    for (const e of [...p.ennemis]) bouge(e.t, e.commande(p.temps, PAS));
    for (const o of p.obus) { const c = avance(A, o); if (!c) continue; o.fini = true; if (c.tank) blesse(c.tank, c, o); else { dit('impact', { id: o.de.id, point: c.point, normale: normale(A, c), sens: c.sens, solide: c.solide, sur: c.sol ? 'sol' : c.solide.epave ? 'epave' : 'mur', nom: c.sol ? 'sol' : c.solide.nom, obus: o.n }); const q = c.solide?.tient || c.solide; if (q?.casse) casse(q, 'obus', [c.sens[0], c.sens[2]]); } } p.obus = p.obus.filter(o => !o.fini);
    // ce qui reste a faire de lourd, si le pas est encore libre
    if (cherche && commun.lourd() && arrivee()) cherche = false; if (aMesurer.length && commun.lourd()) { const s = aMesurer.shift(); C.mesure(s.x - 7, s.z - 7, s.x + 7, s.z + 7); }
    p.radar.maj(PAS, p.temps, j.P.etat, p.ennemis.map(e => e.t));
    if (n % 30 === 0) { for (const e of A.epaves) e.poussable = bouchee(e); if (A.epaves.length > 2) { const e = A.epaves.find(e => Math.hypot(e.x - j.P.etat.x, e.z - j.P.etat.z) > 40 && p.cache(e.x, e.z, e.cap)); if (e) { A.epaves.splice(A.epaves.indexOf(e), 1); dit('epave-retiree', { id: e.id }); } } }
    if (p.detruits >= MISSION || p.mort && p.temps - p.mort >= 3) { if (p.detruits >= MISSION && !p.mort) { p.gagneA ??= p.temps; if (p.temps - p.gagneA < 2) return; } p.fin = { gagne: p.detruits >= MISSION && !p.mort, temps: p.temps, tirs: p.tirs, touches: p.touches, detruits: p.detruits }; dit('fin', p.fin); } };
  p.evenements = () => L.splice(0); p.repere = () => prevois(A, j); p.chenille = t => t.chen ? [t.chen.cote === 0, t.chen.cote === 1] : [false, false]; p.attente = () => MISSION - p.detruits;
  const etat = t => { const s = t.P.etat; return { id: t.id, vie: t.vie, x: s.x, z: s.z, y: s.y, cap: s.cap, v: s.v, tourelle: s.tourelle, elev: s.elev, tir: s.tir, chen: t.chen && t.chen.cote }; };
  p.photo = () => ({ n, tirage, joueur: etat(j), ennemis: p.ennemis.map(e => ({ ...etat(e.t), conduite: e.conduite, vu: e.vu })), epaves: A.epaves.map(e => [e.id, e.x, e.z, e.cap, e.poussable]), obus: p.obus.map(o => o.p), cassees: p.cassees.length, detruits: p.detruits, tirs: p.tirs, touches: p.touches, contacts: p.radar.contacts.map(c => [c.id, c.eclat]), fin: p.fin });
  // la premiere vague est placee des la creation, pendant le chargement
  for (let i = 0; i < 400 && vagues && fait < 2; i++) arrivee();
  return p;
}
// premiers pas a blanc : le navigateur traduit le code pendant le chargement et non pendant la partie, ou les premiers pas prenaient jusqu'a 20 ms
export function chauffe(o, pilote, pas = 240) { const p = creePartie({ ...o, graine: 201 }), q = pilote(p, 201); for (let i = 0; i < pas; i++) p.pas(q.commande()); }
