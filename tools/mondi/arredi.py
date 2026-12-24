"""Arredi uguali in tutti i mondi: pedana, banco dei comandi, stele della lavagna, portale di ritorno.
Le misure sono le stesse usate dal gioco (src/core/layout.js)."""
from lib import *
def pedana(body, trim, r=.62):
    disco(r - .13, body, .016, seg=48, lm=1.2); pipe(r - .06, r - .13, .024, trim, 48, bev=.004, lm=1.2); lathe([(r, 0), (r - .02, .016), (r - .06, .016)], body, 48, uv='box', lm=1.2)
def banco(stile, body, trim, dark, legno=None):
    """banco: piano inclinato di 18 gradi, centro (0,.94,-.66), largo 1.66; schermo di lettura dietro"""
    W, D = 1.66, .56; piano = legno or body
    with at(0, .94, -.66, rx=math.radians(18)):
        with at(0, -.05, 0): box(W, .05, D, piano, bev=.012, seg=2, lm=2)
        for s in (-1, 1):
            with at(s * (W / 2 + .012), -.06, 0): box(.026, .075, D + .03, trim, bev=.006, lm=1.5)
        with at(0, -.06, D / 2 + .008): box(W + .05, .072, .024, trim, bev=.006, lm=1.5)
    with at(0, 1.075, -.975, rx=math.radians(-14)):      # cornice dello schermo di lettura
        box(1.52, .30, .05, dark, bev=.01, lm=1.5)
        for y in (-.006, .286): 
            with at(0, y, .012): box(1.56, .022, .062, trim, bev=.005)
        for s in (-1, 1):
            with at(s * .77, 0, .012): box(.022, .30, .062, trim, bev=.005)
    if stile == 'pietra':
        prism([(-.40, 0), (.40, 0), (.34, .08), (.30, .12), (.28, .72), (.40, .86), (-.40, .86), (-.28, .72), (-.30, .12), (-.34, .08)], .0 + .42, body, bev=.012) if False else None
        with at(0, 0, -.70): box(1.30, .10, .56, body, bev=.02)
        with at(0, .10, -.70): box(1.12, .62, .40, body, bev=.02)
        with at(0, .72, -.70): box(1.36, .09, .52, body, bev=.025)
        with at(0, .80, -.76): box(1.44, .10, .44, body, bev=.02)
        for s in (-1, 1):
            with at(s * .44, .14, -.495): box(.16, .54, .03, trim, bev=.006)
        with at(0, .2, -.492): box(.56, .42, .02, dark, bev=.006)
    elif stile == 'ghisa':
        for s in (-1, 1):
            with at(s * .66, 0, -.70, ry=PI / 2):
                prism([(-.30, 0), (.30, 0), (.30, .05), (.10, .10), (.055, .20), (.05, .55), (.09, .72), (.24, .87), (.24, .945), (-.24, .79), (-.24, .745), (-.10, .70), (-.05, .55), (-.055, .20), (-.10, .10), (-.30, .05)], .07, body, bev=.012)
                with at(0, .38, 0): torus(.085, .016, trim, 24, 8)
        with at(0, .30, -.70, rz=PI / 2): 
            with at(0, -.66, 0): cyl(.022, 1.32, trim, 14)
        with at(0, .62, -.88): box(1.26, .24, .03, dark, bev=.008)
    elif stile == 'piastra':
        with at(0, 0, -.72): box(1.36, .82, .44, body, bev=.02)
        with at(0, 0, -.72): box(1.46, .07, .54, trim, bev=.012)
        with at(0, .80, -.76): box(1.50, .09, .44, trim, bev=.012)
        for i in range(9):
            for y in (.12, .74):
                with at(-.62 + i * .155, y, -.497, rx=PI / 2): cyl(.014, .012, trim, 10, bev=.004)
        with at(0, .24, -.496): box(1.1, .40, .012, dark, bev=.006)
    elif stile == 'lama':
        with at(0, 0, -.74): box(.5, .05, .46, trim, bev=.01)
        with at(0, .05, -.76): box(.34, .80, .22, body, bev=.02, seg=2)
        with at(0, .80, -.78): box(1.2, .06, .34, body, bev=.02)
        for s in (-1, 1):
            with at(s * .174, .1, -.645): box(.012, .68, .012, 'luce', bev=0)
def stele(body, trim, dark, h=2.42, w=1.30, stile='pietra'):
    """lavagna della missione: schermo 1.10 x 1.28 con centro a 1.60 m"""
    with at(-1.46, 0, -1.16, ry=math.radians(40)):
        with at(0, .0, -.09): box(w + .14, .12, .34, body, bev=.02)
        with at(0, .12, -.09): box(w, h - .12, .13, body, bev=.02, lm=1.4)
        with at(0, .94, -.022): box(1.16, 1.34, .012, dark, bev=.004)
        for y in (.915, 2.265):
            with at(0, y, -.018): box(1.21, .028, .034, trim, bev=.006)
        for s in (-1, 1):
            with at(s * .592, .915, -.018): box(.028, 1.378, .034, trim, bev=.006)
        if stile == 'pietra':
            with at(0, h, -.09): prism([(-w / 2 - .05, 0), (w / 2 + .05, 0), (w / 2 + .02, .09), (0, .26), (-w / 2 - .02, .09)], .17, body, bev=.015)
        else:
            with at(0, h, -.09): box(w + .08, .06, .17, trim, bev=.012)
def portale(body, trim, dark, w=2.0, h=3.0, stile='pietra'):
    """arco del portale verso l'Hub: vano 2.0 x 3.0, centro sul posto"""
    if stile == 'pietra': arch(w, h, .55, body, th=.42, n=11, ph=.5)
    else:
        for s in (-1, 1):
            with at(s * (w / 2 + .16)): box(.32, h, .5, body, bev=.02)
        with at(0, h, 0): box(w + .74, .3, .56, body, bev=.02)
    R = w / 2
    if stile == 'pietra': tube([(-R + .02, 0, .0), (-R + .02, h - R, 0)] + [((R - .02) * math.cos(PI - PI * i / 20), h - R + (R - .02) * math.sin(PI * i / 20), 0) for i in range(1, 20)] + [(R - .02, h - R, 0), (R - .02, 0, 0)], .028, trim, 8)
    with at(0, 0, 0): box(w + 1.1, .06, 1.1, body, bev=.02)
