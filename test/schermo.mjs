// Lo schermo del visore e' separato dalla pagina: qui si controlla che il gioco disegni li' e non sulla pagina.
// L'emulatore da solo non basta, perche' usa la pagina come schermo. Due modi: "layers" (come il browser del Quest) e "base" (gli altri).
import { apri } from './gioco.mjs'; import { writeFileSync } from 'node:fs'; let ko = 0;
for (const modo of (process.env.MODO || 'layers,base').split(',')) {
  const g = await apri({ q: 'w=core&seme=3&q=visore', w: 640, h: 320, visore: true }), { p } = g;
  await p.evaluate(([modo, rotto]) => {
    const A = BIT.app, gl = A.renderer.getContext(), W = 1280, H = 640; let S = null;
    const crea = () => { const old = gl.getParameter(gl.TEXTURE_BINDING_2D), t = (f) => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texStorage2D(gl.TEXTURE_2D, 1, f, W, H); return x; }, c = t(gl.RGBA8), d = t(gl.DEPTH_COMPONENT24); gl.bindTexture(gl.TEXTURE_2D, old); const fo = gl.getParameter(gl.FRAMEBUFFER_BINDING), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, c, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, d, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, fo); return { c, d, fb }; };
    const vp = v => ({ x: v.eye === 'right' ? W / 2 : 0, y: 0, width: W / 2, height: H }), B = window.XRWebGLBinding?.prototype;
    if (modo === 'layers') {
      B.createProjectionLayer = () => { S = crea(); return { textureWidth: W, textureHeight: H, textureArrayLength: 1, ignoreDepthValues: true, fixedFoveation: 0 }; }; B.getViewSubImage = (l, v) => ({ colorTexture: S.c, depthStencilTexture: S.d, viewport: vp(v) });
      const u = XRSession.prototype.updateRenderState; XRSession.prototype.updateRenderState = function (s) { return u.call(this, s.layers ? { baseLayer: new XRWebGLLayer(this, gl) } : s); };
    } else { if (B) delete B.createProjectionLayer; const L = XRWebGLLayer.prototype; Object.defineProperties(L, { framebuffer: { get() { return (S ||= crea()).fb; } }, framebufferWidth: { get: () => W }, framebufferHeight: { get: () => H } }); L.getViewport = vp; }
    window.OCCHI = () => { if (!S) return null; const f = gl.getParameter(gl.FRAMEBUFFER_BINDING), px = new Uint8Array(W * H * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, S.fb); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); gl.bindFramebuffer(gl.FRAMEBUFFER, f); const m = [0, 0]; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; m[x < W / 2 ? 0 : 1] += px[i] + px[i + 1] + px[i + 2]; } const c = Object.assign(document.createElement('canvas'), { width: W, height: H }), im = new ImageData(W, H); for (let y = 0; y < H; y++) im.data.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4); for (let i = 3; i < im.data.length; i += 4) im.data[i] = 255; c.getContext('2d').putImageData(im, 0, 0); return { luce: m.map(v => +(v / (W / 2 * H * 3)).toFixed(1)), jpg: c.toDataURL('image/jpeg', .9), gl: gl.getError() }; };
    if (rotto) { const o = A.draw.bind(A); A.draw = () => { A.renderer.setRenderTarget(null); o(); }; }
    const D = A.draw; window.DISEGNA = 0; A.draw = function () { if (A.xr && window.DISEGNA > 0) { D.call(A); if (window.DISEGNA === 1) window.FOTO = OCCHI(); window.DISEGNA--; } };      // si disegna solo quando serve: qui non c'e' una scheda video
    BIT.st.set.voce = false; A.renderer.setAnimationLoop(t => A.frame(t)); A.ui.S.bVR.click();
  }, [modo, !!process.env.ROTTO]);
  const guarda = async n => { await new Promise(r => setTimeout(r, 5000)); await p.evaluate(() => { window.DISEGNA = 2; }); await p.waitForFunction(() => window.DISEGNA === 0, null, { timeout: 90000, polling: 300 }); const o = await p.evaluate(() => ({ ...window.FOTO, xr: BIT.app.xr, m: BIT.app.m?.nome, car: BIT.app.inCarico, velo: BIT.app.velo?.visible })); if (o.jpg) writeFileSync(`_t/schermo_${modo}_${n}.jpg`, Buffer.from(o.jpg.split(',')[1], 'base64')); const ok = o.xr && o.luce?.every(v => v > 4); if (!ok) ko++; console.log(ok ? 'ok ' : 'KO ', modo, n, 'luce nei due occhi', JSON.stringify(o.luce), 'errore gl', o.gl, o.m, o.car, 'velo', o.velo); };
  await guarda('entrata'); if (!process.env.ROTTO) { await p.evaluate(() => { BIT.app.vai('dune'); });
     await p.waitForFunction(() => BIT.app.m?.nome === 'dune' && !BIT.app.inCarico, null, { timeout: 150000, polling: 500 }).catch(async () => console.log('   dune non pronta', await p.evaluate(() => [BIT.app.m?.nome, BIT.app.inCarico, BIT.app.attK]))); await guarda('dune'); }
  const e = [...new Set(g.err.filter(x => !/404/.test(x)))]; if (e.length) { ko++; console.log('errori', e.slice(0, 4)); } await g.chiudi();
}
console.log(ko ? ko + ' PROBLEMI' : 'TUTTO GIUSTO'); process.exit(ko ? 1 : 0);
