from cuoci import *; from arredi import *
W = 'officina'; Q = os.environ.get('Q', 'bozza')
start('officina', 1.0); C = json.load(open(SKY + 'cieli.json'))[W]
mat('mattone', 'mattone_f', 2.0, (.95, .90, .86)); mat('cemento', 'cemento', 3.0, (.90, .86, .80), .85); mat('assi', 'assi', 1.8, (1.0, .92, .82), .9); mat('legno', 'legno', 1.2, (.98, .82, .64), .7); mat('verde', 'verniciato', 1.4, (.16, .27, .22), .75, .2); mat('giallo', 'verniciato', 1.6, (.80, .50, .06), .7, .2)
mat('ferro', 'lastre', 1.2, (.55, .54, .53), .85, None); mat('ottone', 'spazzolato', .45, (.76, .52, .24), .5, 1); mat('acciaio', 'spazzolato', .4, (.55, .55, .56), .45, 1); mat('scuro', None, 1, (.025, .025, .027), .4); mat('ghiaia', 'roccia', 1.2, (1.5, 1.4, 1.3), 1); mat('luce', None, 1, (0, 0, 0), emit=(9, 6.6, 3.8), show=(4, 2.7, 1.3)); mat('intonaco', 'intonaco', 2.6, (1.25, 1.2, 1.1))
X, Zf, Zb, H, HR = 10.5, -8.6, 7.6, 6.2, 9.4; ZC = (Zf + Zb) / 2; ZL = Zb - Zf
ST = (-66, -22, 22, 66); RP = 3.1
with at(0, 0, ZC): 
    bm = bmesh.new(); v = [bm.verts.new(p) for p in ((-X, 0, -ZL / 2), (-X, 0, ZL / 2), (X, 0, ZL / 2), (X, 0, -ZL / 2))]; bm.faces.new(v); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True); add(bm, 'cemento', wn=False)
# binari a terra che attraversano la sala
for x0 in (0,):
    for s in (-1, 1):
        with at(x0 + s * .72, .0, ZC): box(.07, .012, ZL, 'acciaio', bev=.003); 
        with at(x0 + s * .80, .0, ZC): box(.05, .006, ZL, 'scuro', bev=0)
# muri: pilastri, finestroni ad arco, zoccolo
def finestrone(w=2.3, h=3.6, y=1.35):
    R = w / 2; pts = [(-R, 0), (R, 0), (R, h - R)] + [(R * math.cos(a), h - R + R * math.sin(a)) for a in [PI * i / 14 for i in range(1, 14)]] + [(-R, h - R)]
    with at(0, y, 0):
        for i in range(-2, 3):
            hh = h - R + math.sqrt(max(0, R * R - (i * w / 5) ** 2)) - .02
            if abs(i) < 3:
                with at(i * w / 5 , 0, 0): box(.035, hh, .05, 'verde', bev=.006)
        for j in range(1, 7):
            yy = j * .52; hw = R if yy < h - R else math.sqrt(max(.001, R * R - (yy - (h - R)) ** 2))
            with at(0, yy, 0): box(2 * hw, .03, .045, 'verde', bev=.005)
        tube([(x, yy, 0) for x, yy in pts], .035, 'verde', 6, closed=True)
        with at(0, -.12, .12): box(w + .3, .12, .5, 'intonaco', bev=.02)
