// Quaranta numeri di prova per ogni livello: nessuno deve partire gia' risolto, nessun testo puo' mancare o essere in una lingua sola.
import { apri, MONDI } from './gioco.mjs'; let ko = 0, tot = 0;
for (const mondo of process.argv[2] ? [process.argv[2]] : MONDI) {
  const g = await apri({ q: 'w=' + mondo }), ids = await g.p.evaluate(() => BIT.app.m.st.map(s => s.id));
  for (const id of ids) { await g.p.evaluate(id => { const a = BIT.app, s = a.m.st.find(x => x.id === id); a.oss(s, a.rig.position); a.vai_staz(); }, id); for (const lv of [1, 2, 3]) { const R = await g.p.evaluate(([id, lv]) => { const a = BIT.app, s = a.m.attiva(), out = []; if (s.libera && lv > 1) return out; const T = (n, f) => { const t = typeof f === 'function' ? f() : f; if (!Array.isArray(t) || t.length !== 2 || t.some(x => typeof x !== 'string' || !x || /undefined|\[object|\u2014/.test(x))) out.push(n + ' ' + JSON.stringify(t)); }; for (let k = 0; k < 40; k++) { a.seme = 1000 + k; s.inizia(lv); const P = s.P, q = P.ok(false); if (!s.libera && (q === true || (q === 'altro' && P.giro))) out.push('gia risolto, seme ' + a.seme); T('testo', P.testo); (P.aiuti || []).forEach(h => T('aiuto', h)); if (!s.libera) T('spiega', P.spiega); s.disegna(); } return out; }, [id, lv]); tot += 40; for (const r of new Set(R)) { ko++; console.log('KO', id, 'livello', lv, r.slice(0, 200)); } } }
  await g.chiudi(); console.log(mondo, 'fatto');
}
console.log(ko ? ko + ' problemi' : `tutto giusto: ${tot} prove`); process.exit(ko ? 1 : 0);
