"""Attrezzi comuni per modellare i mondi in Blender (modulo bpy) e calcolarne la luce con Cycles.
Le coordinate sono quelle del gioco (three.js): x destra, y alto, z verso chi guarda, metri."""
import bpy, bmesh, numpy as np, math, os, sys, json, time, random, subprocess, warnings
from mathutils import Vector, Matrix, noise
warnings.filterwarnings('ignore')
LAVORO = os.environ.get('LAVORO', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../lavoro')) + '/'      # foto, oggetti e cieli di partenza, piu' i risultati di Blender
TEXP = LAVORO + 'texp/'; PROPS = LAVORO + 'assets/props/'; ROCKS = LAVORO + 'assets/rocks/'; SKY = LAVORO + 'sky/'; OUT = LAVORO + 'out/'
PI = math.pi; rnd = random.Random(7)
K3 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # gioco -> Blender
stack = [Matrix.Identity(4)]; MATS = {}; OBJ = []; LIGHTS = []

class at:
    """with at(x,y,z, ry=..): tutto quello che si costruisce dentro e' relativo a questo punto"""
    def __init__(s, x=0, y=0, z=0, ry=0, rx=0, rz=0, sc=1): s.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(sc, 4)
    def __enter__(s): stack.append(stack[-1] @ s.m); return s
    def __exit__(s, *a): stack.pop()
def station(theta, r): t = math.radians(theta); return at(math.sin(t) * r, 0, -math.cos(t) * r, ry=-t)

def start(sky=None, strength=1.0, color=(0, 0, 0)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 2))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
    if sky: e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(SKY + sky + '.hdr'); nt.links.new(e.outputs[0], bg.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 2048
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 3; s.cycles.transmission_bounces = 4; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.view_settings.view_transform = 'Raw' if False else s.view_settings.view_transform
    MATS.clear(); OBJ.clear(); LIGHTS.clear(); del stack[1:]; rnd.seed(7)

def mat(name, tex=None, tile=2., tint=(1, 1, 1), rough=1., metal=None, emit=None, nk=1., prop=None, alpha=None, cull=True, extra=None, show=None):
    """registra un materiale: tex = nome della texture, tile = metri coperti da una ripetizione, emit = (r,g,b) radianza"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); img = None
    f = prop + '_c.jpg' if prop else (TEXP + tex + '_c.jpg' if tex else None)
    if f:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'uv0'; nt.links.new(u.outputs[0], t.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        nf = f.replace('_c.jpg', '_n.jpg')
        if os.path.exists(nf): n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(nf, check_existing=True); n.image.colorspace_settings.name = 'Non-Color'; nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'uv0'; nt.links.new(u.outputs[0], n.inputs[0]); nt.links.new(n.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal']); m['nm'] = 1
    else: b.inputs['Base Color'].default_value = (*tint, 1)
    b.inputs['Metallic'].default_value = metal or 0; b.inputs['Roughness'].default_value = max(.08, min(1, rough * (.75 if f else 1)))
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1
    MATS[name] = dict(tex=tex, tile=tile, tint=list(tint), rough=rough, metal=metal, emit=list(show or emit) if emit else None, nk=nk, prop=os.path.basename(prop) if prop else None, alpha=alpha, extra=extra)
    return name

def add(bm, mt, uv='box', smooth=38, lm=1., tile=None, vlit=False, wn=True, uvr=0, hidden=False, off=None):
    """bmesh in coordinate locali -> oggetto; calcola le uv (proiezione a scatola o cilindrica) prima di spostarlo"""
    me = bpy.data.meshes.new('m'); bm.normal_update(); bm.to_mesh(me); bm.free(); return addmesh(me, mt, uv, smooth, lm, tile, vlit, wn, uvr, hidden, off)
def addmesh(me, mt, uv='box', smooth=38, lm=1., tile=None, vlit=False, wn=True, uvr=0, hidden=False, off=None):
    nl = len(me.loops); T = tile or MATS[mt]['tile']
    if uv != 'keep':
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
        nr = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', nr); nr = nr.reshape(-1, 3); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); fi = np.repeat(np.arange(len(lt)), lt); p = co[vi]; n = nr[fi]
        if uv == 'cyl':
            a = np.arctan2(p[:, 0], p[:, 2]); r = np.hypot(p[:, 0], p[:, 2]); cen = np.zeros((len(lt), 3), np.float32); np.add.at(cen, fi, p); cen /= lt[:, None]; ca = np.arctan2(cen[:, 0], cen[:, 2])[fi]; a = ca + (a - ca + PI) % (2 * PI) - PI
            R = np.percentile(r, 90); turns = max(1, round(2 * PI * R / T)); q = np.stack([a / (2 * PI) * turns, p[:, 1] / T], 1); cap = np.abs(n[:, 1]) > .8; q[cap] = np.stack([p[cap, 0], -p[cap, 2]], 1) / T
        else:
            ax = np.abs(n); ax[:, 1] *= 1.02; k = ax.argmax(1); sg = np.where(np.take_along_axis(n, k[:, None], 1)[:, 0] < 0, -1, 1)
            q = np.where((k == 0)[:, None], np.stack([-p[:, 2] * sg, p[:, 1]], 1), np.where((k == 1)[:, None], np.stack([p[:, 0], -p[:, 2] * sg], 1), np.stack([p[:, 0] * sg, p[:, 1]], 1))) / T
        if uvr: q = q[:, ::-1] * np.array([1, -1])
        q = q + (np.array(off) if off is not None else np.array([rnd.random(), rnd.random()]))
        l = me.uv_layers.new(name='uv0'); l.data.foreach_set('uv', q.astype(np.float32).ravel())
    else: me.uv_layers[0].name = 'uv0'
    me.transform(K3 @ stack[-1])
    if (stack[-1].to_3x3().determinant()) < 0: me.flip_normals()
    me.materials.clear(); me.materials.append(bpy.data.materials[mt]); me.shade_smooth() if smooth else me.shade_flat()
    if smooth and smooth < 180: me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(mt, me); bpy.context.scene.collection.objects.link(o)
    if wn and smooth: md = o.modifiers.new('w', 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.weight = 60
    o['lm'] = lm; o['vlit'] = bool(vlit); o['hid'] = hidden; OBJ.append(o); return o

# ---------- forme ----------
def box(sx, sy, sz, mt, bev=.012, seg=1, base=True, **k):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * sx, (v.co.y + (.5 if base else 0)) * sy, v.co.z * sz))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(sx, sy, sz) * .45), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return add(bm, mt, **k)
def lathe(prof, mt, seg=32, a0=0, a1=2 * PI, uv='cyl', **k):
    bm = bmesh.new(); full = abs(a1 - a0 - 2 * PI) < 1e-6; n = seg if full else seg + 1; R = []
    for r, y in prof:
        if r < 1e-6: v = bm.verts.new((0, y, 0)); R.append([v] * n)
        else: R.append([bm.verts.new((r * math.sin(a0 + (a1 - a0) * i / seg), y, r * math.cos(a0 + (a1 - a0) * i / seg))) for i in range(n)])
    for a, b in zip(R, R[1:]):
        for i in range(seg):
            j = (i + 1) % n; q = [a[i], a[j], b[j], b[i]]; u = []
            for v in q:
                if v not in u: u.append(v)
            if len(u) > 2:
                try: bm.faces.new(u)
                except ValueError: pass
    return add(bm, mt, uv=uv, **k)
def cyl(r, h, mt, seg=32, r2=None, bev=.012, **k):
    r2 = r if r2 is None else r2; b = min(bev, h * .4, r * .4); return lathe([(0, 0), (r - b, 0), (r, b), (r2, h - b), (max(0, r2 - b), h), (0, h)], mt, seg, **k)
def disco(r, mt, y=0, ri=0, seg=64, **k): k.setdefault('uv', 'box'); return lathe([(r, y), (ri, y)], mt, seg, **k)      # piano rivolto in su
def pipe(r, ri, h, mt, seg=32, bev=.01, **k): return lathe([(ri, 0), (r - bev, 0), (r, bev), (r, h - bev), (r - bev, h), (ri, h), (ri, 0)], mt, seg, **k)
def prism(pts, d, mt, bev=.012, seg=1, **k):
    """poligono nel piano xy estruso lungo z (centrato)"""
    bm = bmesh.new(); a = [bm.verts.new((x, y, d / 2)) for x, y in pts]; b = [bm.verts.new((x, y, -d / 2)) for x, y in pts]; n = len(pts); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new([b[i], b[(i + 1) % n], a[(i + 1) % n], a[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=bev, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return add(bm, mt, **k)
def tube(pts, r, mt, seg=10, closed=False, **k):
    P = [Vector(p) for p in pts]; n = len(P); bm = bmesh.new(); rings = []; t0 = None; u = None
    for i in range(n):
        t = ((P[(i + 1) % n] if closed or i < n - 1 else P[i]) - (P[i - 1] if closed or i else P[i])).normalized()
        if u is None: u = t.orthogonal().normalized()
        else: u = (u - t * u.dot(t)).normalized()
        w = t.cross(u); rr = r[i] if isinstance(r, (list, tuple)) else r; rings.append([bm.verts.new(P[i] + (u * math.cos(2 * PI * j / seg) + w * math.sin(2 * PI * j / seg)) * rr) for j in range(seg)])
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(seg): bm.faces.new([a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]])
    if not closed: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return add(bm, mt, **k)
def torus(R, r, mt, seg=48, sr=12, a0=0, a1=2 * PI, **k):
    """anello nel piano xy"""
    full = abs(a1 - a0 - 2 * PI) < 1e-6; return tube([(R * math.cos(a0 + (a1 - a0) * i / seg), R * math.sin(a0 + (a1 - a0) * i / seg), 0) for i in range(seg if full else seg + 1)], r, mt, sr, closed=full, **k)
def bez(p0, p1, p2, p3, n=16): f = lambda t: tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)); return [f(i / n) for i in range(n + 1)]
def polar(rs, seg, fn, mt, a0=0, a1=2 * PI, down=False, **k):
    """terreno ad anelli: rs = raggi, fn(x,z) = quota"""
    bm = bmesh.new(); full = abs(a1 - a0 - 2 * PI) < 1e-6; n = seg if full else seg + 1; R = []
    for r in rs: R.append([bm.verts.new((r * math.sin(a0 + (a1 - a0) * i / seg), fn(r * math.sin(a0 + (a1 - a0) * i / seg), r * math.cos(a0 + (a1 - a0) * i / seg)), r * math.cos(a0 + (a1 - a0) * i / seg))) for i in range(n)])
    for a, b in zip(R, R[1:]):
        for i in range(seg): j = (i + 1) % n; bm.faces.new([a[i], b[i], b[j], a[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if (sum(f.normal.y for f in bm.faces) < 0) != down: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); nl = len(me.loops); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); p = co.reshape(-1, 3)[vi]; l = me.uv_layers.new(name='uv0'); T = k.pop('tile', None) or MATS[mt]['tile']; l.data.foreach_set('uv', (np.stack([p[:, 0], -p[:, 2]], 1) / T).astype(np.float32).ravel())
    return addmesh(me, mt, uv='keep', smooth=180, wn=False, **k)
def fbm(x, y, z=0, oct=5, lac=2., g=.5): return _fbm(x, y, z, oct, lac, g)
def _fbm(x, y, z, o, lac, g):
    v = a = 0; w = 1
    for _ in range(o): v += w * noise.noise((x, y, z)); a += w; w *= g; x = x * lac + 3.1; y = y * lac + 1.7; z = z * lac + .9
    return v / a
def rock(sx, sy, sz, mt, seed=0, sub=4, k1=.35, k2=.12, flat=.0, **k):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        d = v.co.normalized(); c = 1 + k1 * _fbm(d.x * 1.3 + seed, d.y * 1.3, d.z * 1.3, 3, 2, .5) * 2 + k2 * abs(_fbm(d.x * 4 + seed, d.y * 4, d.z * 4, 4, 2.1, .55)) * 2; q = d * c
        if flat: q = Vector([round(a / flat) * flat * .5 + a * .5 for a in q])
        v.co = Vector((q.x * sx, q.y * sy, q.z * sz))
    k.setdefault('smooth', 50); return add(bm, mt, wn=False, **k)
def rockwall(R, h, mt, seg=96, rows=16, a0=0, a1=2 * PI, amp=.9, lean=0., seed=0, freq=.35, top=None, col=0, **k):
    """parete di roccia curva (si guarda da dentro); col>0 = colonne di basalto"""
    bm = bmesh.new(); full = abs(a1 - a0 - 2 * PI) < 1e-6; n = seg if full else seg + 1; G = []
    for j in range(rows + 1):
        t = j / rows; row = []
        for i in range(n):
            a = a0 + (a1 - a0) * i / seg; H = h if top is None else h * top(a); y = t * H; r = R + lean * t + amp * 2 * _fbm(math.sin(a) * R * freq + seed, y * freq, math.cos(a) * R * freq, 5, 2.1, .55)
            if col: c = (a * R / col) % 1; r += -.18 * col * (1 - abs(c * 2 - 1) ** 3) + .25 * col * noise.cell((math.floor(a * R / col), math.floor(y / 1.7 + 7 * noise.cell((math.floor(a * R / col), 0, 0))), seed))
            row.append(bm.verts.new((r * math.sin(a), y, r * math.cos(a))))
        G.append(row)
    for a, b in zip(G, G[1:]):
        for i in range(seg): j = (i + 1) % n; bm.faces.new([a[j], a[i], b[i], b[j]])
    bm.normal_update(); bm.faces.ensure_lookup_table(); f = bm.faces[0]; c = f.calc_center_median()
    if f.normal.x * c.x + f.normal.z * c.z > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    k.setdefault('smooth', 55); return add(bm, mt, wn=False, **k)
def blocks(w, h, d, mt, bw=.6, bh=.3, jit=.012, bev=.02, broken=None, skip=None, **k):
    """muro di conci veri, uno per uno; broken(x)=altezza massima in x"""
    rows = max(1, round(h / bh)); H = h / rows
    for r in range(rows):
        x = -w / 2; s = (r % 2) * .5
        while x < w / 2 - .01:
            L = bw * (rnd.uniform(.8, 1.25) if s != .5 or x > -w / 2 else .5); L = min(L, w / 2 - x); L = L if w / 2 - x - L > bw * .3 else w / 2 - x; cx = x + L / 2; y = r * H; x += L
            if (broken and y + H * .6 > broken(cx)) or (skip and skip(cx, y + H / 2)): continue
            with at(cx, y, rnd.uniform(-jit, jit), ry=rnd.uniform(-.012, .012)): box(L - .008, H - .008, d + rnd.uniform(-jit, jit), mt, bev=bev, **k)
def arch(w, h, d, mt, th=.4, n=11, pier=True, bev=.02, ph=None, **k):
    """arco a conci: w luce, h altezza della chiave interna, d spessore"""
    R = w / 2; y0 = h - R
    if pier:
        for s in (-1, 1):
            m = max(1, round(y0 / (ph or .5))); H = y0 / m
            for i in range(m):
                with at(s * (R + th / 2), i * H, 0): box(th + (.05 if i == 0 else 0), H - .008, d + (.05 if i == 0 else 0), mt, bev=bev, **k)
    for i in range(n):
        a, b = PI * i / n + .006, PI * (i + 1) / n - .006; T = th * (1.18 if i == n // 2 else 1); q = [(R * math.cos(a), y0 + R * math.sin(a)), ((R + T) * math.cos(a), y0 + (R + T) * math.sin(a)), ((R + T) * math.cos((a + b) / 2), y0 + (R + T) * math.sin((a + b) / 2)), ((R + T) * math.cos(b), y0 + (R + T) * math.sin(b)), (R * math.cos(b), y0 + R * math.sin(b)), (R * math.cos((a + b) / 2), y0 + R * math.sin((a + b) / 2))]
        prism(q, d + (.06 if i == n // 2 else 0), mt, bev=bev, **k)
def column(h, r, mt, flutes=16, broken=0, seed=0, cap=True, mt2=None, **k):
    mt2 = mt2 or mt
    with at(): box(r * 2.7, r * .5, r * 2.7, mt2, bev=.02)
    lathe([(r * 1.3, r * .5), (r * 1.36, r * .62), (r * 1.3, r * .76), (r * 1.12, r * .82), (r * 1.16, r * .95), (r * 1.02, r * 1.05)], mt2, 40)
    y0 = r * 1.0; H = h - y0 - (r * .9 if cap else 0); seg = flutes * 4; rows = 10; bm = bmesh.new(); G = []
    for j in range(rows + 1):
        t = j / rows; row = []
        for i in range(seg):
            a = 2 * PI * i / seg; f = abs(math.sin(a * flutes / 2)); rr = r * (1 - .14 * t * t) * (.93 + .07 * f ** .5); y = y0 + H * t
            if broken and j >= rows - 2: y -= broken * (.5 + .5 * math.sin(a + seed)) * (.4 if j < rows else 1) * (1 + .5 * noise.noise((math.cos(a) * 2 + seed, math.sin(a) * 2, 0)))
            row.append(bm.verts.new((rr * math.sin(a), y, rr * math.cos(a))))
        G.append(row)
    for a, b in zip(G, G[1:]):
        for i in range(seg): bm.faces.new([a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]])
    c = bm.verts.new((0, sum(v.co.y for v in G[-1]) / seg + (.0 if not broken else -.03), 0)); [bm.faces.new([G[-1][i], G[-1][(i + 1) % seg], c]) for i in range(seg)]
    add(bm, mt, uv='cyl', smooth=60, wn=False, **k)
    if cap and not broken:
        with at(y=h - r * .9): lathe([(r * .88, 0), (r * .95, r * .08), (r * .9, r * .16), (r * 1.2, r * .5), (r * 1.25, r * .56)], mt2, 40)
        with at(y=h - r * .36): box(r * 2.6, r * .36, r * 2.6, mt2, bev=.02)

def maschera(mt, brow=0., mouth=.3, eye=1., nose=1., w=.62, h=.92, sc=1., n=44, glow=None, **k):
    """volto stilizzato scolpito con una formula; occhi e bocca bucati"""
    G = lambda x, s: math.exp(-(x / s) ** 2); bm = bmesh.new(); V = {}
    def f(x, y):
        e = 1 - (x / w) ** 2 - (y / h) ** 2; b = max(0, e) ** .42 * .44; ax = abs(x)
        b += .085 * G(y - .24 - brow * (ax - .22), .07) * G(ax - .25, .2); b -= .15 * math.exp(-(((ax - .235) / .17) ** 2 + ((y - .07) / .11) ** 2) ** 2); b += .20 * nose * G(x, .055 + .035 * max(0, .1 - y)) * (1 / (1 + math.exp(-(y + .27) * 38))) * (1 / (1 + math.exp((y - .2) * 14)))
        b += .06 * math.exp(-(((ax - .33) / .15) ** 2 + ((y + .16) / .17) ** 2)); b += .05 * G(x, .17) * G(y + .72, .1); b += .035 * G(y + .36 - mouth * x * x, .05) * G(x, .26); b += .03 * G(y + .53 - mouth * x * x, .05) * G(x, .2); return b
    def buco(x, y): ax = abs(x); return ((ax - .235) / (.115 * eye)) ** 2 + ((y - .065 - brow * .5 * (ax - .235)) / (.045 * eye)) ** 2 < 1 or (x / .2) ** 2 + ((y + .45 - mouth * x * x) / .028) ** 2 < 1
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / n * 2 - 1; r = math.hypot(u, v); m = max(abs(u), abs(v)); q = m / r if r else 1; x, y = u * q * w, v * q * h; V[i, j] = bm.verts.new((x * sc, y * sc, f(x, y) * sc)); V[i, j].index = 0; V[i, j, 'p'] = (x, y)
    for j in range(n):
        for i in range(n):
            c = [V[a, b, 'p'] for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; cx, cy = sum(p[0] for p in c) / 4, sum(p[1] for p in c) / 4
            if not buco(cx, cy): bm.faces.new([V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]])
    if glow:
        with at(0, 0, -.03 * sc): prism([(w * .8 * sc * math.cos(2 * PI * i / 24), h * .75 * sc * math.sin(2 * PI * i / 24)) for i in range(24)], .02, glow, bev=0)
    add(bm, mt, smooth=180, wn=False, **k); torus_pts = [(w * sc * 1.0 * math.cos(2 * PI * i / 48), h * sc * math.sin(2 * PI * i / 48), 0) for i in range(48)]; tube(torus_pts, .028 * sc, mt, 8, closed=True, **k)
# ---------- oggetti scansionati ----------
_cache = {}
def _export_maps(src, name):
    """copia le mappe dell'oggetto in TEXP come p_nome_c/n/a.jpg"""
    import cv2
    p = TEXP + 'p_' + name
    if os.path.exists(p + '_c.jpg'): return p
    c, n, a = [cv2.imread(x) if x and os.path.exists(x) else None for x in src]; cv2.imwrite(p + '_c.jpg', c, [1, 94]); cv2.imwrite(p + '_n.jpg', n if n is not None else np.full((8, 8, 3), (255, 128, 128), np.uint8), [1, 94]); cv2.imwrite(p + '_a.jpg', a if a is not None else np.full((8, 8, 3), (0, 180, 255), np.uint8), [1, 94]); return p
def load(name, dec=1., rockset=False, only=None, tint=(1, 1, 1), center=True, key=None):
    """importa un modello glTF una volta sola; restituisce [(mesh, materiale)]"""
    key = key or name
    if key in _cache: return _cache[key]
    before = set(bpy.data.objects); path = (ROCKS + name + '.glb') if rockset else f'{PROPS}{name}/{name}_1k.gltf'; bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]; res = []; bpy.context.view_layer.update()
    for o in new:
        if o.type != 'MESH' or (only and not any(s in o.name for s in only)): continue
        me = o.data.copy(); me.transform(o.matrix_world); parts = {}
        for i, m in enumerate(me.materials):
            if len(me.materials) == 1: parts[m.name] = me
            else:
                bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context='FACES')
                if len(bm.faces): x = bpy.data.meshes.new('x'); bm.to_mesh(x); x.materials.append(m); parts[m.name] = x
                bm.free()
        for mn, x in parts.items(): res.append([x, mn])
    for o in new: bpy.data.objects.remove(o)
    out = []; lo = Vector((1e9,) * 3); hi = -lo
    for x, mn in res:
        mm = bpy.data.materials[mn]; nt = mm.node_tree; im = {}
        for nd in nt.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image:
                for l in nd.outputs[0].links:
                    t = l.to_node.type; im['n' if t == 'NORMAL_MAP' else 'a' if t in ('SEPARATE_COLOR', 'SEPRGB') else 'c'] = nd.image
        if 'c' not in im: continue
        reg = 'p_' + (mn if not rockset else name)
        if reg not in MATS:
            fs = []
            for k in 'cna':
                i = im.get(k)
                if i is None: fs.append(None); continue
                f = bpy.path.abspath(i.filepath) if i.filepath and not i.packed_file else f'/tmp/_{reg}_{k}.png'
                if i.packed_file: open(f, 'wb').write(i.packed_file.data)
                fs.append(f)
            p = _export_maps(fs, reg[2:]); mat(reg, prop=p, tile=1, tint=tint, metal=None)
        x.materials.clear(); x.materials.append(bpy.data.materials[reg])
        if dec < 1:
            o = bpy.data.objects.new('t', x); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = dec; bpy.context.view_layer.update(); y = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); x = y
        for v in x.vertices: lo = Vector(map(min, lo, v.co)); hi = Vector(map(max, hi, v.co))
        out.append((x, reg))
    if center:
        c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
        for x, _ in out: x.transform(Matrix.Translation(-c))
    for x, _ in out: x.transform(K3.inverted())          # in coordinate del gioco
    _cache[key] = out; print('  oggetto', key, 'tri', sum(sum(p.loop_total - 2 for p in x.polygons) for x, _ in out), 'dim', [round(v, 2) for v in (hi - lo)], flush=True); return out
