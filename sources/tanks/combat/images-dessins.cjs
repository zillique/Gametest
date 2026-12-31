// Images du tank de pres, a comparer avant/apres : TROIS=<paquet three> node images-dessins.cjs <projet> <dossier de sortie> [simple|beau] [etats, separes par des virgules] [code a passer avant : ex. "LOIN"]
// 4 cotes, au soleil et a l'ombre, pour chaque etat du tank. Puis essais_images : python3 compare-dessins.py <avant> <apres>
const [, , P, dos, mode = 'simple', quels = '', option = ''] = process.argv, { ouvrir } = require(P + '/conduite/serveur.cjs'), fs = require('fs'); fs.mkdirSync(dos, { recursive: true });
const ETATS = { neuf: [0, 0, 0, [0, 0]], abime: [1, 0, 0, [0, 0]], chenille: [0, 0, 0, [1, 0]], feu: [1, 1, 0, [0, 0]], detruit: [1, 1, 1, [0, 0]] }, LIEUX = { soleil: [0, -24.8, Math.PI], ombre: [-3.4, -39, Math.PI] };
(async () => { const o = await ouvrir(960, 540, `?fixe&${mode}&graine=3`, { page: 'combat' }), { pg } = o;
  for (const [lieu, q] of Object.entries(LIEUX)) for (const e in ETATS) { if (quels && !quels.split(',').includes(e)) continue;
    for (let c = 0; c < 4; c++) { const u = await pg.evaluate(([q, et, c, option]) => { const E = essai; if (!c) { E.recommencer(); const P = E.P; P.place(...q); E.C.place(q[2]); for (let i = 0; i < 150; i++) E.avance(1 / 60, { point: [q[0] + 9, 4.2, q[1] - 14] }, 1); } const s = E.etats.get(0); [s.abime, s.feu, s.detruit] = et; s.chenille = et[3]; E.pose();
        if (option !== 'LOIN') E.T.choisis('pres'); else E.T.choisis('loin'); const x = E.P.etat.x, z = E.P.etat.z, a = q[2] + [.45, 2.0, 3.5, 5.1][c], d = [6.2, 5.2, 6.2, 5.4][c]; E.camera.position.set(x + Math.sin(a) * d, 2.6, z + Math.cos(a) * d); E.camera.lookAt(x, 1.0, z); E.camera.fov = 50; E.camera.updateProjectionMatrix(); E.camera.updateMatrixWorld(); E.scene.updateMatrixWorld(true);
        for (let k = 0; k < 2; k++) { E.LP.dessine(1); E.comp ? E.comp.render() : E.R.render(E.scene, E.camera); }   // deux fois : avant l'etape 4, le masque et le tube gardaient une image de retard
        return E.R.domElement.toDataURL('image/png'); }, [q, ETATS[e], c, option]); fs.writeFileSync(`${dos}/${lieu}-${e}-${c}.png`, Buffer.from(u.split(',')[1], 'base64')); } }
  console.log(dos, 'erreurs', o.e.erreurs); await o.fermer(); process.exit(0); })();
