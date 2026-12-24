"""Panorama 8K della Città Encodata: grattacieli con finestre a 0 e 1, insegne al neon, foschia. Rende sky/citta.hdr e citta_8k.png."""
from cuoci import *; import cv2
from PIL import Image, ImageDraw, ImageFont; from fontTools.ttLib import TTFont
T = '/tmp/citta/'; os.makedirs(T, exist_ok=True); F = os.path.dirname(os.path.abspath(__file__)) + '/../../assets/font/'
for n in ('titoli', 'mono'):
    if not os.path.exists(T + n + '.ttf'): f = TTFont(F + n + '.woff2'); f.flavor = None; f.save(T + n + '.ttf')
def font(n, s, w=800):
    f = ImageFont.truetype(T + n + '.ttf', s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
R = np.random.default_rng(11); CEL = 64; N = 32
def facciata(kind, seed):
    r = np.random.default_rng(seed); em = np.zeros((N * CEL, N * CEL, 3), np.float32); al = np.full((N * CEL, N * CEL, 3), .05, np.float32); fm = font('mono', 54)
    for j in range(N):
        fl = r.random() < .12; fc = np.array([(1, .78, .5), (.9, .95, 1), (.65, .85, 1), (1, .62, .32)][r.integers(4)])
        for i in range(N):
            y, x = j * CEL, i * CEL; lit = fl or r.random() < {'uffici': .30, 'case': .26, 'vetro': .22, 'bit': .62}[kind]; c = fc if fl else np.array([(1, .78, .5), (.92, .95, 1), (.6, .82, 1), (1, .55, .25), (1, .88, .7)][r.choice(5, p=[.34, .25, .16, .1, .15])]); k = r.uniform(.25, 1.15)
            if kind == 'case': y0, y1, x0, x1 = y + 14, y + 50, x + 12, x + 52
            elif kind == 'uffici': y0, y1, x0, x1 = y + 16, y + 58, x + 3, x + 61
            else: y0, y1, x0, x1 = y + 4, y + 60, x + 3, x + 61
            al[y0:y1, x0:x1] = (.018, .022, .03)
            if kind == 'bit':
                im = Image.new('L', (CEL, CEL)); ImageDraw.Draw(im).text((CEL / 2, CEL / 2), str(int(r.random() < .5)), font=fm, fill=255, anchor='mm'); g = np.asarray(im, np.float32)[..., None] / 255; em[y:y + CEL, x:x + CEL] = g * np.array([(.25, .85, 1), (1, .35, .8), (.5, 1, .7)][r.choice(3, p=[.72, .18, .10])]) * (1.5 if lit else .06); continue
            if lit:
                h, w = y1 - y0, x1 - x0; g = np.linspace(1.15, .55, h)[:, None] * (1 - .25 * np.abs(np.linspace(-1, 1, w))[None]); q = g[..., None] * c * k
                if r.random() < .3: q[int(h * r.uniform(.3, .8)):] *= .35
                if r.random() < .25: q[:, int(w * r.uniform(.2, .8)):] *= .4
                for s in range(r.integers(0, 3)): a = r.integers(0, w - 8); q[int(h * .55):, a:a + 8] *= .3
                em[y0:y1, x0:x1] = q
            if kind == 'uffici' and i % 2 == 0: em[y0:y1, x + 60:x + 64] = 0
    if kind == 'vetro': al[:, ::CEL] = .10; al[::CEL] = .10
    p = T + f'{kind}{seed}'; cv2.imwrite(p + '_e.png', (np.clip(em / 1.6, 0, 1) ** (1 / 2.2) * 255)[..., ::-1].astype(np.uint8)); cv2.imwrite(p + '_c.png', (al ** (1 / 2.2) * 255)[..., ::-1].astype(np.uint8)); return p
def insegna(txt, col, k, vert=False):
    s = 160; f = font('titoli', s); w = int(f.getlength(txt)) + 90; im = Image.new('RGB', (w, 230)); d = ImageDraw.Draw(im); d.rounded_rectangle((12, 12, w - 13, 217), 26, outline=tuple(int(255 * c) for c in col), width=7); d.text((w / 2, 116), txt, font=f, fill=tuple(int(255 * (.35 + .65 * c)) for c in col), anchor='mm'); p = T + f'ins{k}.png'; im.save(p); return p, w / 230
start(None, 0); SC = bpy.context.scene
w = SC.world.node_tree; sk = cv2.imread(LAVORO + 'assets/hdri/qwantani_dusk_2_puresky_4k.hdr', -1)[..., ::-1]; sk = np.roll(sk, 700, 1); lum = sk[:1024].mean(); sk = sk / lum; el = np.linspace(1, 0, 1024)[:, None, None]; top = sk[:1024] * (np.array([.75, .62, 1.15]) * .16) * (1 - .72 * el ** .6); top += np.exp(-((1 - el) - 1) ** 2 / .012) * np.array([.16, .045, .13]) * .6; sk[:1024] = top; sk[1024:] = np.array([.02, .014, .03]); cv2.imwrite(T + 'cielo.hdr', sk[..., ::-1].astype(np.float32))
e = w.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(T + 'cielo.hdr'); w.links.new(e.outputs[0], w.nodes['Background'].inputs[0]); w.nodes['Background'].inputs[1].default_value = 1
def M(name, p, k, rough=.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'uv0'
    for suf, sock in (('_c.png', 'Base Color'), ('_e.png', 'Emission Color')):
        if not os.path.exists(p + suf): continue
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p + suf); nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs[sock])
    b.inputs['Emission Strength'].default_value = k; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .6; MATS[name] = dict(tile=1, emit=None); return name
