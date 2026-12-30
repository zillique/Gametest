// Briques et debris libres : le tank les ecrase au passage. pos : les sommets du maillage des briques, 36 par brique (108 nombres). Rien n'est ajoute ni retire, seuls les sommets touches descendent.
const N = 108, C = 2, VOIE = 1.4, DEMI = .5, SOUS = .42, RESTE = .035;   // milieu et demi-largeur d'une chenille, un peu elargie ; hauteur libre sous le ventre ; epaisseur d'une brique ecrasee
export function creeDebris(monde, pos) {
  const neuf = pos.slice(), nb = pos.length / N, cases = new Map(), B = []; const cle = (x, z) => Math.floor(x / C) * 4096 + Math.floor(z / C);
  for (let i = 0; i < nb; i++) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, y1 = -1e9; for (let j = i * N; j < i * N + N; j += 3) { x0 = Math.min(x0, pos[j]); x1 = Math.max(x1, pos[j]); z0 = Math.min(z0, pos[j + 2]); z1 = Math.max(z1, pos[j + 2]); y1 = Math.max(y1, pos[j + 1]); } const x = (x0 + x1) / 2, z = (z0 + z1) / 2, b = { i, x, z, r: Math.hypot(x1 - x0, z1 - z0) / 2, y: y1 }; B.push(b); const k = cle(x, z); if (!cases.has(k)) cases.set(k, []); cases.get(k).push(b); }
  let place = null;
  return { nombre: nb, briques: B,
    // e : etat dessine du tank. Rend la liste des briques changees
    passe(e) { if (place && Math.hypot(place.x - e.x, place.z - e.z) < .02 && Math.abs(place.cap - e.cap) < .004) return []; place = { x: e.x, z: e.z, cap: e.cap }; const S = Math.sin(e.cap), K = Math.cos(e.cap), l = [];
      for (let i = Math.floor((e.x - 5) / C); i <= Math.floor((e.x + 5) / C); i++) for (let j = Math.floor((e.z - 5) / C); j <= Math.floor((e.z + 5) / C); j++) for (const b of cases.get(i * 4096 + j) || []) { const dx = b.x - e.x, dz = b.z - e.z, lg = dx * S + dz * K, la = dx * K - dz * S; if (Math.abs(lg) > 3.6 + b.r || Math.abs(la) > VOIE + DEMI + b.r) continue; let bouge = false;
        for (let q = b.i * N; q < b.i * N + N; q += 3) { const x = pos[q] - e.x, z = pos[q + 2] - e.z, u = x * S + z * K, v = Math.abs(x * K - z * S); if (Math.abs(u) > 3.6 + b.r || v > VOIE + DEMI + b.r) continue; const chenille = Math.abs(Math.abs(la) - VOIE) < DEMI + b.r;   // une brique mordue par la chenille descend en entier
          const h = monde.hauteur(pos[q], pos[q + 2]) + (chenille ? RESTE : SOUS) + Math.max(0, Math.abs(u) - 2.4) * .6; if (pos[q + 1] > h) { pos[q + 1] = h; bouge = true; } }
        if (bouge) l.push(b.i); } return l; },
    remet() { pos.set(neuf); place = null; } };
}
export const TAILLE = N;
