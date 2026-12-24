from cuoci import *; from arredi import *
W = 'citta'; Q = os.environ.get('Q', 'bozza')
start('citta', 1.7)
mat('intonaco', 'intonaco', 2.6, (.72, .74, .82), .85); mat('asfalto', 'asfalto', 3.2, (.62, .64, .72), .42, nk=1.1); mat('verniciato', 'verniciato', 1.5, (.20, .22, .30), .7, .2); mat('ferro', 'lastre', 1.3, (.42, .43, .48), .8, None); mat('acciaio', 'spazzolato', .5, (.44, .46, .50), .45, 1); mat('ottone', 'spazzolato', .4, (.30, .33, .40), .4, 1); mat('scuro', None, 1, (.014, .016, .022), .25); mat('assi', 'assi', 1.8, (.55, .52, .56), .8)
mat('ciano', None, 1, (0, 0, 0), emit=(1.6, 8.5, 11), show=(.25, 2.3, 3.1)); mat('magenta', None, 1, (0, 0, 0), emit=(11, 1.6, 6.5), show=(3.3, .3, 1.7)); mat('ambra', None, 1, (0, 0, 0), emit=(12, 5.4, 1.2), show=(3.4, 1.4, .25)); mat('luce', None, 1, (0, 0, 0), emit=(5, 2.2, 11), show=(1.3, .5, 3.1)); mat('led', None, 1, (0, 0, 0), emit=(.5, 3, 1.4), show=(.3, 2.4, 1.0))
ST = (-140, -100, -60, -20, 20, 60, 100, 140); RP = 3.9; R = 9.4
disco(1.5, 'ferro', seg=48); pipe(1.56, 1.5, .012, 'ciano', 64, bev=.003); disco(R, 'asfalto', ri=1.56, seg=96)
for i in range(24):
    with at(ry=2 * PI * i / 24): 
        with at(0, .001, -7.2): box(.10, .004, 1.0, 'intonaco', bev=0)
# parapetto con copertina e tubo al neon
N = 40
for i in range(N):
    a = 2 * PI * (i + .5) / N; w = 2 * (R + .1) * math.tan(PI / N)
    with at(ry=a):
        with at(0, 0, -R - .12): box(w, .92, .24, 'intonaco', bev=0)
        with at(0, .92, -R - .12): box(w + .01, .07, .36, 'acciaio', bev=.012)
for m, a0, a1 in (('magenta', -2.0, -.2), ('ciano', .2, 2.0), ('luce', 2.3, 3.98)): tube([((R - .05) * math.sin(a0 + (a1 - a0) * i / 40), .80, -(R - .05) * math.cos(a0 + (a1 - a0) * i / 40)) for i in range(41)], .022, m, 6)
with at(y=-6): lathe([(R + .24, 0), (R + .24, 6)], 'intonaco', 40)
for t in ST:
    with station(t, RP): pedana('ferro', 'luce'); banco('piastra', 'verniciato', 'acciaio', 'scuro'); stele('verniciato', 'acciaio', 'scuro', stile='metallo')
def traliccio(h, w, m='ferro', r=.028, n=None):
    n = n or max(2, round(h / w / 1.1)); C4 = [(-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2)]
    for x, z in C4: tube([(x, 0, z), (x, h, z)], r, m, 6)
    for k in range(n):
        y0, y1 = h * k / n, h * (k + 1) / n
        for i in range(4): a, b = C4[i], C4[(i + 1) % 4]; p, q = (a, b) if k % 2 else (b, a); tube([(p[0], y0, p[1]), (q[0], y1, q[1])], r * .6, m, 5); tube([(a[0], y1, a[1]), (b[0], y1, b[1])], r * .6, m, 5)
# 5.1 telegrafo: traliccio con antenna e radio d'epoca
with station(ST[0], RP):
    with at(.9, 0, -4.0): traliccio(4.6, .5); 
    with at(.9, 4.6, -4.0): cyl(.03, 1.6, 'acciaio', 10); torus(.0001, .0001, 'acciaio', 4, 3) if False else None
    for k in range(4):
        with at(.9, 4.9 + k * .3, -4.0): box(1.2 - k * .22, .025, .025, 'acciaio', bev=.004)
    with at(-.7, 0, -3.1): box(1.3, .62, .6, 'assi', bev=.015)
    prop('vintage_radio_transceiver', -.7, .62, -3.1, .15, 1.0, dec=.35)
