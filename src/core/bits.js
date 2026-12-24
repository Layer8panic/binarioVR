// Matematica del binario. Nessuna dipendenza: e' il modulo che decide se una risposta e' giusta.
// I numeri a n bit sono sempre interi senza segno 0..2^n-1; il segno si legge con s2(), sm(), c1(), bias().
export const mask = n => n >= 32 ? 0xFFFFFFFF : (1 << n >>> 0) - 1 >>> 0;
export const trunc = (x, n) => n >= 32 ? x >>> 0 : (x & mask(n)) >>> 0;
export const bit = (x, i) => (x >>> i) & 1;
export const bin = (x, n) => trunc(x, n).toString(2).padStart(n, '0');
export const nib = s => s.replace(/(?=(....)+$)/g, ' ').trim();
export const hex = (x, d = 2) => (x >>> 0).toString(16).toUpperCase().padStart(d, '0');
export const oct = (x, d = 0) => (x >>> 0).toString(8).padStart(d, '0');
export const fromBits = a => a.reduce((s, b) => (s << 1 | b) >>> 0, 0);               // a[0] = MSB
export const toBits = (x, n) => Array.from({ length: n }, (_, i) => bit(x, n - 1 - i));  // [0] = MSB
export const powers = (x, n) => { const r = []; for (let i = n - 1; i >= 0; i--) if (bit(x, i)) r.push(2 ** i); return r; };
export const popcount = x => { let c = 0; x >>>= 0; while (x) { x = (x & (x - 1)) >>> 0; c++; } return c; };
export const parity = x => popcount(x) & 1;
export const isPow2 = x => x > 0 && (x & (x - 1)) === 0;
export const msb = x => 31 - Math.clz32(x);
export const swapBytes = (x, bytes) => { let r = 0; for (let i = 0; i < bytes; i++) r = (r << 8 | (x >>> (8 * i)) & 255) >>> 0; return r; };
// ---- quattro letture dello stesso schema di bit
export const s2 = (x, n) => bit(x, n - 1) ? trunc(x, n) - 2 ** n : trunc(x, n);                        // complemento a 2
export const c1 = (x, n) => bit(x, n - 1) ? -trunc(~x, n) : trunc(x, n);                               // complemento a 1 (11..1 = -0)
export const sm = (x, n) => { const m = trunc(x, n - 1); return bit(x, n - 1) ? -m : m; };            // modulo e segno (10..0 = -0)
export const bias = (x, n, b = 2 ** (n - 1) - 1) => trunc(x, n) - b;                                   // eccesso b
export const enc2 = (v, n) => trunc(v, n);
export const enc1 = (v, n) => v < 0 ? trunc(~(-v), n) : v;
export const encSM = (v, n) => v < 0 ? (2 ** (n - 1) | -v) >>> 0 : v;
export const encBias = (v, n, b = 2 ** (n - 1) - 1) => v + b;
export const neg = (x, n) => trunc(~x + 1, n);
// ---- virgola fissa
export const fix = (x, frac) => x / 2 ** frac;
export const toFix = (v, frac) => Math.round(v * 2 ** frac);
// ---- IEEE 754 (metodo generale: e bit di esponente, m di mantissa)
export function fpDecode(x, e, m) {
  const s = bit(x, e + m), E = trunc(x >>> m, e), M = trunc(x, m), B = 2 ** (e - 1) - 1, top = 2 ** e - 1, sg = s ? -1 : 1;
  if (E === top) return { s, E, M, B, kind: M ? 'nan' : 'inf', value: M ? NaN : sg * Infinity };
  if (E === 0) return { s, E, M, B, kind: M ? 'sub' : 'zero', exp: 1 - B, frac: M / 2 ** m, value: sg * M / 2 ** m * 2 ** (1 - B) };
  return { s, E, M, B, kind: 'norm', exp: E - B, frac: 1 + M / 2 ** m, value: sg * (1 + M / 2 ** m) * 2 ** (E - B) };
}
export function fpEncode(v, e, m) {
  const B = 2 ** (e - 1) - 1, top = 2 ** e - 1, S = (v < 0 || Object.is(v, -0)) ? 1 : 0, sh = 2 ** (e + m), a = Math.abs(v);
  if (Number.isNaN(v)) return top * 2 ** m + 2 ** (m - 1);
  if (a === Infinity) return S * sh + top * 2 ** m;
  if (a === 0) return S * sh;
  let x = Math.floor(Math.log2(a)); if (2 ** x > a) x--; if (2 ** (x + 1) <= a) x++;
  const rne = q => { const f = Math.floor(q), d = q - f; return d > .5 || (d === .5 && f % 2) ? f + 1 : f; };   // al pari piu' vicino
  if (x < 1 - B) { const M = rne(a / 2 ** (1 - B - m)); return S * sh + M; }
  let M = rne((a / 2 ** x - 1) * 2 ** m); if (M === 2 ** m) { M = 0; x++; }
  return x > B ? S * sh + top * 2 ** m : S * sh + (x + B) * 2 ** m + M;
}
export const fp16 = v => fpEncode(v, 5, 10), un16 = x => fpDecode(x, 5, 10), fp32 = v => fpEncode(v, 8, 23), un32 = x => fpDecode(x, 8, 23);
// ---- aritmetica passo passo. Colonna 0 = LSB
export function add(a, b, n, cin = 0) {
  const cols = []; let c = cin;
  for (let i = 0; i < n; i++) { const x = bit(a, i), y = bit(b, i), t = x + y + c; cols.push({ i, a: x, b: y, cin: c, s: t & 1, cout: t >> 1, p: x ^ y, g: x & y }); c = t >> 1; }
  const s = trunc(a + b + cin, n), V = bit(a, n - 1) === bit(b, n - 1) && bit(s, n - 1) !== bit(a, n - 1) ? 1 : 0;
  return { s, cols, C: c, V, Z: s === 0 ? 1 : 0, N: bit(s, n - 1), full: trunc(a, n) + trunc(b, n) + cin };
}
export function subBorrow(a, b, n) {
  const cols = []; let c = 0;
  for (let i = 0; i < n; i++) { const x = bit(a, i), y = bit(b, i), t = x - y - c; cols.push({ i, a: x, b: y, cin: c, s: t & 1, cout: t < 0 ? 1 : 0 }); c = t < 0 ? 1 : 0; }
  return { s: trunc(a - b, n), cols, B: c };
}
export const sub = (a, b, n) => { const r = add(a, trunc(~b, n), n, 1); return { ...r, nb: trunc(~b, n), borrow: r.C ? 0 : 1 }; };
export function mul(m, q, n) {                                  // shift-and-add: un passo per bit del moltiplicatore
  const steps = []; let acc = 0; for (let i = 0; i < n; i++) { const b = bit(q, i), part = b ? m * 2 ** i : 0; acc += part; steps.push({ i, b, part, acc }); } return { p: acc, steps };
}
export function booth(m, q, n) {                                // m,q in complemento a 2 a n bit; A tiene un bit in piu' (serve quando m = -2^(n-1))
  const M = s2(m, n), w = n + 1, steps = []; let A = 0, Q = trunc(q, n), q1 = 0;
  for (let k = 0; k < n; k++) {
    const pair = (Q & 1) << 1 | q1, op = pair === 2 ? '-' : pair === 1 ? '+' : '0', A0 = trunc(A, n); if (op === '-') A = trunc(A - M, w); else if (op === '+') A = trunc(A + M, w);
    const A1 = trunc(A, n); q1 = Q & 1; Q = trunc((A & 1) << (n - 1) | Q >>> 1, n); A = trunc(s2(A, w) >> 1, w); steps.push({ k, pair, op, A0, A1, A: trunc(A, n), Q, q1 });
  }
  return { p: s2(trunc(A, n) * 2 ** n + Q, 2 * n) + 0, steps };
}
export function div(a, d, n) {                                  // restoring: dal bit piu' alto
  const steps = []; let R = 0, Q = 0; if (!d) return { err: true, steps, q: 0, r: 0 };
  for (let i = n - 1; i >= 0; i--) { const R0 = R * 2 + bit(a, i), T = R0 - d, b = T >= 0 ? 1 : 0; R = b ? T : R0; Q = Q * 2 + b; steps.push({ i, down: bit(a, i), R0, T, b, R, Q }); }
  return { q: Q, r: R, steps };
}
export function divNR(a, d, n) {                                // non-restoring: somma o sottrae secondo il segno del resto
  const steps = []; let R = 0, Q = 0; if (!d) return { err: true, steps, q: 0, r: 0 };
  for (let i = n - 1; i >= 0; i--) { const op = R >= 0 ? '-' : '+', R0 = R * 2 + bit(a, i), T = op === '-' ? R0 - d : R0 + d, b = T >= 0 ? 1 : 0; R = T; Q = Q * 2 + b; steps.push({ i, down: bit(a, i), op, R0, T, b, R, Q }); }
  const fixup = R < 0; if (fixup) R += d; return { q: Q, r: R, steps, fixup };
}
// ---- bitwise
export const OPS = { AND: (a, b) => a & b, OR: (a, b) => a | b, XOR: (a, b) => a ^ b, NAND: (a, b) => ~(a & b), NOR: (a, b) => ~(a | b), XNOR: (a, b) => ~(a ^ b), NOT: a => ~a };
export const op = (k, a, b, n = 8) => trunc(OPS[k](a, b), n);
export const lsl = (x, k, n) => trunc(x * 2 ** k, n), lsr = (x, k, n) => trunc(x, n) >>> k, asr = (x, k, n) => trunc(s2(x, n) >> k, n);
export const rol = (x, k, n) => { k = ((k % n) + n) % n; return k ? trunc(trunc(x, n) * 2 ** k, n) | trunc(x, n) >>> (n - k) : trunc(x, n); }, ror = (x, k, n) => rol(x, n - (k % n), n);
export const shiftOp = { LSL: lsl, LSR: lsr, ASR: asr, ROL: rol, ROR: ror };
// cammino piu' corto da a a b con le mosse di spostamento di 1 posto
export function shiftPath(a, b, moves, n = 8, max = 8) {
  const q = [[a, []]], seen = new Set([a]); while (q.length) { const [x, p] = q.shift(); if (x === b) return p; if (p.length >= max) continue; for (const m of moves) { const y = shiftOp[m](x, 1, n); if (!seen.has(y)) { seen.add(y); q.push([y, [...p, m]]); } } } return null;
}
// ---- ALU con flag, come in una CPU vera (C dopo una sottrazione = "nessun prestito")
export function alu(k, a, b, n, cin = 0) {
  a = trunc(a, n); b = trunc(b, n); let r = 0, C = 0, V = 0, hi = null; const sh = b % (2 * n);
  if (k === 'ADD' || k === 'ADC') { const t = add(a, b, n, k === 'ADC' ? cin : 0); r = t.s; C = t.C; V = t.V; }
  else if (k === 'SUB') { const t = sub(a, b, n); r = t.s; C = t.C; V = t.V; }
  else if (k === 'MUL') { const p = a * b; r = p % 2 ** n; hi = Math.floor(p / 2 ** n); C = V = hi ? 1 : 0; }
  else if (k === 'DIV') { if (!b) return { r: mask(n), hi: a, err: 'div0', Z: 0, N: 1, C: 0, V: 1 }; r = Math.floor(a / b); hi = a % b; }
  else if (k in shiftOp) { r = k === 'ROL' || k === 'ROR' ? shiftOp[k](a, sh, n) : sh >= n ? (k === 'ASR' && bit(a, n - 1) ? mask(n) : 0) : shiftOp[k](a, sh, n); if (sh) C = k === 'LSL' ? (sh <= n ? bit(a, n - sh) : 0) : k === 'ROL' ? bit(r, 0) : k === 'ROR' ? bit(r, n - 1) : sh <= n ? bit(a, sh - 1) : k === 'ASR' ? bit(a, n - 1) : 0; }
  else r = op(k, a, b, n);
  return { r, hi, Z: r === 0 ? 1 : 0, N: bit(r, n - 1), C, V };
}
// ---- codifiche
export const utf8 = s => [...new TextEncoder().encode(s)];
export const utf8Bytes = cp => cp < 0x80 ? 1 : cp < 0x800 ? 2 : cp < 0x10000 ? 3 : 4;
export const rle = s => (s.match(/(.)\1*/g) || []).map(r => [r.length, r[0]]);
export const unrle = a => a.map(([n, c]) => c.repeat(n)).join('');
export const blend = (src, dst, a) => src.map((c, i) => Math.round((c * a + dst[i] * (255 - a)) / 255));
export const xorBytes = (d, k) => d.map((b, i) => b ^ k[i % k.length]);
// ---- reti
export const ip = s => s.split('.').reduce((r, x) => (r * 256 + +x) >>> 0, 0), ipStr = x => [24, 16, 8, 0].map(s => (x >>> s) & 255).join('.');
export const cidrMask = p => p === 0 ? 0 : (0xFFFFFFFF << (32 - p)) >>> 0;
export function subnet(addr, p) { const m = cidrMask(p), net = (addr & m) >>> 0, bc = (net | ~m) >>> 0, size = 2 ** (32 - p); return { mask: m, net, bc, size, hosts: p >= 31 ? (p === 31 ? 2 : 1) : size - 2, first: p >= 31 ? net : net + 1, last: p >= 31 ? bc : bc - 1 }; }
export const prefixFor = hosts => { for (let p = 30; p >= 0; p--) if (2 ** (32 - p) - 2 >= hosts) return p; return 0; };
// ---- controllo degli errori
export function crc(data, dn, poly, pn) {                        // pn = numero di bit del polinomio; resto a pn-1 bit
  const k = pn - 1, steps = []; let r = data * 2 ** k; for (let i = dn - 1; i >= 0; i--) { const on = Math.floor(r / 2 ** (i + k)) % 2, r0 = r; if (on) r = xorBig(r, poly * 2 ** i); steps.push({ i, on, r0, r }); } return { rem: r, steps, frame: data * 2 ** k + r };
}
export const xorBig = (a, b) => { const H = 2 ** 26; return (Math.floor(a / H) ^ Math.floor(b / H)) * H + ((a % H) ^ (b % H)); };
export const crcCheck = (frame, fn, poly, pn) => { let r = frame; for (let i = fn - pn; i >= 0; i--) if (Math.floor(r / 2 ** (i + pn - 1)) % 2) r = xorBig(r, poly * 2 ** i); return r; };
export const checksum8 = a => trunc(~a.reduce((s, x) => { s += x; return (s & 255) + (s >> 8); }, 0), 8);
export function hamming(d) {                                     // d = [d1,d2,d3,d4] -> parola [p1,p2,d1,p4,d2,d3,d4], posizioni 1..7
  const [a, b, c, e] = d; return [a ^ b ^ e, a ^ c ^ e, a, b ^ c ^ e, b, c, e];
}
export const syndrome = w => { let s = 0; w.forEach((b, i) => { if (b) s ^= i + 1; }); return s; };
export const HGROUP = { 1: [1, 3, 5, 7], 2: [2, 3, 6, 7], 4: [4, 5, 6, 7] };
export function secded(w8) {                                     // 7 bit di Hamming + parita' totale in coda
  const s = syndrome(w8.slice(0, 7)), P = w8.reduce((x, y) => x ^ y, 0); return !s && !P ? { ok: true } : P ? { single: s || 8 } : { double: true };
}
// ---- audio PCM
export const quant = (v, b) => Math.max(0, Math.min(2 ** b - 1, Math.round((v + 1) / 2 * (2 ** b - 1)))), dequant = (q, b) => q / (2 ** b - 1) * 2 - 1;
export const alias = (f, fs) => { const m = ((f % fs) + fs) % fs; return m > fs / 2 ? fs - m : m; };
export const pcmRate = (fs, b, ch) => fs * b * ch;
// ---- piccola CPU a 8 bit: 4 bit di istruzione, 4 di operando
export const ISA = { 0: 'NOP', 1: 'LDI', 2: 'ADD', 3: 'SUB', 4: 'AND', 5: 'OR', 6: 'XOR', 7: 'SHL', 8: 'MOV', 9: 'PRESA', 10: 'LASCIA', 11: 'JNZ', 15: 'HALT' };
export function cpu(prog, st = {}, max = 200) {                   // il droide: A accumulatore, pos posizione sul binario, box pacco in mano
  let { A = 0, pos = 0, hold = false, box = 6, len = 8 } = st, pc = 0; const log = []; let halted = false, err = null;
  for (let k = 0; k < max && !halted; k++) {
    if (pc >= prog.length) { err = 'fine'; break; }
    const w = prog[pc], o = w >> 4, x = w & 15, at = pc; pc++;
    if (o === 1) A = x; else if (o === 2) A = trunc(A + x, 8); else if (o === 3) A = trunc(A - x, 8); else if (o === 4) A &= x; else if (o === 5) A |= x; else if (o === 6) A ^= x; else if (o === 7) A = lsl(A, x, 8);
    else if (o === 8) { pos = s2(A, 8); if (pos < 0 || pos >= len) { err = 'fuori'; } } else if (o === 9) { if (pos === box && !hold) { hold = true; box = -1; } else err = 'vuoto'; } else if (o === 10) { if (hold) { hold = false; box = pos; } else err = 'mano'; }
    else if (o === 11) { if (A !== 0) pc = x; } else if (o === 15) halted = true; else if (o !== 0) err = 'opcode';
    log.push({ pc: at, w, o, x, A, pos, hold, box, err }); if (err) break;
  }
  return { A, pos, hold, box, halted, err: err || (halted ? null : 'ciclo'), log };
}
// ---- macchina a stati del semaforo: 00 rosso, 01 verde, 10 giallo; ingressi: t = tempo scaduto, p = pedone
export const FSM = { names: ['ROSSO', 'VERDE', 'GIALLO', '-'], next: (s, t, p) => s === 0 ? (t && !p ? 1 : 0) : s === 1 ? (t || p ? 2 : 1) : s === 2 ? (t ? 0 : 2) : 0 };
// ---- generatore casuale ripetibile (stesso seme = stessa prova per tutta la classe)
export function rng(seed) { let s = seed >>> 0 || 1; const f = () => { s = Math.imul(s ^ s >>> 15, 1 | s); s = s + Math.imul(s ^ s >>> 7, 61 | s) ^ s; return ((s ^ s >>> 14) >>> 0) / 4294967296; }; f.int = (a, b) => a + Math.floor(f() * (b - a + 1)); f.pick = a => a[Math.floor(f() * a.length)]; f.shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(f() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }; return f; }
