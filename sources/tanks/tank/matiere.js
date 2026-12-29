// Ajoute aux matieres du tank : grain fin vu de pres, eclats de peinture nets, et ombre douce sous la tourelle et entre les roues.
import * as THREE from 'three';
export function matiereTank(m, { peinture, terre, metres, taille, genre, uni }) {
  const e = metres / .55; m.normalScale.y = Math.abs(m.normalScale.y); m.envMapIntensity = 1; m.aoMapIntensity = 1;   // rangement des images : couleur, creux a part, rugosite + metal, pente x + pente y (voir compresse.mjs)
  for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { dPeint: { value: peinture }, dTerre: { value: terre }, uTourelle: uni.tourelle, uFumee: uni.brule });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vTank;').replace('#include <begin_vertex>', `#include <begin_vertex>
      vTank = transformed;
      #ifdef USE_INSTANCING
        vTank = ( instanceMatrix * vec4( transformed, 1. ) ).xyz;
      #endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D dPeint, dTerre; uniform vec4 uTourelle; varying vec3 vTank; vec3 gGrain; vec2 gU, gX, gY; vec3 normaleTank( vec4 t ) { vec2 q = vec2( t.r, t.a ) * 2. - 1.; return vec3( q, sqrt( max( .02, 1. - dot( q, q ) ) ) ); }`)
      .replace('#include <map_fragment>', THREE.ShaderChunk.map_fragment.replace('texture2D( map, vMapUv );', 'textureGrad( map, gU, gX, gY );').replace('#ifdef USE_MAP', `#ifdef USE_MAP
        { gX = dFdx( vMapUv ); gY = dFdy( vMapUv ); vec2 u = vMapUv * ${e.toFixed(3)}; gU = vMapUv + ( vec2( texture2D( dPeint, u * 1.7 ).b, texture2D( dPeint, u * 1.7 + .37 ).b ) - .5 ) * ${(4 / taille).toFixed(5)} * ( 1. - smoothstep( 3., 9., vViewPosition.z ) ); }   // bords brises : cache les carres de la compression`))
      .replace('#include <roughnessmap_fragment>', THREE.ShaderChunk.roughnessmap_fragment.replace('texture2D( roughnessMap, vRoughnessMapUv )', 'textureGrad( roughnessMap, gU, gX, gY )').replace('texelRoughness.g', 'texelRoughness.r'))
      .replace('#include <metalnessmap_fragment>', THREE.ShaderChunk.metalnessmap_fragment.replace('texture2D( metalnessMap, vMetalnessMapUv )', 'textureGrad( metalnessMap, gU, gX, gY )').replace('texelMetalness.b', 'texelMetalness.a') + `
      { vec2 u = vMapUv * ${e.toFixed(3)}; vec3 a = texture2D( dPeint, u ).rgb, b = texture2D( dTerre, u * .8 ).rgb; float loin = 1. - smoothstep( 5., 22., vViewPosition.z );
        float t = smoothstep( .76, .90, roughnessFactor ) * ( 1. - metalnessFactor ), M = metalnessFactor, k = 4. * M * ( 1. - M );
        gGrain = mix( a, b, t ); float g = gGrain.b - .5; diffuseColor.rgb *= 1. + g * loin * mix( .22, .55, t );
        float net = smoothstep( .40, .60, M + ( .5 - a.b ) * .95 * step( .04, M ) ); metalnessFactor = mix( M, net, k * loin );
        vec3 acier = vec3( .34, .325, .30 ); diffuseColor.rgb = mix( diffuseColor.rgb, mix( diffuseColor.rgb * .62, max( acier, diffuseColor.rgb ), net ), k * .85 * loin );
        roughnessFactor = clamp( roughnessFactor + g * loin * mix( .16, .10, t ) - k * net * .12, .04, 1. ); gGrain.xy = ( gGrain.xy - .5 ) * 2. * loin * mix( .30, .85, t ) * smoothstep( .1, .3, roughnessFactor ); }`)
      .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace(/texture2D\( normalMap, vNormalMapUv \)\.xyz \* 2\.0 - 1\.0/g, 'normaleTank( texture2D( normalMap, vNormalMapUv ) )') + '\n normal = normalize( normal + tbn[ 0 ] * gGrain.x + tbn[ 1 ] * gGrain.y );')
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
      { float o = 1.; vec3 p = vTank;
        ${genre === 'caisse' ? `vec2 q = vec2( p.x * uTourelle.x - p.z * uTourelle.y, p.x * uTourelle.y + p.z * uTourelle.x ); vec2 d = abs( q - vec2( 0., -.35 ) ) - vec2( 1.12, 1.85 ); float s = length( max( d, 0. ) ) + min( max( d.x, d.y ), 0. );
          o = mix( 1., mix( .22, 1., smoothstep( -.55, .55, s ) ), smoothstep( 1.0, 1.35, p.y ) * smoothstep( 1.9, 1.5, p.y ) );` : ''}
        ${genre === 'train' ? `o = mix( 1., .16, smoothstep( .45, .98, p.y ) * smoothstep( 3.25, 2.7, abs( p.z ) ) ) * mix( .35, 1., smoothstep( 1.0, 1.72, abs( p.x ) ) );` : ''}
        reflectedLight.indirectDiffuse *= o; reflectedLight.indirectSpecular *= o; }`);
  };
  m.customProgramCacheKey = () => 'tank-' + genre + e.toFixed(2); m.needsUpdate = true; return m;
}
