// Matieres de la ville : teinte par sommet x photo grise, relief, salissure, et lumiere calculee d'avance.
// Le soleil reste calcule en direct (relief et eclats), mais sa part d'ombre vient de la carte ; un objet mobile y ajoute la sienne sans jamais assombrir une ombre.
import * as THREE from 'three';
// nom : [matiere photographiee, rugosite, metal, options]
export const FAMILLES = { enduit: ['enduit', 1, 0], bois: ['bois', 1.05, 0], boispeint: ['boispeint', .95, 0], tuiles: ['tuiles', 1, 0, { mousse: 1 }], terre: ['enduit', 1, 0, { mousse: 1 }], pierre: ['pierre', 1.05, 0, { mousse: 1 }], brique: ['brique', 1.1, 0], paves: ['paves', 1, 0, { eau: 1 }], dalles: ['dalles', 1, 0, { eau: 1 }], fer: [null, .5, .6], fonte: [null, .6, .5], zinc: [null, .42, .75], laiton: [null, .3, 1], toile: [null, .92, 0, { deux: 1 }], divers: ['divers', .85, 0, { decoupe: 1, deux: 1 }], enseigne: ['divers', .55, 0], interieur: ['divers', 1, 0, { eclat: 1.0 }], rideau_allume: ['divers', 1, 0, { eclat: 1.15 }], verre: [null, .04, 0, { vitre: 1 }] };
export function fabrique({ photos, infos, lots, reflets, partage }) {
  const cache = {};
  return function matiere(nom, lot) {
    const cle = nom + '|' + lot; if (cache[cle]) return cache[cle]; const [ph, rug, met, o = {}] = FAMILLES[nom], L = lots[lot], M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: rug, metalness: met, side: o.deux ? THREE.DoubleSide : THREE.FrontSide, envMap: reflets, envMapIntensity: 1 });
    M.name = nom; M.lightMap = L.a; M.lightMapIntensity = L.max * 1.55; if (ph) M.map = photos[ph + '_c']; if (ph && photos[ph + '_n']) { M.normalMap = photos[ph + '_n']; M.normalScale.set(1, -1); }
    if (o.decoupe) M.alphaTest = .45; if (o.vitre) { M.transparent = true; M.depthWrite = false; M.blending = THREE.CustomBlending; M.blendSrc = THREE.OneFactor; M.blendDst = THREE.OneMinusSrcAlphaFactor; M.color.set(0x05080a); }
    const D = { GAIN: (ph && infos[ph]?.gain || 1).toFixed(4), ...(o.mousse && { MOUSSE: 1 }), ...(o.eau && { EAU: 1 }), ...(o.eclat && { ECLAT: o.eclat.toFixed(3) }), ...(o.vitre && { VITRE: 1 }), ...(o.decoupe && { FEUILLE: 1 }) }; M.defines = { ...M.defines, ...D };
    M.onBeforeCompile = s => { s.uniforms.tB = { value: L.b }; Object.assign(s.uniforms, partage);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMonde; varying vec3 vNm;').replace('#include <fog_vertex>', '#include <fog_vertex>\nvMonde = (modelMatrix * vec4(transformed, 1.)).xyz; vNm = normalize(mat3(modelMatrix) * objectNormal);');
      let f = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tB; uniform float uPrecalcule, uArgile; varying vec3 vMonde; varying vec3 vNm; vec3 lB; vec3 tN; float gMouille;')
        .replace('#include <map_fragment>', `lB = texture2D(tB, vLightMapUv).rgb; tN = vec3(.5, .5, 1.); gMouille = 0.;
        #ifdef USE_NORMALMAP
          tN = texture2D(normalMap, vNormalMapUv).rgb;
        #endif
        float grain = .5;
        #ifdef USE_MAP
          vec4 tC = texture2D(map, vMapUv); grain = dot(tC.rgb, vec3(.333)) * GAIN; diffuseColor *= vec4(tC.rgb * GAIN, tC.a);
        #endif`)
        .replace('#include <color_fragment>', `#include <color_fragment>
        { float g = clamp(1.35 - .55 * grain, .5, 1.3);
        #if !defined(FEUILLE) && !defined(ECLAT) && !defined(VITRE)
          float sal = clamp(lB.g * 1.25 * g, 0., .92); float lu = dot(diffuseColor.rgb, vec3(.3, .59, .11));
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, vec3(lu), .25) * vec3(.34, .29, .24), sal);
        #endif
        #ifdef MOUSSE
          float mo = smoothstep(.25, .75, lB.b * (1.55 - .75 * grain)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .125, .035) * (.55 + .7 * grain), mo * .8);
        #endif
        #ifdef EAU
          gMouille = smoothstep(.15, .8, lB.b + (.5 - grain * .5) * .5); diffuseColor.rgb *= mix(1., .5, gMouille);
        #endif
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.5), uArgile); }`)
        .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness;
        #ifdef USE_NORMALMAP
          roughnessFactor *= tN.b;
        #endif
        #ifdef EAU
          roughnessFactor = mix(roughnessFactor, .13, gMouille);
        #endif
        roughnessFactor = clamp(roughnessFactor, .03, 1.);`)
        .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = vec3(tN.rg * 2. - 1., 0.); mapN.z = sqrt(max(.05, 1. - dot(mapN.xy, mapN.xy))); mapN.xy *= mix(1., .35, gMouille);'))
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
        #ifdef VITRE
          float fr = .13 + .87 * pow(1. - clamp(dot(normalize(vViewPosition), normal), 0., 1.), 4.); outgoingLight = getIBLRadiance(normalize(vViewPosition), normal, .05) * fr * 1.5 + reflectedLight.directSpecular; outgoingLight += vec3(.05, .045, .038) * lB.g; gl_FragColor = vec4(outgoingLight, clamp(fr + .06 + .25 * lB.g, 0., 1.));
        #else
          gl_FragColor = vec4(outgoingLight, 1.);
        #endif`);
      s.fragmentShader = f; }; M.customProgramCacheKey = () => JSON.stringify(D) + (ph || '') + !!M.normalMap; return cache[cle] = M; };
}
