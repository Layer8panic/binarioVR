from cuoci import *; from arredi import *
W = 'core'; Q = os.environ.get('Q', 'bozza')
start('labirinto', 2.2)
mat('nero', 'marmo_n', 2.4, (1.25, 1.25, 1.35), .55); mat('scuro', 'spazzolato', .6, (.085, .095, .115), .62, 1); mat('acciaio', 'spazzolato', .5, (.42, .44, .47), .5, 1); mat('ottone', 'spazzolato', .5, (.74, .49, .21), .5, 1); mat('schermo', None, 1, (.012, .014, .018), .25)
mat('rame', 'spazzolato', .35, (.70, .32, .17), .45, 1); mat('luce', None, 1, (0, 0, 0), emit=(2.6, 5.6, 8), show=(.55, 1.9, 3.1)); mat('calda', None, 1, (0, 0, 0), emit=(13, 7.4, 3), show=(3.6, 1.7, .55)); mat('wafer', 'spazzolato', .8, (.26, .20, .34), .3, 1, extra='wafer')
CZ = -6.5; R = 13.; H = 7.2            # sala tonda, la torre sta al centro della cupola
ACT = {1: (.95, .55, .16), 2: (1., .22, .08), 3: (.98, .78, .20), 4: (.18, .62, 1.), 5: (.85, .22, 1.), 6: (.25, .95, .72)}
for k, c in ACT.items(): mat('atto%d' % k, None, 1, (0, 0, 0), emit=tuple(v * 7 for v in c), show=tuple(v * 2.1 for v in c))
with at(0, 0, CZ):
    # pavimento: marmo nero con piste di ottone come un circuito stampato
    disco(R, 'nero', ri=2.6, seg=96); 
    for r in (3.4, 6.5, 6.62, 9.4): pipe(r + .028, r - .028, .006, 'ottone', 120, bev=.002)
    for k in range(48):
        a = 2 * PI * k / 48 + .02; r0 = rnd.choice((2.7, 3.4, 6.62)); r1 = rnd.uniform(r0 + 1.2, 12.6); r2 = min(12.7, r1 + rnd.uniform(.5, 2)); da = rnd.choice((-1, 1)) * rnd.uniform(.06, .16); w = rnd.choice((.018, .03, .045)); m = 'ottone' if k % 6 else 'luce'
        P = [(r0, a), (r1, a), (r1 + .5, a + da), (r2 + .5, a + da)]; Z = [(r * math.sin(t), -r * math.cos(t)) for r, t in P]
        for (x0, z0), (x1, z1) in zip(Z, Z[1:]):
            L = math.hypot(x1 - x0, z1 - z0)
            with at((x0 + x1) / 2, 0, (z0 + z1) / 2, ry=-math.atan2(z1 - z0, x1 - x0)): box(L + w, .006, w, m, bev=0)
        for x, z in (Z[0], Z[-1]):
            with at(x, 0, z): cyl(w * 2.2, .008, m, 20, bev=.002)
    # parete: 24 lesene, lastre, fascia luminosa
    N = 24
    for i in range(N):
        a = 2 * PI * (i + .5) / N
        with at(ry=a):
            with at(0, 0, -R + .22): box(.62, H, .5, 'scuro', bev=.03); box(.78, .5, .66, 'nero', bev=.03)
            with at(0, H - .55, -R + .22): box(.78, .3, .66, 'ottone', bev=.02)
            with at(0, .7, -R + .49): box(.10, H - 1.7, .02, 'luce' if i % 2 else 'scuro', bev=0)
        b = 2 * PI * i / N; w = 2 * R * math.tan(PI / N)
        with at(ry=b):
            with at(0, 0, -R - .06): box(w, H, .16, 'nero', bev=0)
            for y in (1.2, 2.9, 4.6):
                with at(0, y, -R + .035): box(w - .75, .03, .03, 'ottone', bev=.006)
            for s in (-1, 1):
                with at(s * (w / 2 - .62), 1.2, -R + .035): box(.03, 3.43, .03, 'ottone', bev=.006)
            for j in range(5):
                with at(rnd.uniform(-.7, .7), rnd.uniform(1.5, 4.4), -R + .03): box(rnd.uniform(.2, .7), .02, .02, 'luce' if j == 0 else 'ottone', bev=0)
    with at(y=H): lathe([(R - .9, .0), (R - .9, .16), (R - .55, .34), (R - .5, .6), (R - .1, .75)], 'scuro', 120, uv='cyl'); lathe([(R + .1, 0), (R - .9, 0)], 'scuro', 120)
    with at(y=H + .36): lathe([(R - .52, .0), (R - .86, .02)][::-1], 'calda', 120)
    # cupola a costoloni con occhio aperto sul cielo
    D = 6.2; dome = lambda t: ((R - .1) * math.cos(t) ** .9 * 1.0, H + .75 + D * math.sin(t)); T = [i / 14 * 1.24 for i in range(15)]; prof = [dome(t) for t in T]; lathe(prof[::-1] and prof, 'nero', 96, uv='cyl', smooth=60, tile=3) if False else lathe([(r, y) for r, y in prof][::1], 'nero', 96, uv='cyl', smooth=60, tile=3)
    for i in range(N):
        a = 2 * PI * (i + .5) / N; P = [(-(r - .10) * math.sin(a), y - .06, -(r - .10) * math.cos(a)) for r, y in prof]; tube(P, .10, 'scuro', 6); tube([(x * .985, y - .09, z * .985) for x, y, z in P], .022, 'ottone', 6)
    for i in (4, 8, 11):
        r, y = prof[i]
        with at(y=y - .1): torus_h = tube([((r - .12) * math.sin(2 * PI * k / 96), 0, (r - .12) * math.cos(2 * PI * k / 96)) for k in range(96)], .055, 'scuro', 6, closed=True)
    r, y = prof[-1]
    with at(y=y - .1): tube([((r - .05) * math.sin(2 * PI * k / 72), 0, (r - .05) * math.cos(2 * PI * k / 72)) for k in range(72)], .2, 'ottone', 10, closed=True); tube([((r - .28) * math.sin(2 * PI * k / 72), -.06, (r - .28) * math.cos(2 * PI * k / 72)) for k in range(72)], .03, 'luce', 6, closed=True)
    # la torre: wafer di silicio impilati, montanti di rame, lame di luce
    for r, h, y, m in ((2.6, .16, 0, 'scuro'), (2.35, .16, .16, 'nero'), (2.05, .22, .32, 'scuro')):
        with at(y=y): cyl(r, h, m, 96, bev=.03)
    with at(y=.16): pipe(2.615, 2.58, .012, 'luce', 96, bev=.001)
    with at(y=.33): pipe(2.36, 2.33, .012, 'luce', 96, bev=.001)
    y = .54; k = 0
    while y < 11.4:
        rr = 1.18 + .16 * math.sin(y * .9) ** 2 + (.28 if k % 7 == 3 else 0)
        with at(y=y): cyl(rr, .055, 'wafer', 72, bev=.012)
        with at(y=y + .055): cyl(.82, .19, 'scuro', 40, bev=.01)
        with at(y=y + .115): pipe(.90, .82, .055, 'luce' if k % 7 != 3 else 'calda', 40, bev=.004)
        y += .245; k += 1
    for i in range(6):
        a = 2 * PI * i / 6
        with at(math.sin(a) * 1.62, .54, math.cos(a) * 1.62): cyl(.055, 11.2, 'rame', 14, bev=.004)
    for yy in (2.6, 5.4, 8.2, 11.2):
        with at(y=yy): pipe(1.70, 1.54, .12, 'ottone', 72, bev=.015)