FA = [M(f'f{i}', facciata(k, i), st_) for i, (k, st_) in enumerate((('uffici', 1.9), ('case', 1.7), ('vetro', 1.6), ('bit', 1.8), ('uffici', 1.5), ('vetro', 2.0), ('case', 2.0)))]
mat('tetto', None, 1, (.03, .03, .035), .8); mat('rosso', None, 1, (0, 0, 0), emit=(9, .5, .3)); mat('strada', None, 1, (.02, .02, .025), .4)
COL = [(.15, .85, 1), (1, .2, .65), (1, .55, .12), (.45, 1, .6), (.7, .4, 1), (1, .25, .2)]
INS = []
for k, t in enumerate(('BITFALL', '0xFF', 'ASCII', '1010', 'XOR', 'UTF-8', 'NAND', '/24', 'ARCHIVIO', 'HEX', 'CRC-8', 'RGB', '2^16', 'BIT', 'IEEE 754')):
    p, r = insegna(t, COL[k % 6], k); m = bpy.data.materials.new(f'i{k}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'uv0'; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(p); nt.links.new(u.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 5.5; b.inputs['Base Color'].default_value = (.01, .01, .012, 1); MATS[f'i{k}'] = dict(tile=1, emit=None); INS.append((f'i{k}', r))
def quad(w, h, m):
    me = bpy.data.meshes.new('q'); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], [], [(0, 1, 2, 3)]); l = me.uv_layers.new(name='uv0'); l.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); addmesh(me, m, uv='keep', smooth=0, wn=False)
