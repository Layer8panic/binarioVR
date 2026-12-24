// Animazioni e attese: tutto passa dal tempo del gioco, cosi' le prove automatiche possono accelerarlo.
export const ease = { lin: t => t, io: t => t < .5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2, out: t => 1 - (1 - t) ** 3, in: t => t * t * t, back: t => { const c = 1.70158; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; }, el: t => t === 0 ? 0 : t === 1 ? 1 : 2 ** (-9 * t) * Math.sin((t * 8 - .75) * 2.0944) + 1, bounce: t => { const n = 7.5625, d = 2.75; return t < 1 / d ? n * t * t : t < 2 / d ? n * (t -= 1.5 / d) * t + .75 : t < 2.5 / d ? n * (t -= 2.25 / d) * t + .9375 : n * (t -= 2.625 / d) * t + .984375; } };
let now = 0; const L = new Set(), F = new Set();
export const clock = () => now;
export function step(dt) { now += dt; for (const a of [...L]) { if (a.dead) { L.delete(a); continue; } a.t += dt; if (a.t < a.wait) continue; const k = a.d <= 0 ? 1 : Math.min(1, (a.t - a.wait) / a.d); a.f?.(a.e(k), k); if (k >= 1) { L.delete(a); a.res(true); } } for (const f of [...F]) f(dt, now); }
// anim(durata, k => ..., {e: curva, wait, key: annulla quella con la stessa chiave}) -> promessa (con .stop())
const keys = new Map();
export function anim(d, f, { e = ease.io, wait = 0, key } = {}) { let res; const p = new Promise(r => res = r), a = { t: 0, d, f, e, wait, res: v => res(v), dead: false }; if (key) { keys.get(key)?.stop(); keys.set(key, { stop() { a.dead = true; } }); } p.stop = () => { a.dead = true; }; L.add(a); return p; }
export const attendi = s => anim(s, null);
export const every = f => { F.add(f); return () => F.delete(f); };
export const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const moveTo = (o, x, y, z, d = .5, opt = {}) => { const p = o.position.clone(); return anim(d, k => o.position.set(lerp(p.x, x, k), lerp(p.y, y, k) + (opt.arc || 0) * 4 * k * (1 - k), lerp(p.z, z, k)), { key: o.uuid + 'p', ...opt }); };
export const rotTo = (o, ax, v, d = .4, opt = {}) => { const r = o.rotation[ax]; return anim(d, k => { o.rotation[ax] = lerp(r, v, k); }, { key: o.uuid + ax, ...opt }); };
export const scaleTo = (o, v, d = .3, opt = {}) => { const s = o.scale.x; return anim(d, k => o.scale.setScalar(Math.max(1e-4, lerp(s, v, k))), { key: o.uuid + 's', ...opt }); };
export function clearAll() { for (const a of L) a.dead = true; L.clear(); keys.clear(); }
