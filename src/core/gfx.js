// Grafica: renderer, curva colore, texture compresse, mondi con luce precalcolata, cielo 8K, riflessi.
import * as THREE from 'three';
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

// curva AgX con un po' di contrasto: la stessa usata per preparare i cieli (tools/mondi/cuoci.py)
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', /* glsl */`
vec3 CustomToneMapping( vec3 color ) {
	const mat3 A = mat3( 0.5448121, 0.1404193, 0.0888171, 0.3737974, 0.7541078, 0.1788598, 0.0813810, 0.1053967, 0.7323154 );
	const mat3 O = mat3( 1.1271006, -.1413298, -.1413298, -.1106066, 1.1578237, -.1106066, -.0164939, -.0164939, 1.2519364 );
	color = clamp( ( log2( max( A * ( color * toneMappingExposure ), vec3( 1e-10 ) ) ) + 12.47393 ) / 16.5, 0., 1. );
	color = pow( max( agxDefaultContrastApprox( color ), vec3( 0. ) ), vec3( 1.12 ) );
	color = mix( vec3( dot( color, vec3( .2126, .7152, .0722 ) ) ), color, 1.18 );
	return clamp( LINEAR_REC2020_TO_LINEAR_SRGB * pow( max( O * color, vec3( 0. ) ), vec3( 2.2 ) ), 0., 1. );
}`);

export const BASE = new URL(globalThis.BITFALL_BASE || './', location.href).href, url = p => BASE + p;
export const Q = { tier: 'alta', skyDrop: 0, texDrop: 0, aniso: 8 };
let ktx, gl, pmrem; export const texCache = new Map();
export const prog = { done: 0, tot: 0, cb: null }; const tick = p => p.finally(() => { prog.done++; prog.cb?.(Math.min(.99, prog.done / Math.max(1, prog.tot))); });
export function initGfx(renderer) {
  gl = renderer; ktx = new KTX2Loader().setTranscoderPath(url('app/basis/')).setWorkerLimit(Q.tier === 'visore' ? 2 : 3).detectSupport(renderer); pmrem = new THREE.PMREMGenerator(renderer);
  renderer.toneMapping = THREE.CustomToneMapping; renderer.toneMappingExposure = 1; renderer.outputColorSpace = THREE.SRGBColorSpace;
}
function dropMips(t, n) { while (n-- > 0 && t.mipmaps?.length > 1 && t.mipmaps[1].width >= 4) t.mipmaps.shift(); if (t.mipmaps?.length) { t.image.width = t.mipmaps[0].width; t.image.height = t.mipmaps[0].height; } return t; }
export function tex(path, { srgb = false, wrap = true, drop = Q.texDrop, aniso = Q.aniso, raw = false } = {}) {
  if (texCache.has(path)) return texCache.get(path);
  prog.tot++; const p = tick(ktx.loadAsync(url(path)).then(t => { dropMips(t, drop); t.wrapS = t.wrapT = wrap ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.colorSpace = raw ? THREE.NoColorSpace : srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = Math.min(aniso, gl.capabilities.getMaxAnisotropy()); t.needsUpdate = true; t.name = path; return t; }));
  texCache.set(path, p); p.catch(() => texCache.delete(path)); return p;                  // se la rete cade, al prossimo tentativo si riscarica
}
export async function unzip(path) { prog.tot++; return tick(fetch(url(path)).then(r => { if (!r.ok) throw new Error(path + ' ' + r.status); return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); })); }

// ---- materiali fermi: luce dalla mappa (o dai vertici), rilievo e riflessi in tempo reale
export const shared = { uSunV: { value: new THREE.Vector3(0, 1, 0) }, uTime: { value: 0 }, uOp: { value: 1 } };   // uOp: alfa scritto dalle superfici che non brillano (0 quando c'e' il post-processo: l'alfa porta il bagliore)
function staticMaterial(m, meta, maps) {
  const M = new THREE.MeshStandardMaterial({ color: new THREE.Color(...m.tint), roughness: Math.min(1, m.rough), metalness: m.metal ?? 1, map: maps.c || null, normalMap: maps.n || null, roughnessMap: maps.a || null, vertexColors: m.lit === 'v' }); if (maps.n) M.normalScale.setScalar(m.nk || 1);
  M.name = m.name; if (m.lit === 'lm') { M.lightMap = maps.lm; M.lightMapIntensity = Math.PI * meta.scale; M.lightMap.channel = 1; } const vs = (Math.PI * meta.vscale).toFixed(4), noA = !maps.a;
  M.onBeforeCompile = s => { s.uniforms.uSunV = shared.uSunV; s.uniforms.uOp = shared.uOp; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform vec3 uSunV; uniform float uOp;\nvoid main() {')
    .replace('#include <color_fragment>', '').replace('#include <metalnessmap_fragment>', noA ? 'float metalnessFactor = metalness;' : 'float metalnessFactor = metalness * texelRoughness.b;')
    .replace('#include <lights_fragment_begin>', '#undef RE_Direct\n#include <lights_fragment_begin>')
    .replace('#include <lights_fragment_maps>', /* glsl */`
      vec3 Li = ${m.lit === 'v' ? `vColor.rgb * vColor.rgb * ${vs}` : 'texture2D( lightMap, vLightMapUv ).rgb * lightMapIntensity'};
      ${maps.n ? 'float ra = max( dot( normal, uSunV ), 0. ), rb = max( dot( nonPerturbedNormal, uSunV ), 0. ); Li *= mix( 1., ( ra + .3 ) / ( rb + .3 ), .85 );' : ''}
      ${noA ? '' : 'Li *= mix( 1., texelRoughness.r, .9 );'}
      irradiance += Li;
      float so = clamp( dot( Li, vec3( .2126, .7152, .0722 ) ) * ${(meta.so || 1.6).toFixed(2)}, .12, 1. );
      radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) * so;`)
    .replace('#include <aomap_fragment>', '').replace('#include <opaque_fragment>', 'gl_FragColor = vec4( outgoingLight, uOp );'); };
  M.customProgramCacheKey = () => 'fermo' + m.lit + noA + !!maps.n + (meta.so || 1.6) + (m.lit === 'v' ? vs : ''); return M;
}
export function glowMaterial(rgb) { const M = new THREE.MeshBasicMaterial({ color: new THREE.Color(...rgb) }); M.onBeforeCompile = s => { s.uniforms.uOp = shared.uOp; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uOp;\nvoid main() {').replace('#include <opaque_fragment>', 'gl_FragColor = vec4( outgoingLight, max( uOp, .5 ) );'); }; return M; }

export const PIATTI = new Set(['marmo', 'marmo_n']);        // pietre lucidate a specchio: senza rilievo il riflesso resta pulito
export async function loadWorld(name, espo = 1) {
  await MeshoptDecoder.ready; const env = unzip(`assets/w/${name}_env.bin`), buf = await unzip(`assets/w/${name}.bin`), dv = new DataView(buf), hl = dv.getUint32(4, true), meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, hl))), _e = (meta.scale *= espo, meta.vscale *= espo), base = 8 + hl, group = new THREE.Group(), own = []; group.name = name;
  const u8 = ([o, n]) => new Uint8Array(buf, base + o, n), vb = (r, n, s) => { const t = new Uint8Array(n * s); MeshoptDecoder.decodeVertexBuffer(t, n, s, u8(r)); return t.buffer; };
  const hasLm = meta.mats.some(m => m.lit === 'lm'), lm = hasLm ? tex(`assets/w/${name}_lm.ktx2`, { srgb: true, wrap: false, drop: 0, aniso: 4 }) : null; if (hasLm) own.push(`assets/w/${name}_lm.ktx2`);
  await Promise.all(meta.mats.map(async m => {
    const T = m.prop || m.tex, P = T ? ['c', 'n', 'a'].map(k => `assets/tex/${T}_${k}.ktx2`) : []; own.push(...P); const [c, n, a, l] = await Promise.all([T && tex(P[0], { srgb: true }), T && !PIATTI.has(T) && tex(P[1]), T && tex(P[2]), m.lit === 'lm' && lm]);
    const g = new THREE.BufferGeometry(), N = m.nv, p = new Uint16Array(vb(m.p, N, 8)), pos = new Float32Array(N * 3), ui = new Int32Array(vb(m.u, N, 8)), uv = new Float32Array(N * 2);
    for (let i = 0; i < N; i++) for (let k = 0; k < 3; k++) pos[i * 3 + k] = m.lo[k] + p[i * 4 + k] / 65535 * m.sz[k]; for (let i = 0; i < N * 2; i++) uv[i] = ui[i] / 8192;
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const nb = new THREE.InterleavedBuffer(new Int8Array(vb(m.n, N, 4)), 4); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(nb, 3, 0, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    if (m.l) g.setAttribute('uv1', new THREE.BufferAttribute(new Uint16Array(vb(m.l, N, 4)), 2, true)); if (m.c) { const cb = new THREE.InterleavedBuffer(new Uint8Array(vb(m.c, N, 4)), 4); g.setAttribute('color', new THREE.InterleavedBufferAttribute(cb, 3, 0, true)); }
    const I = new Uint8Array(m.ni * 4); MeshoptDecoder.decodeIndexBuffer(I, m.ni, 4, u8(m.i)); let ix = new Uint32Array(I.buffer); if (N < 65536) ix = new Uint16Array(ix); g.setIndex(new THREE.BufferAttribute(ix, 1)); g.computeBoundingSphere(); g.computeBoundingBox();
    const o = new THREE.Mesh(g, m.emit ? glowMaterial(m.emit) : staticMaterial(m, meta, { c, n, a, lm: l })); o.name = m.name; o.matrixAutoUpdate = false; group.add(o);
  }));
  const eb = await env, W = new DataView(eb).getUint16(0, true), H = new DataView(eb).getUint16(2, true);
  return { name, group, meta, own, env: envFrom(new Uint8Array(eb, 4), W, H), dispose() { group.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); this.env.dispose(); for (const p of new Set(own)) { texCache.get(p)?.then(t => t.dispose()); texCache.delete(p); } } };
}
function envFrom(q, W, H) {              // RGBE -> PMREM (mezza precisione); la riga 0 e' in alto
  const f = new Uint16Array(W * H * 4), h = THREE.DataUtils.toHalfFloat, one = h(1); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const s = (y * W + x) * 4, d = ((H - 1 - y) * W + x) * 4, e = q[s + 3] ? 2 ** (q[s + 3] - 136) : 0; f[d] = h(q[s] * e); f[d + 1] = h(q[s + 1] * e); f[d + 2] = h(q[s + 2] * e); f[d + 3] = one; }
  const t = new THREE.DataTexture(f, W, H, THREE.RGBAFormat, THREE.HalfFloatType); t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; const r = pmrem.fromEquirectangular(t); t.dispose(); return r.texture;
}
// ---- cielo: sfera a distanza infinita, foto 8K gia' passata per la curva colore (il file va da +90 a -11.25 gradi)
const skyGeo = new THREE.SphereGeometry(1, 96, 64); { const u = skyGeo.attributes.uv, p = skyGeo.attributes.position; for (let i = 0; i < u.count; i++) { u.setX(i, 1 - u.getX(i)); } p.needsUpdate = true; }
export function skyMesh(map) {
  const m = new THREE.ShaderMaterial({ uniforms: { map: { value: map }, k: { value: 1 }, uOp: shared.uOp }, depthWrite: false, side: THREE.BackSide, toneMapped: false, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; mat4 v = modelViewMatrix; v[3].xyz = vec3(0.); gl_Position = projectionMatrix * v * vec4( position * 50., 1. ); gl_Position.z = gl_Position.w * .999999; }', fragmentShader: 'varying vec2 vUv; uniform sampler2D map; uniform float k, uOp; void main(){ gl_FragColor = vec4( texture2D( map, vec2( vUv.x, ( vUv.y - .4375 ) / .5625 ) ).rgb * k, uOp ); }' });
  const o = new THREE.Mesh(skyGeo, m); o.frustumCulled = false; o.renderOrder = 60; o.name = 'cielo'; o.matrixAutoUpdate = false; return o;
}
export async function loadSky(name) { const t = await tex(`assets/sky/${name}.ktx2`, { wrap: true, drop: Q.skyDrop, aniso: 4, raw: true }); t.wrapT = THREE.ClampToEdgeWrapping; return skyMesh(t); }
export function freeTex(p) { texCache.get(p)?.then(t => t.dispose()); texCache.delete(p); }