def palazzo(x, z, wx, wz, h, m, ry=0, base=-75):
    cw, ch = 3.0, 3.5; ox, oy = R.integers(0, 32) / 32, R.integers(0, 32) / 32
    with at(x, base, z, ry=ry):
        me = bpy.data.meshes.new('p'); a, b = wx / 2, wz / 2; H = round(h / ch) * ch; v = [(-a, 0, b), (a, 0, b), (a, 0, -b), (-a, 0, -b)]; v += [(p[0], H, p[2]) for p in v]; me.from_pydata(v, [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); l = me.uv_layers.new(name='uv0'); uv = []
        for k, L in enumerate((wx, wz, wx, wz)): u = round(L / cw) / N; u0 = ox + k * .25; uv += [u0, oy, u0 + u, oy, u0 + u, oy + H / ch / N, u0, oy + H / ch / N]
        l.data.foreach_set('uv', uv); addmesh(me, m, uv='keep', smooth=0, wn=False)
        with at(0, H, 0): box(wx, .6, wz, 'tetto', bev=0)
        if R.random() < .6:
            with at(R.uniform(-.2, .2) * wx, H, R.uniform(-.2, .2) * wz): box(wx * .4, R.uniform(3, 7), wz * .4, 'tetto', bev=0)
        if R.random() < .45 and h > 60:
            hh = R.uniform(8, 26)
            with at(0, H, 0): box(.35, hh, .35, 'tetto', bev=0)
            with at(0, H + hh, 0): box(.8, .8, .8, 'rosso', bev=0)
        if R.random() < .16:
            c = COL[R.integers(6)]; nm = f'bordo{len(MATS)}'; mat(nm, None, 1, (0, 0, 0), emit=tuple(3.2 * q for q in c))
            with at(0, H - .5, 0): box(wx + .3, .45, wz + .3, nm, bev=0)
        if R.random() < .34:
            m2, r = INS[R.integers(len(INS))]; d = math.atan2(-x, -z) - ry; f = round(d / (PI / 2)) % 4; L = (wx, wz, wx, wz)[f]; D_ = (b, a, b, a)[f]; hs = min(L * .8 / r, 13)
            with at(ry=f * PI / 2):
                with at(0, H * R.uniform(.55, .85) if R.random() < .6 else H + 1.2, D_ + .5): quad(hs * r, hs, m2)
for gx in range(-13, 14):
    for gz in range(-13, 14):
        x, z = gx * 46 + 14 * math.sin(gz * 1.3), gz * 46 + 11 * math.sin(gx * 1.7); d = math.hypot(x, z)
        if d < 44 or d > 590: continue
        n = 2 if R.random() < .4 else 1
        for q in range(n):
            wx, wz = R.uniform(15, 30) / (1 if n == 1 else 1.7), R.uniform(15, 30); h = 75 + R.uniform(-48, 30) + (R.uniform(0, 95) if R.random() < .34 else 0) + 22 * math.exp(-((d - 260) / 120) ** 2); 
            if d < 80: h = min(h, 75 + R.uniform(-30, 26))
            palazzo(x + (q - .5) * 17 * (n - 1), z + R.uniform(-3, 3), wx, wz, h, FA[R.choice(7, p=[.18, .17, .15, .14, .14, .12, .10])], R.uniform(-.08, .08))
with at(0, -75.2, 0): box(1300, .2, 1300, 'strada', bev=0)
mat('auto_r', None, 1, (0, 0, 0), emit=(5, .35, .15)); mat('auto_b', None, 1, (0, 0, 0), emit=(5, 4.2, 3)); mat('lampione', None, 1, (0, 0, 0), emit=(11, 5.5, 1.8))
for g in range(-13, 14):
    for s, m in ((-2.4, 'auto_r'), (2.4, 'auto_b')):
        for q in range(26):
            p = R.uniform(-560, 560); L = R.uniform(3, 14)
            with at(p, -74.6, g * 46 + 23 + s + 11 * math.sin(p / 46 * 1.7)): box(L, .4, .5, m, bev=0)
            with at(g * 46 + 23 + s + 14 * math.sin(p / 46 * 1.3), -74.6, p): box(.5, .4, L, m, bev=0)
    for q in range(-12, 13):
        with at(q * 46 + 23, -66, g * 46 + 23): box(.9, .3, .9, 'lampione', bev=0)
print('palazzi', len(OBJ), flush=True); apply_mods()
W, H = (8192, 4096) if 'finale' in sys.argv else (2048, 1024); camera((0, 1.6, 0), equi=True); SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.use_border = True; SC.render.use_crop_to_border = True; SC.render.border_min_x, SC.render.border_max_x, SC.render.border_min_y, SC.render.border_max_y = 0, 1, .4375, 1; SC.cycles.max_bounces = 3; SC.cycles.diffuse_bounces = 1; SC.cycles.glossy_bounces = 2
import OpenEXR
def rend(f, spp, dn):                                      # a strisce verticali con un po' di bordo: intero, a 8K, non sta in 8 GB di memoria
    SC.cycles.samples = spp; SC.cycles.use_denoising = dn; SC.render.image_settings.file_format = 'OPEN_EXR'; SC.render.image_settings.color_depth = '16'; SC.render.filepath = f; SC.render.use_persistent_data = True; n = 8 if W == 8192 else 1; L = W // n; mg = 64 if n > 1 else 0; out = None
    for i in range(n):
        x0, x1 = max(0, i * L - mg), min(W, (i + 1) * L + mg); SC.render.border_min_x, SC.render.border_max_x = x0 / W, x1 / W; bpy.ops.render.render(write_still=True); q = OpenEXR.File(f).channels(); q = (q.get('RGB') or q.get('RGBA')).pixels[..., :3].astype(np.float32)
        if out is None: out = np.zeros((q.shape[0], W, 3), np.float32)
        out[:, i * L:(i + 1) * L] = q[:, i * L - x0:i * L - x0 + L]; print('  striscia', i + 1, q.shape, round(time.time() - T0), 's', flush=True)
    return out
T0 = time.time()
t0 = time.time(); a = rend(T + 'col.exr', int(os.environ.get('SPP', 20)), True); print('colore', a.shape, round(time.time() - t0), 's', flush=True)
m = bpy.data.materials.new('dist'); m.use_nodes = True; nt = m.node_tree; em = nt.nodes.new('ShaderNodeEmission'); lp = nt.nodes.new('ShaderNodeLightPath'); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = .001; nt.links.new(lp.outputs['Ray Length'], mt.inputs[0]); nt.links.new(mt.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0]); bpy.context.view_layer.material_override = m; SC.world.node_tree.nodes['Background'].inputs[1].default_value = 0; z = rend(T + 'z.exr', 1, False)[..., 0] * 1000
h, wd = a.shape[:2]; el = (np.linspace(90, -11.25, h) * PI / 180)[:, None].astype(np.float32); sky = z < 1; z[sky] = 0; hz = np.array([.115, .05, .125], np.float32); hz2 = np.array([.20, .085, .15], np.float32); az = np.linspace(0, 2 * PI, wd, dtype=np.float32)[None]; g = (.5 + .5 * np.cos(az - 1.9))[..., None]; hc = hz * (1 - g) + hz2 * g; f = (1 - np.exp(-z / 430)) * np.exp(-np.maximum(0, np.sin(el) * z + 0) / 260); f[sky] = 0; a = a * (1 - f[..., None]) + hc * f[..., None]
q = cv2.resize(a, (wd // 4, h // 4), interpolation=cv2.INTER_AREA); br = np.clip(q - .55, 0, 6); pad = 200; br = np.pad(br, ((0, 0), (pad, pad), (0, 0)), 'wrap'); S_ = wd / 8192; gl = sum(cv2.GaussianBlur(br, (0, 0), sg * S_) * k for sg, k in ((3, .30), (10, .16), (34, .10)))[:, pad:-pad]; a = a + cv2.resize(gl, (wd, h), interpolation=cv2.INTER_LINEAR)
np.save(T + 'pano.npy', a.astype(np.float16)); full = np.zeros((4096 // 2, 4096, 3), np.float32); lo = cv2.resize(a, (4096, 1152), interpolation=cv2.INTER_AREA); full[:1152] = lo; full[1152:] = lo[-1:].mean(1, keepdims=True) * .5; cv2.imwrite(SKY + 'citta.hdr', full[..., ::-1]); o = np.empty(a.shape, np.uint8); rr = np.random.default_rng(1)
for y in range(0, h, 256): o[y:y + 256] = np.clip(oetf(agx(a[y:y + 256])) * 255 + rr.random((min(256, h - y), wd, 1), np.float32), 0, 255).astype(np.uint8)
cv2.imwrite(SKY + 'citta_8k.png', o[::-1, :, ::-1], [16, 1]); cv2.imwrite(SKY + 'citta.jpg', cv2.resize(o, (1600, 450), interpolation=cv2.INTER_AREA)[..., ::-1]); cv2.imwrite(OUT + 'c0.jpg', cv2.resize(o[int(h * .45):, int(wd * .12):int(wd * .38)], (1300, int(1300 * h * .55 / (wd * .26))))[..., ::-1]); print('fatto', round(time.time() - t0), 's', flush=True)
