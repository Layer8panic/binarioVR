// Attrezzi condivisi dalle macchine: mosse automatiche (aiuto "te lo mostro" e prove), prove a piu' giri, conti in colonna sulla stele.
import { Nodo } from '../core/batch.js'; import * as B from '../core/bits.js'; import qrcode from 'qrcode-generator'; import { T, L } from '../core/stato.js';
export const tt = (a, b) => T([a, b]), somma = (v, n) => { const p = B.powers(v, n); return p.length ? p.join(' + ') : '0'; }, spazi = s => B.nib(s), sg = v => String(v).replace('-', '−'), sgp = v => (v > 0 ? '+' : '') + sg(v), vir = v => String(v).replace('.', L() ? '.' : ',');
export const fraz = (x, frac) => vir(+(x / 2 ** frac).toFixed(8));
export const par = s => v => v < 0 ? `(${sg(v)})` : String(v);
// porta un registro al valore giusto un bit alla volta
export const passoBit = (reg, v) => { for (const b of reg.b) { const q = Math.floor(v / 2 ** (reg.n - 1 - reg.b.indexOf(b))) % 2; if (b.value !== q) { b.clic(); return true; } } return false; };
export const passoCifre = (num, v) => { const m = Math.abs(v); if (num.sg && num.sg.value !== (v < 0 ? 1 : 0)) { num.sg.clic(); return true; } const s = String(m).padStart(num.d.length, '0'); for (let i = 0; i < num.d.length; i++) if (num.d[i].value !== +s[i]) { num.d[i].set(+s[i]); num.d[i].onchange?.(); return true; } return false; };
export const passoLeva = (l, v) => { if (l.value === v) return false; l.clic(v); return true; };
export const passoCursore = (c, v) => { if (c.value === v) return false; c.vai(v); return true; };
// gettoni nelle nicchie: want[i] = dato voluto nella nicchia i (undefined = vuota)
export const passoGettoni = (nic, tk, want) => { for (let i = 0; i < nic.length; i++) { const g = nic[i].get?.dato; if (g === want[i]) continue; if (nic[i].get) { nic[i].get.clic(null); return true; } if (want[i] === undefined) continue; const t = tk.find(t => t.dato === want[i] && (!t.nic || want[nic.indexOf(t.nic)] !== t.dato)); if (!t) return false; t.clic(nic[i]); return true; } return false; };
// prova a piu' giri: ogni conferma giusta porta al giro dopo, l'ultima chiude il livello
export function giri(S, dati, crea) {
  let i = 0, n = new Nodo(S.liv), p = crea(dati[0], n, 0); const P = { get giro() { return dati.length > 1 ? [i + 1, dati.length] : null; } }; for (const k of ['testo', 'errori', 'aiuti', 'spiega', 'auto']) Object.defineProperty(P, k, { get: () => p[k] }); for (const k of ['traccia', 'lettura', 'guarda', 'passo', 'vivo', 'sbaglio', 'vinto']) P[k] = (...a) => p[k]?.(...a);
  P.ok = vero => { const r = p.ok(vero); if (r !== true || i === dati.length - 1) return r; if (!vero) return 'altro'; const msg = p.spiega; p.vinto?.(); i++; const v = n; n = new Nodo(S.liv); v.free(); p = crea(dati[i], n, i); S.passi = 0; p.vivo?.(); return { passo: true, msg }; }; return P;
}
// conto in colonna: righe = [{v, op, d, col}], tutte allineate sui bit
export function colonna(b, a, righe, n, { s = null, y = a.y + 6, dx = 0 } = {}) { const z = s || Math.min(66, (a.w - 230) / (n * 1.14 + Math.floor((n - 1) / 4) * .34)), cx = b.w / 2 - 40 + dx; for (const r of righe) { if (r.linea) { b.line([[cx - (n * z * 1.14 + z) / 2 - 20, y + 4], [cx + (n * z * 1.14 + z) / 2 + 10, y + 4]], b.tema.ink, 4); y += 18; continue; } const q = b.bits(Array.isArray(r.v) ? r.v : B.toBits(r.v, n), cx, y, z, { col: r.col, labs: r.labs, hots: r.hots, dim: b.tema.dim }); if (r.op) b.riga(r.op, cx - q.W / 2 - z * .75, y + z * .78, z * .85, { f: 'm', w: 700, al: 0, col: b.tema.dim2 }); if (r.d !== undefined) b.riga(String(r.d), cx + q.W / 2 + z * .35, y + z * .74, z * .62, { f: 'm', w: 700, col: r.col || b.tema.dim2 }); y += z * 1.16; } return y; }
// codice QR disegnato sulla stele (nel visore si inquadra con il telefono, da uno schermo pure)
const QC = new Map(); export function qrMat(t) { let q = QC.get(t); if (!q) { q = qrcode(0, 'L'); q.addData(t); q.make(); QC.set(t, q); if (QC.size > 12) QC.delete(QC.keys().next().value); } return q; }
export function disegnaQr(b, t, x, y, s) { const q = qrMat(t), n = q.getModuleCount(), m = s / (n + 6), c = b.x; b.rect(x, y, s, s, 12, '#ffffff'); c.fillStyle = '#05080c'; for (let r = 0; r < n; r++) for (let k = 0; k < n; k++) if (q.isDark(r, k)) c.fillRect(x + (k + 3) * m, y + (r + 3) * m, m + .6, m + .6); b.dirty = true; }
