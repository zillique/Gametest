// Radar : donnees seulement. Une trace fait le tour en 2 s ; un ennemi s'allume quand elle passe sur lui, puis s'eteint peu a peu.
export const TOUR = 2, RAYON = 120;
// le lieu ou se trouve le joueur donne la portee : places et boulevards degages, ou ruelles et pieds de tours
export const portee = (x, z) => Math.abs(x) <= 13 && Math.abs(z) <= 13 || Math.max(Math.abs(x), Math.abs(z)) >= 45.5 ? 120 : 70;
export function creeRadar() {
  const C = new Map(), r = { trace: 0, portee: 70, contacts: [] };
  r.maj = (dt, t, s, ennemis) => { const a0 = r.trace, a1 = a0 + dt / TOUR * 2 * Math.PI; r.trace = a1 % (2 * Math.PI); r.portee = portee(s.x, s.z);
    for (const e of ennemis) { const q = e.P.etat, dx = q.x - s.x, dz = q.z - s.z, b = ((Math.atan2(dx, dz) - s.cap) % 6.283185 + 6.283185) % 6.283185, sous = b >= a0 && b < a1 || b + 6.283185 < a1; if (sous && Math.hypot(dx, dz) <= r.portee) C.set(e.id, { id: e.id, x: q.x, z: q.z, t, force: e.immobile >= 4 ? .5 : 1 }); }
    for (const [id, c] of C) { c.eclat = c.force * Math.max(0, 1 - (t - c.t) / TOUR / 1.05); if (c.eclat <= 0 || !ennemis.some(e => e.id === id)) C.delete(id); } r.contacts = [...C.values()]; };
  return r;   // trace : angle depuis l'avant du tank, vers la gauche ; contacts : { id, x, z, eclat de 0 a 1 }, a la place vue au passage de la trace
}
