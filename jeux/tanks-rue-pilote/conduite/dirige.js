// Conduite simple (demande 21) : on montre une direction a l'ecran, la caisse s'oriente toute seule en roulant.
// haut : la ou regarde la camera ; gauche, droite : ces cotes de l'ecran ; bas : marche arriere, tout droit, ou en biais avec gauche ou droite.
// Entree : { avance, tourne, tir } de commandes.js. Sortie : la meme chose, que physique.js comprend. Le clic droit (viser de pres) garde le cap : on peut viser de cote en roulant.
const DEG = Math.PI / 180, borne = (v, a, b) => v < a ? a : v > b ? b : v, tour = a => Math.atan2(Math.sin(a), Math.cos(a)), palier = (x, a, b) => borne((x - a) / (b - a), 0, 1);
export const DIRIGE = { rotation: 60 * DEG, frein: 8.5, arriere: 60 * DEG, plein: 9 * DEG, lent: 22 * DEG, pivote: 75 * DEG, arrete: 110 * DEG, allure: 4, pas: 2 };   // rad/s et m/s2 du tank du joueur ; angles ; m/s en tournant beaucoup
// tank du joueur en mode arcade (demande 22) : tourne et freine bien plus fort, sans jamais glisser
export const ARCADE = { rotation: 130 * DEG, lateral: 22, frein: 20, accel: 5, etablie: .12, arretee: .1, braquage: .1, tourelle: 110 * DEG, canon: 40 * DEG };
export function creeDirige(options = {}) {
  const O = { ...DIRIGE, ...options }; let sens = 0, cap0 = null, touche = '', colle = 0, degage = 0, pris = 0, vu = null, calme = 9, arr = false, plan = null, age = 9, tirVu = -99, demande = null, droit = 0; const guide = O.guide;
  const o = { but: null, suit: false,
    // vue qui suit (au choix du joueur) : elle se remet derriere le tank qui avance, si la souris ne bouge plus depuis 0,8 s. La direction demandee reste celle du moment ou l'on a appuye : tenir « droite » fait un virage, pas un cercle
    vue(C, e, dt, tient = false) { dt = Math.min(dt, .1); if (e.tir !== tirVu) { tirVu = e.tir; calme = Math.min(calme, -.7); } if (tient) calme = Math.min(calme, 0);   // un pouce pose pour viser, ou un tir il y a moins de 1,5 s : la vue ne bouge pas
      if (vu !== null) { const main = C.lacet - vu; if (Math.abs(main) > 1e-6) { calme = Math.min(calme, 0); if (o.suit && cap0 !== null) cap0 += main; } else calme += dt; } if (o.suit && !tient && calme > .8 && (e.v > 1 || guide && demande !== null) && !arr && !C.vise) C.lacet += borne(tour(e.cap - C.lacet) * Math.min(1, dt * 2.5), -60 * DEG * dt, 60 * DEG * dt); vu = C.lacet; },
    oublie() { vu = null; calme = 9; o.remet(); }, remet() { sens = 0; cap0 = null; touche = ''; colle = degage = 0; o.but = null; plan = demande = null; guide?.oublie(); }, commande(c, e, lacet, vise = false, dt = 1 / 60) {
    const m = Math.min(1, Math.hypot(c.avance, c.tourne)); if (m < .02) { arr = false; o.remet(); return { ...c, avance: 0, tourne: 0 }; }
    const t = Math.round(Math.atan2(c.tourne, c.avance) * 4) + ''; const a0 = Math.atan2(c.tourne, c.avance); if (o.suit ? cap0 === null || Math.abs(tour(a0 - pris)) > 40 * DEG : !vise || cap0 === null || t !== touche) { cap0 = lacet; pris = a0; } if (t !== touche && !guide) colle = degage = 0; touche = t;
    if (o.suit && guide && Math.abs(a0) < .1) { cap0 = lacet; pris = a0; }   // tout droit avec la vue qui suit : le tank suit la rue, et la vue suit le tank
    const a = Math.atan2(c.tourne, c.avance), recule = Math.abs(a) > Math.PI - O.arriere; arr = recule;   // a : 0 vers le haut, + vers la gauche
    if (recule) { const biais = tour(a + Math.PI); if (Math.abs(biais) < 8 * DEG) { o.but = e.cap; sens = 0; return { ...c, avance: -m, tourne: 0 }; } o.but = tour(cap0 + biais); }
    else o.but = tour(cap0 + a);
    // assistance : le meilleur trajet, refait 15 fois par seconde
    if (guide && !recule) { if (demande === null || Math.abs(tour(o.but - demande)) > 30 * DEG) { droit = e.cap; age = 9; } demande = o.but; if (++age >= 4) { age = 0; plan = guide.choisis(e, o.but, droit); } o.attend = plan.attend; o.but = plan.but; if (plan.allure < 2.1 && Math.abs(tour(o.but - e.cap)) < 15 * DEG) plan.allure = 3; } else { demande = null; plan = null; }
    let d = tour(o.but - e.cap); if (Math.abs(d) > 150 * DEG && sens && Math.sign(d) !== sens) d += sens * 2 * Math.PI; sens = Math.sign(d);   // demi-tour : ne change pas d'avis en route
    // la rotation met un peu de temps a s'arreter : on vise l'angle ou elle s'arretera
    const reste = d - e.w * (guide ? .06 : .1), r = Math.abs(d), tourne = borne(reste / (guide ? 12 * DEG : O.plein), -1, 1);
    const allure = plan ? (r > O.arrete && e.v < 3 ? 0 : plan.allure >= 12.4 ? 1e9 : plan.allure) : r < O.lent ? 1e9 : r < O.pivote ? O.allure + 4 * (1 - palier(r, O.lent, O.pivote)) : r < O.arrete ? O.pas + (O.allure - O.pas) * (1 - palier(r, O.pivote, O.arrete)) : 0, s = recule ? -1 : 1, v = e.v * s, vm = recule ? 15 / 3.6 : 12.5;
    let av = allure > vm ? m : v > allure + .4 ? (v > .5 ? -borne((v - allure) * .4, .35, 1) : 0) : Math.min(m, allure / vm / (1 - .4 * Math.abs(tourne)));
    // coince contre un mur ou une voiture alors qu'il reste a tourner : petite manoeuvre toute seule, dans l'autre sens, comme un conducteur
    if (degage > 0) { degage -= dt; return { ...c, avance: -.7 * s, tourne }; }
    if (guide ? plan && r > 5 * DEG && e.v < 1.2 && (plan.note < 2.5 || Math.abs(e.w) < 4 * DEG) : r > 5 * DEG && Math.abs(e.v) < .3 && Math.abs(e.w) < 4 * DEG) { colle += dt; if (colle > (guide ? .25 : .35)) { colle = 0; degage = .9; } } else colle = Math.max(0, colle - dt);
    return { ...c, avance: av * s, tourne }; } };
  return o;
}