# 5.2 cartellone: telaio (i LED li disegna il gioco)
with station(ST[1], RP):
    for s in (-1, 1):
        with at(s * 1.55, 0, -4.35): traliccio(3.9, .34)
    with at(0, 1.45, -4.1): box(3.0, 3.0, .16, 'scuro', bev=.02)
    for y in (1.36, 4.45):
        with at(0, y, -4.06): box(3.24, .10, .26, 'acciaio', bev=.015)
    for s in (-1, 1):
        with at(s * 1.57, 1.36, -4.06): box(.10, 3.19, .26, 'acciaio', bev=.015)
# 5.3 casse del sintetizzatore
with station(ST[2], RP):
    for s in (-1, 1):
        with at(s * 1.7, 0, -3.3, ry=-s * .25):
            box(.95, 2.5, .8, 'verniciato', bev=.03)
            for y, r in ((.55, .34), (1.30, .34), (1.95, .20)):
                with at(0, y, .40, rx=PI / 2): lathe([(r * 1.12, 0), (r * 1.12, .02), (r, .03), (r * .9, .005), (r * .35, -.10), (r * .3, -.06), (0, -.03)], 'scuro', 32); torus_ = None
                with at(0, y, .43): torus(r * 1.05, .018, 'acciaio', 36, 6)
            with at(0, 2.5, .1): box(.8, .03, .03, 'magenta' if s < 0 else 'ciano', bev=0)
# 5.4 armadi di rete
with station(ST[3], RP):
    for i in range(4):
        with at(-1.8 + i * 1.2, 0, -3.7):
            box(.98, 2.3, .8, 'verniciato', bev=.02)
            with at(0, .12, .405): box(.84, 2.05, .012, 'scuro', bev=0)
            for j in range(11):
                with at(0, .2 + j * .175, .415): box(.80, .14, .02, 'ferro', bev=.005)
                for k in range(6):
                    if rnd.random() < .7:
                        with at(-.34 + k * .055, .26 + j * .175, .428): box(.022, .022, .004, 'led' if rnd.random() < .75 else 'ambra', bev=0)
    for i in range(3): tube(bez((-1.6 + i * 1.2, 2.3, -3.7), (-1.6 + i * 1.2, 3.1, -3.7), (-.8 + i * 1.2, 3.1, -3.7), (-.8 + i * 1.2, 2.3, -3.7), 12), .03, 'scuro', 7)
# 5.5 dogana dei pacchetti: nastro e varco
with station(ST[4], RP):
    with at(0, 0, -3.3):
        for x in (-1.7, -.57, .57, 1.7):
            for z in (-.3, .3): 
                with at(x, 0, z): box(.07, .85, .07, 'ferro', bev=.008)
        with at(0, .85, 0): box(4.4, .10, .78, 'acciaio', bev=.015); 
        with at(0, .95, 0): box(4.36, .02, .62, 'scuro', bev=.004)
        for s in (-1, 1):
            with at(0, .85, s * .50): box(.44, 1.35, .16, 'verniciato', bev=.02)
        with at(0, 2.2, 0): box(.44, .20, 1.16, 'verniciato', bev=.02); 
        for s in (-1, 1):
            with at(.225, 1.0, s * .41): box(.012, 1.15, .02, 'ciano', bev=0)
# 5.6 torre di Hamming
with station(ST[5], RP):
    with at(0, 0, -3.8): 
        cyl(1.5, .20, 'intonaco', 40, bev=.03); 
        for i in range(3):
            a = 2 * PI * i / 3 + PI / 2
            with at(1.28 * math.cos(a) * 1.0, .2, .2 - .5 * math.sin(a)): traliccio(1.0, .2, r=.018)
