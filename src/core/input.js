// Un solo modo di toccare le cose per mouse, dito, controller e mani nude.
// Ogni comando registra una scatola (collider) e riceve: su(p) entra, via(p) esce, giu(p) preme/afferra, muovi(p), lascia(p).
import * as THREE from 'three';
import { XRControllerModelFactory } from 'three/examples/jsm/webxr/XRControllerModelFactory.js';
import { XRHandModelFactory } from 'three/examples/jsm/webxr/XRHandModelFactory.js';
import { url, shared } from './gfx.js'; import { st } from './stato.js'; import { clock } from './tempo.js';
const M = new THREE.Matrix4(), A = new THREE.Vector3(), B = new THREE.Vector3(), O = new THREE.Vector3(), D = new THREE.Vector3(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), R0 = new THREE.Raycaster();
export class Ingressi {
  constructor(app) {
    this.app = app; this.list = new Set(); this.ps = []; this.enabled = true; const { renderer: r, camera } = app; this.last = 'mouse'; this.keys = new Set();
    this.mouse = this.pointer('mouse'); this.mouse.on = false; this.initDom(r.domElement); this.initXR(r); this.pads = [];
  }
  pointer(type, hand) { const p = { type, hand, ray: new THREE.Ray(), tip: null, giu: false, cap: null, over: null, hit: new THREE.Vector3(), dist: 0, armed: new Map(), near: false, buzz: () => { }, on: true, wait: 0 }; this.ps.push(p); return p; }
  // node: oggetto di riferimento, half: semi-lati, off: centro; tocco: si attiva anche spingendolo con la punta del dito
  add(node, half, h, { off = [0, 0, 0], tocco = true, pri = 0, cur = 'pointer', magnete = 0, afferra = false } = {}) { const c = { node, half: new THREE.Vector3(...half), off: new THREE.Vector3(...off), h, tocco, pri, cur, on: true, magnete, afferra }; this.list.add(c); c.free = () => { this.list.delete(c); for (const p of this.ps) { if (p.cap === c) p.cap = null; if (p.over === c) p.over = null; } }; return c; }
  vis(c) { if (!c.on) return false; for (let o = c.node; o; o = o.parent) if (!o.visible) return false; return true; }
  hitBox(c, ray, pad = 0) { M.copy(c.node.matrixWorld).invert(); O.copy(ray.origin).applyMatrix4(M).sub(c.off); D.copy(ray.direction).transformDirection(M); let a = -1e9, b = 1e9; for (const k of ['x', 'y', 'z']) { const h = c.half[k] + pad, d = D[k]; if (Math.abs(d) < 1e-9) { if (Math.abs(O[k]) > h) return null; continue; } let t0 = (-h - O[k]) / d, t1 = (h - O[k]) / d; if (t0 > t1) [t0, t1] = [t1, t0]; a = Math.max(a, t0); b = Math.min(b, t1); if (a > b) return null; } const t = a > 0 ? a : b; if (t < 0) return null; A.copy(D).multiplyScalar(t).add(O).add(c.off).applyMatrix4(c.node.matrixWorld); return A.distanceTo(ray.origin); }
  pick(p) { let best = null, bd = 1e9; for (const c of this.list) { if (!this.vis(c)) continue; const d = this.hitBox(c, p.ray, p.type === 'dito' ? .012 : p.type === 'mouse' ? .003 : .008); if (d === null) continue; const k = d - c.pri * .5; if (k < bd) { bd = k; best = c; p.dist = d; } } if (best) p.hit.copy(p.ray.direction).multiplyScalar(p.dist).add(p.ray.origin); return best; }
  local(c, w, out = B) { return out.copy(w).applyMatrix4(M.copy(c.node.matrixWorld).invert()).sub(c.off); }
  nearest(p, lim) { let best = null, bd = lim; for (const c of this.list) { if (!this.vis(c)) continue; const l = this.local(c, p.tip), s = c.node.matrixWorld.getMaxScaleOnAxis(), d = Math.hypot(Math.max(0, Math.abs(l.x) - c.half.x), Math.max(0, Math.abs(l.y) - c.half.y), Math.max(0, Math.abs(l.z) - c.half.z)) * s; if (d < bd) { bd = d; best = c; } } return best && { c: best, d: bd }; }
  setOver(p, c) { if (p.over === c) return; p.over?.h.via?.(p); p.over = c; c?.h.su?.(p); if (c && p.type !== 'mouse') p.buzz(.12, 8); if (p.type === 'mouse') this.app.renderer.domElement.style.cursor = c ? c.cur : 'grab'; }
  press(p) { if (!this.enabled) return; this.last = p.type; p.giu = true; const c = p.over; if (c) { p.cap = c; p.buzz(.35, 18); c.h.giu?.(p); return true; } return false; }
  release(p) { p.giu = false; const c = p.cap; p.cap = null; if (c) c.h.lascia?.(p); }
  // ---------- aggiornamento di ogni fotogramma
  update(dt) {
    for (const p of this.ps) {
      if (!p.on) { if (p.vis) p.vis.visible = false; continue; } p.near = false;
      if (p.src) { p.src.getWorldPosition(p.ray.origin); p.ray.direction.set(0, 0, -1).applyQuaternion(p.src.getWorldQuaternion(Q)); this.tip(p); if (p.src.visible === false) { this.setOver(p, null); p.vis.visible = false; continue; } }
      if (p.type === 'mouse' && !p.moved && !p.cap) continue;
      if (p.cap) { if (!this.list.has(p.cap)) p.cap = null; else p.cap.h.muovi?.(p); }
      if (!p.cap && this.enabled) {
        let c = null; if (p.tip) { const n = this.nearest(p, .11); if (n) { p.near = true; c = n.c; p.hit.copy(p.tip); p.dist = 0; } this.poke(p); }
        if (!c) c = this.pick(p); this.setOver(p, c);
      }
      if (p.vis) this.drawRay(p);
    }
  }
  poke(p) {
    if (p.giu) return; for (const c of this.list) {
      if (!c.tocco || !this.vis(c)) { p.armed.delete(c); continue; } const l = this.local(c, p.tip), s = c.node.matrixWorld.getMaxScaleOnAxis(), m = .012 / s, inXY = Math.abs(l.x) < c.half.x + m && Math.abs(l.y) < c.half.y + m, z = (l.z - c.half.z) * s, a = p.armed.get(c);
      if (!inXY || z > .06) { if (a) { p.armed.delete(c); c.h.spinta?.(0); } continue; }
      if (z > .008) { p.armed.set(c, 1); c.h.spinta?.(0); } else if (a === 1 && z < .002 && z > -.06) { p.armed.set(c, 2); this.last = p.type; p.hit.copy(p.tip); p.buzz(.6, 22); c.h.giu?.(p); c.h.lascia?.(p); p.wait = clock() + .12; } if (a) c.h.spinta?.(Math.max(0, .008 - z));
    }
  }
  tip(p) { if (p.type === 'mani') { const j = p.handObj.joints?.['index-finger-tip'], t = p.handObj.joints?.['thumb-tip']; if (j?.visible) { p.tip ||= new THREE.Vector3(); j.getWorldPosition(p.tip); if (p.giu && t) p.tip.add(t.getWorldPosition(A)).multiplyScalar(.5); } else p.tip = null; } else { p.tip ||= new THREE.Vector3(); p.tip.copy(p.ray.direction).multiplyScalar(.015).add(p.ray.origin); } }
  drawRay(p) { const v = p.vis, far = !p.near && !p.cap?.afferra, L = p.over || p.cap ? Math.max(.05, p.dist) : 1.1; v.visible = far && !this.app.volo; if (!v.visible) { p.dot.visible = false; return; } v.scale.z = L; p.dot.visible = !!p.over; if (p.over) { p.dot.position.copy(p.hit); p.dot.scale.setScalar(.6 + p.dist * .35); p.dot.lookAt(this.app.head(A)); } v.material.opacity = p.over ? .85 : .28; }
  // ---------- mouse, tastiera, dito
  initDom(el) {
    const p = this.mouse, ndc = new THREE.Vector2(); let sx, sy, look = false, moved = 0, id = null; const cam = this.app.camera;
    const set = e => { const b = el.getBoundingClientRect(); ndc.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2); R0.setFromCamera(ndc, cam); p.ray.copy(R0.ray); p.moved = true; p.on = true; p.type = 'mouse'; p.touch = e.pointerType === 'touch'; };
    el.addEventListener('pointerdown', e => { if (this.app.xr) return; if (id !== null && e.pointerId !== id) return; id = e.pointerId; el.setPointerCapture?.(e.pointerId); set(e); this.setOver(p, this.enabled ? this.pick(p) : null); sx = e.clientX; sy = e.clientY; moved = 0; if (e.button === 2 || !this.press(p)) { look = true; p.giu = false; } this.app.wake(); });
    el.addEventListener('pointermove', e => { if (this.app.xr || (id !== null && e.pointerId !== id)) return; set(e); if (look) { const dx = e.clientX - sx, dy = e.clientY - sy; moved += Math.abs(dx) + Math.abs(dy); sx = e.clientX; sy = e.clientY; const k = p.touch ? .0052 : .0032; this.app.look(dx * k, dy * k); } });
    const up = e => { if (e.pointerId !== id) return; id = null; if (look) { look = false; if (moved < 7) this.app.tapFloor(p); } else this.release(p); if (p.touch) { this.setOver(p, null); p.moved = false; } };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('wheel', e => { e.preventDefault(); const c = p.cap || p.over; if (c?.h.rotella) c.h.rotella(Math.sign(e.deltaY)); else this.app.zoom(e.deltaY); }, { passive: false });
    addEventListener('keydown', e => { if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName)) return; this.keys.add(e.code); this.app.key?.(e); }); addEventListener('keyup', e => this.keys.delete(e.code)); addEventListener('blur', () => this.keys.clear());
  }
  // ---------- controller e mani
  initXR(r) {
    const cf = new XRControllerModelFactory(); cf.path = url('app/xr').replace(/\/$/, ''); const hf = new XRHandModelFactory(); hf.path = url('app/xr/generic-hand/');
    const beam = new THREE.CylinderGeometry(.0016, .0009, 1, 8, 1, true).rotateX(-Math.PI / 2).translate(0, 0, -.5), dotG = new THREE.CircleGeometry(.009, 20);
    for (let i = 0; i < 2; i++) {
      const c = r.xr.getController(i), g = r.xr.getControllerGrip(i), h = r.xr.getHand(i), p = this.pointer('ctrl'); p.on = false; p.src = c; p.handObj = h; this.app.rig.add(c, g, h); c.visible = false;
      p.vis = new THREE.Mesh(beam, new THREE.MeshBasicMaterial({ color: 0xbfe9ff, transparent: true, opacity: .4, depthWrite: false, toneMapped: false })); p.vis.renderOrder = 90; c.add(p.vis); p.dot = new THREE.Mesh(dotG, new THREE.MeshBasicMaterial({ color: 0xffffff, depthTest: false, transparent: true, opacity: .9, toneMapped: false })); p.dot.renderOrder = 95; p.dot.visible = false; this.app.scene.add(p.dot);
      let model; c.addEventListener('connected', e => { const s = e.data; p.on = true; p.hand = s.handedness; p.type = s.hand ? 'mani' : 'ctrl'; p.gp = s.gamepad; p.is = s; const a = s.gamepad?.hapticActuators?.[0]; p.buzz = (k, ms) => { try { a?.pulse?.(k, ms); } catch { } }; if (!s.hand && !model) { model = cf.createControllerModel(g); g.add(model); } if (s.hand && !h.userData.m) { h.userData.m = hf.createHandModel(h, 'mesh'); h.add(h.userData.m); h.traverse(o => { if (o.isMesh) { o.frustumCulled = false; } }); setTimeout(() => h.traverse(o => { if (o.isMesh && o.material) { o.material.color?.set(0xc9d6e2); o.material.roughness = .55; o.frustumCulled = false; } }), 2500); } g.visible = !s.hand; });
      c.addEventListener('disconnected', () => { p.on = false; this.release(p); this.setOver(p, null); p.vis.visible = p.dot.visible = false; p.gp = null; });
      c.addEventListener('selectstart', () => { if (clock() < p.wait) return; p.sel = true; if (!this.press(p)) this.app.selFloor(p, true); }); c.addEventListener('selectend', () => { p.sel = false; if (p.cap) this.release(p); else this.app.selFloor(p, false); p.giu = false; }); c.addEventListener('squeezestart', () => { if (!p.giu && p.type === 'ctrl') this.press(p); }); c.addEventListener('squeezeend', () => { if (p.cap) this.release(p); p.giu = false; });
    }
  }
}
// ---------- aiuti geometrici per i trascinamenti
export function rayPlane(p, node, out, nAxis = 'z', off = 0) { // intersezione del raggio (o della punta del dito) col piano locale del nodo: coordinate locali
  M.copy(node.matrixWorld).invert(); if (p.near || (p.cap?.afferra && p.tip && p.type !== 'mouse' && p.presoVicino)) return out.copy(p.tip).applyMatrix4(M); O.copy(p.ray.origin).applyMatrix4(M); D.copy(p.ray.direction).transformDirection(M); const t = (off - O[nAxis]) / (D[nAxis] || 1e-9); return t > 0 && t < 60 ? out.copy(D).multiplyScalar(t).add(O) : null;
}
