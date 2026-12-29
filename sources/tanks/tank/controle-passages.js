// A lancer dans la page d'essai : AVANT="$(cat controle-passages.js)" node images.cjs ... Joue abime, feu, chenille, detruit a 60 images par seconde et cherche les sauts.
(() => { T.repare(); const V = cam.position.clone(), M = T.objet.matrixWorld.clone(), pt = {}, pire = {}, note = (k, v, t) => { if (!pire[k] || v > pire[k][0]) pire[k] = [+v.toFixed(4), +t.toFixed(2)]; }; let u0 = null, f0 = null;
  T.passe('abime', 1); T.passe('chenille', 2.2, 0); T.passe('feu', 3); T.passe('detruit', 8);
  for (let i = 0; i < 660; i++) { const t = i / 60; T.maj({ temps: t, camera: cam }); T.objet.updateMatrixWorld(true); const p = {};
    const c = T.caisse.forme.geometry.attributes.position; for (let j = 0; j < c.count; j += 7) p['caisse' + j] = V.fromBufferAttribute(c, j).applyMatrix4(T.caisse.matrixWorld).toArray(); p.tourelle = T.tourelle.getWorldPosition(V).toArray(); p.bouche = T.bouche.getWorldPosition(V).toArray();
    for (const k in T.inst) for (let j = 0; j < T.inst[k].count; j++) { T.inst[k].getMatrixAt(j, M); p[k + j] = V.setFromMatrixPosition(M).toArray(); }
    for (const k in p) if (pt[k]) note(k.replace(/\d+$/, ''), Math.hypot(...p[k].map((x, q) => x - pt[k][q])), t); Object.assign(pt, p);
    const e = T.uni.etat, u = { brulure: e.uBrule.value, braise: e.uBraise.value, lumiere: e.uFeu.value[0].w }; if (u0) for (const k in u) note(k, Math.abs(u[k] - u0[k]), t); u0 = u;
    const L = T.feu?.visible ? T.feu.userData.liste : [], f = { flammes: L.filter(q => q[4] === 0).reduce((s, q) => s + q[3] * q[7], 0), fumee: L.filter(q => q[4] > 0).reduce((s, q) => s + q[3] * q[7], 0) / 20, particules: L.length }; if (f0) for (const k of ['flammes', 'fumee']) note(k, Math.abs(f[k] - f0[k]), t); note('nombre de particules', f.particules, t); f0 = f; }
  console.log('INFO', JSON.stringify(pire)); T.repare(); T.maj(); window.passages = JSON.stringify(pire); })()
