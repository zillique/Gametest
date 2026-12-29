// Ajoute aux matieres du tank : grain fin vu de pres, eclats de peinture nets, et ombre douce sous la tourelle et entre les roues.
import * as THREE from 'three';
// ---- peinture de l'ennemi : seule la peinture kaki change ; boue, metal, caoutchouc et usure restent. Sable, larges taches brunes, bandes rouges, numero 84.
const ENNEMI = genre => `if ( uPeint.x > .5 ) { vec3 c = diffuseColor.rgb, m = texture2D( map, vMapUv + ( vec2( bTache( vLoc.xyz * 90. ), bTache( vLoc.xyz * 90. + 9. ) ) - .5 ) * .0045 * ( 1. - smoothstep( 3., 7., vViewPosition.z ) ), 2.4 ).rgb; float s = max( m.r, max( m.g, m.b ) ) + 1e-4, vr = m.g / ( m.r + 1e-4 ) + ( bTache( vLoc.xyz * 70. ) - .5 ) * .10, bl = m.b / s, pe = smoothstep( .72, .84, vr ) * ( 1. - smoothstep( .62, .74, bl ) ) * ( 1. - metalnessFactor ) * smoothstep( .012, .03, s ), Z = 0.;
        float l = clamp( dot( c, vec3( .3, .6, .1 ) ) / .116, .35, 1.6 ); vec3 rouge = vec3( .36, .028, .016 ), craie = vec3( .62, .59, .51 ); float r = 0., w = 0., ax = abs( vTank.x );
        ${genre === 'train' ? '' : `float blanc = smoothstep( .22, .34, s ) * smoothstep( .58, .70, bl ) * ( 1. - metalnessFactor ) * step( .5, roughnessFactor ); pe = max( pe, blanc ); l = mix( l, 1.05, blanc );`}
        ${genre === 'tourelle' ? `r = max( step( abs( vTank.z - 4.62 ), .17 ), step( abs( vTank.z + .98 ), .15 ) * step( vTank.z, 0. ) ); { vec2 u = vec2( - sign( vTank.x ) * ( vTank.z + .262 ), vTank.y - .54 ) / .115; w = marque( u ) * step( .9, ax ); Z = zone( u ) * step( .9, ax ); }` : ''}
        ${genre === 'caisse' ? `{ vec2 u = vec2( - sign( vTank.x ) * ( vTank.z + ( vTank.x > 0. ? 2.18 : 1.05 ) ), vTank.y - 1.0 ) / .19; w = marque( u ) * step( 1.7, ax ); Z = zone( u ) * step( 1.7, ax ); r = step( abs( vTank.z - 2.72 ), .13 ) * step( 1.70, ax ) * step( vTank.y, 1.3 ); Z = max( Z, step( length( vTank - vec3( -.80, 1.02, 3.02 ) ), .30 ) ); Z = max( Z, step( length( vTank - vec3( 0., 1.22, -3.24 ) ), .30 ) ); }` : ''}
        { float z = Z * smoothstep( .30, .38, bl ); pe = max( pe, z ); l = mix( l, 1.05, Z * smoothstep( .34, .48, bl ) ); }   // l'ancien numero 27 disparait
        vec3 q = vLoc.xyz * vec3( 1., 1.15, .72 ) + 11.; q += ( vec3( bTache( q * 2.1 ), bTache( q * 2.1 + 5. ), bTache( q * 2.1 + 9. ) ) - .5 ) * .55; float n = bTache( q * 1.25 ) * .72 + bTache( q * 2.9 ) * .28, b = smoothstep( .535, .56, n + ( bTache( vLoc.xyz * 55. ) - .5 ) * .012 );
        vec3 p = mix( vec3( .43, .315, .175 ), vec3( .098, .054, .034 ), ${genre === 'train' ? '0.' : 'b'} ); float use = smoothstep( .30, .44, fTache( vLoc.xyz * 17. ) ); p = mix( p, rouge, r * mix( .75, 1., use ) ); p = mix( p, craie, w * mix( .55, .95, use ) ); diffuseColor.rgb = mix( c, p * l, pe * .96 ); }
      `;
