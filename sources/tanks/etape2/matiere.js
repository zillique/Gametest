// Matieres de la ville : teinte par sommet x photo grise, relief, salissure, et lumiere calculee d'avance.
// Le soleil reste calcule en direct (relief et eclats), mais sa part d'ombre vient de la carte ; un objet mobile y ajoute la sienne sans jamais assombrir une ombre.
import * as THREE from 'three';
// nom : [matiere photographiee, rugosite, metal, options]
// Reglages de lumiere communs a toute la ville : ne pas les changer immeuble par immeuble.
export const LUMIERE = { ombre: 1.15, exposition: 1.12, ciel: .8, halo: [.16, .5, 1.15], couleur: 1.06, contraste: .3, bord: .22 };
export const FAMILLES = { enduit: ['enduit', 1, 0, { enduit: 1 }], bois: ['bois', 1.05, 0], boispeint: ['boispeint', .95, 0], tuiles: ['tuiles', 1, 0, { mousse: 1 }], terre: ['enduit', 1, 0, { mousse: 1 }], pierre: ['pierre', 1.05, 0, { mousse: 1 }], brique: ['brique', 1.1, 0], paves: ['paves', 1, 0, { eau: 1, paves: 1 }], dalles: ['dalles', 1, 0, { eau: 1 }], fer: [null, .55, .5, { rouille: 1 }], fonte: [null, .6, .5, { rouille: 1 }], zinc: [null, .42, .75], laiton: [null, .3, 1], toile: [null, .92, 0, { deux: 1 }], divers: ['divers', .8, 0, { decoupe: 1, deux: 1 }], enseigne: ['divers', .55, 0], lampe: ['divers', 1, 0, { eclat: 3.0 }], rideau_allume: ['divers', 1, 0, { eclat: .8 }], piece: [null, 1, 0, { piece: 1 }], verre: [null, .04, 0, { vitre: 1 }] };
const OUTILS = `
float h3(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float bruit(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
// reflet net des alentours : deux photos rondes (rue, place), corrigees pour que chaque chose se reflete a sa place
vec3 dansBoite(vec3 p, vec3 d, vec3 a, vec3 b, vec3 c) { vec3 t = max((a - p) / d, (b - p) / d); return p + d * max(min(min(t.x, t.y), t.z), 0.) - c; }
vec3 alentours(vec3 p, vec3 d, float versPlace, float flou) { d += vec3(1e-5); vec3 r = textureLod(tRue, dansBoite(p, d, vec3(-5.2, -.05, -14.), vec3(5.3, 16., 46.), vec3(0., 3.2, 18.)) * vec3(-1., 1., 1.), flou).rgb; if (versPlace < .01) return r; return mix(r, textureLod(tPlace, dansBoite(p, d, vec3(-10.5, -.05, -10.5), vec3(13., 16., 15.7), vec3(4.5, 3., 9.)) * vec3(-1., 1., 1.), flou).rgb, versPlace); }
`;
export function fabrique({ photos, infos, lots, reflets, partage }) {
  const cache = {};
  return function matiere(nom, lot) {
    const cle = nom + '|' + lot; if (cache[cle]) return cache[cle]; const [ph, rug, met, o = {}] = FAMILLES[nom], L = lots[lot], M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: rug, metalness: met, side: o.deux ? THREE.DoubleSide : THREE.FrontSide, envMap: reflets, envMapIntensity: 1 });
    M.name = nom; M.lightMap = L.a; M.lightMapIntensity = L.max * LUMIERE.ombre; if (ph) M.map = photos[ph + '_c']; if (ph && photos[ph + '_n']) { M.normalMap = photos[ph + '_n']; M.normalScale.set(1, -1); }
    if (o.decoupe) M.alphaTest = .45; if (o.vitre) { M.transparent = true; M.depthWrite = false; M.blending = THREE.CustomBlending; M.blendSrc = THREE.OneFactor; M.blendDst = THREE.OneMinusSrcAlphaFactor; M.color.set(0x05080a); }
    const D = { GAIN: (ph && infos[ph]?.gain || 1).toFixed(4), ...(o.mousse && { MOUSSE: 1 }), ...(o.eau && { EAU: 1 }), ...(o.enduit && { ENDUIT: 1 }), ...(o.paves && { PAVES: 1 }), ...(o.rouille && { ROUILLE: 1 }), ...(o.piece && { PIECE: 1 }), ...(o.eclat && { ECLAT: o.eclat.toFixed(3) }), ...(o.vitre && { VITRE: 1 }), ...(o.decoupe && { FEUILLE: 1 }) }; M.defines = { ...M.defines, ...D };
    M.onBeforeCompile = s => { s.uniforms.tB = { value: L.b }; Object.assign(s.uniforms, partage);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMonde; varying vec3 vNm; varying vec2 vU0;').replace('#include <fog_vertex>', '#include <fog_vertex>\nvMonde = (modelMatrix * vec4(transformed, 1.)).xyz; vNm = normalize(mat3(modelMatrix) * objectNormal); vU0 = uv;');
      let f = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tB; uniform float uPrecalcule, uArgile; uniform samplerCube tRue, tPlace; varying vec3 vMonde; varying vec3 vNm; varying vec2 vU0; vec3 lB; vec3 tN; float gMouille, gFlaque, gRouille;' + OUTILS)
        .replace('#include <map_fragment>', `lB = texture2D(tB, vLightMapUv).rgb; tN = vec3(.5, .5, 1.); gMouille = 0.; gFlaque = 0.; gRouille = 0.;
        #ifdef USE_NORMALMAP
          tN = texture2D(normalMap, vNormalMapUv).rgb;
        #endif
        float grain = .5;
        #ifdef USE_MAP
          vec4 tC = texture2D(map, vMapUv);
          #ifdef ENDUIT   // deux prises de la meme photo, tournees et melangees : aucune tache ne revient
            tC = mix(tC, texture2D(map, vMapUv.yx * vec2(.83, -.83) + .37), smoothstep(.35, .65, bruit(vMonde * 1.7 + 3.)));
          #endif
          grain = dot(tC.rgb, vec3(.333)) * GAIN; diffuseColor *= vec4(tC.rgb * GAIN, tC.a);
        #endif`)
        .replace('#include <color_fragment>', `#include <color_fragment>
        { float g = clamp(1.35 - .55 * grain, .5, 1.3);
        #if !defined(FEUILLE) && !defined(ECLAT) && !defined(VITRE)
          float sal = clamp(lB.g * 1.25 * g, 0., .92); float lu = dot(diffuseColor.rgb, vec3(.3, .59, .11));
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, vec3(lu), .25) * vec3(.34, .29, .24), sal);
        #endif
        #ifdef ENDUIT
          float ec = smoothstep(.42, .5, lB.b + (bruit(vMonde * 11.) - .5) * .34 + (bruit(vMonde * 34.) - .5) * .22), eb = smoothstep(.3, .42, lB.b + (bruit(vMonde * 11.) - .5) * .34 + (bruit(vMonde * 34.) - .5) * .22) - ec;
          if (vMonde.y > 3.25) { diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.40, .30, .185) * (.7 + .6 * bruit(vMonde * 60.)), ec * .85); diffuseColor.rgb *= 1. - eb * .28; }
          diffuseColor.rgb *= .86 + .28 * bruit(vMonde * vec3(1.3, .9, 1.3) + 5.);
        #endif
        #ifdef PAVES
          { vec2 q = vMapUv, c = floor(q); float a = tC.a, f = a < .83 ? fract((a - .3) * 2. + h3(vec3(c, 3.))) : (a - .86) / .14, g2 = fract(f * 7.3 + .2); vec3 P0 = vec3(.185, .108, .054), P1 = vec3(.098, .064, .042), P2 = vec3(.098, .101, .106), P3 = vec3(.168, .096, .072), P4 = vec3(.215, .142, .072), P5 = vec3(.080, .070, .062); float t = f * 6.; vec3 T = t < 1. ? P0 : t < 2. ? P1 : t < 3. ? P2 : t < 4. ? P3 : t < 5. ? P4 : P5; T *= .75 + .5 * g2;
            float loin = smoothstep(.02, .09, length(fwidth(q))); T = mix(T, vec3(.140, .097, .068), loin * .75); float creux = smoothstep(.62, .2, grain); diffuseColor.rgb = tC.rgb * GAIN * T * (vColor.rgb / vec3(.254, .168, .117)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.022, .019, .013), creux * .75); }
        #endif
        #ifdef ROUILLE
          gRouille = smoothstep(.38, .68, bruit(vMonde * 14.) * .4 + bruit(vMonde * 55.) * .35 + bruit(vMonde * 170.) * .3) * .85; diffuseColor.rgb = mix(diffuseColor.rgb * (.7 + .6 * bruit(vMonde * 50.)), vec3(.19, .075, .028) * (.7 + 1.1 * bruit(vMonde * 120.)), gRouille);
        #endif
        #ifdef MOUSSE
          float mo = smoothstep(.25, .75, lB.b * (1.55 - .75 * grain)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .125, .035) * (.55 + .7 * grain), mo * .8);
        #endif
        #ifdef EAU
          gFlaque = smoothstep(.60, .69, lB.b - (grain - 1.) * .07) * step(.6, normalize(vNm).y); gMouille = max(gFlaque, smoothstep(.12, .6, lB.b + (.9 - grain) * .22)); diffuseColor.rgb *= mix(1., .55, gMouille); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.030, .024, .018), gFlaque * .6);
        #endif
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.5), uArgile); }`)
        .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness;
        #ifdef USE_NORMALMAP
          roughnessFactor *= tN.b;
        #endif
        #ifdef EAU
          roughnessFactor = mix(roughnessFactor, .3, gMouille * .85); roughnessFactor = mix(roughnessFactor, .06, gFlaque);
        #endif
        #ifdef ROUILLE
          roughnessFactor = mix(roughnessFactor, .95, gRouille);
        #endif
        #ifdef MOUSSE
          roughnessFactor *= 1. - .35 * smoothstep(1., .0, vMonde.y) * step(.0, vMonde.y);
        #endif
        roughnessFactor = clamp(roughnessFactor, .03, 1.);`)
        .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = vec3(tN.rg * 2. - 1., 0.); mapN.z = sqrt(max(.05, 1. - dot(mapN.xy, mapN.xy))); mapN.xy *= mix(1.25, .0, gFlaque);'))
        .replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', `getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= mix(1., smoothstep(.02, .98, lB.r), uPrecalcule);
        #ifdef FEUILLE
          directLight.color *= .8;
        #endif`))
        .replace('#include <lights_fragment_maps>', `{ vec3 lm = texture2D(lightMap, vLightMapUv).rgb; lm = lm * lm * lightMapIntensity; vec3 ng = normalize(vNm) * faceDirection, nb = inverseTransformDirection(normal, viewMatrix), od = normalize(ng + vec3(0., .75, 0.));
          float rel = pow((.52 + .48 * dot(nb, od)) / (.52 + .48 * dot(ng, od)), 2.); irradiance += lm * clamp(rel, .25, 1.9);
          float jour = clamp(dot(lm, vec3(.3, .59, .11)) * .62, .04, 1.); radiance += getIBLRadiance(geometryViewDir, normal, material.roughness) * jour; iblIrradiance += lm; }`)
        .replace('#include <opaque_fragment>', `
        #ifdef ECLAT
          outgoingLight = diffuseColor.rgb * ECLAT * (.62 + .38 * normalize(vNm).y * .5 + .19);
        #endif
        #ifdef PIECE   // une piece de 3 m de profondeur derriere la fenetre, sans aucun triangle de plus
          { vec3 V = normalize(vMonde - cameraPosition), n = normalize(vNm), d = vec3(dot(V, normalize(cross(vec3(0., 1., 0.), n))), V.y, -dot(V, n)) + 1e-5, o = vec3(vU0, 0.); float hz = vColor.g; vec3 a = vec3(-1.5 - hz * .4, -.85, 0.), b = vec3(1.3 + hz * .5, 1.72, 2.4 + hz), t3 = max((a - o) / d, (b - o) / d); float t = min(min(t3.x, t3.y), t3.z); vec3 h = o + d * t, mu = mix(vec3(.46, .36, .24), vec3(.30, .36, .33), step(.5, vColor.b)), c;
            if (t == t3.z) { vec2 q = h.xy - vec2(hz - .6, .55); c = mu; if (abs(q.x) < .36 && abs(q.y) < .27) c = abs(q.x) < .31 && abs(q.y) < .22 ? mix(vec3(.12, .17, .2), vec3(.42, .33, .17), smoothstep(-.1, .1, q.y + .06 * sin(q.x * 9.))) : vec3(.12, .06, .03); if (abs(h.x - 1.2 + hz * 2.2) < .42 && h.y < .95) c = vec3(.13, .065, .03) * (abs(h.x - 1.2 + hz * 2.2) < .015 ? .3 : 1.); }
            else if (t == t3.y) c = d.y > 0. ? vec3(.62, .57, .48) : vec3(.20, .11, .055) * (.8 + .2 * step(.08, fract(h.x * 5.))); else c = mu * .85;
            vec3 lj = texture2D(lightMap, vLightMapUv).rgb; lj *= lj * lightMapIntensity; float j = .38 / (1. + 1.1 * h.z * h.z); vec3 L = lj * j; L += vColor.r * vec3(1.9, 1.05, .48) / (.55 + dot(h - vec3(0., 1.3, 1.3), h - vec3(0., 1.3, 1.3))); outgoingLight = c * (L + .012); }
        #endif
        #ifdef EAU
          if (gFlaque > .01) { vec3 V = normalize(vMonde - cameraPosition), n = normalize(vec3((bruit(vMonde * 7.) - .5) * .012, 1., (bruit(vMonde * 7. + 9.) - .5) * .012)); float F = .02 + .98 * pow(1. - clamp(-dot(V, n), 0., 1.), 5.); outgoingLight = mix(outgoingLight, reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + alentours(vMonde, reflect(V, n), smoothstep(16., 12., vMonde.z), 0.) * F + reflectedLight.directSpecular * .3, gFlaque); }
        #endif
        #ifdef VITRE
          { vec3 V = normalize(vMonde - cameraPosition), n = normalize(normalize(vNm) + (vec3(bruit(vMonde * 2.3), bruit(vMonde * 2.3 + 7.), bruit(vMonde * 2.3 + 13.)) - .5) * .035); float fr = .09 + .91 * pow(1. - clamp(-dot(V, n), 0., 1.), 5.); outgoingLight = alentours(vMonde, reflect(V, n), smoothstep(-.4, -.6, n.z), .5) * fr + reflectedLight.directSpecular + vec3(.05, .048, .045) * lB.g * .6; gl_FragColor = vec4(outgoingLight, clamp(fr + .03 + .16 * lB.g, 0., 1.)); }
        #else
          gl_FragColor = vec4(outgoingLight, 1.);
        #endif`);
      s.fragmentShader = f; }; M.customProgramCacheKey = () => JSON.stringify(D) + (ph || '') + !!M.normalMap; return cache[cle] = M; };
}
