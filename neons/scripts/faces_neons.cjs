// faces.cjs sortie : les dix immeubles vus de face a 24 m, tout ce qui est a plus de 2,6 m devant la facade est coupe
const fs = require('fs'), path = require('path'), N = __dirname, out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
(async () => { const { pg, ferme } = await require(N + '/etape2/page.cjs').ouvre(N + '/don', 1200, 1500, 'fixe'); const p = JSON.parse(fs.readFileSync(N + '/maquette/plan.json'));
  for (const b of p.immeubles.filter(b => /^N\d+$/.test(b.id))) { const s = b.z < 0 ? 1 : -1, u = await pg.evaluate(([x, s]) => { debug.cam.near = 21.4; voir({ camera: [x, 14.5, s * (-5.5 + 24)], cible: [x, 14.5, -s * 5.5], champ: 68 }); return document.querySelector('canvas').toDataURL('image/png'); }, [b.x, s]); fs.writeFileSync(`${out}/${b.id}.png`, Buffer.from(u.split(',')[1], 'base64')); }
  await ferme(); process.exit(); })();
