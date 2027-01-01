// Les matieres de toute la ville : trois en tout (ville, feuilles, verre). Les photos tiennent dans un seul tableau d'images, la lumiere dans un autre.
// Chaque point porte le numero de sa famille ; la lumiere, les ombres, les reflets et les motifs du decor sont calcules d'avance : ici on ne fait que lire des images.
// Le soleil n'est refait en direct que pour le relief et les eclats : sa part d'ombre vient de la carte ; un objet mobile y ajoute la sienne.
import * as THREE from 'three'; import { LIT_EXEMPLAIRE } from './ville.js';
// Reglages de lumiere communs a toute la ville : ne pas les changer immeuble par immeuble.
export const LUMIERE = { max: 3.2, ombre: 1.15, exposition: 1.12, neons: 8, ciel: .8, halo: [.0256, .5, 1.15], couleur: 1.06, contraste: .3, bord: .22 };
export const COUCHES = ['enduit', 'bois', 'boispeint', 'tuiles', 'pierre', 'brique', 'paves', 'dalles', 'tole', 'carreaux', 'boue', 'acier', 'divers', 'fer', 'tons', 'affiches', 'ruines', 'boutiques', 'neons'];   // ordre dans le tableau d'images ; les sept dernieres n'ont pas de relief
// famille : [photo, rugosite, metal, eclat]
const FAMILLES = { platre: ['enduit', 1, 0, 0], papier: ['ruines', .95, 0, 0], image: ['ruines', .8, 0, 0], boutique: ['boutiques', .7, 0, 0], caissonb: ['neons', .35, 0, 1.45], vignette: ['neons', .8, 0, 0], boue: ['boue', 1, 0, 0], enduit: ['enduit', 1, 0, 0], bois: ['bois', 1.05, 0, 0], boispeint: ['boispeint', .95, 0, 0], tuiles: ['tuiles', 1, 0, 0], terre: ['enduit', 1, 0, 0], pierre: ['pierre', 1.05, 0, 0], brique: ['brique', 1.1, 0, 0], paves: ['paves', 1, 0, 0], dalles: ['dalles', 1, 0, 0], fer: ['fer', .55, .5, 0], fonte: ['fer', .6, .5, 0], zinc: ['', .42, .75, 0], laiton: ['', .3, 1, 0], toile: ['', .92, 0, 0], divers: ['divers', .8, 0, 0], rideau: ['divers', .9, 0, 0], acier: ['acier', 1, .55, 0], enseigne: ['divers', .55, 0, 0], lampe: ['divers', 1, 0, 3], rideau_allume: ['divers', 1, 0, .8], piece: ['', 1, 0, 0], beton: ['enduit', 1, 0, 0], tole: ['tole', .9, 0, 0], carreaux: ['carreaux', .8, 0, 0], affiche: ['affiches', .9, 0, 0], article: ['affiches', .55, 0, 0], caisson: ['affiches', .35, 0, 1.45], neon: ['', .3, 0, 7], plastique: ['', .5, 0, 0], verre: ['', .04, 0, 0], laque: ['tole', .7, 0, 0], vitrage: ['', .06, 0, 0] };
export const OCTO = `
vec2 octo(vec3 d, bool demi) { d /= abs(d.x) + abs(d.y) + abs(d.z); if (demi) return vec2(d.x + d.z, d.x - d.z) * .5 + .5; vec2 p = d.xz; if (d.y < 0.) p = (1. - abs(p.yx)) * vec2(p.x >= 0. ? 1. : -1., p.y >= 0. ? 1. : -1.); return p * .5 + .5; }
vec3 deOcto(vec2 u, bool demi) { u = u * 2. - 1.; if (demi) { vec2 p = vec2(u.x + u.y, u.x - u.y) * .5; return normalize(vec3(p.x, 1. - abs(p.x) - abs(p.y), p.y)); } vec3 d = vec3(u.x, 1. - abs(u.x) - abs(u.y), u.y); if (d.y < 0.) d.xz = (1. - abs(d.zx)) * vec2(d.x >= 0. ? 1. : -1., d.z >= 0. ? 1. : -1.); return normalize(d); }`;
const OUTILS = `
${OCTO}
vec4 reflet(vec3 d, float n, bool demi, float flou) { vec4 c = textureLod(tReflets, vec3(octo(d, demi), n), flou); return vec4(c.rgb * c.rgb * 8., c.a); }
// vitres : photo ronde de la rue ou de la place, corrigee pour que chaque chose se reflete a sa place
vec3 dansBoite(vec3 p, vec3 d, vec3 a, vec3 b, vec3 c) { vec3 t = max((a - p) / d, (b - p) / d); return normalize(p + d * max(min(min(t.x, t.y), t.z), 0.) - c); }
vec3 alentours(vec3 p, vec3 d, float versPlace) { d += vec3(1e-5);
  if (VITRES > 2 && p.x > 11.2 && p.z < -3.) return reflet(dansBoite(p, d, vec3(uBoite[2].x, -.05, uBoite[2].z), vec3(uBoite[2].y, 16., uBoite[2].w), uSonde[2].xyz), 2., false, .5).rgb;
  vec3 r = reflet(dansBoite(p, d, vec3(-5.2, -.05, -14.), vec3(5.3, 16., 46.), uSonde[0].xyz), 0., false, .5).rgb; if (versPlace < .01) return r; return mix(r, reflet(dansBoite(p, d, vec3(-10.5, -.05, -10.5), vec3(13., 16., 15.7), uSonde[1].xyz), 1., false, .5).rgb, versPlace); }
// facades de verre des tours : l'avenue ou la place, boites hautes de 60 m ; resultat continu, rien ne peut se dechirer
vec3 deLaTour(vec3 p, vec3 d, float versPlace, float flou) { d += vec3(1e-5); vec3 a = VITRES > 3 ? reflet(dansBoite(p, d, vec3(uBoite[3].x, -.05, uBoite[3].z), vec3(uBoite[3].y, 60., uBoite[3].w), uSonde[3].xyz), 3., false, flou).rgb : vec3(.3); if (versPlace < .01) return a; return mix(a, reflet(dansBoite(p, d, vec3(-40., -.05, -10.6), vec3(40., 60., 46.), uSonde[1].xyz), 1., false, flou).rgb, versPlace); }
// eau : photo ronde prise au ras de la flaque, relue comme si le decor etait pose sur des plans simples (deux facades, les bouts de la rue, ciel a l'infini).
// Le resultat est continu : rien ne peut se dechirer. Lecture adoucie (cubique) : aucun carre, meme de tout pres
vec3 doux(vec2 u, float n, float l) { float t = float(textureSize(tReflets, 0).x) * exp2(-floor(l)); vec2 p = u * t - .5, f = fract(p), i = p - f; vec2 a = f * f, b = a * f, w0 = (1. - 3. * f + 3. * a - b) / 6., w1 = (4. - 6. * a + 3. * b) / 6., w3 = b / 6., w2 = 1. - w0 - w1 - w3, g0 = w0 + w1, g1 = w2 + w3, h0 = (i - .5 + w1 / g0) / t, h1 = (i + 1.5 + w3 / g1) / t;
  vec3 c = (textureLod(tReflets, vec3(h0, n), l).rgb * g0.x + textureLod(tReflets, vec3(h1.x, h0.y, n), l).rgb * g1.x) * g0.y + (textureLod(tReflets, vec3(h0.x, h1.y, n), l).rgb * g0.x + textureLod(tReflets, vec3(h1, n), l).rgb * g1.x) * g1.y; return c * c * 8.; }
vec3 dansEau(vec3 p, vec3 d, float flou) {
  int n = VITRES; float m = 1e9; for (int i = VITRES; i < SONDES; i++) { float e = distance(p.xz, uSonde[i].xz); if (e < m) { m = e; n = i; } }
  vec3 c = uSonde[n].xyz; vec4 B = uBoite[n]; d.y = max(d.y, .012); d = normalize(d); vec2 a = max((B.xz - p.xz) / d.xz, (B.yw - p.xz) / d.xz); float t = max(min(a.x, a.y), 0.);
  vec3 q = normalize(p + d * t - c); q = normalize(mix(q, d, smoothstep(.75, 1.7, (p.y + d.y * t) / uSonde[n].w))); q.y = max(q.y, .006); vec2 u = octo(q, true), g = fwidth(u) * float(textureSize(tReflets, 0).x); return doux(u, float(n), max(flou, log2(max(max(g.x, g.y), 1.)))); }
mat3 repere(vec3 e, vec3 n, vec2 u) { vec3 a = dFdx(e), b = dFdy(e); vec2 s = dFdx(u), t = dFdy(u); vec3 p = cross(b, n), q = cross(n, a), T = p * s.x + q * t.x, B = p * s.y + q * t.y; float m = max(dot(T, T), dot(B, B)), k = m == 0. ? 0. : inversesqrt(m); return mat3(T * k, B * k, n); }
vec2 onde(vec2 p) { return textureLod(tReliefs, vec3(p, 0.), 3.).rg - .5; }   // petites inegalites des vitres, lues dans le relief de l'enduit
vec2 rides(vec2 p) { float t = uTemps; return vec2(.8, .6) * sin(dot(p, vec2(17., 12.7)) + t * 2.1) + vec2(-.5, .87) * sin(dot(p, vec2(-13.6, 23.5)) - t * 2.6 + 1.3) * .8 + vec2(.97, -.26) * sin(dot(p, vec2(37., -9.8)) + t * 3.4 + 4.) * .5 + vec2(.2, .98) * sin(dot(p, vec2(4.4, 9.1)) + t * 1.3) * .9; }   // eau : rides fines qui bougent, donc calculees en direct
`;
// Calcul de l'eclairage propre a la ville : il ne depend plus des formules de three.js, qui changent d'une version a l'autre (l'aspect valide est celui de la 0.180).
export const ECLAIRAGE = `
vec3 gDiffus, gF0; float gRug;
void directVille(const in IncidentLight l, const in vec3 p, const in vec3 n, const in vec3 v, const in vec3 cn, const in PhysicalMaterial m, inout ReflectedLight r) {
  float nl = saturate(dot(n, l.direction)); vec3 h = normalize(l.direction + v), i = nl * l.color; float a = gRug * gRug, nv = saturate(dot(n, v));
  r.directSpecular += i * F_Schlick(gF0, 1., saturate(dot(v, h))) * (V_GGX_SmithCorrelated(a, nl, nv) * D_GGX(a, saturate(dot(n, h)))); r.directDiffuse += i * RECIPROCAL_PI * gDiffus; }
vec3 rayonVille(vec3 v, vec3 n, float rug) { vec3 d = normalize(mix(reflect(-v, n), n, rug * rug)); return textureLod(envMap, envMapRotation * inverseTransformDirection(d, viewMatrix), roughnessToMip(rug)).rgb * envMapIntensity; }
// lumiere calculee d'avance (diffuse), et reflet doux de la rue
void indirectVille(vec3 lum, vec3 lumPlate, vec3 rayon, vec3 n, vec3 v, inout ReflectedLight r) {
  float nv = saturate(dot(n, v)); vec4 q = gRug * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); vec2 f = vec2(-1.04, 1.04) * (min(q.x * q.x, exp2(-9.28 * nv)) * q.x + q.y) + q.zw;
  vec3 s = gF0 * f.x + f.y, mo = gF0 + (1. - gF0) * .047619; float e = 1. - f.x - f.y; vec3 m = s * mo / (1. - e * mo) * e, t = s + m;
  r.indirectDiffuse += gDiffus * RECIPROCAL_PI * (lum + lumPlate * (1. - max(max(t.r, t.g), t.b))); r.indirectSpecular += rayon * s + m * lumPlate * RECIPROCAL_PI; }
#undef RE_Direct
#define RE_Direct directVille
`;
const PREPARE = `#include <lights_physical_fragment>
          gDiffus = diffuseColor.rgb * (1. - metalnessFactor); gF0 = mix(vec3(.04), diffuseColor.rgb, metalnessFactor); gRug = min(max(roughnessFactor, .0525) + geometryRoughness, 1.);`;
