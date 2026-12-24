// Partita automatica: gioca ogni livello di ogni macchina con la "prossima mossa giusta" e controlla che venga accettato.
//   node test/partita.mjs [mondo] [macchina]
import { apri, MONDI } from './gioco.mjs'; const [m0, s0] = process.argv.slice(2); let ko = 0, tot = 0;
for (const mondo of m0 ? [m0] : MONDI.slice(0, 6)) {
  const g = await apri({ q: 'w=' + mondo }); await g.p.evaluate(() => { BIT.st.set.voce = false; }); const ids = await g.p.evaluate(() => BIT.app.m.st.map(s => s.id));
  for (const id of ids.filter(i => !s0 || i === s0)) for (let lv = 1; lv <= 3; lv++) {
    const seme = 1 + Math.floor(Math.random() * 9999); tot++; await g.p.evaluate(([id, lv, seme]) => { const a = BIT.app, s = a.m.st.find(x => x.id === id); a.seme = seme; if (a.m.attiva() !== s) { a.oss(s, a.rig.position); a.yaw = s.yaw; a.lvVoluto = lv; a.vai_staz(); } else s.inizia(lv); }, [id, lv, seme]); await g.corri(.9);
    let esito = 'mosse finite'; for (let n = 0; n < 90; n++) { const x = await g.p.evaluate(async () => { const s = BIT.app.m.attiva(); if (s.risolto) return 'ok'; const q = await Promise.race([s.P.passo(), new Promise(r => setTimeout(r, 30))]); if (q !== false) return ''; const e = s.err; s.conferma(); return s.err > e ? 'rifiutato: ' + JSON.stringify(s.msg?.t) : s.risolto ? 'ok' : ''; }).catch(e => 'errore: ' + e.message); await g.corri(.6); if (x) { esito = x; break; } }
    if (esito !== 'ok') ko++; console.log(esito === 'ok' ? 'ok' : 'KO', id, 'livello', lv, 'seme', seme, esito === 'ok' ? '' : esito);
  }
  const e = g.err.filter(e => !/404/.test(e)); if (e.length) { ko++; console.log('KO errori in console', mondo, e[0]); } await g.chiudi();
}
console.log(ko ? `${ko} problemi` : `tutto giusto: ${tot} livelli`); process.exit(ko ? 1 : 0);