def muro(L, n, w=2.3, h=3.6, y=1.35, vuoti=()):
    """parete lungo x, faccia verso +z, con n finestre"""
    P = L / n; R = w / 2; d = .42
    for i in range(n):
        x = -L / 2 + P * (i + .5)
        with at(x, 0, 0):
            if i in vuoti: 
                with at(0, 0, -d / 2): box(P, H, d, 'mattone', bev=0)
            else:
                a = [PI * k / 12 for k in range(13)]; hole = [(R * math.cos(t), y + h - R + R * math.sin(t)) for t in a]
                pts = [(-P / 2, 0), (P / 2, 0), (P / 2, H), (-P / 2, H)]; bm = bmesh.new(); o = [bm.verts.new((px, py, 0)) for px, py in ((-P / 2, 0), (-R, 0), (R, 0), (P / 2, 0), (P / 2, y), (P / 2, y + h - R), (P / 2, H), (0, H), (-P / 2, H), (-P / 2, y + h - R), (-P / 2, y))]
                a0, a1 = bm.verts.new((-R, y, 0)), bm.verts.new((R, y, 0)); hv = [bm.verts.new((px, py, 0)) for px, py in hole]; m = 6
                for f in ((o[0], o[1], a0, o[10]), (o[1], o[2], a1, a0), (o[2], o[3], o[4], a1), (o[10], a0, hv[-1], o[9]), (a1, o[4], o[5], hv[0])): bm.faces.new(f)
                bm.faces.new([hv[0], o[5], o[6]]); [bm.faces.new([hv[k], o[6], hv[k + 1]][:: 1]) for k in range(0, 5)] if False else None
                bm.faces.new([hv[k] for k in range(0, m + 1)] + [o[7], o[6]][:: 1]); bm.faces.new([hv[k] for k in range(m, 13)] + [o[9], o[8], o[7]])
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); 
                if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
                bmesh.ops.triangulate(bm, faces=bm.faces[:]); add(bm, 'mattone', wn=False, off=(x / 2.0, 0))
                rim = [(-R, y), (R, y)] + hole[:]; bm = bmesh.new(); f0 = [bm.verts.new((px, py, 0)) for px, py in rim]; f1 = [bm.verts.new((px, py, -d)) for px, py in rim]; N = len(rim)
                for k in range(N): bm.faces.new([f0[k], f0[(k + 1) % N], f1[(k + 1) % N], f1[k]])
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); c = Vector((0, y + h / 2, -d / 2)); 
                if sum((f.normal.dot(c - f.calc_center_median())) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
                add(bm, 'mattone', wn=False)
                with at(0, 0, -.2): finestrone(w, h, y)
                for k in range(9):          # ghiera di mattoni in rilievo
                    t = PI * (k + .5) / 9
                    with at((R + .16) * math.cos(t), y + h - R + (R + .16) * math.sin(t), .02, rz=t - PI / 2): box(.36, .30, .07, 'intonaco' if k == 4 else 'mattone', bev=.012, base=False)
        with at(-L / 2 + P * i, 0, .12): box(.62, H, .3, 'mattone', bev=.015); 
        with at(-L / 2 + P * i, 0, .13): box(.74, .5, .4, 'intonaco', bev=.02)
        with at(-L / 2 + P * i, H - .3, .13): box(.74, .3, .4, 'intonaco', bev=.02)
    with at(0, 0, .03): box(L, .32, .08, 'intonaco', bev=.01)
with at(0, 0, Zf): muro(2 * X, 5)
with at(0, 0, Zb, ry=PI): muro(2 * X, 5, vuoti=(2,))
with at(-X, 0, ZC, ry=PI / 2): muro(ZL, 4)
with at(X, 0, ZC, ry=-PI / 2): muro(ZL, 4)
# timpani e tetto con lucernario
for z, r in ((Zf, 0), (Zb, PI)):
    with at(0, H, z, ry=r): prism([(-X, 0), (X, 0), (1.9, HR - H), (-1.9, HR - H)], .3, 'mattone', bev=0)
for s in (-1, 1):
    L = math.hypot(X - 1.9, HR - H); a = math.atan2(HR - H, X - 1.9)
    with at(s * (X + 1.9) / 2, (H + HR) / 2 + .05, ZC, rz=-s * a): box(L + .3, .10, ZL + .4, 'assi', bev=0, uvr=1, base=False)
    for k in range(8):
        with at(s * (X + 1.9) / 2, (H + HR) / 2 - .09, Zf + ZL * (k + .5) / 8, rz=-s * a): box(L, .16, .09, 'assi', bev=.01, base=False)
for k in range(9):                                       # lucernario
    with at(0, HR + .02, Zf + ZL * k / 8): box(3.9, .07, .05, 'verde', bev=.008)
for x in (-1.9, -.95, 0, .95, 1.9):
    with at(x, HR + .02, ZC): box(.05, .06, ZL, 'verde', bev=.008)
for k in range(4):                                       # capriate di ferro
    z = Zf + ZL * (k + .5) / 4
    with at(0, 0, z):
        P = [(-X, H - .05), (-1.9, HR - .1), (1.9, HR - .1), (X, H - .05)]
        tube([(x, y, 0) for x, y in P], .075, 'verde', 6); tube([(-X, H - .05, 0), (X, H - .05, 0)], .07, 'verde', 6)
        for i in range(1, 8):
            x = -X + 2 * X * i / 8; yt = HR - .1 if abs(x) < 1.9 else H + (HR - H) * (X - abs(x)) / (X - 1.9); tube([(x, H - .05, 0), (x, yt, 0)], .035, 'verde', 6); x2 = -X + 2 * X * (i + (1 if i < 4 else -1)) / 8; y2 = HR - .1 if abs(x2) < 1.95 else H + (HR - H) * (X - abs(x2)) / (X - 1.9); tube([(x, H - .05, 0), (x2, y2, 0)], .028, 'verde', 6)
# carroponte
with at(0, 5.3, -3.2):
    for s in (-1, 1): 
        with at(0, 0, s * .45): box(2 * X - .5, .42, .16, 'giallo', bev=.015)
    with at(3.0, .30, 0): box(1.3, .5, 1.3, 'giallo', bev=.03); 
    with at(3.0, .28, 0): box(.8, .3, .9, 'ferro', bev=.02, base=False)
    tube([(3.0, .1, 0), (3.0, -1.0, 0)], .016, 'acciaio', 6); 
    with at(3.0, -1.35, 0): box(.2, .36, .14, 'giallo', bev=.03); tube([(0, -.02, 0), (0, -.12, 0), (.09, -.2, 0), (.09, -.31, 0), (0, -.37, 0), (-.08, -.32, 0)], .024, 'acciaio', 8)
for s in (-1, 1):
    with at(s * (X - .34), 5.12, ZC): box(.16, .16, ZL, 'ferro', bev=.01)
for t in ST:
    with station(t, RP): pedana('cemento', 'ottone'); banco('ghisa', 'verde', 'ottone', 'scuro', legno='legno'); stele('verde', 'ottone', 'scuro', stile='metallo')
def viadotto(L, y, z, n):                                 # ponte in miniatura per il treno dei riporti
    with at(0, 0, z):
        for i in range(n + 1):
            with at(-L / 2 + L * i / n, 0, 0): box(.16, y - .16, .34, 'mattone', bev=.012, tile=1.2); box(.22, .12, .42, 'intonaco', bev=.012)
        for i in range(n):
            w = L / n - .16
            with at(-L / 2 + L * (i + .5) / n, y - .16 - w / 2 - .02, 0): 
                q = [(-w / 2 - .01, 0), (-w / 2 - .01, w / 2 + .05), (w / 2 + .01, w / 2 + .05), (w / 2 + .01, 0)] + [(w / 2 * math.cos(PI * k / 10), w / 2 * math.sin(PI * k / 10)) for k in range(11)]; prism(q, .32, 'mattone', bev=0, tile=1.2)
        with at(0, y - .14, 0): box(L + .5, .07, .44, 'intonaco', bev=.012); 
        with at(0, y - .07, 0): box(L + .5, .03, .34, 'ghiaia', bev=.01)
        for i in range(int(L / .11)):
            with at(-L / 2 + .055 + i * .11, y - .045, 0): box(.045, .022, .27, 'legno', bev=.004)
        for s in (-1, 1):
            with at(0, y - .024, s * .085): box(L + .5, .024, .016, 'acciaio', bev=.004)
with station(ST[0], RP): viadotto(3.4, 1.34, -2.15, 8)
with station(ST[1], RP): 
    viadotto(3.4, 1.34, -2.15, 8)
    with at(1.15, 1.34, -2.42): cyl(.02, .5, 'ferro', 10); 
# 3.3 pressa
with station(ST[2], RP):
    with at(0, 0, -2.6):
        box(2.7, .5, 1.1, 'ferro', bev=.03)
        with at(0, .5, 0): box(2.4, .12, .9, 'acciaio', bev=.015)
        for s in (-1, 1):
            with at(s * 1.18, .5, -.2): box(.24, 2.6, .5, 'verde', bev=.02); 
            with at(s * .86, .62, .12): cyl(.05, 2.2, 'acciaio', 20)
        with at(0, 2.9, -.2): box(2.7, .5, .7, 'verde', bev=.03)
        with at(0, 3.4, -.2): cyl(.34, .5, 'ottone', 32, bev=.02)
        with at(-1.05, 3.15, .24, rx=PI / 2): cyl(.52, .1, 'ferro', 40, bev=.015); torus(.44, .03, 'ottone', 40, 8)
        for k in range(8):
            with at(-1.05 + .3 * math.cos(k * PI / 4), 3.15 + .3 * math.sin(k * PI / 4), .30, rz=k * PI / 4): box(.32, .035, .03, 'ferro', bev=.006, base=False)
# 3.4 canale della divisione: scivolo con vasche
with station(ST[3], RP):
    with at(0, 0, -2.5):
        for i in range(5):
            with at(-1.5 + i * .75, 0, 0): box(.08, 1.92 - i * .16, .5, 'assi', bev=.008); 
        for s in (-1, 1):
            with at(0, 1.56, s * .17, rz=-.21): box(3.5, .12, .03, 'legno', bev=.006)
        with at(0, 1.52, 0, rz=-.21): box(3.5, .03, .32, 'legno', bev=.004)
        with at(1.95, .0, 0): box(.7, .85, .62, 'legno', bev=.015); 
        with at(1.95, .85, 0): 
            for a, b, c, d in ((.7, .04, 0, .29), (.7, .04, 0, -.29), (.04, .54, .33, 0), (.04, .54, -.33, 0)): 
                with at(c, 0, d): box(a, .2, b, 'ottone', bev=.006)
        with at(-1.95, 0, 0): box(.5, 2.0, .5, 'legno', bev=.015)
with at(0, 0, Zb - .35, ry=PI): portale('verde', 'ottone', 'scuro', stile='metallo')
# attrezzi scansionati
D = PI / 2
for n, x, z, ry, sc in (('old_military_compressor', -8.4, 3.6, D, 1), ('tool_cart', -5.2, 5.9, 2.6, 1), ('hand_truck', 5.9, 6.6, PI, 1), ('steel_frame_shelves_02', 9.5, 3.4, -D, 1), ('steel_frame_shelves_02', 9.5, 5.2, -D, 1), ('industrial_storage_cart', 7.0, 5.6, -2.2, 1), ('metal_office_desk', -9.2, -1.2, D, 1), ('metal_stool_01', -8.3, -1.0, 1, 1), ('barrel_03', 9.6, .9, .3, 1), ('barrel_03', 9.4, 1.7, 1.4, 1), ('ladder_sectioned_01', -9.7, 6.4, 1.2, 1), ('portable_generator', 5.0, 4.9, 2.4, 1), ('wall_clock', 0, 0, 0, 1)):
    if n == 'wall_clock': prop(n, 0, 4.2, Zf + .16, 0, 2.2); continue
    prop(n, x, 0, z, ry, sc, dec=.35 if n in ('old_military_compressor',) else .5 if n in ('tool_cart', 'portable_generator', 'ladder_sectioned_01', 'industrial_storage_cart') else 1, only=None)
for x, z in ((-6.4, -4.6), (6.4, -4.6), (-6.4, 3.0), (6.4, 3.0)):       # lampade a campana
    with at(x, 4.5, z): lathe([(.34, 0), (.30, .03), (.12, .16), (.06, .2), (.05, .3), (0, .31)], 'verde', 24); lathe([(0, .10), (.10, .06), (0, .02)][::-1], 'luce', 16); tube([(0, .3, 0), (0, 1.65, 0)], .012, 'scuro', 5); spot(0, .02, 0, 0, -4, 0, 170, (1, .80, .55), 120, .6, .1)
area(0, HR - .15, ZC, 3.6, ZL - 1, 900, (.86, .93, 1))
for t in ST:
    with station(t, RP): spot(.5, 4.6, 1.5, 0, .9, -.8, 90, (1, .88, .72), 60, .8, .25)
if __name__ == '__main__':
    if 'foto' in sys.argv: apply_mods(); shot(OUT + 'o1.jpg', (0, 1.65, 2.6), (0, 2.2, -6), 78, 640, 360, 10); shot(OUT + 'o2.jpg', (-2.6, 1.6, -1.0), (-5.6, 1.6, -3.0), 76, 640, 360, 10); shot(OUT + 'o3.jpg', (-1.4, 1.7, -4.0), (4, 1.6, 6), 78, 640, 360, 10)
    else: bake(W, *((1024, 24, 48) if Q == 'bozza' else (3072, 48, 256)), extra=dict(C, so=1.8))
