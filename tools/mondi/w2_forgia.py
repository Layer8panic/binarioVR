from cuoci import *; from arredi import *; from lib import _fbm
W = 'forgia'; Q = os.environ.get('Q', 'bozza')
start('forgia', 1.5); C = json.load(open(SKY + 'cieli.json'))[W]
mat('basalto', 'basalto', 2.6, (.95, .80, .72), 1, nk=1.3); mat('roccia', 'roccia', 2.4, (.80, .62, .54), 1, nk=1.3); mat('lastre', 'lastre', 1.7, (.92, .88, .84), 1, None); mat('ferro', 'ruggine', 1.2, (.55, .50, .48), .9, None)
mat('ottone', 'spazzolato', .45, (.66, .40, .16), .7, 1); mat('acciaio', 'spazzolato', .4, (.36, .36, .38), .62, 1); mat('scuro', None, 1, (.02, .018, .017), .4); mat('mattoni', 'mattone', 1.9, (.62, .50, .46))
mat('lava', None, 3, (0, 0, 0), emit=(5.2, 1.5, .22), show=(2.6, .7, .1)); mat('fuoco', None, 1, (0, 0, 0), emit=(16, 5.2, .9), show=(5, 1.5, .22)); mat('occhi', None, 1, (0, 0, 0), emit=(9, 2.6, .3), show=(4.2, 1.15, .14)); mat('luce', None, 1, (0, 0, 0), emit=(9, 3, .5), show=(3.8, 1.1, .16))
ST = (-66, -22, 22, 66); RP = 3.0; RL = 6.4
# piattaforma: lastre di ferro su un pilastro di basalto
disco(2.0, 'lastre', seg=48); pipe(2.14, 2.0, .03, 'ferro', 64, bev=.008); disco(5.7, 'lastre', ri=2.14, seg=96); pipe(RL, 5.7, .05, 'ferro', 96, bev=.012)
for i in range(16):
    with at(ry=2 * PI * (i + .5) / 16):
        with at(0, 0, -3.95): box(.10, .022, 3.5, 'ferro', bev=.006)
        for r in (2.6, 3.4, 4.2, 5.0):
            with at(0, .02, -r): cyl(.026, .014, 'acciaio', 8, bev=.006)
for i in range(64):
    with at(ry=2 * PI * i / 64):
        with at(0, .048, -6.05): cyl(.034, .02, 'acciaio', 8, bev=.008)
with at(y=-2.2): rockwall_n = lathe([(RL + .55, 0), (RL + .3, .8), (RL + .12, 1.6), (RL, 2.2)], 'basalto', 96, tile=2.2)
for i in range(44):                                     # colonne di basalto intorno al bordo
    a = 2 * PI * i / 44 + rnd.uniform(-.03, .03); h = rnd.uniform(1.4, 2.15)
    with at(math.sin(a) * (RL + .34), -2.2, math.cos(a) * (RL + .34), ry=rnd.random()): cyl(rnd.uniform(.38, .5), h, 'basalto', 6, bev=.03, smooth=30)
polar([5.5, 7, 8.5, 10, 11.5, 13.5], 64, lambda x, z: -1.15, 'lava')
# caverna: pareti a colonne, soffitto con cratere
rockwall(12.2, 12.5, 'basalto', 150, 18, amp=1.1, lean=-1.2, seed=3, freq=.22, col=1.05) if False else None
with at(y=-1.6): rockwall(12.0, 14.5, 'basalto', 168, 20, amp=1.25, lean=-1.6, seed=4, freq=.20, col=.95)
polar([4.2, 4.5, 5.2, 6.2, 7.4, 8.8, 10.2, 11.8, 13], 96, lambda x, z: 11.2 + 1.5 * _fbm(x * .3, z * .3, 4, 5, 2, .55) * 2 - .22 * (math.hypot(x, z) - 4.2) + (1.5 if math.hypot(x, z) < 4.4 else 0), 'roccia', down=True, tile=2.6)
with at(y=11.0): lathe([(4.25, 0), (4.15, 1.4), (4.6, 3.4)], 'roccia', 64, tile=2.4)
for i in range(26):                                     # rocce nella lava e stalattiti
    a = rnd.uniform(0, 2 * PI); r = rnd.uniform(8.6, 11.2); s = rnd.uniform(.35, 1.1)
    with at(math.sin(a) * r, -1.25, math.cos(a) * r, ry=a * 3): rock(s, s * rnd.uniform(.35, .8), s, 'basalto', i, 3, flat=.5)
