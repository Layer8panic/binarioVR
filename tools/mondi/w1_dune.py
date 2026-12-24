from cuoci import *; from arredi import *
W = 'dune'; Q = os.environ.get('Q', 'bozza')
start('dune'); C = json.load(open(SKY + 'cieli.json'))[W]
mat('arenaria', 'arenaria', 2.6, (.98, .86, .70), nk=1); mat('mattoni', 'mattoni_s', 1.7, (.95, .80, .62)); mat('pietra', 'calcare', 1.3, (.93, .80, .63), 1); mat('sabbia', 'sabbia', 2.2, (.89, .76, .60), nk=1.2)
mat('ottone', 'spazzolato', .5, (.72, .47, .20), .55, 1); mat('scuro', None, 1, (.035, .03, .028), .5); mat('fuoco', None, 1, (0, 0, 0), 1, 0, emit=(9, 3.2, .7))
ST = (-66, -22, 22, 66); RP = 3.2
def ss(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def dune(x, z):
    r = math.hypot(x, z); a = math.degrees(math.atan2(x, -z))
    d1 = 1 - abs(math.sin(x * .072 + z * .045 + 1.2 * fbm(x * .03, z * .03, 3, 3) * 2)); d2 = 1 - abs(math.sin(x * .16 - z * .11 + 2 * fbm(x * .05, z * .05, 8, 3)))
    d = 4.2 * d1 ** 1.6 + .8 * d2 ** 1.5 + .5 * fbm(x * .11, z * .11, 1, 4); front = ss(17, 27, r) if abs(a) < 95 else ss(11, 19, r)
    h = -.62 + .16 * fbm(x * .35, z * .35, 2, 4) + front * d * .8 * (1 - ss(46, 66, r)) - .5 * ss(40, 70, r)
    if r < 9.6: h = min(h, -.34 - .1 * fbm(x * .5, z * .5, 5, 3) * 2) + .16 * (1 - ss(8.2, 9.6, r))
    return h
polar([7.9 * 1.075 ** i for i in range(31)], 168, dune, 'sabbia', lm=.10)
# pavimento: disco, anelli di conci, canale d'acqua, bordo
disco(1.5, 'arenaria'); pipe(1.72, 1.5, .012, 'pietra', 48, bev=.005); pipe(6.9, 6.62, .016, 'pietra', 96, bev=.006); disco(6.62, 'arenaria', ri=1.72, seg=96)
for k in range(16):
    with at(ry=2 * PI * k / 16): 
        with at(0, -.004, -4.3): box(.07, .012, 4.6, 'pietra', bev=.003)
lathe([(7.72, .06), (7.72, -.42), (6.9, -.42), (6.9, 0)], 'pietra', 96); N = 40
for i in range(N):
    a = 2 * PI * i / N
    with at(ry=a):
        if any(abs((math.degrees(-a) - t + 180) % 360 - 180) < 9 for t in (ST[0],)): continue
        with at(0, -.7 + rnd.uniform(-.015, .015), -7.98, ry=rnd.uniform(-.02, .02)): box(2 * PI * 7.98 / N - .015, .80, .52, 'pietra', bev=.025)
with at(y=-1.2): lathe([(8.25, 0), (8.25, .62)], 'mattoni', 96)
for k, t in enumerate(ST):
    with station(t, RP): pedana('pietra', 'ottone'); banco('pietra', 'pietra', 'ottone', 'scuro'); stele('pietra', 'ottone', 'scuro')
# --- 1.1 chiusa: spalle, architrave, canale
with station(ST[0], RP):
    for s in (-1, 1):
        with at(s * 1.62, -.8, -5.6): box(.86, 4.3, .95, 'mattoni', bev=.03)
        with at(s * 1.62, 3.5, -5.6): box(1.08, .22, 1.15, 'pietra', bev=.03)
        with at(s * 1.27, -.6, -9.2): box(.36, .85, 6.4, 'pietra', bev=.03)
        with at(s * 1.18, -.4, -5.05): box(.1, 3.9, .14, 'ottone', bev=.012)
    with at(0, 3.72, -5.6): box(4.5, .5, .9, 'pietra', bev=.04)
    with at(0, 4.22, -5.6): prism([(-1.5, 0), (1.5, 0), (1.1, .34), (-1.1, .34)], .7, 'pietra', bev=.03)
    with at(0, -.62, -9.0): box(2.3, .1, 7.4, 'pietra', bev=.01)
    for i in range(8):
        with at((i - 3.5) * 1.55, -.75, -11.6): box(1.24, .52, 1.24, 'pietra', bev=.04); 
        with at((i - 3.5) * 1.55, -.24, -11.6): pipe(.58, .47, .06, 'ottone', 4, bev=.01) if False else box(1.06, .05, 1.06, 'ottone', bev=.012)
# --- 1.2 forno a cupola con due bocche
with station(ST[1], RP):
    with at(0, 0, -3.3):
        box(3.0, .34, 2.3, 'pietra', bev=.03); lathe([(1.18, .34), (1.2, 1.0), (1.12, 1.45), (.92, 1.86), (.62, 2.16), (.34, 2.3), (.30, 2.9), (.36, 2.98), (.36, 3.06), (.24, 3.06), (.22, 2.4)], 'mattoni', 40, tile=1.3, smooth=60)
        for s in (-1, 1):
            with at(s * .52, .52, 1.02): arch(.56, .74, .42, 'pietra', th=.15, n=7, ph=.25, bev=.012)
            with at(s * .52, .56, .98): box(.54, .66, .02, 'scuro', bev=0)
            with at(s * .52, .58, 1.02): box(.46, .16, .05, 'fuoco', bev=0)
            point(s * .52, .85, 1.45, 14, (1, .45, .14), .1)
        for y in (.98, 1.62): torus_y = None
        with at(0, 1.05, 0): lathe([(1.2, 0), (1.235, .01), (1.235, .07), (1.19, .08)], 'ottone', 40)
        for a in range(12):
            with at(ry=2 * PI * a / 12):
                with at(0, 1.05, -1.235): box(.05, .07, .03, 'ottone', bev=.008)
# --- 1.3 clessidra: telaio (il vetro e la sabbia li muove il gioco)
with station(ST[2], RP):
    with at(0, 0, -3.1):
        cyl(1.25, .26, 'pietra', 48, bev=.03)
        for y in (.26, 3.32):
            with at(y=y): lathe([(0, 0), (.98, 0), (1.02, .02), (1.02, .05), (.96, .08), (.96, .11), (0, .11)], 'ottone', 48)
        for i in range(4):
            a = PI / 4 + i * PI / 2
            with at(math.sin(a) * .86, .37, math.cos(a) * .86): lathe([(.055, 0), (.055, .08), (.03, .12), (.028, 1.36), (.05, 1.42), (.05, 1.54), (.028, 1.6), (.03, 2.84), (.055, 2.88), (.055, 2.96)], 'ottone', 16)
        with at(0, 1.80, 0): pipe(.20, .13, .09, 'ottone', 32, bev=.012)
# --- 1.4 biblioteca della memoria: 8 nicchie
with station(ST[3], RP):
    with at(0, 0, -3.3):
        box(4.3, .22, 1.1, 'pietra', bev=.03)
        with at(0, .22, -.42): box(4.0, 2.6, .14, 'mattoni', bev=.01)
        for i in range(5):
            with at(-1.9 + i * .95, .22, -.02): box(.17, 2.6, .8, 'pietra', bev=.02)
        for j in range(3):
            with at(0, .22 + j * 1.24, -.0): box(4.0, .14, .86, 'pietra', bev=.02)
        with at(0, 2.84, 0): box(4.3, .22, 1.0, 'pietra', bev=.03)
        with at(0, 3.06, 0): prism([(-2.1, 0), (2.1, 0), (0, .62)], .7, 'pietra', bev=.03)
        for i in range(4):
            for j in range(2):
                with at(-1.425 + i * .95, .385 + j * 1.24, .43): box(.34, .10, .012, 'ottone', bev=.004)
# portale di ritorno
with at(0, 0, 5.75, ry=PI): portale('pietra', 'ottone', 'scuro')
# colonne, archi, muri rotti
for t, h, b in ((-44, 4.6, 0), (0, 3.1, .5), (44, 4.6, 0), (-96, 2.2, .6), (96, 4.6, 0), (-124, 4.6, 0), (124, 1.5, .5), (-150, 3.4, .6), (150, 4.6, 0)):
    with station(t, 6.2): column(h, .29, 'pietra', 16, broken=b, seed=t, cap=not b, mt2='pietra', smooth=60) if False else column(h, .29, 'pietra', 16, broken=b, seed=t, cap=not b, mt2='pietra')
for a, b in ((-124, -96), (96, 124)): pass
with station(-110, 6.2):
    pass
for t, w, h, s in ((-88, 5.2, 2.6, 1), (92, 6, 3.2, 2), (-140, 4.4, 1.9, 3), (138, 5, 2.5, 4), (180, 9, 3.4, 5)):
    with station(t, 9.1):
        with at(0, -.6, 0): blocks(w, h, .55, 'arenaria' if s % 2 else 'pietra', .85, .42, .02, .035, broken=lambda x, h=h, s=s, w=w: h * (.62 + .5 * fbm(x * .55 + s * 3, s, 0, 3) * 2) * (1 - .35 * abs(x / w * 2) ** 3))
for x, y, z, sx, ry, rz in ((-9.4, -.35, 2.3, .9, .4, .2), (9.6, -.4, 1.4, 1.0, 1.1, -.15), (-10.4, -.45, 4.6, .8, 2.0, .1), (10.9, -.42, -4.2, .7, .3, .3), (3.2, -.5, 10.6, .9, .9, .12), (-4.6, -.45, 11.2, 1.1, .2, -.2)):
    with at(x, y, z, ry=ry, rz=rz): box(sx, .42, .55, 'pietra', bev=.05)
with at(-10.6, -.42, -2.8, ry=.5, rz=PI / 2 - .06): column(3.4, .30, 'pietra', 16, broken=.5, seed=9, cap=False)
# massi scansionati
T = (.80, .60, .42)
for n, dec, L in (('namaqualand_boulder_02', .5, ((-13.5, -.9, -9.5, .4, 1.5), (14.5, -.8, -8.5, 2.4, 1.3), (19, -1, 6, 4, 2.1))), ('namaqualand_boulder_04', .5, ((16.8, -.8, -11.5, 1.2, 1.7), (-17.5, -.9, -5.8, 3.1, 1.9), (-12.4, -.7, 8.8, .9, 1.2))), ('namaqualand_boulder_05', .45, ((-19.5, -1, -13, 5.2, 2.2), (12.2, -.8, 9.8, 2.2, 1.5))), ('namaqualand_boulders_01', .5, ((9.9, -.75, -9.4, .7, 1.3), (-15.8, -.9, 3.2, 4.4, 1.6), (21.5, -1.1, -4.6, 3.3, 2.2)))):
    for x, y, z, ry, sc in L: prop(n, x, dune(x, z) + y * .25, z, ry, sc, rockset=True, dec=1, tint=T)
if __name__ == '__main__':
    if 'foto' in sys.argv:
        apply_mods(); shot(OUT + 'w1a.jpg', (0, 1.65, 1.2), (0, 1.35, -6), 72, 1100, 620, 20); shot(OUT + 'w1b.jpg', (-2.92, 1.6, -1.3), (-7.6, 1.5, -3.4), 72, 1100, 620, 20); shot(OUT + 'w1c.jpg', (6, 2.6, 13), (-1, 1, -4), 60, 1100, 620, 20)
    else: bake(W, *((1024, 24, 48) if Q == 'bozza' else (2048, 56, 256)), extra=C)
