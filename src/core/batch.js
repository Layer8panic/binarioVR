// Pezzi mobili delle macchine: tutti in quattro disegni soli (BatchedMesh), qualunque sia il loro numero.
// "Nodo" = Object3D che ricalcola la matrice solo se e' cambiato qualcosa. "Pezzo" = nodo che possiede un'istanza in un lotto.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { shared, tex, PIATTI } from './gfx.js';
const V4 = new THREE.Vector4(), C = new THREE.Color(), Z = new THREE.Matrix4().makeScale(0, 0, 0);

export class Nodo extends THREE.Object3D {
  constructor(p) { super(); this._k = new Float64Array(10).fill(NaN); if (p) p.add(this); }
  updateMatrix() { const p = this.position, q = this.quaternion, s = this.scale, k = this._k; if (k[0] === p.x && k[1] === p.y && k[2] === p.z && k[3] === q._x && k[4] === q._y && k[5] === q._z && k[6] === q._w && k[7] === s.x && k[8] === s.y && k[9] === s.z) return; k[0] = p.x; k[1] = p.y; k[2] = p.z; k[3] = q._x; k[4] = q._y; k[5] = q._z; k[6] = q._w; k[7] = s.x; k[8] = s.y; k[9] = s.z; super.updateMatrix(); }
  at(x, y, z) { this.position.set(x, y, z); return this; }
  rot(x, y, z) { this.rotation.set(x, y, z); return this; }
  show(v) { if (this.visible !== v) { this.visible = v; this.traverse(o => o._vis?.()); } return this; }
  free() { this.traverse(o => { if (o._free) o._free(); }); this.removeFromParent(); }
}
const shown = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
export class Pezzo extends Nodo {
  constructor(parent, lot, geo) { super(parent); this.lot = lot; this.gid = lot.geo(geo); this.id_ = lot.mesh.addInstance(this.gid); lot.used++; lot.mesh.setMatrixAt(this.id_, Z); this.v = true; this._vis(); }
  updateMatrixWorld(f) { this.updateMatrix(); if (this.matrixWorldNeedsUpdate || f) { this.matrixWorld.multiplyMatrices(this.parent.matrixWorld, this.matrix); this.matrixWorldNeedsUpdate = false; f = true; if (this.id_ >= 0) this.lot.mesh.setMatrixAt(this.id_, this.matrixWorld); } for (const c of this.children) c.updateMatrixWorld(f); }
  _vis() { const v = shown(this); if (v !== this.v) { this.v = v; if (this.id_ >= 0) this.lot.mesh.setVisibleAt(this.id_, v); } }
  // colore: rgb lineare; per l'opaco a = +-(luce + ruvidita') : segno meno = metallo, parte intera = quarti di emissione
  col(c, rough, metal = false, glow = 0) { C.set(c); if (rough !== undefined) { this.r = Math.min(.97, Math.max(.03, rough)); this.m = metal; } this.g = glow; const a = (Math.min(120, Math.round(glow * 4)) + (this.r ?? .5)) * (this.m ? -1 : 1); this.c = [C.r, C.g, C.b]; if (this.id_ >= 0) this.lot.mesh.setColorAt(this.id_, V4.set(C.r, C.g, C.b, a)); return this; }
  rgba(r, g, b, a = 1) { if (this.id_ >= 0) this.lot.mesh.setColorAt(this.id_, V4.set(r, g, b, a)); return this; }
  tint(c, k = 1, a = 1) { C.set(c); return this.rgba(C.r * k, C.g * k, C.b * k, a); }
  geo(g) { const id = this.lot.geo(g); if (id !== this.gid) { this.gid = id; if (this.id_ >= 0) this.lot.mesh.setGeometryIdAt(this.id_, id); } return this; }
  _free() { if (this.id_ >= 0) { this.lot.mesh.deleteInstance(this.id_); this.id_ = -1; this.lot.used--; } }
}
class Lotto {
  constructor(mat, ni, nv, nx, order = 0) { this.mesh = new THREE.BatchedMesh(ni, nv, nx, mat); this.mesh._initColorsTexture(); this.mesh.sortObjects = false; this.mesh.perObjectFrustumCulled = false; this.mesh.frustumCulled = false; this.mesh.renderOrder = order; this.mesh.matrixAutoUpdate = false; this.ids = new Map(); this.used = 0; }
  geo(g) { let i = this.ids.get(g.uuid); if (i !== undefined) return i; const nv = g.attributes.position.count, nx = g.index.count, m = this.mesh; if (m.unusedVertexCount < nv || m.unusedIndexCount < nx) m.setGeometrySize(m._maxVertexCount * 2 + nv, m._maxIndexCount * 2 + nx); i = m.addGeometry(g); this.ids.set(g.uuid, i); return i; }
}
// ---- materiali
const uberFrag = s => s.replace('#include <color_fragment>', 'float pk = abs( vColor.a ), glow = floor( pk + .001 ) * .25, rg = fract( pk ); bool met = vColor.a < 0.; diffuseColor.rgb = glow > 0. ? vColor.rgb * .04 : vColor.rgb;')
  .replace('#include <roughnessmap_fragment>', 'float grana = texture2D( roughnessMap, vRoughnessMapUv ).g; float roughnessFactor = clamp( rg * mix( 1., grana * 1.7, met ? .55 : .3 ), .04, 1. );').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = met ? 1. : 0.;')
  .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += vColor.rgb * glow;').replace('#include <opaque_fragment>', 'gl_FragColor = vec4( outgoingLight, max( uOp, min( 1., glow * .22 ) ) );').replace('void main() {', 'uniform float uOp;\nvoid main() {');