// le meme calcul pour le decor de la maquette (matieres simples de three.js)
export function commeLaVille(M) { M.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + ECLAIRAGE).replace('#include <lights_physical_fragment>', PREPARE).replace('#include <lights_fragment_maps>', 'indirectVille(vec3(0.), getIBLIrradiance(geometryNormal), rayonVille(geometryViewDir, geometryNormal, gRug), geometryNormal, geometryViewDir, reflectedLight);').replace('#include <lights_fragment_end>', ''); }; return M; }
// noms des images de lumiere, dans l'ordre du tableau : a, b, n pour les pages avec neons, puis a, b pour les dernieres, qui n'en ont pas (lots.json, neons)
export const nomsPages = lots => Array.from({ length: lots.pages ?? 1 }, (_, p) => (p < (lots.neons ?? 1e3) ? ['a', 'b', 'n'] : ['a', 'b']).map(k => `page_${p}_${k}`)).flat();
export function fabrique({ couleurs, reliefs, infos, familles, lumieres, reflets, sondes, partage }) {
  const N = familles.map(n => { const [p, r, m, e] = FAMILLES[n]; return new THREE.Vector4(p ? COUCHES.indexOf(p) : -1, r, m, e); }), C = COUCHES.map(n => new THREE.Vector4(infos[n]?.gain ?? 1, 1 / (infos[n]?.metres ?? 1), infos[n] ? 1 : 0, 0)), noms = familles.map((n, i) => `#define F_${n.toUpperCase()} ${i}`).join('\n');
  Object.assign(partage, { tCouleurs: { value: couleurs }, tReliefs: { value: reliefs }, tLumieres: { value: lumieres }, tReflets: { value: reflets }, uFam: { value: N }, uCouche: { value: C }, uSonde: { value: sondes.map(s => new THREE.Vector4(s.x, s.y, s.z, s.haut ?? 9)) }, uBoite: { value: sondes.map(s => new THREE.Vector4(...(s.boite ?? [-5, 5, -40, 46]))) }, uTemps: { value: 0 }, tExemplaires: { value: null }, uMax: { value: LUMIERE.max * LUMIERE.ombre }, uMaxNeon: { value: LUMIERE.neons }, uAvec: { value: lumieres.avec ?? 1e3 }, uTard: { value: new Uint32Array(2) }, uArrive: { value: 1 }, uUniA: { value: new THREE.Vector4() }, uUniB: { value: new THREE.Vector4() } });   // uTard : un bit par page de lumiere arrivee apres le depart ; uArrive : 0 image unie, 1 vraie lumiere
  const cache = {};
  return (groupe, fondu = false) => { const cle = groupe + fondu; if (cache[cle]) return cache[cle]; const lit = v => v.replace('#include <common>', '#include <common>\n' + LIT_EXEMPLAIRE).replace('void main() {', 'void main() { litExemplaire();');
    if (groupe.startsWith('ombre_')) { const O = cache[cle] = new THREE.MeshDepthMaterial(); O.customProgramCacheKey = () => 'ombre'; O.onBeforeCompile = s => { s.uniforms.tExemplaires = partage.tExemplaires; s.vertexShader = lit(s.vertexShader); }; return O; }   // ombre portee sur la maquette
    const M = cache[cle] = new THREE.MeshStandardMaterial({ side: groupe === 'feuilles' ? THREE.DoubleSide : THREE.FrontSide }); M.name = groupe; M.defines = { ...M.defines, [groupe.toUpperCase()]: 1, SONDES: sondes.length, VITRES: sondes.filter(s => !s.nom.startsWith('flaque')).length, COUCHE_TONS: COUCHES.indexOf('tons'), COUCHE_BRIQUE: COUCHES.indexOf('brique'), ...(fondu && { FONDU: 1 }) };
    if (groupe === 'verre') { M.transparent = true; M.depthWrite = false; M.blending = THREE.CustomBlending; M.blendSrc = THREE.OneFactor; M.blendDst = THREE.OneMinusSrcAlphaFactor; }
    M.customProgramCacheKey = () => cle; M.onBeforeCompile = s => { Object.assign(s.uniforms, partage);
      s.vertexShader = lit(s.vertexShader).replace('#include <common>', `#include <common>
        attribute vec2 uv1; attribute vec4 color; varying vec3 vMonde, vNm, vTeinte; varying vec2 vU; centroid varying vec2 vL; flat varying float vFam, vFondu, vPage, vTard; uniform uvec2 uTard;`)
        .replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.y += iMat.w * sin(clamp(transformed.x, 0., 1.) * 3.14159265);')
        .replace('#include <fog_vertex>', `#include <fog_vertex>
        { mat3 mi = mat3(instanceMatrix); vec3 no = mi * (objectNormal / vec3(dot(mi[0], mi[0]), dot(mi[1], mi[1]), dot(mi[2], mi[2]))); vMonde = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz; vNm = normalize(mat3(modelMatrix) * no); float f = floor(color.a * 255. + .5); vFam = mod(f, 64.); vTeinte = color.rgb * (f > 63.5 ? iTeinte.rgb : vec3(1.)); vFondu = iTeinte.w; vU = vec2(uv.x * iMat.z, uv.y) + iMat.xy; vPage = floor(iLum.x * .5); { uint p = uint(vPage); vTard = float(((p < 32u ? uTard.x : uTard.y) >> (p & 31u)) & 1u); } vL = vec2(iLum.x - 2. * vPage, iLum.y) + uv1 * iLum.zw; }`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        precision highp sampler2DArray;
        ${noms}
        uniform sampler2DArray tCouleurs, tReliefs, tLumieres, tReflets; uniform vec4 uFam[${N.length}], uCouche[${C.length}], uSonde[SONDES], uBoite[SONDES]; uniform float uAvec, uTemps, uMax, uMaxNeon, uNeon, uPrecalcule, uArgile; varying vec3 vMonde, vNm, vTeinte; varying vec2 vU; centroid varying vec2 vL; flat varying float vFam, vFondu, vPage, vTard; uniform vec4 uUniA, uUniB; uniform float uArrive;
        vec4 lA, lB; vec3 lN; vec3 tN; float gMouille, gFlaque, gEau, gAutour, gRouille, gArete, tEcl; vec2 gU; int fam; ` + OUTILS)
        .replace('#include <map_fragment>', `fam = int(vFam + .5);
        #ifdef FONDU   // passage d'un niveau de detail a l'autre : les deux se partagent les points de l'image
          if (vFondu < 1.) { float g = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (vFondu > 0. ? g >= vFondu : g < -vFondu) discard; }   // dure 0,3 s, jamais fige ; les deux parts se completent : aucun point n'appartient aux deux niveaux
        #endif
        float rang = vPage * 2. + min(vPage, uAvec); lA = textureLod(tLumieres, vec3(vL, rang), 0.); lB = textureLod(tLumieres, vec3(vL, rang + 1.), 0.); if (vTard > .5) { lA = mix(uUniA, lA, uArrive); lB = mix(uUniB, lB, uArrive); } lN = vPage < uAvec ? textureLod(tLumieres, vec3(vL, rang + 2.), 0.).rgb : vec3(0.); lN *= lN * uMaxNeon * uNeon;   // la lumiere des neons est rangee a part : elle peut baisser, clignoter ou s'eteindre
        #ifdef VILLE   // un dos des vieilles maisons, dessine seulement si ville.js le demande (dessous de toit, revers de tuile, bout de poutre ouvert) : avant, il n'etait pas dessine et on voyait le ciel a travers. Bois sombre, sans aucun autre calcul. Les objets minces (rideau, fer, zinc, pots) gardent leur aspect des deux cotes
          if (!gl_FrontFacing && (fam <= F_BRIQUE || fam == F_PLATRE || fam == F_BETON)) { gl_FragColor = vec4(vec3(.11, .08, .06) * RECIPROCAL_PI * min(lA.rgb * lA.rgb * uMax, vec3(1.5)), 1.);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
            #include <fog_fragment>
            return; }
        #endif
        tN = vec3(.5, .5, 1.); gMouille = gFlaque = gEau = gAutour = gRouille = gArete = 0.; float grain = .5; vec4 F0 = uFam[fam]; int co = int(max(F0.x, 0.)); vec4 K = uCouche[co]; gU = K.z > .5 ? vU * vec2(K.y, -K.y) : vU; vec2 dx = dFdx(gU), dy = dFdy(gU);
        vec4 tC = textureGrad(tCouleurs, vec3(gU, float(co)), dx, dy); if (F0.x < 0.) tC = vec4(1.); else { if (K.z > .5) tN = textureGrad(tReliefs, vec3(gU, float(co)), dx, dy).rgb;
        #ifdef VILLE
          if (fam == F_ENDUIT || fam == F_BETON) tC = mix(tC, textureGrad(tCouleurs, vec3(gU.yx * vec2(.83, -.83) + .37, float(co)), dx.yx * vec2(.83, -.83), dy.yx * vec2(.83, -.83)), lA.a);   // deux prises melangees selon la carte de l'immeuble : aucune tache ne revient
        #endif
        #ifdef VILLE
          if (fam == F_PLATRE) tC = mix(tC, textureGrad(tCouleurs, vec3(gU.yx * vec2(.83, -.83) + .37, float(co)), dx.yx * vec2(.83, -.83), dy.yx * vec2(.83, -.83)), lA.a);
          if (fam == F_PAPIER) {   // papier peint : la case du dessin est dans le rouge, il se repete tous les 53 cm comme un vrai rouleau
            float id = floor(vTeinte.r * 15. + .5); vec2 q = vU / .53, a = dFdx(q), b = dFdy(q); float m = min(1., .05 / max(max(length(a), length(b)), 1e-5)); float bo = max(.006, .6 * m * max(length(a), length(b))); q = clamp(fract(q), bo, 1. - bo); tC = textureGrad(tCouleurs, vec3((vec2(mod(id, 4.), floor(id * .25)) + vec2(q.x, 1. - q.y)) * .25, float(co)), a * m * .25, b * m * .25); }
        #endif
          grain = fam == F_PAPIER ? .5 : fam == F_FER || fam == F_FONTE ? .5 : dot(tC.rgb, vec3(.333)) * K.x; tC.rgb *= K.x; }
        #ifdef FEUILLES
          if (tC.a < .45) discard;
        #endif
        diffuseColor.rgb = (fam == F_PAPIER ? vTeinte.bbb * 1.3 : vTeinte) * tC.rgb; diffuseColor.a = 1.; tEcl = tC.a;
        #ifdef VILLE
          if (fam == F_LAQUE) { gRouille = (1. - tC.a) * smoothstep(.92, 1.08, lA.a + lB.g * .25); diffuseColor.rgb = mix(vTeinte * mix(vec3(1.), tC.rgb, .35), vec3(.21, .085, .034) * tC.rgb, gRouille); }   // tole des enseignes : peinture propre, tres peu de rouille
          if (fam == F_TOLE) { gRouille = (1. - tC.a) * smoothstep(.42, .62, lA.a + lB.g * .35); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.21, .085, .034) * tC.rgb, gRouille); }   // la rouille ne sort que par endroits : la meme tache ne revient pas partout
        #endif`)
        .replace('#include <color_fragment>', `
        #ifndef VERRE
        { float g = clamp(1.35 - .55 * grain, .5, 1.3); if (fam != F_DIVERS && fam != F_ARTICLE && F0.w == 0.) { float sal = clamp(lB.g * 1.25 * g, 0., .92), lu = dot(diffuseColor.rgb, vec3(.3, .59, .11)); diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, vec3(lu), .25) * vec3(.34, .29, .24), sal); }
        #ifdef VILLE
          if (fam == F_ENDUIT || fam == F_BETON) {
            if (vMonde.y > 3.25 && lB.b > .08) {   // enduit ecaille : la carte de l'immeuble dit ou, l'image dit le dessin du bord ; dessous, le mortier avec sa propre photo
              float px = length(fwidth(vMonde)), e0 = lB.b + (textureGrad(tCouleurs, vec3(gU, float(co)), dx, dy).a - .5) * .6, ec = smoothstep(.47 - .012 - px * 2., .47 + .012 + px * 2., e0), e1 = lB.b + (textureGrad(tCouleurs, vec3(gU + vec2(-.005, -.011) * K.y, float(co)), dx, dy).a - .5) * .6, ha = 1. - smoothstep(.004, .02, px);
              vec4 de = textureGrad(tCouleurs, vec3(gU * 2.7 + .2, float(co)), dx * 2.7, dy * 2.7); vec3 dessous = (fam == F_BETON ? vec3(.34, .315, .30) : vec3(.46, .30, .155)) * pow(de.rgb * K.x, vec3(1.7)) * (.7 + .6 * de.a);
              gArete = (smoothstep(.46, .48, e0) - smoothstep(.46, .48, e1)) * ha; float tour = smoothstep(.36, .47, e0) * (1. - ec); diffuseColor.rgb = mix(diffuseColor.rgb * (1. - tour * .2), dessous, ec); diffuseColor.rgb *= clamp(1. - gArete * .62, .35, 1.5); }
            diffuseColor.rgb *= .86 + .28 * lB.a; }
          else if (fam == F_PLATRE || fam == F_PAPIER) {   // enduit tombe : la brique dessous ; papier arrache : le platre dessous. La carte dit ou, l'image dit le dessin du bord
            vec4 K1 = uCouche[0]; vec2 gE = vU * vec2(K1.y, -K1.y), ex = dFdx(gE), ey = dFdy(gE); bool pap = fam == F_PAPIER; vec4 te = textureGrad(tCouleurs, vec3(gE, 0.), ex, ey); float px = length(fwidth(vMonde)), fo = pap ? .5 : .6, e0 = lB.b + (te.a - .5) * fo, ec = smoothstep(.47 - .01 - px * 2., .47 + .01 + px * 2., e0), e1 = lB.b + (textureGrad(tCouleurs, vec3(gE + vec2(-.005, -.011) * K1.y, 0.), ex, ey).a - .5) * fo, ha = 1. - smoothstep(.004, .02, px); vec3 dessous;
            if (pap) { float us = vTeinte.g; dessous = mix(vec3(.53, .42, .30), vec3(.43, .31, .20), lA.a) * te.rgb * K1.x * (.82 + .36 * te.a); float tour = smoothstep(.40, .455, e0) * (1. - ec); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(.3, .59, .11))) * vec3(1.06, 1., .88), .10 + .22 * us * lA.a) * (.80 + .28 * lB.a) * mix(1., te.r * K1.x, .5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .57, .47), tour * .75 * ha); }
            else { vec4 KB = uCouche[COUCHE_BRIQUE]; vec2 gB = vU * vec2(KB.y, -KB.y); vec3 b_ = textureGrad(tCouleurs, vec3(gB, float(COUCHE_BRIQUE)), dFdx(gB), dFdy(gB)).rgb * KB.x; dessous = vec3(.40, .125, .062) * b_ * (.8 + .4 * lB.a); float mo = smoothstep(.62, .47, e0 - .03); dessous = mix(dessous, vec3(.42, .33, .24) * te.rgb * K1.x, mo * .7);   /* un reste de mortier au bord */ tN = mix(tN, textureGrad(tReliefs, vec3(gB, float(COUCHE_BRIQUE)), dFdx(gB), dFdy(gB)).rgb, ec * (1. - mo)); diffuseColor.rgb *= .84 + .3 * lB.a; }
            float sal = clamp(lB.g * 1.2 * (1.35 - .55 * te.g * K1.x), 0., .9); dessous = mix(dessous, dot(dessous, vec3(.3, .59, .11)) * vec3(.34, .29, .24), sal * .8); gArete = (smoothstep(.46, .48, e0) - smoothstep(.46, .48, e1)) * ha * (pap ? .45 : 1.); diffuseColor.rgb = mix(diffuseColor.rgb, dessous, ec) * clamp(1. - gArete * .62, .35, 1.5); }
          else if (fam == F_PAVES) {   // chaque pave a son ton, range dans une image de 4 x 4 fois la photo
            vec3 T = textureGrad(tCouleurs, vec3(gU * .25, float(COUCHE_TONS)), dx * .25, dy * .25).rgb * .4; float creux = smoothstep(.62, .2, grain); diffuseColor.rgb = tC.rgb * T * (vTeinte / vec3(.254, .168, .117)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.022, .019, .013), creux * .75);
            float sal = clamp(lB.g * 1.25 * g, 0., .92), lu = dot(diffuseColor.rgb, vec3(.3, .59, .11)); diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, vec3(lu), .25) * vec3(.42, .35, .27), sal * .8); }
          else if (fam == F_FER || fam == F_FONTE) { gRouille = tC.b; diffuseColor.rgb = vTeinte * tC.r * 1.3 + vec3(.19, .075, .028) * tC.g * 1.8; }
          else if (fam == F_TUILES || fam == F_TERRE || fam == F_PIERRE) { if (fam == F_TUILES) diffuseColor.rgb *= .84 + .32 * lB.a; float mo = smoothstep(.25, .75, lB.b * (1.55 - .75 * grain)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .125, .035) * (.55 + .7 * grain), mo * .8); }
          if (fam == F_BOUE) diffuseColor.rgb *= .8 + .4 * lB.a;
          if (fam == F_PAVES || fam == F_DALLES || fam == F_BOUE) {   // eau : lB.b dit le niveau, la photo dit la hauteur de chaque pave ; elle entre d'abord par les joints
            float niv = lB.b * 10. - 6., haut = fam == F_PAVES ? tC.a * 2.2 + (textureGrad(tCouleurs, vec3(gU * .25, float(COUCHE_TONS)), dx * .25, dy * .25).g - .28) * 3. : fam == F_BOUE ? tC.a * 2.6 : 2.; gEau = niv + 2.2 - haut;   // centimetres d'eau au-dessus de ce point : niveau de la flaque moins hauteur du pave, un peu differente d'un pave a l'autre
            gFlaque = clamp(gEau / max(fwidth(gEau) * 1.2, .22) + .5, 0., 1.) * step(.6, normalize(vNm).y); gAutour = smoothstep(-5.4, -2.6, niv + (1. - haut * .45) * .9); gMouille = max(gFlaque, max(gAutour, smoothstep(.62, .1, haut * .45) * .35 + .12));
            diffuseColor.rgb *= mix(1., .5, gMouille) * mix(1., .42, gAutour); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * mix(.8, .36, smoothstep(0., 3., gEau)) + vec3(.006, .006, .004) * smoothstep(1., 5., gEau), gFlaque); }
        #endif
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.5), uArgile); }
        #endif`)
        .replace('#include <roughnessmap_fragment>', `float roughnessFactor = F0.y * tN.b; if (fam == F_PAVES || fam == F_DALLES || fam == F_BOUE) { roughnessFactor = mix(roughnessFactor, .46, gMouille * .8); roughnessFactor = mix(roughnessFactor, .07, gFlaque); } roughnessFactor = mix(roughnessFactor, .95, gRouille); if (fam == F_PIERRE) roughnessFactor *= 1. - .35 * smoothstep(1., .0, vMonde.y) * step(.0, vMonde.y); roughnessFactor = clamp(roughnessFactor, .03, 1.);`)
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = F0.z;')
        .replace('#include <normal_fragment_maps>', `if (F0.x >= 0. && K.z > .5) { vec3 mapN = vec3(tN.rg * 2. - 1., 0.); mapN.z = sqrt(max(.05, 1. - dot(mapN.xy, mapN.xy))); mapN.xy *= vec2(1., -1.) * mix(1.25, .0, max(gFlaque, .55 * gAutour)); normal = normalize(repere(-vViewPosition, normal, gU) * mapN); if (fam == F_PAVES || fam == F_DALLES || fam == F_BOUE) { vec3 dn = max(abs(dFdx(normal)), abs(dFdy(normal))); roughnessFactor = mix(sqrt(roughnessFactor * roughnessFactor + min(dot(dn, dn) * .8, .45)), roughnessFactor, gFlaque); } }   /* relief plus fin qu'un point de l'image : l'eclat s'etale au lieu de scintiller */`)
        .replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + ECLAIRAGE)
        .replace('#include <lights_physical_fragment>', PREPARE)
        .replace('#include <lights_fragment_end>', '')
        .replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= mix(1., smoothstep(.02, .98, lB.r), uPrecalcule) * (fam == F_DIVERS ? .8 : 1.);').replace('( NUM_POINT_LIGHTS > 0 )', '( 0 > 1 )'))   // les neons fixes sont dans la lumiere calculee d'avance
        .replace('#include <lights_fragment_maps>', `vec3 lmA = lA.rgb * lA.rgb * uMax + lN; { vec3 ng = normalize(vNm) * faceDirection, nb = inverseTransformDirection(normal, viewMatrix), od = normalize(ng + vec3(0., .75, 0.));
          float rel = pow((.52 + .48 * dot(nb, od)) / (.52 + .48 * dot(ng, od)), 2.); vec3 lum = lmA * clamp(rel, .25, 1.9);
          float jour = clamp(dot(lmA, vec3(.3, .59, .11)) * .62, .04, 1.); indirectVille(lum, lmA, rayonVille(geometryViewDir, normal, gRug) * jour, normal, geometryViewDir, reflectedLight); }`)
        .replace('#include <opaque_fragment>', `
        #ifdef VILLE
          if (F0.w > 0.) { float joint = fam == F_CAISSON && abs(vTeinte.b - .25) < .02 ? 1. - smoothstep(12., 25., distance(vMonde, cameraPosition)) : 0.; if (fam == F_CAISSON && vTeinte.b < .3) diffuseColor.b *= 4.;
          if (fam == F_RIDEAU_ALLUME && min(tC.r, min(tC.g, tC.b)) > .9) diffuseColor.rgb *= 1. + .1 * clamp((textureLod(tCouleurs, vec3((vMonde.xz * vec2(1., 1.) + vMonde.yy * vec2(.35, .8)) * .45, 0.), 3.).g * uCouche[0].x - 1.) * 2.5, -1., 1.);   // store uni : 10 % de variation
            outgoingLight = diffuseColor.rgb * F0.w * (.62 + .38 * normalize(vNm).y * .5 + .19); if (fam == F_NEON || fam == F_CAISSON || fam == F_CAISSONB) { float al = fam == F_NEON ? .05 + .95 * uNeon : .22 * dot(lmA, vec3(.333)) * smoothstep(1.2, .2, uNeon) + uNeon * (.55 + 3.6 * tEcl * tEcl); outgoingLight *= al; if (fam == F_NEON) outgoingLight = mix(outgoingLight, vec3(dot(outgoingLight, vec3(.333)) * 1.25), .5 * pow(clamp(dot(normalize(vNm), normalize(cameraPosition - vMonde)), 0., 1.), 3.) * uNeon); else outgoingLight += reflectedLight.directSpecular + reflectedLight.indirectSpecular; } outgoingLight *= 1. - .92 * joint; }   // tube : coeur presque blanc, bords colores
          if (fam == F_PIECE)   // une piece de 3 m de profondeur derriere la fenetre, sans aucun triangle de plus
          { vec3 V = normalize(vMonde - cameraPosition), n = normalize(vNm), d = vec3(dot(V, normalize(cross(vec3(0., 1., 0.), n))), V.y, -dot(V, n)) + 1e-5, o = vec3(vU, 0.), vc = vTeinte; float hz = vc.g; vec3 a = vec3(-1.5 - hz * .4, -.85, 0.), b = vec3(1.3 + hz * .5, 1.72, 2.4 + hz), t3 = max((a - o) / d, (b - o) / d); float t = min(min(t3.x, t3.y), t3.z); vec3 h = o + d * t, mu = mix(vec3(.46, .36, .24), vec3(.30, .36, .33), step(.5, vc.b)), c;
            if (t == t3.z) { vec2 q = h.xy - vec2(hz - .6, .55); c = mu; if (abs(q.x) < .36 && abs(q.y) < .27) c = abs(q.x) < .31 && abs(q.y) < .22 ? mix(vec3(.12, .17, .2), vec3(.42, .33, .17), smoothstep(-.1, .1, q.y + .06 * sin(q.x * 9.))) : vec3(.12, .06, .03); if (abs(h.x - 1.2 + hz * 2.2) < .42 && h.y < .95) c = vec3(.13, .065, .03) * (abs(h.x - 1.2 + hz * 2.2) < .015 ? .3 : 1.); }
            else if (t == t3.y) c = d.y > 0. ? vec3(.62, .57, .48) : vec3(.20, .11, .055) * (.8 + .2 * step(.08, fract(h.x * 5.))); else c = mu * .85;
            vec3 L = lmA * .38 / (1. + 1.1 * h.z * h.z) + vc.r * (vc.b > .2 && vc.b < .8 ? (vc.b < .35 ? vec3(2.1, .75, 1.35) : vc.b < .5 ? vec3(.7, 1.75, 1.65) : vc.b < .65 ? vec3(1.35, .85, 2.1) : vec3(2.2, 1.6, .85)) * 1.25 : vec3(1.9, 1.05, .48)) / (.55 + dot(h - vec3(0., 1.3, 1.3), h - vec3(0., 1.3, 1.3))); outgoingLight = c * (L + .012); }
          if (fam == F_VITRAGE)   // vitre de tour : bureau de 5 m de profondeur derriere (plafond a dalles, rampes, bureau, store), verre teinte un peu inegal, joints noirs, pluie
          { vec3 V = normalize(vMonde - cameraPosition), n = normalize(vNm), tx = normalize(cross(vec3(0., 1., 0.), n)); float hz = fract(vTeinte.g * 57.3), h2 = fract(vTeinte.g * 211.7), h3 = fract(vTeinte.g * 631.1), dore = step(.495, vTeinte.g), w2 = vTeinte.b * 2.; vec3 d = vec3(dot(V, tx), V.y, -dot(V, n)) + 1e-5, o = vec3(vU, 0.);
            vec3 a = vec3(-w2 - 3. * hz, .02, 0.), b = vec3(w2 + 3. * (1. - hz), 2.78, 4.2 + 1.8 * h2), t3 = max((a - o) / d, (b - o) / d); float t = min(min(t3.x, t3.y), t3.z); vec3 q = o + d * t, c = mix(vec3(.52, .5, .46), vec3(.36, .45, .47), step(.5, h3)); float fele = step(abs(vTeinte.r - .3), .03), al = vTeinte.r * (1. - fele), em = 0.;
            float pas_ = max(length(fwidth(vMonde)) * 1.5, .012);
            if (t == t3.y) { if (d.y > 0.) { vec2 g = abs(fract(vec2(q.x, q.z) / .6) - .5); c = vec3(.66) * (1. - .45 * smoothstep(.5 - pas_ * 1.6 - .012, .5, max(g.x, g.y)) * step(pas_, .12)); em = step(.35, fract(q.z / 2.4)) * step(fract(q.z / 2.4), .6) * step(abs(fract(q.x / 1.8 + .3) - .5), .34); } else c = vec3(.16, .17, .19); }
            else if (t == t3.z) { c *= .9; if (abs(q.x - (hz - .5) * 2.) < .45 && q.y < 2.1) c = vec3(.22, .13, .07); else if (q.y > 1.1 && q.y < 1.9 && abs(fract(q.x * .45 + h2) - .5) < .22) c = mix(vec3(.5, .3, .12), vec3(.12, .3, .36), h3); } else c *= .75;
            float tb = 1.25 / d.z; vec3 e = o + d * tb;   // bureau, ecran, dossier de chaise : une image plate a 1,25 m
            if (tb < t && h3 > .25) { float x = mod(e.x + hz * 3., 1.9) - .95; if (abs(e.y - .74) < .025 && abs(x) < .8) { c = vec3(.45, .33, .2); q = e; em = 0.; } else if (abs(x - .1) < .28 && e.y > .86 && e.y < 1.2) { c = al > 0. ? vec3(.2, .42, .55) : vec3(.03); q = e; em = 0.; } else if (abs(x + .5) < .23 && e.y > .42 && e.y < 1.12) { c = vec3(.07, .08, .1); q = e; em = 0.; } }
            vec3 jourI = lmA * .55 * exp(-q.z * .55) + lmA * .05, L = jourI + al * vec3(1.5, 1.22, .86) * (.75 + .5 * (1. - smoothstep(0., 3., abs(q.y - 2.2)))), I = c * L + em * (al > 0. ? vec3(3.4, 2.9, 2.1) * al : vec3(.05));
            float st = h2 < .42 ? 2.96 - (.35 + 2.2 * h3 * h3) : 9.; float x_ = vU.x + d.x / d.z * .1, y_ = vU.y + d.y / d.z * .1;   // store a 10 cm derriere le verre
            if (y_ > st) { float la = fract(y_ * 11.), ti = clamp((textureLod(tCouleurs, vec3(vec2(x_ + hz * 9., y_ * .4) * .8, 0.), 3.).g * uCouche[0].x - 1.) * 2.5, -1., 1.); I = mix(vec3(.80, .77, .68), vec3(.70, .76, .74), step(.5, hz)) * (1. + .075 * ti) *   /* tissu : 7 % de variation */
              (.82 + .18 * smoothstep(.0, .5, la) * step(pas_, .06)) * (lmA * .55 + directionalLights[0].color * max(dot(normal, directionalLights[0].direction), 0.) * smoothstep(.02, .98, lB.r) * .16 + al * vec3(.5, .4, .27)); }
            vec3 T = dore > .5 ? vec3(.90, .56, .13) : mix(vec3(.17, .56, .54), vec3(.30, .70, .66), h2), Rf = dore > .5 ? vec3(1.15, .74, .22) : mix(vec3(.28, .76, .74), vec3(.44, .96, .90), h3);
            vec3 nr = normalize(n + tx * ((hz - .5) * .012 + onde(vMonde.xy * .11 + vMonde.zz * .11 + hz * 3.).x * .012) + vec3(0., (h2 - .5) * .010 + onde(vec2(vMonde.x + vMonde.z, vMonde.y) * .09 + h3).y * .01, 0.)), R = reflect(V, nr); float co = clamp(-dot(V, nr), 0., 1.), fr = .34 + .66 * pow(1. - co, 5.);
            vec3 ref = deLaTour(vMonde, R, smoothstep(.4, .6, n.z), .4) * mix(Rf, vec3(1.), pow(1. - co, 4.));
            float sale = clamp(lB.g * 1.15 - .12, 0., 1.) * (.75 + .5 * onde(vec2((vMonde.x + vMonde.z) * 2.3, vMonde.y * .12)).x * 2.); vec3 di = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse; di /= max(vTeinte, vec3(.02));
            outgoingLight = I * T * (1. - fr) * (1. - .5 * sale) + ref * fr * (1. - .55 * sale) + di * (T * .10 + vec3(.30, .28, .24) * sale * .55) + reflectedLight.directSpecular;
            float bo = min(min(w2 - .127 - abs(vU.x), vU.y - .012), min(2.945 - vU.y, 9.)), jo = 1. - smoothstep(.022 - pas_ * .3, .022 + pas_ * .3, bo), mo_ = (1. - smoothstep(.014 - pas_ * .4, .014 + pas_ * .4, abs(vU.y - .92))) * min(1., .028 / pas_); outgoingLight = mix(outgoingLight, di * .025, max(jo, mo_));
            float loin = 1. - smoothstep(12., 25., distance(vMonde, cameraPosition)); if (fele * loin > 0.) {   // vitre felee : sept fentes droites depuis le point de choc, tres fines, effacees a 25 m
              vec2 p = vU - vec2(-.28 * w2, 1.86); float px = length(fwidth(vU)), k = 0., hq = floor(hz * 64. + .5) / 64.; for (int i = 0; i < 7; i++) { float a = float(i), h = fract(sin(a * 12.99 + hq * 78.2) * 43758.5), an = (a + .55 * h) * .8976 + hq * 6., lo = .35 + .95 * fract(h * 17.3); vec2 e = vec2(cos(an), sin(an)); float s = dot(p, e), l = .0022 * (1. - .7 * clamp(s / lo, 0., 1.)); k = max(k, step(0., s) * (1. - smoothstep(lo * .75, lo, s)) * (1. - smoothstep(l, l + px, abs(p.x * e.y - p.y * e.x))) * clamp(l * 2.4 / px, .55, 1.)); }
              k = max(k, 1. - smoothstep(.006, .006 + px, length(p))); outgoingLight = mix(outgoingLight, vec3(.80, .9, .9) * (dot(di, vec3(.333)) * .8 + .12), k * .38 * loin * (1. - jo)); } }
          if (gFlaque > .004) { vec3 V = normalize(vMonde - cameraPosition); float prof = smoothstep(0., 3.5, gEau); vec2 w = rides(vMonde.xz) * .0016 * smoothstep(40., 6., distance(vMonde, cameraPosition)); vec3 n = normalize(vec3(w.x, 1., w.y)); float F = (.05 + .95 * pow(1. - clamp(-dot(V, n), 0., 1.), 2.7)) * .86; vec3 fond = (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse) * (1. - F); outgoingLight = mix(outgoingLight, fond + dansEau(vMonde, reflect(V, n), mix(1.2, 0., prof)) * F, gFlaque); }
        #endif
        #ifdef VERRE
          { vec3 V = normalize(vMonde - cameraPosition), n = normalize(normalize(vNm) + vec3(onde(vec2(vMonde.x + vMonde.z, vMonde.y) * .14), 0.).xyx * (vMonde.x < -9. && vMonde.z < -9.9 ? .04 : .12)); float fr = .09 + .91 * pow(1. - clamp(-dot(V, n), 0., 1.), 5.); vec3 rv = reflect(V, n); outgoingLight = (vMonde.x < -9. && vMonde.z < -9.9 ? deLaTour(vMonde, rv, smoothstep(.4, .6, n.z), .5) : alentours(vMonde, rv, max(smoothstep(-.4, -.6, n.z), step(9., vMonde.x) * step(vMonde.z, 0.)))) * fr + reflectedLight.directSpecular + vec3(.05, .048, .045) * lB.g * .6; bool te_ = vMonde.x < -9. && vMonde.z < -9.9; float te = 1. - min(vTeinte.r, min(vTeinte.g, vTeinte.b)); if (te_) outgoingLight *= mix(vec3(1.), vTeinte * 1.5, .85 * te); outgoingLight += vTeinte * lmA * (te_ ? .24 : .3) * te; gl_FragColor = vec4(outgoingLight, clamp(max(fr + .03 + .16 * lB.g, te * (te_ ? .93 : .62)), 0., 1.)); }   // te : verre teinte dans la masse
        #else
          gl_FragColor = vec4(outgoingLight, 1.);
        #endif`); };
    return M; };
}
