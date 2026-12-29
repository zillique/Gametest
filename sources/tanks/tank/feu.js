// Feu et fumee : un seul dessin, des carres tournes vers la camera, sans image a charger. Les flammes sont des nappes fixees a leur source : elles ne sautent pas d'une image a l'autre.
import * as THREE from 'three';
function bruitTuile(n = 128) { // bruit doux qui se repete, fabrique une fois au chargement (64 ko)
  let g = 7; const h = () => (g = (g * 16807) % 2147483647) / 2147483647, d = new Uint8Array(n * n * 4);
  for (let c = 0; c < 4; c++) { const oct = [4, 8, 16, 32].map(k => { const a = new Float32Array(k * k); for (let i = 0; i < k * k; i++) a[i] = h(); return [k, a]; }); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let v = 0, s = 0, w = 1; for (const [k, a] of oct) { const u = x / n * k, t = y / n * k, i = Math.floor(u), j = Math.floor(t); let p = u - i, q = t - j; p = p * p * (3 - 2 * p); q = q * q * (3 - 2 * q); const A = (e, f) => a[(e % k) + (f % k) * k]; v += w * ((A(i, j) * (1 - p) + A(i + 1, j) * p) * (1 - q) + (A(i, j + 1) * (1 - p) + A(i + 1, j + 1) * p) * q); s += w; w *= .55; } d[(y * n + x) * 4 + c] = 255 * Math.min(1, Math.max(0, (v / s - .5) * 1.7 + .5)); } }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
