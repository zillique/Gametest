// Ajoute aux matieres du tank : grain fin vu de pres, eclats de peinture nets, et ombre douce sous la tourelle et entre les roues.
import * as THREE from 'three';
export function matiereTank(m, { peinture, terre, metres, taille, genre, uni }) {
  const e = metres / .55, train = genre === 'train', caisse = genre === 'caisse'; m.normalScale.y = Math.abs(m.normalScale.y); m.envMapIntensity = 1; m.aoMapIntensity = 1;   // rangement des images : couleur, creux a part, rugosite + metal, pente x + pente y (voir compresse.mjs)
  for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { dPeint: { value: peinture }, dTerre: { value: terre }, uTourelle: uni.tourelle, uBase: uni.base, uFumee: uni.brule });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
uniform mat4 uBase; varying vec3 vTank; ${train ? 'attribute vec2 aTache; varying vec4 vLoc;' : ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>
      vTank = ( uBase * vec4( transformed, 1. ) ).xyz; ${train ? 'vLoc = vec4( transformed * aTache.y, aTache.x );' : ''}
      #ifdef USE_INSTANCING
        vTank = ( instanceMatrix * vec4( transformed, 1. ) ).xyz;
      #endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D dPeint, dTerre; uniform vec4 uTourelle; varying vec3 vTank; vec3 gGrain; vec2 gU, gX, gY; vec3 normaleTank( vec4 t ) { vec2 q = vec2( t.r, t.a ) * 2. - 1.; return vec3( q, sqrt( max( .02, 1. - dot( q, q ) ) ) ); }
      ${train ? `varying vec4 vLoc;
      float hTache( vec3 p ) { p = fract( p * .1031 ); p += dot( p, p.zyx + 31.32 ); return fract( ( p.x + p.y ) * p.z ); }
      float bTache( vec3 p ) { vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); vec2 o = vec2( 0., 1. );
        return mix( mix( mix( hTache( i ), hTache( i + o.yxx ), f.x ), mix( hTache( i + o.xyx ), hTache( i + o.yyx ), f.x ), f.y ), mix( mix( hTache( i + o.xxy ), hTache( i + o.yxy ), f.x ), mix( hTache( i + o.xyy ), hTache( i + o.yyy ), f.x ), f.y ), f.z ); }` : ''}
      ${caisse ? `uniform mat4 modelMatrix; uniform mat4 uBase; vec3 gPhare = vec3( 0. ); vec4 gVerre = vec4( 0. );` : ''}`)
      .replace('#include <envmap_physical_pars_fragment>', '#include <envmap_physical_pars_fragment>' + (caisse ? `
      // phare : une vraie coupe argentee calculee derriere la vitre rainuree, pour chaque point de l'ecran
      vec3 fondPhare( vec2 q, vec3 d, mat3 M ) {
        float r = sin( q.x * 34. ); d.xy *= .66; d.x += r * .19 * max( .3, -d.z ); d = normalize( d ); const float D = .85;
        float a = D * dot( d.xy, d.xy ), b = 2. * D * dot( q, d.xy ) - d.z, c = D * ( dot( q, q ) - 1. ), t = - 2. * c / ( b + sqrt( max( b * b - 4. * a * c, 0. ) ) ); vec3 p = vec3( q, 0. ) + d * t, n = normalize( vec3( -2. * D * p.xy, 1. ) ), w = reflect( d, n );
        vec3 o = vec3( 0., 0., -D + .42 ), v = o - vec3( q, 0. ); float amp = smoothstep( .20, .15, length( v - d * dot( v, d ) ) ); vec3 v2 = o - p; float amp2 = smoothstep( .30, .12, length( v2 - w * max( 0., dot( v2, w ) ) ) );
        vec3 c0 = vec3( .30 );
        #if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_CUBE_UV )
          c0 = textureCubeUV( envMap, envMapRotation * normalize( M * w ), .12 ).rgb * envMapIntensity;
        #endif
        float h = length( p.xy ), creux = .55 + .45 * dot( n, normalize( vec3( -.25, .75, .6 ) ) ); // haut de la coupe dans l'ombre du boitier, bas eclaire
        c0 *= .80 * mix( .16, 1., smoothstep( 1.02, .66, h ) ) * mix( .22, 1.15, creux * creux ); c0 *= 1. - .35 * smoothstep( .32, .16, h ); c0 = mix( c0, c0 * vec3( .62, .60, .55 ), amp2 * .7 ); return mix( c0, c0 * vec3( .95, .90, .78 ) + .03, amp ); }` : ''))
      .replace('#include <map_fragment>', THREE.ShaderChunk.map_fragment.replace('texture2D( map, vMapUv );', 'textureGrad( map, gU, gX, gY );').replace('#ifdef USE_MAP', `#ifdef USE_MAP
        { gX = dFdx( vMapUv ); gY = dFdy( vMapUv ); vec2 u = vMapUv * ${e.toFixed(3)}; gU = vMapUv + ( vec2( texture2D( dPeint, u * 1.7 ).b, texture2D( dPeint, u * 1.7 + .37 ).b ) - .5 ) * ${(4 / taille).toFixed(5)} * ( 1. - smoothstep( 3., 9., vViewPosition.z ) ); }   // bords brises : cache les carres de la compression`))
      .replace('#include <roughnessmap_fragment>', THREE.ShaderChunk.roughnessmap_fragment.replace('texture2D( roughnessMap, vRoughnessMapUv )', 'textureGrad( roughnessMap, gU, gX, gY )').replace('texelRoughness.g', 'texelRoughness.r'))
      .replace('#include <metalnessmap_fragment>', THREE.ShaderChunk.metalnessmap_fragment.replace('texture2D( metalnessMap, vMetalnessMapUv )', 'textureGrad( metalnessMap, gU, gX, gY )').replace('texelMetalness.b', 'texelMetalness.a') + `
      ${train ? `{ float s = vLoc.w * 37., k = step( 1., vLoc.w ); vec3 p = vLoc.xyz * 17. + vec3( s, s * 1.7, -s ); float v = bTache( p ) * .60 + bTache( p * 2.7 + 9. ) * .27 + bTache( p * 7.1 ) * .13;
        float rou = k * smoothstep( .44, .58, bTache( p * 1.6 + 40. ) * .6 + bTache( p * 5. ) * .4 ) * .6; diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .058, .034, .022 ), rou ); roughnessFactor = mix( roughnessFactor, .72, rou ); metalnessFactor *= 1. - rou * .8;
        float bo = smoothstep( 0., .09, v - mix( .62, .54, k ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .098, .064, .038 ) * ( .6 + .7 * v ), bo * .9 ); roughnessFactor = mix( roughnessFactor, .92, bo ); metalnessFactor *= 1. - bo; }` : ''}
      ${caisse ? `{ vec2 c = vec2( abs( vTank.x ) - 1.335, vTank.y - 1.325 ); c.x = abs( c.x ) - .075; vec2 q = c / .0612; if ( dot( q, q ) < 1.03 && abs( vTank.z - 2.787 + .006 * length( q ) ) < .0014 ) {
        mat3 M = mat3( modelMatrix ); M[ 0 ] = normalize( M[ 0 ] ); M[ 1 ] = normalize( M[ 1 ] ); M[ 2 ] = normalize( M[ 2 ] ); vec3 d = normalize( inverseTransformDirection( normalize( -vViewPosition ), viewMatrix ) * M );
        vec2 qq = vec2( ( abs( vTank.x ) - 1.335 - sign( abs( vTank.x ) - 1.335 ) * .075 ) * sign( vTank.x ), c.y ) / .0612; gPhare = fondPhare( qq, d, M ); float bord = smoothstep( .90, 1., length( qq ) );
        gVerre = vec4( normalize( vec3( qq * .32 + vec2( cos( qq.x * 34. ) * .05, 0. ), 1. ) ), 1. ); diffuseColor.rgb = mix( vec3( .012 ), vec3( .02 ), bord ); gPhare *= 1. - .75 * bord; roughnessFactor = .16; metalnessFactor = 0.; } }` : ''}
      { vec2 u = vMapUv * ${e.toFixed(3)}; vec3 a = texture2D( dPeint, u ).rgb, b = texture2D( dTerre, u * .8 ).rgb; float loin = 1. - smoothstep( 5., 22., vViewPosition.z );
        float t = smoothstep( .76, .90, roughnessFactor ) * ( 1. - metalnessFactor ), M = metalnessFactor, k = 4. * M * ( 1. - M );
        gGrain = mix( a, b, t ); float g = gGrain.b - .5; diffuseColor.rgb *= 1. + g * loin * mix( .22, .55, t );
        float net = smoothstep( .40, .60, M + ( .5 - a.b ) * .95 * step( .04, M ) ); metalnessFactor = mix( M, net, k * loin );
        vec3 acier = vec3( .34, .325, .30 ); diffuseColor.rgb = mix( diffuseColor.rgb, mix( diffuseColor.rgb * .62, max( acier, diffuseColor.rgb ), net ), k * .85 * loin );
        roughnessFactor = clamp( roughnessFactor + g * loin * mix( .16, .10, t ) - k * net * .12, .04, 1. ); gGrain.xy = ( gGrain.xy - .5 ) * 2. * loin * mix( .30, .85, t ) * smoothstep( .1, .3, roughnessFactor ); }`)
      .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace(/texture2D\( normalMap, vNormalMapUv \)\.xyz \* 2\.0 - 1\.0/g, 'normaleTank( texture2D( normalMap, vNormalMapUv ) )') + '\n normal = normalize( normal + tbn[ 0 ] * gGrain.x + tbn[ 1 ] * gGrain.y );' + (caisse ? '\n if ( gVerre.w > .5 ) normal = normalize( mat3( viewMatrix ) * mat3( modelMatrix ) * gVerre.xyz );' : ''))
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>' + (caisse ? '\n totalEmissiveRadiance += gPhare;' : ''))
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
      { float o = 1.; vec3 p = vTank;
        ${genre === 'caisse' ? `vec2 q = vec2( p.x * uTourelle.x - p.z * uTourelle.y, p.x * uTourelle.y + p.z * uTourelle.x ); vec2 d = abs( q - vec2( 0., -.35 ) ) - vec2( 1.12, 1.85 ); float s = length( max( d, 0. ) ) + min( max( d.x, d.y ), 0. );
          o = mix( 1., mix( .22, 1., smoothstep( -.55, .55, s ) ), smoothstep( 1.0, 1.35, p.y ) * smoothstep( 1.9, 1.5, p.y ) );` : ''}
        ${genre === 'train' ? `o = mix( 1., .16, smoothstep( .45, .98, p.y ) * smoothstep( 3.25, 2.7, abs( p.z ) ) ) * mix( .35, 1., smoothstep( 1.0, 1.72, abs( p.x ) ) );` : ''}
        reflectedLight.indirectDiffuse *= o; reflectedLight.indirectSpecular *= o; }`);
  };
  m.customProgramCacheKey = () => 'tank-' + genre + e.toFixed(2); m.needsUpdate = true; return m;
}
