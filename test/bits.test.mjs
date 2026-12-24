// node test/bits.test.mjs : verifica la matematica contro calcoli indipendenti (BigInt, DataView, valori noti)
import * as B from '../src/core/bits.js'; import assert from 'node:assert/strict';
let n = 0; const eq = (a, b, m) => { n++; assert.deepEqual(a, b, m); };
for (let a = 0; a < 256; a++) {
  eq(B.bin(a, 8), a.toString(2).padStart(8, '0')); eq(B.fromBits(B.toBits(a, 8)), a); eq(B.powers(a, 8).reduce((x, y) => x + y, 0), a); eq(B.s2(a, 8), new Int8Array([a])[0]); eq(B.s2(B.neg(a, 8), 8), a === 128 ? -128 : (-B.s2(a, 8)) + 0 || 0); eq(B.popcount(a), a.toString(2).split('1').length - 1);
  eq(B.encSM(B.sm(a, 8), 8) === a || a === 128, true); eq(B.enc1(B.c1(a, 8), 8) === a || a === 255, true); eq(B.bias(a, 8), a - 127); eq(B.rol(a, 3, 8), ((a << 3) | (a >> 5)) & 255); eq(B.ror(B.rol(a, 5, 8), 5, 8), a); eq(B.asr(a, 2, 8), new Int8Array([a])[0] >> 2 & 255);
  for (let b = 0; b < 256; b++) {
    const r = B.add(a, b, 8), S = B.s2(a, 8) + B.s2(b, 8); eq(r.s, (a + b) & 255); eq(r.C, a + b > 255 ? 1 : 0); eq(r.V, S > 127 || S < -128 ? 1 : 0); eq(B.fromBits(r.cols.map(c => c.s).reverse()), r.s);
    const s = B.sub(a, b, 8), D = B.s2(a, 8) - B.s2(b, 8); eq(s.s, (a - b) & 255); eq(s.borrow, a < b ? 1 : 0); eq(s.V, D > 127 || D < -128 ? 1 : 0); eq(B.subBorrow(a, b, 8).B, a < b ? 1 : 0); eq(B.fromBits(B.subBorrow(a, b, 8).cols.map(c => c.s).reverse()), s.s);
    eq(B.mul(a, b, 8).p, a * b); eq(B.booth(a, b, 8).p, B.s2(a, 8) * B.s2(b, 8) + 0 || 0, `booth ${a} ${b}`);
    if (b) { const d = B.div(a, b, 8), q = B.divNR(a, b, 8); eq([d.q, d.r], [Math.floor(a / b), a % b]); eq([q.q, q.r], [d.q, d.r], `NR ${a}/${b}`); }
    eq(B.op('NAND', a, b), ~(a & b) & 255); eq(B.op('XNOR', a, b), ~(a ^ b) & 255);
  }
}
// IEEE 754: tutti i 65536 FP16, e FP32 contro DataView
for (let x = 0; x < 65536; x++) { const d = B.un16(x); if (d.kind === 'nan') { eq(Number.isNaN(d.value), true); continue; } eq(B.fp16(d.value), x, 'fp16 ' + x); }
{ const dv = new DataView(new ArrayBuffer(4)), r = B.rng(5); for (let i = 0; i < 20000; i++) { const u = (r() * 2 ** 32) >>> 0; dv.setUint32(0, u); const v = dv.getFloat32(0), d = B.un32(u); if (Number.isNaN(v)) { eq(d.kind, 'nan'); continue; } eq(Object.is(d.value, v), true); eq(B.fp32(v), u); const w = (r() - .5) * 10 ** r.int(-40, 38); dv.setFloat32(0, w); eq(B.fp32(w), dv.getUint32(0)); } }
eq(B.fp32(0.15625), 0x3E200000); eq(B.fp16(-6.25), 0b1100011001000000); eq(B.fp16(1.5), 0b0011111000000000); eq(B.un16(1).value, 2 ** -24); eq(B.fp16(65504), 0x7BFF); eq(B.fp16(65520), 0x7C00);
// ALU: flag
eq(B.alu('ADD', 127, 1, 8), { r: 128, hi: null, Z: 0, N: 1, C: 0, V: 1 }); eq(B.alu('SUB', 5, 9, 8), { r: 252, hi: null, Z: 0, N: 1, C: 0, V: 0 }); eq(B.alu('SUB', 9, 5, 8).C, 1); eq(B.alu('LSL', 0x81, 1, 8), { r: 2, hi: null, Z: 0, N: 0, C: 1, V: 0 }); eq(B.alu('MUL', 200, 3, 8).hi, 2); eq(B.alu('DIV', 7, 0, 8).err, 'div0'); eq(B.alu('MUL', 65535, 65535, 16), { r: 1, hi: 65534, Z: 0, N: 0, C: 1, V: 1 }); eq(B.alu('ASR', 0x80, 9, 8).r, 255);
// reti
eq(B.ipStr(B.subnet(B.ip('192.168.1.77'), 26).net), '192.168.1.64'); eq(B.ipStr(B.subnet(B.ip('192.168.1.77'), 26).bc), '192.168.1.127'); eq(B.subnet(B.ip('10.0.0.5'), 24).hosts, 254); eq(B.ipStr(B.cidrMask(20)), '255.255.240.0'); eq(B.prefixFor(50), 26); eq(B.prefixFor(62), 26); eq(B.prefixFor(63), 25); eq(B.subnet(B.ip('255.1.2.3'), 0).size, 2 ** 32); eq(B.prefixFor(500), 23);
// errori
eq(B.crc(0b11010011101100, 14, 0b1011, 4).rem, 0b100); for (let d = 0; d < 256; d++) { const c = B.crc(d, 8, 0b1011, 4); eq(B.crcCheck(c.frame, 11, 0b1011, 4), 0); for (let i = 0; i < 11; i++) eq(B.crcCheck(B.xorBig(c.frame, 2 ** i), 11, 0b1011, 4) !== 0, true); }
for (let d = 0; d < 16; d++) { const w = B.hamming(B.toBits(d, 4)); eq(B.syndrome(w), 0); for (let i = 0; i < 7; i++) { const e = [...w]; e[i] ^= 1; eq(B.syndrome(e), i + 1); for (let j = i + 1; j < 8; j++) { const p = [...w, w.reduce((x, y) => x ^ y)]; p[i] ^= 1; eq(B.secded(p), { single: i + 1 }); p[j] ^= 1; eq(B.secded(p), { double: true }); } } }
eq(B.checksum8([0x45, 0x10]) , 0xAA); { const a = [18, 200, 99]; eq(B.checksum8([...a, B.checksum8(a)]), 0); }
// codifiche
eq(B.utf8('è'), [0xC3, 0xA8]); eq(B.utf8('A'), [65]); eq(B.utf8('€'), [0xE2, 0x82, 0xAC]); eq(B.utf8Bytes(0x1F600), 4); eq(B.unrle(B.rle('WWWBBW')), 'WWWBBW'); eq(B.blend([255, 0, 0], [0, 0, 255], 128), [128, 0, 127]); eq(B.xorBytes(B.xorBytes([1, 2, 3], [9, 8]), [9, 8]), [1, 2, 3]);
eq(B.alias(700, 1000), 300); eq(B.alias(300, 1000), 300); eq(B.pcmRate(44100, 16, 2), 1411200); eq(B.quant(-1, 4), 0); eq(B.quant(1, 4), 15); eq(B.swapBytes(0x12345678, 4), 0x78563412);
// CPU del droide
{ const r = B.cpu([0x16, 0x80, 0x90, 0x12, 0x80, 0xA0, 0xF0]); eq([r.box, r.pos, r.halted, r.err], [2, 2, true, null]); eq(B.cpu([0x90]).err, 'vuoto'); eq(B.cpu([0x13, 0x31, 0xB1, 0xF0]).halted, true); eq(B.cpu([0x11, 0xB1]).err, 'ciclo'); }
// percorsi di spostamento
eq(B.shiftPath(0b1, 0b100, ['LSL']), ['LSL', 'LSL']); eq(B.shiftPath(0b1, 0b10000000, ['ROL', 'ROR']), ['ROR']); eq(B.shiftPath(1, 3, ['LSL']), null);
console.log('ok,', n, 'verifiche');