let bruit; const hash = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
export function creeFeu({ max = 84 } = {}) {
  bruit ||= bruitTuile(); const g = new THREE.InstancedBufferGeometry(); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3));
  const A = new Float32Array(max * 4), B = new Float32Array(max * 4), a = new THREE.InstancedBufferAttribute(A, 4), b = new THREE.InstancedBufferAttribute(B, 4); a.usage = b.usage = THREE.DynamicDrawUsage; g.setAttribute('aA', a); g.setAttribute('aB', b); g.instanceCount = 0;
  const u = { tB: { value: bruit }, uT: { value: 0 }, uSoleil: { value: new THREE.Vector3(.5, .6, .6).normalize() }, uLum: { value: new THREE.Color(1.5, 1.35, 1.15) }, uAmb: { value: new THREE.Color(.50, .56, .66) }, uFeu: { value: 0 } };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, side: THREE.DoubleSide,
    vertexShader: `attribute vec4 aA, aB; varying vec2 vU; varying vec4 vB; varying vec3 vS, vH; varying float vPied; uniform vec3 uSoleil;
      #include <clipping_planes_pars_vertex>
      void main() { vU = position.xy; vB = aB; float flamme = step( aB.x, .5 ); vec3 c = aA.xyz; vec4 mv = viewMatrix * vec4( c, 1. ); vec3 haut = normalize( ( viewMatrix * vec4( 0., 1., 0., 0. ) ).xyz ), z = normalize( -mv.xyz ), dr = normalize( cross( haut, z ) );
        vec2 q = position.xy * aA.w; if ( flamme > .5 ) { q.x *= .62; haut = normalize( haut + .25 * cross( z, dr ) ); mv.xyz += dr * q.x + haut * ( q.y + aA.w * .86 ); } else mv.xyz += dr * q.x + cross( z, dr ) * q.y;
        mv.xyz += normalize( -mv.xyz ) * min( aA.w * mix( .45, .12, flamme ), .5 * length( mv.xyz ) ); vS = ( viewMatrix * vec4( uSoleil, 0. ) ).xyz; vS = vec3( dot( vS, dr ), dot( vS, cross( z, dr ) ), dot( vS, z ) ); vH = vec3( ( viewMatrix * vec4( 0., 1., 0., 0. ) ).xyz ); vec4 mvPosition = mv; vPied = ( vec4( mv.xyz - viewMatrix[ 3 ].xyz, 0. ) * viewMatrix ).y;
        #include <clipping_planes_vertex>
        gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform sampler2D tB; uniform float uT, uFeu; uniform vec3 uLum, uAmb; varying vec2 vU; varying vec4 vB; varying vec3 vS, vH; varying float vPied; // vB : genre, graine, age, force
      #include <common>
      #include <clipping_planes_pars_fragment>
      vec4 fumee() { float s = vB.y * 41., ag = vB.z, an = s * 2.4 + ag * 1.1 * ( vB.y - .5 ); vec2 q = mat2( cos( an ), sin( an ), - sin( an ), cos( an ) ) * vU; vec2 v = q * .30 + vec2( s, s * 1.7 );
        vec2 dv = texture2D( tB, v * .8 + vec2( 0., uT * .012 ) ).xy - .5; vec4 n1 = texture2D( tB, v + dv * .16 - vec2( 0., uT * .02 ) ), n2 = texture2D( tB, v * 2.6 + dv * .22 + vec2( uT * .015, 0. ) ); float r = length( vU ), corps = n1.x * .62 + n2.y * .38;
        float d = smoothstep( .30, .82, ( 1. - r * r ) * 1.05 + ( corps - .5 ) * 1.25 - .10 ) * smoothstep( 1., .80, r ); vec2 gr = mat2( cos( an ), - sin( an ), sin( an ), cos( an ) ) * ( vec2( n1.y - .5, n1.z - .5 ) * 1.5 + vec2( n2.z - .5, n2.w - .5 ) * 1.0 );
        vec3 n = normalize( vec3( vU * .95 + gr * 1.1, .75 ) ); float so = dot( n, normalize( vS ) ), lu = smoothstep( -.45, 1., so ); float creux = .45 + .75 * corps; vec3 al = mix( vec3( .030, .028, .027 ), vec3( .13, .125, .12 ), vB.x > 1.5 ? .85 : smoothstep( .1, 1., ag ) * .55 );
        vec3 c = al * ( uLum * lu * 1.5 + uAmb * ( .55 + .45 * n.y ) ) * creux; c += vec3( 1.5, .40, .07 ) * uFeu * smoothstep( .10, .0, ag ) * smoothstep( .35, .75, 1. - corps + .15 - n.y * .35 ) * .55; float o = clamp( d * vB.w, 0., 1. ); return vec4( c * o, o ); }
      vec4 flamme() { float s = vB.y * 17.; vec2 p = vec2( vU.x, vU.y * .5 + .5 ); float t = uT * 1.05 + s; vec2 dv = texture2D( tB, vec2( p.x * .22 + s, p.y * .26 - t * .55 ) ).xy - .5; p.x += dv.x * ( .30 + 1.15 * p.y ); float n = texture2D( tB, vec2( p.x * .34 + s * 1.3, p.y * .30 - t * .80 ) ).z * .58 + texture2D( tB, vec2( p.x * .85 - s, p.y * .62 - t * 1.35 ) + dv * .15 ).w * .42;
        float larg = mix( .80, .22, pow( p.y, .85 ) ) * smoothstep( -.02, .30, p.y + ( n - .5 ) * .25 ), f = 1. - abs( p.x ) / max( larg, .02 ), x = f * .95 + ( n - .5 ) * 2.0 - p.y * .92 + .34; x *= smoothstep( 0., .26, p.y + ( n - .5 ) * .2 ) * smoothstep( 1., .82, p.y ) * smoothstep( 1., .82, abs( vU.x ) );
        float k = smoothstep( .05, .95, x ); vec3 c = mix( vec3( .80, .07, .006 ), vec3( 2.1, .40, .030 ), smoothstep( .10, .52, k ) ); c = mix( c, vec3( 2.8, .88, .09 ), smoothstep( .55, 1., k ) ); float o = smoothstep( .0, .28, k ) * vB.w; return vec4( c * o, o * .62 ); }
      void main() {
        #include <clipping_planes_fragment>
        vec4 q = vB.x < .5 ? flamme() : fumee(); if ( q.a < .004 ) discard; q *= smoothstep( .0, .25, vPied ); gl_FragColor = vec4( q.a > 0. ? q.rgb / q.a : q.rgb, 1. );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        gl_FragColor = vec4( gl_FragColor.rgb * q.a, q.a ); }`, clipping: true });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 5; mesh.name = 'feu'; mesh.visible = false; mesh.castShadow = false; const L = [], P = new THREE.Vector3(), W = new THREE.Vector3();
  // sources : [x, y, z, taille des flammes] dans le repere du monde ; feu et fumee de 0 a 1 ; vent : vecteur du monde
  mesh.userData.maj = ({ camera, temps, feu, fumee, legere, sources, filet, vent = W.set(.55, 0, -.25) }) => { L.length = 0; mesh.visible = feu > .01 || fumee > .01 || legere > .01; if (!mesh.visible) return; u.uT.value = temps % 600; u.uFeu.value = feu;
    if (feu > .01) sources.forEach((s, i) => { const nb = s[3] > .9 ? 3 : 2; for (let j = 0; j < nb; j++) { const k = i * 5 + j, e = .32 * s[3] * (j ? 1 : 0), an = k * 2.4; L.push([s[0] + e * Math.cos(an), s[1] - .06, s[2] + e * Math.sin(an), s[3] * (.72 + .4 * hash(k, 1)) * (.35 + .65 * feu), 0, hash(k, 2), 0, Math.min(1, feu * 1.6)]); } });
    const nF = Math.ceil(44 * Math.min(1, fumee * 2)), H = 11.5, vie = 5.2; for (let i = 0; i < nF; i++) { const s = sources[i % Math.min(sources.length, 3)], x = temps / vie + i / 44 + hash(i, 3) * .01, tour = Math.floor(x), ag = x - tour, gr = hash(i + tour * 53, 4), h = H * Math.pow(ag, .80), d = ag * ag; P.set(s[0], s[1], s[2]); const r = .25 + 1.0 * ag; L.push([P.x + vent.x * d * 9 + (gr - .5) * r * 1.4 + .35 * Math.sin(ag * 7 + i), P.y + .25 + h * (.65 + .35 * fumee), P.z + vent.z * d * 9 + (hash(i + tour * 53, 5) - .5) * r * 1.4, (.50 + 2.25 * Math.pow(ag, .8)) * (.6 + .4 * fumee), 1, gr, ag, Math.min(1, 44 * fumee * 2 - i) * fumee * .92 * Math.min(1, ag * 9) * (1 - Math.pow(ag, 2.2))]); }
    const nL = Math.ceil(18 * Math.min(1, legere * 2)); for (let i = 0; i < nL; i++) { const s = filet, x = temps / 3.4 + i / 18, tour = Math.floor(x), ag = x - tour, gr = hash(i + tour * 31, 7); L.push([s[0] + vent.x * ag * ag * 3.5 + (gr - .5) * .5 * ag, s[1] + .1 + 3.6 * Math.pow(ag, .85), s[2] + vent.z * ag * ag * 3.5 + (hash(i + tour * 31, 8) - .5) * .5 * ag, .16 + .72 * ag, 2, gr, ag, Math.min(1, 18 * legere * 2 - i) * legere * .72 * Math.min(1, ag * 8) * (1 - ag)]); }
    if (L.length > max) L.length = max; if (camera) { const c = camera.position; for (const p of L) p.d = (p[0] - c.x) ** 2 + (p[1] - c.y) ** 2 + (p[2] - c.z) ** 2 - (p[4] === 0 ? 1.5 : 0); L.sort((p, q) => q.d - p.d); }
    L.forEach((p, i) => { A.set([p[0], p[1], p[2], p[3]], i * 4); B.set([p[4], p[5], p[6], p[7]], i * 4); }); a.needsUpdate = b.needsUpdate = true; g.instanceCount = L.length; };
  Object.assign(mesh.userData, { reglages: u, liste: L }); return mesh;
}