# 5.7 cassaforte: parete blindata col vano tondo
with station(ST[6], RP):
    with at(0, 0, -3.9):
        for s in (-1, 1):
            with at(s * 1.72, 0, 0): box(.75, 3.2, .8, 'intonaco', bev=.03)
        with at(0, 0, 0): box(2.8, .42, .8, 'intonaco', bev=.02)
        with at(0, 2.78, 0): box(2.8, .42, .8, 'intonaco', bev=.02)
        q = [(1.36 * math.cos(2 * PI * i / 40), 1.18 * math.sin(2 * PI * i / 40)) for i in range(40)]
        with at(0, 1.6, .06): torus(1.17, .11, 'acciaio', 64, 10); 
        with at(0, 1.6, -.35): pipe_ = None
        for i in range(12):
            a = 2 * PI * i / 12
            with at(1.17 * math.cos(a), 1.6 + 1.17 * math.sin(a), .17, rx=PI / 2): cyl(.035, .03, 'acciaio', 10, bev=.008)
        for sx in (-1, 1):
            for sy in (-1, 1):
                with at(sx * 1.15, 1.6 + sy * .98, 0): box(.55, .42, .7, 'intonaco', bev=0, base=False)
        with at(0, .5, -.42): box(2.7, 2.3, .06, 'scuro', bev=0)
# 5.8 centrale IoT: binario dei pacchi, semaforo
with station(ST[7], RP):
    with at(0, 0, -3.0):
        box(4.2, .55, .7, 'verniciato', bev=.02)
        with at(0, .55, 0): box(4.24, .05, .74, 'acciaio', bev=.01)
        for i in range(8):
            with at(-1.75 + i * .5, .60, 0): box(.42, .012, .42, 'scuro', bev=.003)
    with at(2.05, 0, -3.9): cyl(.07, 3.3, 'ferro', 14); 
    with at(2.05, 2.4, -3.82): box(.38, 1.05, .28, 'scuro', bev=.03)
with at(0, 0, 7.6, ry=PI): portale('verniciato', 'ciano', 'scuro', stile='metallo')
# impianti del tetto
for n, x, z, ry, sc in (('exterior_aircon_unit', -7.7, 4.2, 1.1, 1.0), ('exterior_aircon_unit', 7.9, 3.6, -1.2, 1.0), ('utility_box_01', 3.4, 8.3, PI, 1), ('power_box_01', -3.4, 8.7, PI, 1), ('security_camera_02', 0, 0, 0, 1), ('plastic_crate_02', 6.4, 5.7, .6, 1), ('barrel_03', -6.0, 6.3, .5, 1)):
    if n == 'security_camera_02': continue
    prop(n, x, 0, z, ry, sc, dec=.5 if n in ('exterior_aircon_unit', 'power_box_01') else 1)
with at(-10.6, -1.2, -9.4):                                 # serbatoio dell'acqua sul tetto vicino
    traliccio(3.4, 2.0, r=.06)
    with at(0, 3.4, 0): cyl(1.35, 2.5, 'assi', 28, bev=.03); 
    with at(0, 5.9, 0): lathe([(1.5, 0), (0, .9)], 'ferro', 28)
    for y in (3.7, 4.6, 5.5):
        with at(0, y, 0): pipe(1.38, 1.34, .05, 'acciaio', 28, bev=.006)
for a, y, m, w in ((-.9, 2.9, 'magenta', 1.6), (.95, 3.3, 'ciano', 1.8)): pass
for t, m in ((-120, 'magenta'), (-40, 'ciano'), (40, 'magenta'), (120, 'ciano'), (0, 'luce')):
    with station(t, 8.3):
        cyl(.05, 3.0, 'ferro', 12, bev=.005)
        with at(0, 2.5, .02): box(.08, .9, .06, 'verniciato', bev=.01); 
        with at(0, 2.1, .06): box(.05, .85, .02, m, bev=0)
for t in ST:
    with station(t, RP): spot(.4, 4.6, 1.6, 0, .9, -.8, 210, (.80, .86, 1), 60, .8, .25)
area(-7, 5, -6, 3, 3, 260, (1, .25, .65), ry=-.7, rx=.6); area(7, 5, -6, 3, 3, 260, (.2, .75, 1), ry=.7, rx=.6)
if __name__ == '__main__':
    if 'foto' in sys.argv: apply_mods(); shot(OUT + 'c1.jpg', (0, 1.65, 3.4), (0, 1.9, -6), 78, 640, 360, 10); shot(OUT + 'c2.jpg', (-1.0, 1.65, -.6), (-6, 2.0, -4.2), 78, 640, 360, 10); shot(OUT + 'c3.jpg', (1.5, 1.7, -3.0), (-2, 1.5, 6), 78, 640, 360, 10)
    else: bake(W, *((1024, 24, 48) if Q == 'bozza' else (2560, 36, 192)), extra=dict(so=2.4, sunDir=[-.3, .85, .43], sunE=[.55, .6, .85]))
