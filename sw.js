/* BITFALL senza internet (stesso metodo di Porte Logiche VR).
   Ogni file viene tenuto con la sua impronta (offline.json, scritto da tools/build.mjs): a ogni nuova versione
   si riscaricano solo i file cambiati, e un file vecchio non finisce mai accanto a uno nuovo. */
const CACHE = 'bitfall', BASE = new URL('./', self.location).href, LIST = BASE + 'offline.json'; let man = null, job = null;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
const key = (p, h) => `${BASE}${p}?h=${h}`;
async function manifest(fresh) {
  const c = await caches.open(CACHE); if (fresh) try { const r = await fetch(LIST, { cache: 'no-store' }); if (r.ok) { await c.put(LIST, r.clone()); man = await r.json(); return man; } } catch { /* senza rete vale la copia */ }
  if (!man) { const r = await c.match(LIST); man = r ? await r.json() : null; } return man;
}
const hex = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-1', b))].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 16);
// scarica un file e lo conserva solo se e' davvero quello della versione in uso
async function keep(p, h, url) { const r = await fetch(url || BASE + p, { cache: 'no-cache' }); if (r.status !== 200) return [r, false]; const b = await r.clone().arrayBuffer(); if (await hex(b) !== h) return [r, false]; await (await caches.open(CACHE)).put(key(p, h), r.clone()); return [r, true]; }
async function page(req, u) {
  const c = await caches.open(CACHE), K = u.origin + u.pathname; const net = (async () => { const r = await fetch(req, { cache: 'no-cache' }); if (r.ok) { await c.put(K, r.clone()); await manifest(true); } return r; })();
  try { return await Promise.race([net, new Promise((_, ko) => setTimeout(() => ko(new Error('rete lenta')), 6000))]); } catch { net.catch(() => { }); return (await c.match(K)) || (await c.match(BASE)) || net; }
}
async function asset(req, u, p) { const m = await manifest(), h = m?.files[p]; if (!h) return fetch(req); const hit = await (await caches.open(CACHE)).match(key(p, h)); return hit || (await keep(p, h, req.url))[0]; }
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url); if (r.method !== 'GET' || !u.href.startsWith(BASE) || r.headers.has('range')) return; const p = decodeURIComponent(u.href.slice(BASE.length).split(/[?#]/)[0]);
  if (r.mode === 'navigate') { e.respondWith(page(r, u)); return; } if (p === 'sw.js' || p === 'offline.json') return; e.respondWith(asset(r, u, p));
});
// "scarica tutto": quattro file per volta, dicendo alla pagina a che punto siamo
async function all(tell) {
  const m = await manifest(true); if (!m) throw new Error('elenco non disponibile'); const c = await caches.open(CACHE), L = Object.entries(m.files), good = new Set(L.map(([p, h]) => key(p, h))); for (const k of await c.keys()) if (k.url.includes('?h=') && !good.has(k.url)) await c.delete(k);
  for (const p of ['', 'index.html', 'docente.html', 'docs/GUIDA_DOCENTE.html', 'docs/GDD.html']) { const r = await fetch(BASE + p, { cache: 'no-cache' }); if (r.ok) await c.put(BASE + p, r); } let done = 0, bad = 0, i = 0;
  const one = async () => { while (i < L.length) { const [p, h] = L[i++]; if (!await c.match(key(p, h))) { let ok = false; for (let k = 0; k < 2 && !ok; k++) try { ok = (await keep(p, h, k ? `${BASE}${p}?r=${Date.now()}` : null))[1]; } catch { /* si riprova */ } if (!ok) bad++; } tell({ fatto: Math.min(++done, L.length - 1), tot: L.length }); } }; await Promise.all([one(), one(), one(), one()]);
  if (bad) throw new Error(bad + ' file mancanti'); return { fatto: L.length, tot: L.length };
}
self.addEventListener('message', e => { const pt = e.ports[0], tell = m => pt?.postMessage(m); if (e.data === 'scarica') { job = job || all(tell).finally(() => { job = null; }); e.waitUntil(job.then(tell, x => tell({ err: x.message }))); } });
