from cuoci import *; from arredi import *
W = 'sandbox'; Q = os.environ.get('Q', 'bozza')
start('sandbox', 1.0); C = json.load(open(SKY + 'cieli.json'))[W]
mat('marmo', 'marmo', 2.4, (1.0, .99, .97), .5); mat('nero', 'marmo_n', 1.8, (1.5, 1.5, 1.6), .35); mat('cromo', 'spazzolato', .5, (.78, .79, .81), .4, 1); mat('ottone', 'spazzolato', .45, (.83, .60, .34), .42, 1); mat('scuro', None, 1, (.03, .034, .042), .35); mat('legno', 'legno', 1.4, (1.25, 1.05, .86), .75)
mat('luce', None, 1, (0, 0, 0), emit=(3.2, 6.2, 5.4), show=(.8, 2.6, 2.1))
ST = (-60, -20, 20, 60); RP = 3.0; R = 6.6
disco(1.3, 'nero', seg=48); pipe(1.37, 1.3, .010, 'cromo', 64, bev=.003); disco(4.9, 'legno', ri=1.37, seg=96); pipe(4.97, 4.9, .010, 'cromo', 96, bev=.003); disco(R, 'marmo', ri=4.97, seg=96)
with at(y=-.42): lathe([(R - .5, 0), (R + .12, .16), (R + .16, .36), (R + .08, .42), (R, .42)], 'marmo', 120)
with at(y=-.05): pipe(R + .19, R + .15, .025, 'luce', 120, bev=.002)
# pontile, anelli concentrici sull'acqua, archi sottili
for k, (r, h) in enumerate(((9.4, 5.2), (13.5, 7.4), (18.5, 9.8))):
    for s in (0,):
        with at(0, -.6, -r * .55): torus(r * .62, .09 + .02 * k, 'cromo' if k % 2 else 'marmo', 96, 10, 0, PI)
for i in range(7):
    with at(0, -.30, R + 1.0 + i * 1.7): box(2.2, .16, 1.5, 'marmo', bev=.03)
for a in range(20, 341, 20):                             # parapetto leggero
    if min(abs((a - 180 + 180) % 360 - 180), 999) < 16: continue
    with station(a - 0, R - .22) if False else at(math.sin(math.radians(a)) * (R - .22), 0, math.cos(math.radians(a)) * (R - .22)): cyl(.022, .98, 'cromo', 12, bev=.004); 
arc = [math.radians(a) for a in range(20, 341, 4)]
for y in (.98, .52): tube([(math.sin(a) * (R - .22), y, math.cos(a) * (R - .22)) for a in arc], .018 if y > .9 else .009, 'cromo', 8)
for t in ST:
    with station(t, RP): pedana('nero', 'luce'); banco('lama', 'marmo', 'cromo', 'nero', legno='marmo'); stele('marmo', 'cromo', 'scuro', stile='metallo')
with station(ST[2], RP):                                  # oscilloscopio gigante
    with at(0, 0, -2.75):
        for s in (-1, 1):
            with at(s * 1.72, 0, 0): box(.14, 3.3, .3, 'marmo', bev=.02)
        with at(0, .96, 0): box(3.5, .14, .34, 'cromo', bev=.02); 
        with at(0, 3.1, 0): box(3.6, .16, .36, 'marmo', bev=.02)
        with at(0, 1.10, -.04): box(3.3, 2.0, .08, 'scuro', bev=0)
with station(ST[1], RP):                                  # piedistallo della ALU
    with at(0, 0, -2.6): cyl(.95, .16, 'marmo', 48, bev=.03); 
    with at(0, .16, -2.6): cyl(.70, .10, 'nero', 48, bev=.02); pipe(.62, .58, .108, 'luce', 48, bev=.001)
with station(ST[3], RP):
    with at(0, 0, -3.0): box(3.4, .22, .8, 'marmo', bev=.03)
    for i in range(4):
        with at(-1.2 + i * .8, .22, -3.0): box(.62, .10, .56, 'nero', bev=.02)
with at(0, 0, 5.7, ry=PI): portale('marmo', 'cromo', 'scuro', stile='metallo')
for x, z in ((-3.0, 5.2), (3.0, 5.2)): prop('planter_box_02', x, 0, z, .4, 1.0, dec=.5); prop('potted_plant_02', x, .30, z, 1.2, 1.35, dec=.22)
sun(-.33, -.62, .62, 1.7, (1, .86, .72), 3)
if __name__ == '__main__':
    if 'foto' in sys.argv: apply_mods(); shot(OUT + 's1.jpg', (0, 1.65, 2.4), (0, 1.7, -6), 78, 640, 360, 10); shot(OUT + 's2.jpg', (2.2, 1.7, -2.4), (-3, 1.5, 5), 78, 640, 360, 10)
    else: bake(W, *((1024, 24, 48) if Q == 'bozza' else (2048, 36, 192)), extra=dict(C, so=1.2, sunDir=[.35, .66, -.66], sunE=[1.7, 1.46, 1.22]))