export function makeUber(a) { const m = new THREE.MeshStandardMaterial({ roughnessMap: a, roughness: 1, metalness: 1 }); m.onBeforeCompile = s => { s.uniforms.uOp = shared.uOp; s.fragmentShader = uberFrag(s.fragmentShader); }; m.customProgramCacheKey = () => 'uber'; return m; }
export function makeBody(c, n, a, o = {}) { const m = new THREE.MeshStandardMaterial({ map: c, normalMap: n, roughnessMap: a, roughness: o.rough ?? 1, metalness: o.metal ?? 0 }); m.onBeforeCompile = s => { s.uniforms.uOp = shared.uOp; s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb *= vColor.rgb;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metalness * texelRoughness.b;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * max( 0., vColor.a - 1. );').replace('#include <opaque_fragment>', 'gl_FragColor = vec4( outgoingLight, uOp );').replace('void main() {', 'uniform float uOp;\nvoid main() {'); }; m.customProgramCacheKey = () => 'corpo'; return m; }
export function makeGlass() { const m = new THREE.MeshStandardMaterial({ roughness: .05, metalness: 0, transparent: true, depthWrite: false, premultipliedAlpha: true }); m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb = vColor.rgb;').replace('#include <opaque_fragment>', 'float fr = pow( 1. - saturate( dot( normal, normalize( vViewPosition ) ) ), 3. ); float al = clamp( vColor.a + fr * .5, 0., .95 ); gl_FragColor = vec4( totalSpecular + totalDiffuse * ( vColor.a + fr * .25 ), al );').replace('#include <premultiplied_alpha_fragment>', '')
  // il riflesso si somma a uno sfondo gia' passato dalla curva colore: si aggiunge la differenza che farebbe su un grigio medio
  .replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', `vec3 bg = vec3( .20 );
      #ifdef TONE_MAPPING
      gl_FragColor.rgb = max( vec3( 0. ), linearToOutputTexel( vec4( toneMapping( gl_FragColor.rgb + bg ), 1. ) ).rgb - linearToOutputTexel( vec4( toneMapping( bg ), 1. ) ).rgb );
      #else
      gl_FragColor.rgb = max( vec3( 0. ), linearToOutputTexel( vec4( gl_FragColor.rgb + bg, 1. ) ).rgb - linearToOutputTexel( vec4( bg, 1. ) ).rgb );
      #endif`); }; m.customProgramCacheKey = () => 'vetro'; return m; }
// ---- lettere: campo di distanza (SDF), nitide a qualunque distanza
const CELL = 96, PAD = 12, COLS = 21, CH = [...' 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,:;!?+-×÷=/\\()[]{}<>%#&@*_|"\'^~°²±−·…€àèéìòùÀÈÉ→←↑↓≤≥≠∞⊕∧∨¬■●○▲▼◀▶✓✗★⟲⟳½¼'];
function sdf(img, n) { // distanza euclidea esatta (Felzenszwalb)
  const INF = 1e12, edt = (g, w, h) => { const f = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1), d1 = (o, st, len) => { for (let q = 0; q < len; q++) f[q] = g[o + q * st]; let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF; for (let q = 1; q < len; q++) { let s; do { const r = v[k]; s = (f[q] - f[r] + q * q - r * r) / (q - r) / 2; } while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = INF; } for (let q = 0, k = 0; q < len; q++) { while (z[k + 1] < q) k++; const r = v[k]; g[o + q * st] = f[r] + (q - r) ** 2; } }; for (let x = 0; x < w; x++) d1(x, w, h); for (let y = 0; y < h; y++) d1(y * w, 1, w); };
  const a = new Float64Array(n * n), b = new Float64Array(n * n), out = new Uint8Array(n * n); for (let i = 0; i < n * n; i++) { const v = img[i * 4 + 3] / 255; a[i] = v >= .999 ? 0 : v <= .001 ? INF : Math.max(0, .5 - v) ** 2; b[i] = v >= .999 ? INF : v <= .001 ? 0 : Math.max(0, v - .5) ** 2; } edt(a, n, n); edt(b, n, n);
  for (let i = 0; i < n * n; i++) out[i] = Math.max(0, Math.min(255, Math.round(255 - 255 * ((Math.sqrt(a[i]) - Math.sqrt(b[i])) / (PAD * 1.0) * .5 + .5)))); return out;
}
let atlas; export const glyph = new Map();
export function makeAtlas() {
  if (atlas) return atlas; const rows = Math.ceil(CH.length / COLS), W = 2048, H = 1024, data = new Uint8Array(W * H * 4), c = Object.assign(document.createElement('canvas'), { width: CELL, height: CELL }), x = c.getContext('2d', { willReadFrequently: true }), fs = CELL - PAD * 2 - 8; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#fff';
  CH.forEach((ch, i) => { x.clearRect(0, 0, CELL, CELL); x.font = `700 ${fs}px Mono, Simboli, monospace`; x.fillText(ch, CELL / 2, CELL * .72); const s = sdf(x.getImageData(0, 0, CELL, CELL).data, CELL), ox = (i % COLS) * CELL, oy = Math.floor(i / COLS) * CELL; for (let j = 0; j < CELL; j++) for (let k = 0; k < CELL; k++) { const p = ((H - 1 - oy - j) * W + ox + k) * 4; data[p] = data[p + 1] = data[p + 2] = data[p + 3] = s[j * CELL + k]; }
    const u0 = ox / W, u1 = (ox + CELL) / W, v1 = 1 - oy / H, v0 = 1 - (oy + CELL) / H, e = CELL / fs / 2, g = new THREE.BufferGeometry(), dy = -.07 * CELL / fs; g.setAttribute('position', new THREE.Float32BufferAttribute([-e, -e + dy + .14, 0, e, -e + dy + .14, 0, e, e + dy + .14, 0, -e, e + dy + .14, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([u0, v0, u1, v0, u1, v1, u0, v1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]); glyph.set(ch, g); });
  atlas = new THREE.DataTexture(data, W, H, THREE.RGBAFormat); atlas.generateMipmaps = true; atlas.minFilter = THREE.LinearMipmapLinearFilter; atlas.magFilter = THREE.LinearFilter; atlas.anisotropy = 8; atlas.needsUpdate = true; return atlas;
}
function makeText() { const m = new THREE.MeshBasicMaterial({ map: makeAtlas(), transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); m.onBeforeCompile = s => { s.uniforms.uOp = shared.uOp; s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'float d = texture2D( map, vMapUv ).a, w = max( fwidth( d ), .004 ) * .75; diffuseColor.a = smoothstep( .5 - w, .5 + w, d );').replace('#include <color_fragment>', 'diffuseColor.rgb = vColor.rgb; diffuseColor.a *= vColor.a; if ( diffuseColor.a < .01 ) discard;'); }; m.customProgramCacheKey = () => 'lettere'; return m; }

export class Officina {              // i quattro lotti di un mondo
  constructor(scene, body) { this.scene = scene; const a = body.grana;
    this.uber = new Lotto(makeUber(a), 1800, 90000, 260000); this.corpo = new Lotto(makeBody(body.c, body.n, body.a, body), 500, 40000, 120000); this.vetro = new Lotto(makeGlass(), 160, 14000, 60000, 70); this.testo = new Lotto(makeText(), 2600, 700, 1200, 80); this.root = new Nodo(); scene.add(this.root); for (const l of this.all()) scene.add(l.mesh); }
  all() { return [this.uber, this.corpo, this.vetro, this.testo]; }
  // costruttori brevi
  p(parent, geo, c = '#888', rough = .5, metal = false, glow = 0) { return new Pezzo(parent, this.uber, geo).col(c, rough, metal, glow); }
  b(parent, geo, c = '#fff') { const q = new Pezzo(parent, this.corpo, geo); C.set(c); return q.rgba(C.r, C.g, C.b, 1); }
  g(parent, geo, c = '#cfe8ff', a = .14) { const q = new Pezzo(parent, this.vetro, geo); C.set(c); return q.rgba(C.r, C.g, C.b, a); }
  t(parent, text, size = .1, c = '#fff', o = {}) { return new Scritta(this, parent, text, size, c, o); }
  dispose() { this.root.free(); this.root.removeFromParent(); for (const l of this.all()) { l.mesh.removeFromParent(); l.mesh.material.dispose(); l.mesh.dispose(); } }
}
export class Scritta extends Nodo {   // testo 3D: una istanza per lettera
  constructor(of, parent, text, size, c, { align = 0, k = 1, a = 1, sp = .60 } = {}) { super(parent); this.of = of; this.size = size; this.L = []; this.c = c; this.k = k; this.a = a; this.al = align; this.sp = sp; this.set(text); }
  set(text) { text = String(text); if (text === this.text) return this; this.text = text; const ch = [...text], w = ch.length * this.sp * this.size; while (this.L.length > ch.length) { const l = this.L.pop(); l._free(); l.removeFromParent(); }
    ch.forEach((q, i) => { const g = glyph.get(q) || glyph.get('?'); let l = this.L[i]; if (!l) { l = this.L[i] = new Pezzo(this, this.of.testo, g); l.scale.setScalar(this.size); l.tint(this.c, this.k, this.a); } else l.geo(g); l.position.set((i + .5) * this.sp * this.size - w * (this.al + 1) / 2, 0, 0); }); return this; }
  color(c, k = 1, a = 1) { this.c = c; this.k = k; this.a = a; for (const l of this.L) l.tint(c, k, a); return this; }
}
// ---- geometrie con misure, condivise tramite cache
const G = new Map(), memo = (k, f) => { let g = G.get(k); if (!g) { g = f(); if (!g.index) { const n = g.attributes.position.count; g.setIndex([...Array(n).keys()]); } for (const a of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(a)) g.deleteAttribute(a); g.clearGroups(); G.set(k, g); } return g; };
function boxUV(g, t) { const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv; for (let i = 0; i < p.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i)); if (ax > ay && ax > az) u.setXY(i, p.getZ(i) / t, p.getY(i) / t); else if (ay > az) u.setXY(i, p.getX(i) / t, p.getZ(i) / t); else u.setXY(i, p.getX(i) / t, p.getY(i) / t); } return g; }
export const geo = {
  box: (x, y, z, r = .008, s = 2, t = .5) => memo(`b${x},${y},${z},${r},${s},${t}`, () => { const q = Math.min(r, x / 2.01, y / 2.01, z / 2.01), g = new RoundedBoxGeometry(x, y, z, s, q); const m = g.index ? g : idx(g); return boxUV(m, t); }),
  cyl: (r, h, s = 28, b = .004, r2 = r) => memo(`c${r},${h},${s},${b},${r2}`, () => geo.lathe([[0, -h / 2], [r - b, -h / 2], [r, -h / 2 + b], [r2, h / 2 - b], [r2 - b, h / 2], [0, h / 2]], s)),   // asse y
  lathe: (P, s = 28) => memo('l' + s + P.join(';'), () => { const pts = []; P.forEach(([r, y], i) => { pts.push(new THREE.Vector2(Math.max(r, 1e-5), y)); }); const seg = []; for (let i = 0; i < pts.length - 1; i++) seg.push(new THREE.LatheGeometry([pts[i], pts[i + 1]], s)); let g = mergeGeometries(seg); if (s <= 6) { g = g.toNonIndexed(); g.computeVertexNormals(); return idx(g); } smoothN(g, .55); return g; }),   // con pochi lati (obelischi, piramidi) le facce restano piatte
  uv: (g, t) => memo('w' + g.uuid + t, () => boxUV(g.clone(), t)),        // stessa forma con la trama proiettata a scatola (t = metri per ripetizione)
  sph: (r, s = 20) => memo(`s${r},${s}`, () => new THREE.SphereGeometry(r, s, Math.round(s * .7))),
  tor: (R, r, s = 40, t = 10, arc = Math.PI * 2) => memo(`t${R},${r},${s},${t},${arc}`, () => new THREE.TorusGeometry(R, r, t, s, arc)),
  cap: (r, h, s = 12) => memo(`k${r},${h},${s}`, () => new THREE.CapsuleGeometry(r, h, 4, s)),
  plane: (x, y) => memo(`p${x},${y}`, () => new THREE.PlaneGeometry(x, y)),
  disc: (r, s = 36) => memo(`d${r},${s}`, () => new THREE.CircleGeometry(r, s)), ring: (a, b, s = 48, t0 = 0, t1 = Math.PI * 2) => memo(`r${a},${b},${s},${t0},${t1}`, () => new THREE.RingGeometry(a, b, s, 1, t0, t1)),
  ext: (key, pts, d, b = .006, t = .5) => memo('e' + key + d + ',' + b, () => { const sh = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))), g = idx(new THREE.ExtrudeGeometry(sh, { depth: d - b * 2, bevelEnabled: b > 0, bevelSize: b, bevelThickness: b, bevelOffset: -b, bevelSegments: 2, curveSegments: 12 })); g.translate(0, 0, -d / 2 + b); return boxUV(g, t); }),
  cone: (r, h, s = 24) => memo(`o${r},${h},${s}`, () => new THREE.ConeGeometry(r, h, s)), tube: (key, pts, r, n = 40, s = 10) => memo('u' + key, () => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), n, r, s)),
  make: memo, merge: a => mergeGeometries(a.map(g => g.index ? g : idx(g)))
};
function idx(g) { const n = g.attributes.position.count; g.setIndex([...Array(n).keys()]); return g; }
function smoothN(g, lim) { // unisce le normali dei vertici coincidenti se l'angolo e' piccolo
  const p = g.attributes.position, n = g.attributes.normal, m = new Map(); for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(v => Math.round(v * 1e4)).join(); (m.get(k) || m.set(k, []).get(k)).push(i); }
  const N = n.array.slice(); for (const L of m.values()) for (const i of L) { let x = 0, y = 0, z = 0; for (const j of L) if (N[i * 3] * N[j * 3] + N[i * 3 + 1] * N[j * 3 + 1] + N[i * 3 + 2] * N[j * 3 + 2] > lim) { x += N[j * 3]; y += N[j * 3 + 1]; z += N[j * 3 + 2]; } const l = Math.hypot(x, y, z) || 1; n.setXYZ(i, x / l, y / l, z / l); }
}
export async function bodyMaps(t, extra = {}) { const [c, n, a, g] = await Promise.all([tex(`assets/tex/${t}_c.ktx2`, { srgb: true }), PIATTI.has(t) ? null : tex(`assets/tex/${t}_n.ktx2`), tex(`assets/tex/${t}_a.ktx2`), tex('assets/tex/spazzolato_a.ktx2')]); return { c, n, a, grana: g, ...extra }; }