def prop(name, x=0, y=0, z=0, ry=0, sc=1, rx=0, rz=0, vlit=True, **k):
    r = []
    for me, reg in load(name, **k):
        with at(x, y, z, ry=ry, rx=rx, rz=rz, sc=sc): r.append(addmesh(me.copy(), reg, uv='keep', smooth=0 if False else 60, wn=False, vlit=vlit))
    return r

# ---------- luci ----------
def area(x, y, z, sx, sz, power, color=(1, 1, 1), rx=0, ry=0, rz=0):
    """luce rettangolare che punta in basso (rx,ry,rz per girarla)"""
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sz; l.energy = power; l.color = color; o = bpy.data.objects.new('a', l); o.matrix_world = K3 @ stack[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx - PI / 2, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z'); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; LIGHTS.append(o); return o
def point(x, y, z, power, color=(1, 1, 1), r=.08):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.color = color; l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); o.matrix_world = K3 @ stack[-1] @ Matrix.Translation((x, y, z)); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; LIGHTS.append(o); return o
def spot(x, y, z, tx, ty, tz, power, color=(1, 1, 1), deg=50, blend=.5, r=.1):
    l = bpy.data.lights.new('s', 'SPOT'); l.energy = power; l.color = color; l.spot_size = math.radians(deg); l.spot_blend = blend; l.shadow_soft_size = r; o = bpy.data.objects.new('s', l); M = K3 @ stack[-1]; p = M @ Vector((x, y, z)); q = M @ Vector((tx, ty, tz)); o.location = p; o.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; LIGHTS.append(o); return o
def sun(dx, dy, dz, power, color=(1, 1, 1), deg=.6):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = color; l.angle = math.radians(deg); o = bpy.data.objects.new('sun', l); o.rotation_euler = (K3.to_3x3() @ Vector((dx, dy, dz))).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); LIGHTS.append(o); return o