# portali: arco di metallo scuro con lama del colore dell'atto
PORT = {1: -92, 2: -61, 3: -30, 4: 30, 5: 61, 6: 92}; PR = 5.9
for k, t in PORT.items():
    with station(t, PR):
        with at(0, 0, 0): cyl(1.45, .07, 'scuro', 64, bev=.02); pipe(1.40, 1.36, .078, 'atto%d' % k, 64, bev=.001)
        for s in (-1, 1):
            with at(s * 1.24, .07, 0): box(.34, 3.0, .52, 'scuro', bev=.03, seg=2)
            with at(s * 1.24, .07, 0): box(.42, .26, .60, 'ottone', bev=.02)
            with at(s * 1.055, .33, .10): box(.02, 2.7, .03, 'atto%d' % k, bev=0)
            with at(s * 1.24, .6, .264): box(.05, 2.2, .012, 'atto%d' % k, bev=0)
        with at(0, 3.07, 0): box(2.94, .40, .56, 'scuro', bev=.03, seg=2)
        with at(0, 3.05, .10): box(2.12, .02, .03, 'atto%d' % k, bev=0)
        with at(0, 3.47, 0): box(2.60, .06, .46, 'ottone', bev=.015)
# banco di prova dietro, bacheche ai lati
with station(180, 1.9): pedana('scuro', 'luce'); banco('piastra', 'scuro', 'ottone', 'schermo'); stele('scuro', 'ottone', 'schermo', stile='metallo')
for t, w in ((-136, 4.2), (136, 3.0)):
    with station(t, 4.9):
        with at(0, 0, 0): box(w + .3, .12, .5, 'scuro', bev=.02)
        with at(0, .12, 0): box(w, 2.75, .16, 'scuro', bev=.02)
        with at(0, .62, .085): box(w - .16, 2.12, .012, 'schermo', bev=0)
        for y in (.60, 2.735):
            with at(0, y, .09): box(w - .1, .025, .03, 'ottone', bev=.006)
        with at(0, 2.87, 0): box(w + .2, .07, .3, 'ottone', bev=.015)
        for s in (-1, 1):
            with at(s * (w / 2 + .06), .12, 0): box(.03, 2.75, .10, 'luce', bev=0)
# luci: faretti sui portali e sulle bacheche
for t in PORT.values():
    with station(t, PR): spot(0, 4.9, 2.2, 0, .6, .2, 260, (1, .86, .68), 62, .7, .15)
for t in (-136, 136, 180):
    with station(t, 2.4): spot(0, 5.2, 1.2, 0, 1.0, -1.6, 220, (1, .88, .72), 60, .8, .15)
with at(0, 0, CZ):
    for i in range(8):
        with at(ry=2 * PI * i / 8): spot(0, 6.9, -R + 1.3, 0, 0, -R + 2.6, 150, (.62, .84, 1), 70, .8, .2)
point(0, 6.4, -1.0, 900, (.88, .92, 1), .8); point(0, 5.6, 3.6, 380, (1, .90, .78), .6)
if __name__ == '__main__':
    if 'foto' in sys.argv: apply_mods(); shot(OUT + 'h1.jpg', (0, 1.65, 1.6), (0, 2.6, -6.5), 78, 880, 495, 16); shot(OUT + 'h2.jpg', (-1.5, 1.65, -2), (3.6, 1.5, 3.4), 78, 880, 495, 16); shot(OUT + 'h3.jpg', (1.2, 1.7, .6), (-6, 1.6, -3), 74, 880, 495, 16)
    else: bake(W, *((1024, 24, 48) if Q == 'bozza' else (3072, 56, 256)), extra=dict(so=3.0, sunDir=[0, .85, -.52], sunE=[0, 0, 0]))
