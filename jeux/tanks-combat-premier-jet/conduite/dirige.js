// Conduite simple (demande 21) : on montre une direction a l'ecran, la caisse s'oriente toute seule en roulant.
// haut : la ou regarde la camera ; gauche, droite : ces cotes de l'ecran ; bas : marche arriere, tout droit, ou en biais avec gauche ou droite.
// Entree : { avance, tourne, tir } de commandes.js. Sortie : la meme chose, que physique.js comprend. Le clic droit (viser de pres) garde le cap : on peut viser de cote en roulant.
const DEG = Math.PI / 180, borne = (v, a, b) => v < a ? a : v > b ? b : v, tour = a => Math.atan2(Math.sin(a), Math.cos(a)), palier = (x, a, b) => borne((x - a) / (b - a), 0, 1);
export const DIRIGE = { rotation: 60 * DEG, frein: 8.5, arriere: 60 * DEG, plein: 9 * DEG, lent: 22 * DEG, pivote: 75 * DEG, arrete: 110 * DEG, allure: 4, pas: 2 };   // rad/s et m/s2 du tank du joueur ; angles ; m/s en tournant beaucoup
export function creeDirige(options = {}) {
  const O = { ...DIRIGE, ...options }; let sens = 0, cap0 = null, touche = '', colle = 0, degage = 0;
  const o = { but: null, remet() { sens = 0; cap0 = null; touche = ''; colle = degage = 0; o.but = null; }, commande(c, e, lacet, vise = false, dt = 1 / 60) {
    const m = Math.min(1, Math.hypot(c.avance, c.tourne)); if (m < .02) { o.remet(); return { ...c, avance: 0, tourne: 0 }; }
    const t = Math.round(Math.atan2(c.tourne, c.avance) * 4) + ''; if (!vise || cap0 === null || t !== touche) cap0 = lacet; if (t !== touche) colle = degage = 0; touche = t;
    const a = Math.atan2(c.tourne, c.avance), recule = Math.abs(a) > Math.PI - O.arriere;   // a : 0 vers le haut, + vers la gauche
    if (recule) { const biais = tour(a + Math.PI); if (Math.abs(biais) < 8 * DEG) { o.but = e.cap; sens = 0; return { ...c, avance: -m, tourne: 0 }; } o.but = tour(cap0 + biais); }
    else o.but = tour(cap0 + a);
    let d = tour(o.but - e.cap); if (Math.abs(d) > 150 * DEG && sens && Math.sign(d) !== sens) d += sens * 2 * Math.PI; sens = Math.sign(d);   // demi-tour : ne change pas d'avis en route
    // la rotation met un peu de temps a s'arreter : on vise l'angle ou elle s'arretera
    const reste = d - e.w * .1, r = Math.abs(d), tourne = borne(reste / O.plein, -1, 1);
    const allure = r < O.lent ? 1e9 : r < O.pivote ? O.allure + 4 * (1 - palier(r, O.lent, O.pivote)) : r < O.arrete ? O.pas + (O.allure - O.pas) * (1 - palier(r, O.pivote, O.arrete)) : 0, s = recule ? -1 : 1, v = e.v * s, vm = recule ? 15 / 3.6 : 12.5;
    let av = allure > vm ? m : v > allure + .4 ? (v > .5 ? -borne((v - allure) * .4, .35, 1) : 0) : Math.min(m, allure / vm / (1 - .4 * Math.abs(tourne)));
    // coince contre un mur ou une voiture alors qu'il reste a tourner : petite manoeuvre toute seule, dans l'autre sens, comme un conducteur
    if (degage > 0) { degage -= dt; return { ...c, avance: -.7 * s, tourne }; }
    if (r > 5 * DEG && Math.abs(e.v) < .3 && Math.abs(e.w) < 4 * DEG) { colle += dt; if (colle > .35) { colle = 0; degage = .9; } } else colle = Math.max(0, colle - dt);
    return { ...c, avance: av * s, tourne }; } };
  return o;
}