// numero 84 au pochoir, trace par le calcul : net a toute distance. u : -1..1 de haut
const MARQUE = `float barre( vec2 p, vec2 c, vec2 d ) { vec2 q = abs( p - c ) - d; return max( q.x, q.y ); }
      float zone( vec2 u ) { return step( abs( u.x ), 2.3 ) * step( abs( u.y ), 1.6 ); }
      float marque( vec2 u ) { vec2 a = u + vec2( .72, 0. ), b = u - vec2( .72, 0. ); float d = max( barre( a, vec2( 0. ), vec2( .54, 1. ) ), - min( barre( a, vec2( 0., .47 ), vec2( .24, .25 ) ), barre( a, vec2( 0., -.47 ), vec2( .24, .25 ) ) ) ); vec2 k = abs( a ); d = max( d, ( k.x + k.y - 1.40 ) * .7 );
        float q = min( barre( b, vec2( .22, 0. ), vec2( .15, 1. ) ), barre( b, vec2( .02, -.30 ), vec2( .60, .15 ) ) ), t = abs( dot( b - vec2( -.17, .34 ), normalize( vec2( -1.2, .72 ) ) ) ) - .15; q = min( q, max( t, max( abs( b.y - .34 ) - .66, b.x - .30 ) ) ); d = min( d, q ); float f = fwidth( u.y ) + .02; return 1. - smoothstep( -f, f, d ); }`;
// ---- impacts : trou, levre de metal fondu, peinture arrachee, suie en etoile. uImp : place et rayon ; uImpN : sens de la tole et avancement
const IMPACTS = `for ( int i = 0; i < 6; i ++ ) { float R = uImp[ i ].w; if ( R <= 0. ) continue; vec3 d = vTank - uImp[ i ].xyz, N = uImpN[ i ].xyz; float h = dot( d, N ), av = uImpN[ i ].w; if ( abs( h ) > R * 2.2 ) continue; vec3 t = d - N * h; float r = length( t ) / R; if ( r > 5. ) continue;
        vec3 dir = t / ( r * R + 1e-5 ); float br = fTache( d * 34. + float( i ) * 7. ) - .5, ray = bTache( dir * 9. + float( i ) * 5. ) - .5, r2 = r * ( 1. + br * .55 + ray * .30 ); av *= 1. - smoothstep( R, R * 2.2, abs( h ) );
        float suie = av * ( 1. - smoothstep( .9, 4.4 + ray * 3.2, r ) ) * ( .86 + .5 * br ), nu = av * ( 1. - smoothstep( .98, 1.04, r2 ) ), trou = av * ( 1. - smoothstep( .27, .31, r * ( 1. + br * .35 ) ) ), levre = av * smoothstep( .27, .33, r2 ) * ( 1. - smoothstep( .46, .60, r2 ) ), appret = av * smoothstep( .98, 1.02, r2 ) * ( 1. - smoothstep( 1.16, 1.22, r2 ) );
        diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .16, .055, .028 ), appret * .85 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .30, .28, .26 ) * ( .6 + .9 * fTache( vec3( dir * 26. ) + d * 8. ) ), nu ); metalnessFactor = mix( metalnessFactor, .92, nu ); roughnessFactor = mix( roughnessFactor, .46 + br * .3, nu );
        diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .34, .24, .17 ), levre * .7 ); roughnessFactor = mix( roughnessFactor, .34, levre * .6 ); float sf = clamp( suie * mix( 1., .62, nu ), 0., .93 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .011, .010, .010 ), sf ); roughnessFactor = mix( roughnessFactor, .92, sf ); metalnessFactor *= 1. - sf * .8;
        diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .002 ), trou ); metalnessFactor *= 1. - trou; roughnessFactor = mix( roughnessFactor, 1., trou ); gTrou = max( gTrou, trou ); gNoir = max( gNoir, suie * .9 );
        float pente = - smoothstep( .24, .34, r2 ) * ( 1. - smoothstep( .36, .44, r2 ) ) * 1.6 + smoothstep( .42, .50, r2 ) * ( 1. - smoothstep( .56, .78, r2 ) ) * 1.1 - smoothstep( .9, 1., r2 ) * ( 1. - smoothstep( 1., 1.1, r2 ) ) * .5; vec3 vd = ( viewMatrix * vec4( mat3( modelMatrix ) * dir, 0. ) ).xyz; gCreux += vd * pente * av * 1.1 + vd * ray * nu * .5; }
      `;