for i in range(18):
    a = rnd.uniform(0, 2 * PI); r = rnd.uniform(6, 11); L = rnd.uniform(.8, 2.4)
    with at(math.sin(a) * r, 11.6 - .22 * (r - 4.2) - L, math.cos(a) * r): lathe([(0, 0), (.05, .1), (.16, L * .5), (.34, L), (.55, L + .7)], 'roccia', 9, uv='cyl', smooth=60)
for a, w, h in ((math.radians(-4), 1.3, 9.5), (math.radians(-100), .8, 7.5), (math.radians(118), 1.0, 8.5)):       # colate di lava
    with at(math.sin(a) * 10.9, -1.3, -math.cos(a) * 10.9, ry=-a):
        n = 14; q = [(-w / 2 * (1 - .35 * i / n) + .12 * fbm(i * .5, a, 1, 2), h * i / n) for i in range(n + 1)] + [(w / 2 * (1 - .35 * i / n) + .12 * fbm(i * .5, a, 7, 2), h * i / n) for i in range(n, -1, -1)]; bm = bmesh.new(); L = [bm.verts.new((x, y, .25 + .5 * math.sin(y * .7) * .5 - y * .02)) for x, y in q[:n + 1]]; R = [bm.verts.new((x, y, .25 + .5 * math.sin(y * .7) * .5 - y * .02)) for x, y in q[n + 1:][::-1]]; [bm.faces.new((L[i], R[i], R[i + 1], L[i + 1])) for i in range(n)]; add(bm, 'lava', smooth=180, wn=False)
        for i in range(9):
            y = rnd.uniform(0, h); sd = rnd.choice((-1, 1))
            with at(sd * (w / 2 + .3), y, .1, ry=i): rock(.45, .6, .5, 'basalto', i + 50, 2, flat=.5)
# stazioni
for t in ST:
    with station(t, RP): pedana('lastre', 'luce'); banco('piastra', 'ferro', 'ottone', 'scuro'); stele('ferro', 'ottone', 'scuro', stile='metallo')
def catena(p, q, n=14, sag=.25, r=.034):
    P, Qv = Vector(p), Vector(q); L = (Qv - P).length; m = max(4, int(L / .095)); d = Qv - P
    for i in range(m):
        t = (i + .5) / m; c = P + d * t - Vector((0, sag * 4 * t * (1 - t), 0)); g = d.normalized() - Vector((0, sag * 4 * (1 - 2 * t) / L, 0)); g.normalize(); R = Vector((1, 0, 0)).rotation_difference(g).to_matrix().to_4x4() @ Matrix.Rotation(PI / 2 * (i % 2) + .3, 4, 'X')
        stack.append(stack[-1] @ Matrix.Translation(c) @ R); tube([(.066 * math.cos(a), .040 * math.sin(a), 0) for a in [2 * PI * k / 8 for k in range(8)]], .0125, 'ferro', 4, closed=True, vlit=True); stack.pop()
# 2.1 maglio: due incudini sul banco (le mette il gioco); dietro, la pressa a vapore
with station(ST[0], RP):
    with at(0, 0, -3.0):
        box(2.3, .34, 1.3, 'basalto', bev=.05)
        for s in (-1, 1):
            with at(s * .92, .34, 0): prism([(-.20, 0), (.20, 0), (.17, .3), (.13, 2.6), (.17, 3.0), (-.17, 3.0), (-.13, 2.6), (-.17, .3)], .5, 'ferro', bev=.02)
        with at(0, 3.3, 0): box(2.36, .46, .66, 'ferro', bev=.04); 
        with at(0, 3.76, 0): cyl(.36, .9, 'ferro', 32, bev=.03); 
        with at(0, 4.66, 0): cyl(.42, .10, 'ottone', 32, bev=.02)
        with at(0, .34, 0): prism([(-.42, 0), (.42, 0), (.30, .16), (.24, .34), (.40, .50), (.40, .62), (-.40, .62), (-.40, .50), (-.24, .34), (-.30, .16)], .62, 'acciaio', bev=.02)
        for x, y in ((-1.02, 3.42), (1.02, 3.42), (-1.02, 3.62), (1.02, 3.62), (0, 3.52)):
            with at(x, y, .33, rx=PI / 2): cyl(.035, .03, 'ottone', 10, bev=.01)
        tube(bez((.36, 4.3, 0), (1.3, 4.3, 0), (1.5, 4.4, -.4), (1.6, 6.8, -1.2), 14), .07, 'ottone', 10)
