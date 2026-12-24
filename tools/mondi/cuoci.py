"""Cottura della luce (Cycles + OIDN) ed esportazione della geometria per il gioco."""
from lib import *
import lib, pyoidn
OIDN = os.path.join(os.path.dirname(pyoidn.__file__), 'oidn/bin/oidnDenoise'); OLIB = os.path.join(os.path.dirname(pyoidn.__file__), 'oidn/lib')
def pfm(f, a): a = np.asarray(a, '<f4')[..., :3]; open(f, 'wb').write(b'PF\n%d %d\n-1.0\n' % (a.shape[1], a.shape[0]) + a[::-1].tobytes())
def rpfm(f): d = open(f, 'rb'); d.readline(); w, h = map(int, d.readline().split()); d.readline(); return np.frombuffer(d.read(), '<f4').reshape(h, w, 3)[::-1].copy()
def denoise(a, kind='RT', alb=None, nrm=None, hdr=True):
    d = '/tmp/oidn_%d_' % os.getpid(); pfm(d + 'c.pfm', a); c = [OIDN, '-f', kind, '--hdr' if hdr else '--ldr', d + 'c.pfm', '-o', d + 'o.pfm', '--quality', 'high', '--maxmem', '2500']
    if alb is not None: pfm(d + 'a.pfm', alb); pfm(d + 'n.pfm', nrm); c += ['--alb', d + 'a.pfm', '--nrm', d + 'n.pfm']
    r = subprocess.run(c, env=dict(os.environ, LD_LIBRARY_PATH=OLIB), capture_output=True, text=True)
    if r.returncode: print(r.stdout[-500:], r.stderr[-500:]); return a
    return rpfm(d + 'o.pfm')
def apply_mods():
    dg = bpy.context.evaluated_depsgraph_get()
    for o in OBJ:
        if o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); o.data = me
def lightmap_uv(objs, margin):
    """unisce gli oggetti e crea le uv della mappa di luce, in proporzione all'area vera"""
    for o in objs:
        w = o['lm']; a = o.data.attributes.new('lmw', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.full(len(o.data.polygons), w, np.float32))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; me = o.data; l = me.uv_layers.new(name='lm'); me.uv_layers.active = l; l.active_render = False; me.uv_layers['uv0'].active_render = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, rotate_method='AXIS_ALIGNED'); bpy.ops.object.mode_set(mode='OBJECT')
    me = o.data; l = me.uv_layers['lm']; n = len(me.loops); uv = np.empty(n * 2, np.float32); l.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); w = np.empty(len(me.polygons), np.float32); me.attributes['lmw'].data.foreach_get('value', w); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); uv *= np.repeat(w, lt)[:, None]; l.data.foreach_set('uv', uv.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); return o
def set_target(img):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = img
        for x in nt.nodes: x.select = False
        n.select = True; nt.nodes.active = n
def grab(o, uvl='lm', light=None):
    """mesh -> vertici unici (pos, norm, uv0, uv1, luce) per materiale"""
    me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); L = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', L); mi = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', mi); nl = len(me.loops)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; no = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    P = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1); N = np.stack([no[:, 0], no[:, 2], -no[:, 1]], 1); uv = np.empty(nl * 2, np.float32); me.uv_layers['uv0'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).copy()
    u1 = np.zeros((nl, 2), np.float32)
    if uvl and uvl in me.uv_layers: me.uv_layers[uvl].data.foreach_get('uv', u1.ravel()) if False else None; t = np.empty(nl * 2, np.float32); me.uv_layers[uvl].data.foreach_get('uv', t); u1 = t.reshape(-1, 2)
    li = light[vi] if light is not None else np.zeros((nl, 3), np.float32); out = {}
    for k, m in enumerate(me.materials):
        l = L[np.repeat(mi == k, 3)]
        if not len(l): continue
        key = np.concatenate([np.round(P[l] * 4096), np.round(N[l] * 100), np.round(uv[l] * 2048), np.round(u1[l] * 16384)], 1).astype(np.int32); _, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); s = l[f]
        out.setdefault(m.name, []).append((P[s], N[s], uv[s], u1[s], li[s], inv.reshape(-1).astype(np.uint32)))
    return out
