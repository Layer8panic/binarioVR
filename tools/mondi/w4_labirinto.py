from cuoci import *; from arredi import *
W = 'labirinto'; Q = os.environ.get('Q', 'bozza')
start('labirinto', 1.35); C = json.load(open(SKY + 'cieli.json'))[W]
mat('marmo', 'marmo', 2.2, (.98, .97, .95), .55); mat('nero', 'marmo_n', 1.8, (1.4, 1.4, 1.5), .4); mat('mosaico', 'mosaico', 1.9, (.86, .90, 1.0), .6); mat('ottone', 'spazzolato', .45, (.78, .54, .25), .42, 1); mat('scuro', None, 1, (.02, .022, .028), .35)
mat('luce', None, 1, (0, 0, 0), emit=(1.6, 5.4, 9), show=(.35, 1.75, 3.2)); mat('ambra', None, 1, (0, 0, 0), emit=(15, 7.2, 2.0), show=(4.2, 1.9, .5)); mat('ghiaia', 'calcare', 1.6, (.62, .63, .68), 1)
ST = (-66, -22, 22, 66); RP = 3.1; R = 7.6
# piazza: mosaico, fasce di marmo nero, rosone
disco(1.35, 'nero', seg=48); pipe(1.42, 1.35, .010, 'ottone', 64, bev=.003); disco(5.9, 'mosaico', ri=1.42, seg=96); pipe(5.97, 5.9, .010, 'ottone', 96, bev=.003); disco(R, 'marmo', ri=5.97, seg=96)
for i in range(8):
    with at(ry=2 * PI * i / 8):
        with at(0, .001, -.70): prism([(0, -.6), (.12, -.05), (0, .62), (-.12, -.05)], .008, 'ottone', bev=.002) if False else box(.05, .008, 1.1, 'ottone', bev=.003)
with at(y=-.5): lathe([(R + .35, 0), (R + .35, .38), (R, .5)], 'marmo', 96)
pipe(R + .02, R - .05, .012, 'luce', 120, bev=.002)
polar([R + .3, 11, 16, 24, 40, 80], 64, lambda x, z: -.45, 'ghiaia')
# muri del labirinto: quinte alte che si perdono nel buio, con zoccolo e lama di luce
def quinta(L, h=3.4, luce=True, d=.5):
    box(L, h, d, 'marmo', bev=.02); box(L + .06, .34, d + .10, 'nero', bev=.02)
    with at(0, h, 0): box(L + .16, .14, d + .20, 'marmo', bev=.025); 
    with at(0, h + .14, 0): box(L + .04, .045, d + .04, 'ottone', bev=.01)
    for s in (-1, 1):
        if luce:
            with at(0, .345, s * (d / 2 + .02)): box(L, .02, .03, 'luce', bev=0)
        n = max(1, round(L / 1.7)); w = L / n
        for i in range(n):
            for y0, hh in ((.62, h - 1.0),):
                x = -L / 2 + w * (i + .5)
                for yy in (y0, y0 + hh):
                    with at(x, yy, s * (d / 2)): box(w - .44, .035, .03, 'ottone', bev=.006)
                for sx in (-1, 1):
                    with at(x + sx * (w / 2 - .22), y0, s * (d / 2)): box(.035, hh + .035, .03, 'ottone', bev=.006)
for t, r, L, h, a in ((-90, 8.6, 5.0, 3.6, 0), (90, 8.6, 5.0, 3.6, 0), (-128, 8.8, 4.6, 3.6, 0), (128, 8.8, 4.6, 3.6, 0), (-44, 10.4, 4.6, 4.2, 0), (44, 10.4, 4.6, 4.2, 0), (0, 10.8, 5.0, 4.2, 0), (-66, 13.6, 6, 4.4, PI / 2), (66, 13.6, 6, 4.4, PI / 2), (-22, 14.8, 7, 4.8, 0), (22, 14.8, 7, 4.8, 0), (-104, 13, 6, 4.4, PI / 2), (104, 13, 6, 4.4, PI / 2), (-150, 13, 7, 4.6, 0), (150, 13, 7, 4.6, 0), (0, 19.5, 9, 5.4, 0), (-48, 19, 9, 5.4, .3), (48, 19, 9, 5.4, -.3), (-86, 19, 9, 5.4, 0), (86, 19, 9, 5.4, 0), (180, 15, 8, 4.8, 0), (-33, 24, 12, 6.4, 0), (33, 24, 12, 6.4, 0)):
    with station(t, r):
        with at(0, -.45, 0, ry=a): quinta(L, h + .45, r < 16)
for t in ST:
    with station(t, RP): pedana('nero', 'luce'); banco('lama', 'marmo', 'ottone', 'nero', legno='nero'); stele('marmo', 'ottone', 'scuro', stile='pietra')
