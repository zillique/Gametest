// Petites copies (512) des images de lumiere, pour le premier affichage de la page rue/ : la grande (1024) arrive pendant le jeu.
// TROIS=<paquet three> node demi.mjs <dossier livre> <dossier npm avec dep.mjs> [dossier de sortie, livre par defaut]. A relancer chaque fois que livre/ change.
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const [L, N, S = L] = process.argv.slice(2).map(x => path.resolve(x)), T = process.env.TROIS; if (!L || !N || !T) throw new Error('indiquer TROIS, le dossier livre et le dossier npm');
const { sharp, encodeToKTX2 } = await import(path.join(N, 'dep.mjs')), B = path.join(T, 'examples/jsm/libs/basis'), W = path.join(S, '.basis.cjs'); fs.mkdirSync(S, { recursive: true }); fs.copyFileSync(path.join(B, 'basis_transcoder.js'), W);
const M = await createRequire(import.meta.url)(W)({ wasmBinary: fs.readFileSync(path.join(B, 'basis_transcoder.wasm')) }); fs.rmSync(W); M.initializeBasis();
const imageDecoder = async b => { const { data, info } = await sharp(b).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { width: info.width, height: info.height, data: new Uint8Array(data) }; }; let poids = 0, n = 0;
const REGLAGE = { isUASTC: true, generateMipmap: false, imageDecoder, isPerceptual: false, isSetKTX2SRGBTransferFunc: false, isNormalMap: false, enableRDO: true, rdoQualityLevel: 1.2, needSupercompression: true, isKTX2File: true }, moy = {};
for (const f of fs.readdirSync(L).filter(f => /^page_\d+_[abn]\.ktx2$/.test(f)).sort()) {
  const k = new M.KTX2File(new Uint8Array(fs.readFileSync(path.join(L, f)))); if (!k.isValid() || !k.startTranscoding()) throw new Error('image illisible ' + f); const w = k.getWidth(), h = k.getHeight(), q = new Uint8Array(k.getImageTranscodedSizeInBytes(0, 0, 0, 13)); if (!k.transcodeImage(q, 0, 0, 0, 13, 0, -1, -1)) throw new Error('image illisible ' + f); k.close(); k.delete();
  // moyenne de 4 points, couche par couche : l'alpha est une mesure, pas une transparence
  const W2 = w / 2, H2 = h / 2, o = Buffer.alloc(W2 * H2 * 4); for (let y = 0; y < H2; y++) for (let x = 0; x < W2; x++) for (let c = 0; c < 4; c++) { const i = (2 * y * w + 2 * x) * 4 + c; o[(y * W2 + x) * 4 + c] = (q[i] + q[i + 4] + q[i + w * 4] + q[i + w * 4 + 4] + 2) >> 2; }
  const mo = moy[f.at(-6)] ??= [0, 0, 0, 0, 0]; for (let i = 0; i < o.length; i += 4) if (o[i] + o[i + 1] + o[i + 2] > 12) { for (let c = 0; c < 4; c++) mo[c] += o[i + c]; mo[4]++; }
  const png = await sharp(o, { raw: { width: W2, height: H2, channels: 4 } }).png().toBuffer(), r = await encodeToKTX2(new Uint8Array(png), REGLAGE);
  fs.writeFileSync(path.join(S, f.replace('.ktx2', `_${W2}.ktx2`)), r); poids += r.length; n++; if (process.env.VOIR) fs.writeFileSync(path.join(S, f.replace('.ktx2', '.png')), png); }
const uni = {}; for (const k in moy) { const [r, v, b, a, c] = moy[k], W2 = 512, o = Buffer.alloc(W2 * W2 * 4), q = uni[k] = [r, v, b, a].map(x => Math.round(x / c)); for (let i = 0; i < o.length; i++) o[i] = q[i % 4];   // image unie de la clarte moyenne : tient la place des pages loin du depart (depart.json, tard)
  const png = await sharp(o, { raw: { width: W2, height: W2, channels: 4 } }).png().toBuffer(), r2 = await encodeToKTX2(new Uint8Array(png), { ...REGLAGE }); fs.writeFileSync(path.join(S, `neutre_${k}_512.ktx2`), r2); poids += r2.length; n++; }
{ const f = path.join(S, 'lots.json'), g = path.join(L, 'lots.json'), d = JSON.parse(fs.readFileSync(fs.existsSync(f) ? f : g)); d.uni = uni; fs.writeFileSync(f, JSON.stringify(d)); }   // la meme valeur en nombres, pour le fondu vers la vraie lumiere
console.log(n, 'images,', (poids / 1e6).toFixed(2), 'Mo');