// ---- tole brulee : peinture cloquee, puis acier oxyde orange, brun et bleu-gris, cendre claire sur le dessus, suie autour des ouvertures
const BRULE = genre => `if ( uBrule > 0. ) { vec3 P = vLoc.xyz + vLoc.w * 13.7; vec3 nW = inverseTransformDirection( normalize( vNormal ) * ( gl_FrontFacing ? 1. : -1. ), viewMatrix ); float a = fTache( P * 1.55 ), b = fTache( P * 5.3 + 21. ), c = fTache( P * 21. + 5. ), f = fTache( P * 74. );
        ${genre === 'caisse' ? 'float ch = .60 + .38 * smoothstep( .75, 1.45, vTank.y ) - .34 * smoothstep( 1.7, 3.3, vTank.z ) + .10 * smoothstep( -1., -3., vTank.z );' : genre === 'tourelle' ? 'float ch = .92 - .42 * smoothstep( 1.9, 4.6, vTank.z );' : 'float ch = .66;'}
        float av = uBrule * 1.25 + ( ch - .72 ) * 1.5 * smoothstep( 0., .5, uBrule ) - .62, x = av + ( a - .5 ) * .95 + ( b - .5 ) * .42 + ( c - .5 ) * .16; float roussi = smoothstep( -.34, .02, x ), nu = smoothstep( .10, .16, x + ( f - .5 ) * .07 ), cloque = roussi * ( 1. - nu );
        float lum = clamp( dot( diffuseColor.rgb, vec3( .3, .6, .1 ) ) / .115, .42, 1.35 ); vec3 col = diffuseColor.rgb; col = mix( col, col * vec3( .30, .22, .16 ), roussi * .9 );
        vec3 rouille = mix( vec3( .150, .068, .036 ), vec3( .205, .118, .074 ), smoothstep( .36, .70, c ) ), brun = mix( vec3( .085, .050, .036 ), vec3( .13, .088, .068 ), c ), gris = mix( vec3( .060, .056, .058 ), vec3( .13, .118, .110 ), b ); float k = fTache( P * 1.25 + 40. ), m2 = fTache( P * 9. + 60. );
        vec3 ac = mix( brun, rouille, smoothstep( .40, .68, k * .78 + m2 * .22 ) ); ac = mix( ac, gris, smoothstep( .53, .66, fTache( P * 2.1 + 80. ) * .72 + c * .28 ) * .85 ); ac *= mix( 1., lum, .62 ) * ( .54 + .40 * f ); col = mix( col, ac, nu ); col = mix( col, vec3( .030, .024, .021 ), smoothstep( .055, .10, x ) * ( 1. - smoothstep( .10, .17, x ) ) * .8 );
        float cendre = smoothstep( .35, .85, nW.y ) * smoothstep( .56, .74, b * .35 + a * .45 + c * .2 ) * smoothstep( .5, .9, uBrule ); col = mix( col, vec3( .30, .275, .25 ) * ( .55 + .7 * f ), cendre * .62 );
        float su = smoothstep( .42, .62, fTache( P * vec3( 1.5, .7, 1.5 ) + 30. ) + .08 * ( 1. - nW.y ) ) * .85;
        ${genre === 'caisse' ? 'float an = length( vTank.xz ); su = max( su, ( 1. - smoothstep( 1.05, 2.1 + 1.2 * ( a - .3 ), an ) ) * smoothstep( 1.1, 1.35, vTank.y ) ); su = max( su, smoothstep( .9, .2, length( vec2( ( abs( vTank.x ) - .62 ) * .9, ( vTank.z + 2.35 ) ) ) + ( a - .5 ) * .7 ) * step( 1.2, vTank.y ) );' : genre === 'tourelle' ? 'su = max( su, smoothstep( .55, .10, vTank.y + ( a - .5 ) * .6 ) * step( vTank.z, 1.9 ) );' : 'su *= .8;'}
        su *= smoothstep( .05, .55, uBrule ) * ( 1. - cendre * .7 ); col = mix( col, vec3( .012, .0108, .010 ) * ( .7 + .8 * f ), clamp( su, 0., .95 ) );
        ${genre === 'train' ? '' : 'col = mix( col, vec3( .012, .011, .010 ), clamp( gNoir, 0., .9 ) * smoothstep( .1, .5, uBrule ) ); col = mix( col, vec3( .001 ), gTrou );'} gSuie = max( roussi * .6, max( nu, su ) ); diffuseColor.rgb = col; metalnessFactor *= 1. - gSuie * .88; roughnessFactor = mix( roughnessFactor, .84 + .14 * f, gSuie );
        float e = max( fwidth( x ), .02 ), re = nu * ( 1. - smoothstep( .16, .34, x ) ); { vec3 g = vec3( fTache( P * 21. + vec3( 5.5, 5., 5. ) ), fTache( P * 21. + vec3( 5., 5.5, 5. ) ), fTache( P * 21. + vec3( 5., 5., 5.5 ) ) ) - c; gCreux -= ( viewMatrix * vec4( mat3( modelMatrix ) * g, 0. ) ).xyz * ( cloque * 1.1 + nu * .32 ) * ( 1. - smoothstep( 6., 20., vViewPosition.z ) ); }
        float br = uBraise * smoothstep( .60, .74, fTache( P * 7. + vec3( 0., - uTemps * .05, 0. ) ) + ( ch - .8 ) * .2 ) * ( ${genre === 'train' ? '.12' : 'gl_FrontFacing || uTrou < .5 ? .07 : 1.'} ); gBraise += vec3( 1.6, .30, .035 ) * br * br * ( .7 + .3 * sin( uTemps * 3. + a * 40. ) ); }
      ${genre === 'train' ? '' : 'if ( uTrou > .5 && ( ! gl_FrontFacing ' + (genre === 'caisse' ? '|| ( abs( vTank.x ) < 1.1 && abs( vTank.z ) < 1.9 && vTank.y > .5 && vTank.y < 1.34 && inverseTransformDirection( normalize( vNormal ), viewMatrix ).y > .6 )' : '') + ' ) ) { float s = fTache( vLoc.xyz * 6. ); diffuseColor.rgb = vec3( .030, .024, .020 ) * ( .5 + s ); metalnessFactor = 0.; roughnessFactor = .95; gBraise += vec3( 1.5, .26, .03 ) * uBraise * pow( smoothstep( .48, .80, fTache( vLoc.xyz * 5. + vec3( 0., - uTemps * .07, 0. ) ) ), 2. ) * ' + (genre === 'caisse' ? 'smoothstep( 1.35, .5, vTank.y )' : '.4') + '; }'}`;