# 2.2 ruota dei numeri: cerchio di ferro (i segni li disegna il gioco) e ponte delle campane
with station(ST[1], RP):
    with at(0, 0, -5.2):
        with at(0, -2.0, 0): cyl(1.9, 2.0, 'basalto', 7, r2=1.6, bev=.06, smooth=30)
        with at(0, 2.35, 0): torus(1.78, .085, 'ferro', 72, 10); torus(1.36, .035, 'ottone', 64, 8); prism([(1.76 * math.cos(2 * PI * i / 64), 1.76 * math.sin(2 * PI * i / 64)) for i in range(64)], .05, 'scuro', bev=0)
        for s in (-1, 1):
            with at(s * 1.95, -.4, 0): box(.26, 5.4, .34, 'ferro', bev=.03)
        with at(0, 5.0, 0): box(5.6, .26, .36, 'ferro', bev=.03)
        for s in (-1, 1): tube([(s * 1.95, 3.6, 0), (s * 2.6, 5.0, 0)], .06, 'ferro', 8); catena((s * 2.5, 5.0, 0), (s * 2.5, 4.62, 0), sag=0)
# 2.3 le quattro maschere
with station(ST[2], RP):
    with at(0, 0, -3.35):
        for s in (-1, 1):
            with at(s * 2.35, 0, 0): box(.2, 3.7, .2, 'ferro', bev=.02); 
        with at(0, 3.6, 0): box(5.0, .2, .24, 'ferro', bev=.02)
        with at(0, .0, 0): box(4.9, .16, .5, 'basalto', bev=.03)
        for i, kw in enumerate((dict(brow=-.5, mouth=-1.6, eye=1.05), dict(brow=.45, mouth=.9, eye=.9), dict(brow=.05, mouth=2.4, eye=1.1, nose=1.2), dict(brow=-.15, mouth=.0, eye=1.3, nose=.8))):
            x = -1.68 + i * 1.12
            with at(x, 2.42, .05): maschera('ottone', sc=.70, glow='occhi', tile=.6, **kw)
            catena((x - .25, 3.6, 0), (x - .25, 2.95, 0), sag=0); catena((x + .25, 3.6, 0), (x + .25, 2.95, 0), sag=0)
            with at(x, 1.32, .06): box(.86, .30, .07, 'ferro', bev=.015)
# 2.4 prisma: piedistallo e arco graduato
with station(ST[3], RP):
    with at(0, 0, -2.7):
        cyl(.66, .18, 'basalto', 8, bev=.03, smooth=30)
        with at(y=.18): lathe([(.44, 0), (.40, .1), (.24, .24), (.20, .7), (.26, .86), (.50, .98), (.50, 1.06), (0, 1.06)], 'ferro', 32)
        with at(y=1.24): pipe(.50, .44, .03, 'ottone', 40, bev=.006)
    with at(0, 1.55, -2.7):
        for r in (2.05, 2.32): tube([(r * math.sin(a), r * math.cos(a) * .0 + 0, -r * math.cos(a)) for a in [(-1.05 + 2.1 * i / 40) for i in range(41)]], .02, 'ottone', 6)
        for i in range(13):
            a = -1.05 + 2.1 * i / 12; tube([(2.05 * math.sin(a), 0, -2.05 * math.cos(a)), (2.32 * math.sin(a), 0, -2.32 * math.cos(a))], .012, 'ottone', 5)
        for a in (-1.05, 1.05, 0): tube([(2.2 * math.sin(a), 0, -2.2 * math.cos(a)), (2.2 * math.sin(a), -1.9, -2.2 * math.cos(a))], .03, 'ferro', 8)
# ringhiera di catene, ponte e portale
P = [math.radians(t) for t in list(range(-172, -80, 13)) + list(range(94, 176, 13))]
for a in P:
    with at(math.sin(a) * 6.05, .05, -math.cos(a) * 6.05): lathe([(.09, 0), (.09, .06), (.045, .1), (.04, .86), (.07, .9), (.08, .97), (.05, 1.03), (0, 1.05)], 'ferro', 12)