def bake(world, size=2048, spp=64, vspp=128, probe=(0, 1.5, 0), pspp=48, margin=.0012, extra=None, far=None):
    t0 = time.time(); d = OUT + world + '/'; os.makedirs(d, exist_ok=True); s = bpy.context.scene; s.cycles.use_adaptive_sampling = False; apply_mods(); ntri = sum(sum(p.loop_total - 2 for p in o.data.polygons) for o in OBJ); print(world, 'oggetti', len(OBJ), 'triangoli', ntri, flush=True)
    A = [o for o in OBJ if not o['vlit'] and not o['hid'] and not MATS[o.name.split('.')[0]].get('emit')]; V = [o for o in OBJ if o['vlit'] and not o['hid']]; E = [o for o in OBJ if MATS[o.name.split('.')[0]].get('emit') and not o['hid']]
    G = {}; info = dict(world=world, scale=1, vscale=1)
    def merge(g, lit):
        for k, L in g.items(): G.setdefault((k, lit), []).extend(L)
    for m in bpy.data.materials:          # la mappa di luce si cuoce senza rilievo (lo aggiunge il gioco) e senza metallo (che non ha luce diffusa)
        if m.use_nodes and m.node_tree.nodes.get('Principled BSDF'): b = m.node_tree.nodes['Principled BSDF']; m['met'] = b.inputs['Metallic'].default_value; b.inputs['Metallic'].default_value = 0
        if m.get('nm') and m.use_nodes:
            for l in list(m.node_tree.links):
                if l.to_socket.name == 'Normal' and l.to_node.type == 'BSDF_PRINCIPLED': m.node_tree.links.remove(l)
    if V:
        for k, o in enumerate(V): o.data = o.data if o.data.users == 1 else o.data.copy()
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in V]; bpy.context.view_layer.objects.active = V[0]
        if len(V) > 1: bpy.ops.object.join()
        v = bpy.context.view_layer.objects.active; ca = v.data.color_attributes.new('luce', 'FLOAT_COLOR', 'POINT'); v.data.color_attributes.active_color = ca
    if A:
        a = lightmap_uv(A, margin); print('  uv %.0fs' % (time.time() - t0), flush=True); img = bpy.data.images.new('lm', size, size, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; set_target(img)
        bpy.ops.object.select_all(action='DESELECT'); a.select_set(True); bpy.context.view_layer.objects.active = a; a.data.uv_layers.active = a.data.uv_layers['lm']; s.cycles.samples = spp
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, margin_type='EXTEND', use_clear=True, target='IMAGE_TEXTURES'); px = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(size, size, 4)[..., :3]; print('  luce %.0fs' % (time.time() - t0), flush=True)
        px = denoise(np.nan_to_num(px), 'RTLightmap'); px = np.clip(px, 0, None); lit = px[px.sum(2) > 1e-5]; sc = float(np.percentile(lit.max(1), 99.7)) * 1.05; info['scale'] = sc; np.save(d + 'lm.npy', px.astype(np.float16)); enc = np.clip(px / sc, 0, 1); enc = np.where(enc <= .0031308, enc * 12.92, 1.055 * enc ** (1 / 2.4) - .055)
        import cv2; cv2.imwrite(d + 'lm.png', (enc[::-1, :, ::-1] * 255 + .5).astype(np.uint8)); merge(grab(a), 'lm')
    if V:
        bpy.ops.object.select_all(action='DESELECT'); v.select_set(True); bpy.context.view_layer.objects.active = v; s.cycles.samples = vspp
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True, target='VERTEX_COLORS'); c = np.empty(len(v.data.vertices) * 4, np.float32); v.data.color_attributes['luce'].data.foreach_get('color', c); c = np.clip(np.nan_to_num(c.reshape(-1, 4)[:, :3]), 0, None); sc = float(np.percentile(c.max(1), 99.5)) * 1.05; info['vscale'] = sc; merge(grab(v, None, np.sqrt(np.clip(c / sc, 0, 1))), 'v'); print('  luce sui vertici %.0fs' % (time.time() - t0), flush=True)
    for o in E: merge(grab(o, None), 'e')
    # ---- esportazione ----
    meta = dict(info, mats=[]); buf = b''
    for (k, lit), L in sorted(G.items()):
        off = 0; I = []; P = [[] for _ in range(5)]
        for t in L:
            for q in range(5): P[q].append(t[q])
            I.append(t[5] + off); off += len(t[0])
        P = [np.concatenate(x).astype(np.float32) for x in P]; I = np.concatenate(I).astype(np.uint32); e = dict(MATS[k], name=k, lit=lit, nv=int(off), ni=int(len(I)), at=len(buf)); buf += b''.join(x.tobytes() for x in P) + I.tobytes(); meta['mats'].append(e); print('   ', k, lit, 'v', off, 'tri', len(I) // 3)
    if extra: meta.update(extra)
    json.dump(meta, open(d + 'geo.json', 'w')); open(d + 'geo.bin', 'wb').write(buf)
    for m in bpy.data.materials:
        if 'met' in m: m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = m['met']
    pano(d + 'env.npy', probe, 1024, pspp); print(world, 'fatto in %.0fs' % (time.time() - t0), flush=True)
def _render(w, h, spp, f):
    s = bpy.context.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoising_quality = 'HIGH'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3].copy(); bpy.data.images.remove(im); return a