# colonne con globi d'ambra
for t in (-110, -146, 110, 146, 0, -44, 44):
    with station(t, 6.75): 
        column(2.7, .17, 'marmo', 12, cap=True, mt2='marmo')
        with at(0, 2.7, 0): cyl(.09, .10, 'ottone', 20, bev=.01)
        with at(0, 2.97, 0): lathe([(.17 * math.sin(PI * i / 12), -.17 * math.cos(PI * i / 12)) for i in range(13)], 'ambra', 20)
        for k in range(4):
            with at(0, 2.97, 0, ry=k * PI / 4): torus(.185, .008, 'ottone', 28, 5)
        point(0, 2.97, 0, 115, (1, .66, .34), .18)
# 4.1 telaio dei tubi di flusso
with station(ST[0], RP):
    with at(0, 0, -3.0):
        for y in (.0,): box(3.5, .3, .9, 'marmo', bev=.03)
        for s in (-1, 1):
            with at(s * 1.72, .3, 0): box(.16, 3.0, .4, 'marmo', bev=.02); 
        for y in (.42, 1.62, 3.06):
            with at(0, y, 0): box(3.4, .16, .34, 'ottone', bev=.02)
# 4.2 muro delle maschere: cornice con otto vani
with station(ST[1], RP):
    with at(0, 0, -3.9):
        box(5.6, .32, .9, 'marmo', bev=.03)
        with at(0, .32, -.18): box(5.3, 3.1, .18, 'nero', bev=0)
        for i in range(9):
            with at(-2.6 + i * .65, .32, 0): box(.09, 3.1, .34, 'marmo', bev=.012)
        with at(0, 3.42, 0): box(5.6, .26, .5, 'marmo', bev=.03); 
        with at(0, 3.68, 0): box(5.4, .05, .4, 'ottone', bev=.012)
        for i in range(8):
            with at(-2.275 + i * .65, .30, .22, rx=-.35): box(.42, .16, .04, 'ottone', bev=.006)
# 4.3 turbina: cavalletti (la ruota la muove il gioco)
with station(ST[2], RP):
    with at(0, 0, -3.5):
        box(3.2, .3, 1.5, 'marmo', bev=.03)
        for z in (-.52, .52):
            for s in (-1, 1): tube([(s * .85, .3, z), (0, 2.25, z)], .06, 'ottone', 10)
            with at(0, 2.25, z, rx=PI / 2): cyl(.16, .14, 'ottone', 28, bev=.015) if z < 0 else cyl(.16, .14, 'ottone', 28, bev=.015)
# 4.4 camera dei trucchi: tre piedistalli
with station(ST[3], RP):
    for i, x in enumerate((-1.35, 0, 1.35)):
        with at(x, 0, -2.9 - (.35 if i == 1 else 0)):
            cyl(.44, .14, 'marmo', 8, bev=.02, smooth=30)
            with at(y=.14): cyl(.32, .86, 'marmo', 8, r2=.27, bev=.02, smooth=30)
            with at(y=1.0): cyl(.42, .12, 'nero', 8, bev=.02, smooth=30); pipe(.36, .33, .128, 'luce', 8, bev=.001)
# portale, vasi di piante, specchio d'acqua ai lati
with at(0, 0, 6.5, ry=PI): portale('marmo', 'ottone', 'scuro')
for x, z, ry in ((-2.6, 6.3, .4), (2.6, 6.3, 2.0), (-6.4, 1.7, 1.0), (6.4, 1.7, 2.6)): prop('planter_box_02', x, 0, z, ry, 1.0, dec=.5); prop('potted_plant_02', x, .30, z, ry, 1.35, dec=.22)
sun(.45, -.74, -.50, 1.15, (.62, .78, 1), 1.2)
for t in ST:
    with station(t, RP): spot(.4, 5.0, 1.8, 0, .9, -.8, 190, (.86, .92, 1), 60, .8, .3)
if __name__ == '__main__':
    if 'foto' in sys.argv: apply_mods(); shot(OUT + 'l1.jpg', (0, 1.65, 2.2), (0, 1.9, -6), 78, 640, 360, 10); shot(OUT + 'l2.jpg', (-1.1, 1.6, -1.4), (-2.9, 1.8, -7), 76, 640, 360, 10); shot(OUT + 'l3.jpg', (1.5, 1.7, -4.0), (-2, 1.5, 6), 78, 640, 360, 10)
    else: bake(W, *((1024, 24, 48) if Q == 'bozza' else (2560, 36, 192)), extra=dict(C, so=2.2, sunDir=[-.45, .74, .5], sunE=[.71, .90, 1.15]))
