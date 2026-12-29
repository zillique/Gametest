// Les matieres de toute la ville : trois en tout (ville, feuilles, verre). Les photos tiennent dans un seul tableau d'images, la lumiere dans un autre.
// Chaque point porte le numero de sa famille ; la lumiere, les ombres et les reflets du decor sont calcules d'avance.
// Le soleil n'est refait en direct que pour le relief et les eclats : sa part d'ombre vient de la carte ; un objet mobile y ajoute la sienne.
import * as THREE from 'three';
// Reglages de lumiere communs a toute la ville : ne pas les changer immeuble par immeuble.
export const LUMIERE = { max: 3.2, ombre: 1.15, exposition: 1.12, ciel: .8, halo: [.16, .5, 1.15], couleur: 1.06, contraste: .3, bord: .22 };
export const COUCHES = ['enduit', 'bois', 'boispeint', 'tuiles', 'pierre', 'brique', 'paves', 'dalles', 'divers'];   // ordre dans le tableau d'images ; « divers » n'a pas de relief
// famille : [photo, rugosite, metal, eclat]
const FAMILLES = { enduit: ['enduit', 1, 0, 0], bois: ['bois', 1.05, 0, 0], boispeint: ['boispeint', .95, 0, 0], tuiles: ['tuiles', 1, 0, 0], terre: ['enduit', 1, 0, 0], pierre: ['pierre', 1.05, 0, 0], brique: ['brique', 1.1, 0, 0], paves: ['paves', 1, 0, 0], dalles: ['dalles', 1, 0, 0], fer: ['', .55, .5, 0], fonte: ['', .6, .5, 0], zinc: ['', .42, .75, 0], laiton: ['', .3, 1, 0], toile: ['', .92, 0, 0], divers: ['divers', .8, 0, 0], rideau: ['divers', .9, 0, 0], pain: ['divers', .8, 0, 0], enseigne: ['divers', .55, 0, 0], lampe: ['divers', 1, 0, 3], rideau_allume: ['divers', 1, 0, .8], piece: ['', 1, 0, 0], verre: ['', .04, 0, 0] };
export const OCTO = `
vec2 octo(vec3 d, bool demi) { d /= abs(d.x) + abs(d.y) + abs(d.z); if (demi) return vec2(d.x + d.z, d.x - d.z) * .5 + .5; vec2 p = d.xz; if (d.y < 0.) p = (1. - abs(p.yx)) * vec2(p.x >= 0. ? 1. : -1., p.y >= 0. ? 1. : -1.); return p * .5 + .5; }
vec3 deOcto(vec2 u, bool demi) { u = u * 2. - 1.; if (demi) { vec2 p = vec2(u.x + u.y, u.x - u.y) * .5; return normalize(vec3(p.x, 1. - abs(p.x) - abs(p.y), p.y)); } vec3 d = vec3(u.x, 1. - abs(u.x) - abs(u.y), u.y); if (d.y < 0.) d.xz = (1. - abs(d.zx)) * vec2(d.x >= 0. ? 1. : -1., d.z >= 0. ? 1. : -1.); return normalize(d); }`;
const OUTILS = `
float h3(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float bruit(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
${OCTO}
vec4 reflet(vec3 d, float n, bool demi, float flou) { vec4 c = textureLod(tReflets, vec3(octo(d, demi), n), flou); return vec4(c.rgb * c.rgb * 8., c.a); }
// vitres : photo ronde de la rue ou de la place, corrigee pour que chaque chose se reflete a sa place
vec3 dansBoite(vec3 p, vec3 d, vec3 a, vec3 b, vec3 c) { vec3 t = max((a - p) / d, (b - p) / d); return normalize(p + d * max(min(min(t.x, t.y), t.z), 0.) - c); }
vec3 alentours(vec3 p, vec3 d, float versPlace) { d += vec3(1e-5); vec3 r = reflet(dansBoite(p, d, vec3(-5.2, -.05, -14.), vec3(5.3, 16., 46.), uSonde[0].xyz), 0., false, .5).rgb; if (versPlace < .01) return r; return mix(r, reflet(dansBoite(p, d, vec3(-10.5, -.05, -10.5), vec3(13., 16., 15.7), uSonde[1].xyz), 1., false, .5).rgb, versPlace); }
// eau : photo ronde prise au ras de la flaque la plus proche, avec la distance de chaque chose ; deux corrections suffisent pour remettre l'image a sa place
vec3 dansEau(vec3 p, vec3 d) { float n = 2., m = 1e9; for (int i = 2; i < SONDES; i++) { float e = distance(p.xz, uSonde[i].xz); if (e < m) { m = e; n = float(i); } } vec3 c = uSonde[int(n)].xyz, q = d; d.y = max(d.y, .012); for (int i = 0; i < 3; i++) { float a = max(reflet(q, n, true, 3.5).a, .02), l = 10. * (1. / a - 1.); vec3 h = c + q * l; float t = max(dot(h - p, d), .5); q = normalize(p + d * t - c); q.y = max(q.y, .006); } return reflet(q, n, true, .6).rgb; }
mat3 repere(vec3 e, vec3 n, vec2 u) { vec3 a = dFdx(e), b = dFdy(e); vec2 s = dFdx(u), t = dFdy(u); vec3 p = cross(b, n), q = cross(n, a), T = p * s.x + q * t.x, B = p * s.y + q * t.y; float m = max(dot(T, T), dot(B, B)), k = m == 0. ? 0. : inversesqrt(m); return mat3(T * k, B * k, n); }
float ecaille(vec3 p, float b) { return b + (bruit(p * 9.) - .5) * .34 + (bruit(p * 31.) - .5) * .13 + (bruit(p * 110.) - .5) * .07; }
`;
export function fabrique({ couleurs, reliefs, infos, familles, lumieres, reflets, sondes, partage }) {
  const N = familles.map(n => { const [p, r, m, e] = FAMILLES[n]; return new THREE.Vector4(p ? COUCHES.indexOf(p) : -1, r, m, e); }), C = COUCHES.map(n => new THREE.Vector4(infos[n]?.gain ?? 1, 1 / (infos[n]?.metres ?? 1), infos[n] ? 1 : 0, 0)), noms = familles.map((n, i) => `#define F_${n.toUpperCase()} ${i}`).join('\n');
  Object.assign(partage, { tCouleurs: { value: couleurs }, tReliefs: { value: reliefs }, tLumieres: { value: lumieres }, tReflets: { value: reflets }, uFam: { value: N }, uCouche: { value: C }, uSonde: { value: sondes.map(s => new THREE.Vector4(s.x, s.y, s.z, 0)) }, uMax: { value: LUMIERE.max * LUMIERE.ombre } });
  const cache = {};
  return (groupe, fondu = false) => { const cle = groupe + fondu; if (cache[cle]) return cache[cle];
    const M = cache[cle] = new THREE.MeshStandardMaterial({ side: groupe === 'feuilles' ? THREE.DoubleSide : THREE.FrontSide }); M.name = groupe; M.defines = { ...M.defines, [groupe.toUpperCase()]: 1, SONDES: sondes.length, ...(fondu && { FONDU: 1 }) };
    if (groupe === 'verre') { M.transparent = true; M.depthWrite = false; M.blending = THREE.CustomBlending; M.blendSrc = THREE.OneFactor; M.blendDst = THREE.OneMinusSrcAlphaFactor; }
    M.customProgramCacheKey = () => cle; M.onBeforeCompile = s => { Object.assign(s.uniforms, partage);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
        attribute vec2 uv1; attribute vec4 color, iLum, iMat, iTeinte; varying vec3 vMonde, vNm, vTeinte; varying vec2 vU, vL; flat varying float vFam, vFondu;`)
        .replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.y += iMat.w * sin(clamp(transformed.x, 0., 1.) * 3.14159265);')
        .replace('#include <fog_vertex>', `#include <fog_vertex>
        { mat3 mi = mat3(instanceMatrix); vec3 no = mi * (objectNormal / vec3(dot(mi[0], mi[0]), dot(mi[1], mi[1]), dot(mi[2], mi[2]))); vMonde = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz; vNm = normalize(mat3(modelMatrix) * no); float f = floor(color.a * 255. + .5); vFam = mod(f, 32.); vTeinte = color.rgb * (f > 31.5 ? iTeinte.rgb : vec3(1.)); vFondu = iTeinte.w; vU = vec2(uv.x * iMat.z, uv.y) + iMat.xy; vL = iLum.xy + uv1 * iLum.zw; }`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        precision highp sampler2DArray;
        ${noms}
        uniform sampler2DArray tCouleurs, tReliefs, tLumieres, tReflets; uniform vec4 uFam[${N.length}], uCouche[${C.length}], uSonde[SONDES]; uniform float uMax, uPrecalcule, uArgile; varying vec3 vMonde, vNm, vTeinte; varying vec2 vU, vL; flat varying float vFam, vFondu;
        vec3 lB, tN; float gMouille, gFlaque, gRouille, gArete; vec2 gU; int fam; ` + OUTILS)
        .replace('#include <map_fragment>', `fam = int(vFam + .5);
        #ifdef FONDU   // passage d'un niveau de detail a l'autre : les deux se partagent les points de l'image
          if (abs(vFondu) < .999) { float g = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (vFondu > 0. ? g >= vFondu : g < -vFondu) discard; }
        #endif
        lB = textureLod(tLumieres, vec3(vL, 1.), 0.).rgb; tN = vec3(.5, .5, 1.); gMouille = gFlaque = gRouille = gArete = 0.; float grain = .5; vec4 F0 = uFam[fam]; int co = int(max(F0.x, 0.)); vec4 K = uCouche[co]; gU = K.z > .5 ? vU * vec2(K.y, -K.y) : vU; vec2 dx = dFdx(gU), dy = dFdy(gU);
        vec4 tC = textureGrad(tCouleurs, vec3(gU, float(co)), dx, dy); if (F0.x < 0.) tC = vec4(1.); else { if (K.z > .5) tN = textureGrad(tReliefs, vec3(gU, float(co)), dx, dy).rgb;
        #ifdef VILLE
          if (fam == F_ENDUIT) tC = mix(tC, textureGrad(tCouleurs, vec3(gU.yx * vec2(.83, -.83) + .37, float(co)), dx.yx * vec2(.83, -.83), dy.yx * vec2(.83, -.83)), smoothstep(.35, .65, bruit(vMonde * 1.7 + 3.)));   // deux prises melangees : aucune tache ne revient
        #endif
          grain = dot(tC.rgb, vec3(.333)) * K.x; tC.rgb *= K.x; }
        #ifdef FEUILLES
          if (tC.a < .45) discard;
        #endif
        diffuseColor.rgb = vTeinte * tC.rgb; diffuseColor.a = 1.;`)
        .replace('#include <color_fragment>', `
        #ifndef VERRE
        { float g = clamp(1.35 - .55 * grain, .5, 1.3); if (fam != F_DIVERS && F0.w == 0.) { float sal = clamp(lB.g * 1.25 * g, 0., .92), lu = dot(diffuseColor.rgb, vec3(.3, .59, .11)); diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, vec3(lu), .25) * vec3(.34, .29, .24), sal); }
        #ifdef VILLE
          if (fam == F_ENDUIT) {
            if (vMonde.y > 3.25 && lB.b > .08) {   // enduit ecaille : le mortier de dessous, avec sa propre photo, et l'epaisseur de l'enduit au bord
              float px = length(fwidth(vMonde)), e0 = ecaille(vMonde, lB.b), ec = smoothstep(.47 - .012 - px * 2., .47 + .012 + px * 2., e0), e1 = ecaille(vMonde + vec3(-.004, .011, .006), lB.b), ha = 1. - smoothstep(.004, .02, px);
              vec3 dessous = textureGrad(tCouleurs, vec3(gU * 2.7 + .2, float(co)), dx * 2.7, dy * 2.7).rgb * K.x; dessous = vec3(.46, .30, .155) * pow(dessous, vec3(1.7)) * (.82 + .36 * bruit(vMonde * 23.)) * (.9 + .2 * bruit(vMonde * 160.));
              gArete = (smoothstep(.46, .48, e0) - smoothstep(.46, .48, e1)) * ha; float tour = smoothstep(.36, .47, e0) * (1. - ec); diffuseColor.rgb = mix(diffuseColor.rgb * (1. - tour * .2), dessous, ec); diffuseColor.rgb *= clamp(1. - gArete * .62, .35, 1.5); }
            diffuseColor.rgb *= .86 + .28 * bruit(vMonde * vec3(1.3, .9, 1.3) + 5.); }
          else if (fam == F_PAVES) {   // chaque pave a son ton : ocres et bruns surtout, un peu de rose et de gris
            vec2 c = floor(gU); float a = tC.a, f = a < .83 ? fract((a - .3) * 2. + h3(vec3(c, 3.))) : (a - .86) / .14, g2 = fract(f * 7.3 + .2), t = f * 8.; vec3 T = t < 1. ? vec3(.200, .118, .058) : t < 2. ? vec3(.108, .068, .042) : t < 3. ? vec3(.228, .148, .070) : t < 4. ? vec3(.150, .092, .052) : t < 5. ? vec3(.178, .108, .064) : t < 6. ? vec3(.215, .132, .062) : t < 7. ? vec3(.118, .092, .070) : vec3(.094, .070, .050); T *= (.78 + .44 * g2) * vec3(1.13, 1., .8);
            float loin = smoothstep(.02, .09, length(fwidth(gU))); T = mix(T, vec3(.157, .102, .062), loin * .75); float creux = smoothstep(.62, .2, grain); diffuseColor.rgb = tC.rgb * T * (vTeinte / vec3(.254, .168, .117)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.022, .019, .013), creux * .75);
            float sal = clamp(lB.g * 1.25 * g, 0., .92), lu = dot(diffuseColor.rgb, vec3(.3, .59, .11)); diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, vec3(lu), .25) * vec3(.42, .35, .27), sal * .8); }
          else if (fam == F_FER || fam == F_FONTE) { gRouille = smoothstep(.38, .68, bruit(vMonde * 14.) * .4 + bruit(vMonde * 55.) * .35 + bruit(vMonde * 170.) * .3) * .85; diffuseColor.rgb = mix(diffuseColor.rgb * (.7 + .6 * bruit(vMonde * 50.)), vec3(.19, .075, .028) * (.7 + 1.1 * bruit(vMonde * 120.)), gRouille); }
          else if (fam == F_TUILES || fam == F_TERRE || fam == F_PIERRE) { if (fam == F_TUILES) diffuseColor.rgb *= .84 + .32 * bruit(vMonde * vec3(1.1, 2.6, 1.1)); float mo = smoothstep(.25, .75, lB.b * (1.55 - .75 * grain)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .125, .035) * (.55 + .7 * grain), mo * .8); }
          if (fam == F_PAVES || fam == F_DALLES) {   // eau : lB.b dit la distance au bord de la flaque ; elle entre d'abord par les joints
            float bord = (lB.b - .6) * 2., creux = fam == F_PAVES ? smoothstep(.75, .25, grain) : .5; gFlaque = smoothstep(-.03, .13, bord + (creux - .4) * .26) * step(.6, normalize(vNm).y); gMouille = max(gFlaque, max(smoothstep(-.42, .02, bord), smoothstep(.12, .6, lB.b + (.9 - grain) * .22) * .8));
            diffuseColor.rgb *= mix(1., .5, gMouille) * mix(1., .72, smoothstep(-.34, -.04, bord)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * .55 + vec3(.010, .008, .006), gFlaque * smoothstep(-.05, .5, bord)); }
        #endif
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.5), uArgile); }
        #endif`)
        .replace('#include <roughnessmap_fragment>', `float roughnessFactor = F0.y * tN.b; if (fam == F_PAVES || fam == F_DALLES) { roughnessFactor = mix(roughnessFactor, .3, gMouille * .85); roughnessFactor = mix(roughnessFactor, .5, smoothstep(-.34, -.04, (lB.b - .6) * 2.)); roughnessFactor = mix(roughnessFactor, .07, gFlaque); } roughnessFactor = mix(roughnessFactor, .95, gRouille); if (fam == F_PIERRE) roughnessFactor *= 1. - .35 * smoothstep(1., .0, vMonde.y) * step(.0, vMonde.y); roughnessFactor = clamp(roughnessFactor, .03, 1.);`)
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = F0.z;')
        .replace('#include <normal_fragment_maps>', `if (F0.x >= 0. && K.z > .5) { vec3 mapN = vec3(tN.rg * 2. - 1., 0.); mapN.z = sqrt(max(.05, 1. - dot(mapN.xy, mapN.xy))); mapN.xy *= vec2(1., -1.) * mix(1.25, .0, gFlaque); normal = normalize(repere(-vViewPosition, normal, gU) * mapN); }`)
        .replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= mix(1., smoothstep(.02, .98, lB.r), uPrecalcule) * (fam == F_DIVERS ? .8 : 1.);').replace('( NUM_POINT_LIGHTS > 0 )', '( 0 > 1 )'))   // les neons fixes sont dans la lumiere calculee d'avance
        .replace('#include <lights_fragment_maps>', `vec3 lmA = textureLod(tLumieres, vec3(vL, 0.), 0.).rgb; lmA *= lmA * uMax; { vec3 ng = normalize(vNm) * faceDirection, nb = inverseTransformDirection(normal, viewMatrix), od = normalize(ng + vec3(0., .75, 0.));
          float rel = pow((.52 + .48 * dot(nb, od)) / (.52 + .48 * dot(ng, od)), 2.); irradiance += lmA * clamp(rel, .25, 1.9);
          float jour = clamp(dot(lmA, vec3(.3, .59, .11)) * .62, .04, 1.); radiance += getIBLRadiance(geometryViewDir, normal, material.roughness) * jour; iblIrradiance += lmA; }`)
        .replace('#include <opaque_fragment>', `
        #ifdef VILLE
          if (F0.w > 0.) outgoingLight = diffuseColor.rgb * F0.w * (.62 + .38 * normalize(vNm).y * .5 + .19);
          if (fam == F_PIECE)   // une piece de 3 m de profondeur derriere la fenetre, sans aucun triangle de plus
          { vec3 V = normalize(vMonde - cameraPosition), n = normalize(vNm), d = vec3(dot(V, normalize(cross(vec3(0., 1., 0.), n))), V.y, -dot(V, n)) + 1e-5, o = vec3(vU, 0.), vc = vTeinte; float hz = vc.g; vec3 a = vec3(-1.5 - hz * .4, -.85, 0.), b = vec3(1.3 + hz * .5, 1.72, 2.4 + hz), t3 = max((a - o) / d, (b - o) / d); float t = min(min(t3.x, t3.y), t3.z); vec3 h = o + d * t, mu = mix(vec3(.46, .36, .24), vec3(.30, .36, .33), step(.5, vc.b)), c;
            if (t == t3.z) { vec2 q = h.xy - vec2(hz - .6, .55); c = mu; if (abs(q.x) < .36 && abs(q.y) < .27) c = abs(q.x) < .31 && abs(q.y) < .22 ? mix(vec3(.12, .17, .2), vec3(.42, .33, .17), smoothstep(-.1, .1, q.y + .06 * sin(q.x * 9.))) : vec3(.12, .06, .03); if (abs(h.x - 1.2 + hz * 2.2) < .42 && h.y < .95) c = vec3(.13, .065, .03) * (abs(h.x - 1.2 + hz * 2.2) < .015 ? .3 : 1.); }
            else if (t == t3.y) c = d.y > 0. ? vec3(.62, .57, .48) : vec3(.20, .11, .055) * (.8 + .2 * step(.08, fract(h.x * 5.))); else c = mu * .85;
            vec3 L = lmA * .38 / (1. + 1.1 * h.z * h.z) + vc.r * vec3(1.9, 1.05, .48) / (.55 + dot(h - vec3(0., 1.3, 1.3), h - vec3(0., 1.3, 1.3))); outgoingLight = c * (L + .012); }
          if (gFlaque > .004) { vec3 V = normalize(vMonde - cameraPosition), n = normalize(vec3((bruit(vMonde * 5.) - .5) * .010, 1., (bruit(vMonde * 5. + 9.) - .5) * .010)); float F = .035 + .965 * pow(1. - clamp(-dot(V, n), 0., 1.), 4.2); vec3 fond = (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse) * (1. - F); outgoingLight = mix(outgoingLight, fond + dansEau(vMonde, reflect(V, n)) * F, gFlaque); }
        #endif
        #ifdef VERRE
          { vec3 V = normalize(vMonde - cameraPosition), n = normalize(normalize(vNm) + (vec3(bruit(vMonde * 2.3), bruit(vMonde * 2.3 + 7.), bruit(vMonde * 2.3 + 13.)) - .5) * .035); float fr = .09 + .91 * pow(1. - clamp(-dot(V, n), 0., 1.), 5.); outgoingLight = alentours(vMonde, reflect(V, n), smoothstep(-.4, -.6, n.z)) * fr + reflectedLight.directSpecular + vec3(.05, .048, .045) * lB.g * .6; gl_FragColor = vec4(outgoingLight, clamp(fr + .03 + .16 * lB.g, 0., 1.)); }
        #else
          gl_FragColor = vec4(outgoingLight, 1.);
        #endif`); };
    return M; };
}