def camera(p, t=None, fov=70, equi=False):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); q = lib.K3 @ Vector(p); o.location = q; c.clip_start = .02; c.clip_end = 5000; bpy.context.scene.camera = o
    if equi: c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o.rotation_euler = (PI / 2, 0, -PI / 2)          # centro immagine = +x, come nello shader del cielo
    else: c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); o.rotation_euler = ((lib.K3 @ Vector(t)) - q).to_track_quat('-Z', 'Y').to_euler()
    return o
def pano(f, p, w=1024, spp=48):
    camera(p, equi=True); a = _render(w, w // 2, spp, '/tmp/pano.exr'); np.save(f, a.astype(np.float16)); return a
def agx(c, punch=(1.0, 1.12, 1.18)):
    """stessa curva dello shader del gioco"""
    a = np.array([[.6274, .3293, .0433], [.0691, .9195, .0113], [.0164, .0880, .8956]]); i = np.array([[.856627153, .0951212405, .0482516061], [.137318973, .761241991, .101439036], [.111898213, .0767994186, .811302368]]); o = np.array([[1.12710058, -.110606643, -.0164939387], [-.141329763, 1.1578237, -.0164939387], [-.141329763, -.110606643, 1.25193641]]); b = np.array([[1.6605, -.5876, -.0728], [-.1246, 1.1329, -.0083], [-.0182, -.1006, 1.1187]])
    x = np.maximum(c.astype(np.float32) @ (i @ a).T.astype(np.float32), 1e-10); x = np.clip((np.log2(x) + 12.47393) / 16.5, 0, 1); x2 = x * x; x4 = x2 * x2; x = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + .4298 * x2 + .1191 * x - .00232
    x = np.maximum(x, 0) * punch[0]; x = x ** punch[1]; l = x @ np.array([.2126, .7152, .0722], np.float32); x = l[..., None] + (x - l[..., None]) * punch[2]; x = np.maximum(x @ o.T.astype(np.float32), 0) ** 2.2; return np.clip(x @ b.T.astype(np.float32), 0, 1)
def oetf(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def shot(f, p, t, fov=62, w=960, h=540, spp=24):
    import cv2; camera(p, t, fov); a = _render(w, h, spp, '/tmp/shot.exr'); cv2.imwrite(f, (oetf(agx(a))[..., ::-1] * 255).astype(np.uint8), [1, 90]); print('  foto', f, flush=True)
