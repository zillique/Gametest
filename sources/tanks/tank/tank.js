// Charge le tank et le fait bouger : tourelle, canon, recul, chenilles, roues qui suivent le sol.
import * as THREE from 'three'; import { chenille, nbMaillons, NB_ROUES } from './train.mjs'; import { matiereTank } from './matiere.js';
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), U = new THREE.Vector3(1, 1, 1), X = new THREE.Vector3(1, 0, 0), D = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);
export async function chargeTank({ glb, ktx, base, reperes: R, infos }) {
  const [g, peinture, terre] = await Promise.all([glb.loadAsync(base + 'tank.glb'), ktx.loadAsync(base + 'detail_peinture.ktx2'), ktx.loadAsync(base + 'detail_terre.ktx2')]); for (const t of [peinture, terre]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; }
  const s = g.scene, n = k => s.getObjectByName(k), uni = { tourelle: { value: new THREE.Vector4(1, 0, 0, 0) }, brule: { value: 0 }, base: { value: new THREE.Matrix4() } }, mats = new Map(); s.updateMatrixWorld(true);
  const groupes = { roue: [], barbotin: [], poulie: [], rouleau: [], maillon: [] }; s.traverse(o => { const k = o.parent?.name.split('_')[0]; if (o.isMesh && groupes[k]) groupes[k].push(o); });
  const train = n('train'), inst = {}; s.traverse(o => { if (o.isMesh) mats.set(o.material.name, o.material); });
  for (const [k, l] of Object.entries(groupes)) { const im = new THREE.InstancedMesh(l[0].geometry, l[0].material, l.length); im.frustumCulled = false; im.name = k; im.userData.base = l[0].matrix.clone(); inst[k] = im;
    const h = new Float32Array(l.length * 2); for (let i = 0; i < l.length; i++) { h[i * 2] = (i * .61803) % 1 + (k === 'maillon' ? 1 : 0); h[i * 2 + 1] = im.userData.base.getMaxScaleOnAxis(); } im.geometry.setAttribute('aTache', new THREE.InstancedBufferAttribute(h, 2)); // des taches propres a chaque piece
    l.forEach(o => o.parent.removeFromParent()); train.add(im); }
  for (const [nom, m] of mats) { const i = infos[{ caisse: 'A', tourelle: 'B', train: 'C' }[nom]]; matiereTank(m, { peinture, terre, metres: i.taille / i.px_par_metre, taille: i.taille, genre: nom, uni }); }
  s.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; if (o.material.name === 'caisse') uni.base.value.copy((n('tank') || s).matrixWorld).invert().multiply(o.matrixWorld); } });
  const N = nbMaillons(R), T = { objet: n('tank') || s, scene: s, tourelle: n('tourelle'), masque: n('masque'), tube: n('tube'), bouche: n('bouche'), trappes: [n('trappe_chargeur'), n('trappe_chef')], N, inst, etat: null };
  const tubeZ = T.tube.position.z, q0 = T.trappes.map(t => t.quaternion.clone());
  const pose = (im, i, f, l, z, a, droite) => { Q.setFromAxisAngle(X, -a); if (droite) Q.multiply(D); M.compose(P.set(l, z, f), Q, U).multiply(im.userData.base); im.setMatrixAt(i, M); };
  // angle du canon le plus bas permis selon l'orientation de la tourelle (calcule par controle.py)
  T.elevMin = az => { const t = R.elev_min; if (!t) return -8; const a = ((az % 360) + 360) % 360 / 360 * t.length, i = Math.floor(a), k = a - i; return Math.max(t[i % t.length], t[(i + 1) % t.length], t[i % t.length] * (1 - k) + t[(i + 1) % t.length] * k); };
  T.maj = ({ azimut = 0, elevation = 0, recul = 0, avance = [0, 0], dz = [[], []], trappes = [0, 0] } = {}) => {
    const a = azimut * Math.PI / 180, el = Math.min(20, Math.max(elevation, T.elevMin(azimut))); T.tourelle.rotation.y = a; T.masque.rotation.x = -el * Math.PI / 180; T.tube.position.z = tubeZ - recul * R.recul; uni.tourelle.value.set(Math.cos(a), Math.sin(a), 0, 0);
    T.trappes.forEach((t, i) => t.quaternion.copy(q0[i]).multiply(new THREE.Quaternion().setFromAxisAngle(X, -(trappes[i] || 0) * Math.PI / 180)));
    T.calcul = [0, 1].map(c => { const l = c ? -R.l : R.l, r = chenille(R, dz[c], avance[c], N), d = !!c;
      R.roues.forEach(([f, z], i) => pose(inst.roue, c * NB_ROUES + i, f, l, z + (dz[c][i] || 0), r.roue + i * .9, d)); pose(inst.barbotin, c, R.barbotin[0], l, R.barbotin[1], r.barbotin, d); pose(inst.poulie, c, R.poulie[0] + r.tension, l, R.poulie[1], r.poulie, d);
      R.rouleaux.forEach(([f, z], i) => pose(inst.rouleau, c * 4 + i, f, l, z, r.rouleau, d)); r.maillons.forEach(([f, z, a], i) => pose(inst.maillon, c * N + i, f, l, z, a, d)); return r; });
    for (const k in inst) inst[k].instanceMatrix.needsUpdate = true; return el; };
  T.triangles = () => { let t = 0, d = 0; s.traverse(o => { if (o.isMesh) { t += o.geometry.index.count / 3 * (o.isInstancedMesh ? o.count : 1); d++; } }); return { triangles: t, appels: d }; };
  T.memoire = () => { const v = new Set([peinture, terre]); for (const m of mats.values()) for (const k of ['map', 'normalMap', 'roughnessMap', 'aoMap', 'metalnessMap']) if (m[k]) v.add(m[k]); const src = new Set(); let o = 0; const l = []; for (const t of v) { if (src.has(t.source)) continue; src.add(t.source); const q = t.mipmaps.reduce((a, b) => a + b.data.byteLength, 0); o += q; l.push([t.name || '', t.image.width, t.format, q]); } return { octets: o, detail: l }; };
  T.maj(); return T;
}