export function matiereTank(m, { peinture, terre, metres, taille, genre, uni }) {
  const e = metres / .55, train = genre === 'train', caisse = genre === 'caisse'; m.normalScale.y = Math.abs(m.normalScale.y); m.envMapIntensity = 1; m.aoMapIntensity = 1;   // rangement des images : couleur, creux a part, rugosite + metal, pente x + pente y (voir compresse.mjs)
  for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { dPeint: { value: peinture }, dTerre: { value: terre }, uTourelle: uni.tourelle, ...uni.etat, uInvT: uni.invT });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
uniform mat4 uInvT; varying vec3 vTank; varying vec4 vLoc; ${train ? 'attribute vec2 aTache;' : ''} ${genre === 'caisse' ? 'attribute vec3 aRepos;' : ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>
      vTank = ${genre === 'caisse' ? 'aRepos' : 'transformed'}; vLoc = vec4( vTank, ${train ? 'aTache.x' : '0.'} );   // vTank : place dans le tank (ou dans la tourelle) ; vLoc : place dans la piece
      #ifdef USE_INSTANCING
        vTank = ( instanceMatrix * vec4( vTank, 1. ) ).xyz;
      #endif
      ${genre === 'tourelle' ? 'vTank = ( uInvT * ( modelMatrix * vec4( vTank, 1. ) ) ).xyz;' : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D dPeint, dTerre; uniform vec4 uTourelle; varying vec3 vTank; vec3 gGrain; vec2 gU, gX, gY; vec3 normaleTank( vec4 t ) { vec2 q = vec2( t.r, t.a ) * 2. - 1.; return vec3( q, sqrt( max( .02, 1. - dot( q, q ) ) ) ); }
      varying vec4 vLoc; uniform float uBrule, uBraise, uTrou, uTemps; uniform vec2 uPeint; uniform vec4 uImp[ 6 ], uImpN[ 6 ], uFeu[ 3 ]; vec3 gBraise = vec3( 0. ); vec3 gCreux = vec3( 0. ); float gSuie = 0., gTrou = 0., gNoir = 0.; uniform mat4 modelMatrix; ${MARQUE}
      float hTache( vec3 p ) { p = fract( p * .1031 ); p += dot( p, p.zyx + 31.32 ); return fract( ( p.x + p.y ) * p.z ); }
      float bTache( vec3 p ) { vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); vec2 o = vec2( 0., 1. );
        return mix( mix( mix( hTache( i ), hTache( i + o.yxx ), f.x ), mix( hTache( i + o.xyx ), hTache( i + o.yyx ), f.x ), f.y ), mix( mix( hTache( i + o.xxy ), hTache( i + o.yxy ), f.x ), mix( hTache( i + o.xyy ), hTache( i + o.yyy ), f.x ), f.y ), f.z ); }
      float fTache( vec3 p ) { return bTache( p ) * .55 + bTache( p * 2.3 + 7. ) * .29 + bTache( p * 5.1 + 3. ) * .16; }
      ${caisse ? `vec3 gPhare = vec3( 0. ); vec4 gVerre = vec4( 0. );` : ''}`)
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
        c0 *= .62 * mix( .16, 1., smoothstep( 1.02, .66, h ) ) * mix( .22, 1.15, creux * creux ); c0 *= 1. - .35 * smoothstep( .32, .16, h ); c0 = mix( c0, c0 * vec3( .62, .60, .55 ), amp2 * .7 ); return mix( c0, c0 * vec3( .95, .90, .78 ) + .03, amp ); }` : ''))
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
      ${caisse ? 'if ( uTrou > .5 && length( vTank.xz ) < 1.0 && abs( vTank.y - 1.43 ) < .09 ) discard;' : genre === 'tourelle' ? 'if ( uTrou > .5 && length( vTank.xz ) < .98 && vTank.y < .06 ) discard;' : ''}`)
      .replace('#include <map_fragment>', THREE.ShaderChunk.map_fragment.replace('texture2D( map, vMapUv );', 'textureGrad( map, gU, gX, gY );').replace('#ifdef USE_MAP', `#ifdef USE_MAP
        { gX = dFdx( vMapUv ); gY = dFdy( vMapUv ); vec2 u = vMapUv * ${e.toFixed(3)}; gU = vMapUv + ( vec2( texture2D( dPeint, u * 1.7 ).b, texture2D( dPeint, u * 1.7 + .37 ).b ) - .5 ) * ${(4 / taille).toFixed(5)} * ( 1. - smoothstep( 3., 9., vViewPosition.z ) ); }   // bords brises : cache les carres de la compression`))
      .replace('#include <roughnessmap_fragment>', THREE.ShaderChunk.roughnessmap_fragment.replace('texture2D( roughnessMap, vRoughnessMapUv )', 'textureGrad( roughnessMap, gU, gX, gY )').replace('texelRoughness.g', 'texelRoughness.r'))
      .replace('#include <metalnessmap_fragment>', THREE.ShaderChunk.metalnessmap_fragment.replace('texture2D( metalnessMap, vMetalnessMapUv )', 'textureGrad( metalnessMap, gU, gX, gY )').replace('texelMetalness.b', 'texelMetalness.a') + `
      ${train ? `{ float s = vLoc.w * 37., k = step( 1., vLoc.w ); vec3 p = vLoc.xyz * 17. + vec3( s, s * 1.7, -s ); float v = bTache( p ) * .60 + bTache( p * 2.7 + 9. ) * .27 + bTache( p * 7.1 ) * .13;
        float rou = k * smoothstep( .44, .58, bTache( p * 1.6 + 40. ) * .6 + bTache( p * 5. ) * .4 ) * .6; diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .058, .034, .022 ), rou ); roughnessFactor = mix( roughnessFactor, .72, rou ); metalnessFactor *= 1. - rou * .8;
        float bo = smoothstep( 0., .09, v - mix( .62, .54, k ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .098, .064, .038 ) * ( .6 + .7 * v ), bo * .9 ); roughnessFactor = mix( roughnessFactor, .92, bo ); metalnessFactor *= 1. - bo; }` : ''}
      ${caisse ? `{ vec2 c = vec2( abs( vTank.x ) - 1.335, vTank.y - 1.325 ); c.x = abs( c.x ) - .075; vec2 q = c / .0612; if ( uBrule < .5 && dot( q, q ) < 1.03 && abs( vTank.z - 2.787 + .006 * length( q ) ) < .0014 ) {
        mat3 M = mat3( modelMatrix ); M[ 0 ] = normalize( M[ 0 ] ); M[ 1 ] = normalize( M[ 1 ] ); M[ 2 ] = normalize( M[ 2 ] ); vec3 d = normalize( inverseTransformDirection( normalize( -vViewPosition ), viewMatrix ) * M );
        vec2 qq = vec2( ( abs( vTank.x ) - 1.335 - sign( abs( vTank.x ) - 1.335 ) * .075 ) * sign( vTank.x ), c.y ) / .0612; gPhare = fondPhare( qq, d, M ); float bord = smoothstep( .90, 1., length( qq ) );
        gVerre = vec4( normalize( vec3( qq * .32 + vec2( cos( qq.x * 34. ) * .05, 0. ), 1. ) ), 1. ); diffuseColor.rgb = mix( vec3( .012 ), vec3( .02 ), bord ); gPhare *= 1. - .75 * bord; roughnessFactor = .16; metalnessFactor = 0.; } }` : ''}
      ${ENNEMI( genre )}${train ? '' : IMPACTS}${BRULE( genre )}
      { vec2 u = vMapUv * ${e.toFixed(3)}; vec3 a = texture2D( dPeint, u ).rgb, b = texture2D( dTerre, u * .8 ).rgb; float loin = 1. - smoothstep( 5., 22., vViewPosition.z );
        float t = smoothstep( .76, .90, roughnessFactor ) * ( 1. - metalnessFactor ), M = metalnessFactor, k = 4. * M * ( 1. - M );
        gGrain = mix( a, b, t ); float g = gGrain.b - .5; diffuseColor.rgb *= 1. + g * loin * mix( .22, .55, t );
        float net = smoothstep( .40, .60, M + ( .5 - a.b ) * .95 * step( .04, M ) ); metalnessFactor = mix( M, net, k * loin );
        vec3 acier = vec3( .34, .325, .30 ); diffuseColor.rgb = mix( diffuseColor.rgb, mix( diffuseColor.rgb * .62, max( acier, diffuseColor.rgb ), net ), k * .85 * loin );
        roughnessFactor = clamp( roughnessFactor + g * loin * mix( .16, .10, t ) - k * net * .12, .04, 1. ); gGrain.xy = ( gGrain.xy - .5 ) * 2. * loin * mix( .30, .85, t ) * smoothstep( .1, .3, roughnessFactor ); }`)
      .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace(/texture2D\( normalMap, vNormalMapUv \)\.xyz \* 2\.0 - 1\.0/g, 'normaleTank( texture2D( normalMap, vNormalMapUv ) )') + '\n normal = normalize( normal + tbn[ 0 ] * gGrain.x + tbn[ 1 ] * gGrain.y + gCreux );' + (caisse ? '\n if ( gVerre.w > .5 ) normal = normalize( mat3( viewMatrix ) * mat3( modelMatrix ) * gVerre.xyz );' : ''))
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>' + '\n totalEmissiveRadiance += gBraise;' + (caisse ? '\n totalEmissiveRadiance += gPhare;' : ''))
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
      { float o = 1.; vec3 p = vTank;
        ${genre === 'caisse' ? `vec2 q = vec2( p.x * uTourelle.x - p.z * uTourelle.y, p.x * uTourelle.y + p.z * uTourelle.x ); vec2 d = abs( q - vec2( 0., -.35 ) ) - vec2( 1.12, 1.85 ); float s = length( max( d, 0. ) ) + min( max( d.x, d.y ), 0. );
          o = mix( 1., mix( .22, 1., smoothstep( -.55, .55, s ) ), smoothstep( 1.0, 1.35, p.y ) * smoothstep( 1.9, 1.5, p.y ) );` : ''}
        ${genre === 'train' ? `o = mix( 1., .16, smoothstep( .45, .98, p.y ) * smoothstep( 3.25, 2.7, abs( p.z ) ) ) * mix( .35, 1., smoothstep( 1.0, 1.72, abs( p.x ) ) );` : ''}
        o = mix( o, 1., uTrou * .6 ); reflectedLight.indirectDiffuse *= o; reflectedLight.indirectSpecular *= o;
        ${train ? '' : 'if ( ! gl_FrontFacing && uTrou > .5 ) { reflectedLight.directDiffuse *= .1; reflectedLight.directSpecular *= 0.; reflectedLight.indirectDiffuse *= .08; reflectedLight.indirectSpecular *= .03; }'}
        // lumiere du feu sur le tank
        if ( uFeu[ 0 ].w > 0. ) { vec3 w = cameraPosition - ( vec4( vViewPosition, 0. ) * viewMatrix ).xyz, n = inverseTransformDirection( normal, viewMatrix ); for ( int i = 0; i < 3; i ++ ) { vec3 d = uFeu[ i ].xyz - w; float q = dot( d, d ); d /= sqrt( q ); reflectedLight.directDiffuse += diffuseColor.rgb * ( 1. - metalnessFactor * .5 ) * vec3( 1., .36, .085 ) * uFeu[ i ].w * ${genre === 'caisse' ? 'smoothstep( .95, 1.25, vTank.y ) * ( 1. - uTrou * .94 * step( abs( vTank.x ), 1.1 ) * step( abs( vTank.z ), 1.9 ) * step( vTank.y, 1.34 ) ) *' : train ? '.12 *' : ''} max( 0., dot( n, d ) * .8 + .2 ) / ( .35 + q ); } } }`);
  };
  m.defines = { ...m.defines }; m.customProgramCacheKey = () => 'tank-' + genre + e.toFixed(2); m.needsUpdate = true; return m;
}