for a, b in zip(P, P[1:]):
    if b - a < .3:
        for y in (.86, .5): catena((math.sin(a) * 6.05, y + .05, -math.cos(a) * 6.05), (math.sin(b) * 6.05, y + .05, -math.cos(b) * 6.05), sag=.14)
with at(0, 0, 8.2): box(2.8, .3, 4.6, 'basalto', bev=.06, base=False); 
with at(0, 0, 8.6, ry=PI): portale('basalto', 'luce', 'scuro')
for s in (-1, 1):
    with at(s * 1.55, .0, 7.0): lathe([(.24, 0), (.2, .1), (.08, .22), (.07, 1.0), (.22, 1.2), (.30, 1.42), (.26, 1.42), (.18, 1.24), (0, 1.2)], 'ferro', 16)
    with at(s * 1.55, 1.30, 7.0): rock(.2, .12, .2, 'fuoco', 5, 2, smooth=60)
    point(s * 1.55, 1.75, 7.0, 60, (1, .42, .12), .12)
# forgia a carbone, attrezzi, botti
with station(-104, 4.9):
    box(1.9, .82, 1.1, 'mattoni', bev=.03)
    with at(0, .82, 0): box(2.0, .1, 1.2, 'basalto', bev=.02)
    for i in range(26):
        with at(rnd.uniform(-.55, .55), .93, rnd.uniform(-.3, .3), ry=rnd.random() * 6): rock(.09, .07, .09, 'fuoco' if i % 3 == 0 else 'basalto', i, 1, smooth=30)
    with at(0, 1.9, -.2): lathe([(.95, 0), (.9, .1), (.34, .9), (.26, 1.0), (.26, 5)], 'ferro', 4, uv='box', smooth=20)
    for s in (-1, 1): tube([(s * .85, .9, -.45), (s * .72, 1.95, -.45)], .035, 'ferro', 6)
    point(0, 1.2, .2, 130, (1, .4, .1), .15)
for n, x, z, ry, sc in (('barrel_03', -5.0, 2.6, .4, 1), ('barrel_03', -4.5, 3.3, 1.9, 1), ('wooden_bucket_01', -3.9, 2.9, .7, 1.1), ('barrel_03', 5.2, 2.4, 2.2, 1), ('wooden_bucket_01', 4.7, 3.1, 2.4, 1.1)): prop(n, x, 0, z, ry, sc)
with station(112, 5.1):
    box(1.5, .09, .6, 'ferro', bev=.02, base=False) if False else None
    for s in (-1, 1): tube([(s * .7, 0, 0), (s * .7, 1.9, 0)], .035, 'ferro', 8)
    tube([(-.8, 1.85, 0), (.8, 1.85, 0)], .03, 'ferro', 8)
    for i in range(5):
        with at(-.56 + i * .28, .95, .02, rz=rnd.uniform(-.04, .04)): cyl(.017, .86, 'ferro', 8, bev=.004); 
        with at(-.56 + i * .28, .86, .02): box(.05 + .05 * (i % 3), .16, .06, 'acciaio', bev=.012)
area(0, 12.5, 0, 6, 6, 3600, (1, .66, .50)); area(-3, 8, 6, 4, 4, 900, (.50, .62, 1), rx=-.6); area(4, 8, -7, 3, 3, 420, (.50, .62, 1), rx=.5)
for t in ST:
    with station(t, RP): spot(.6, 5.4, 1.6, 0, .9, -.9, 620, (1, .78, .58), 60, .8, .2)
if __name__ == '__main__':
    if 'foto' in sys.argv: apply_mods(); shot(OUT + 'f1.jpg', (0, 1.65, 1.8), (0, 1.9, -6), 78, 640, 360, 10); shot(OUT + 'f2.jpg', (1.0, 1.65, -1.2), (3.0, 1.9, -6), 74, 640, 360, 10); shot(OUT + 'f3.jpg', (2.4, 1.7, -2.0), (-4, 1.5, 5), 78, 640, 360, 10)
    else: bake(W, *((1024, 24, 48) if Q == 'bozza' else (2048, 56, 256)), extra=dict(C, so=2.2, sunDir=[.1, .97, .22], sunE=[0, 0, 0]))
