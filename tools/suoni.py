#!/usr/bin/env python3
"""Tutti i suoni di BITFALL calcolati da zero: effetti, ambienti a ciclo continuo e musica. Nessun campione esterno.
Uso: python3 tools/suoni.py [fx] [amb] [mus]"""
import numpy as np, os, sys, subprocess, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/audio/'); R = np.random.default_rng(11); TAU = 2 * np.pi
t_ = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: R.standard_normal(int(d * SR))
def filt(x, kind, f, o=2): return sosfilt(butter(o, np.clip(np.array(f) / (SR / 2), 1e-5, .999), kind, output='sos'), x)
lp, hp, bp = (lambda x, f, o=2: filt(x, 'low', f, o)), (lambda x, f, o=2: filt(x, 'high', f, o)), (lambda x, a, b, o=2: filt(x, 'band', [a, b], o))
def env(n, a, d, k=5): t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)); return e * np.exp(-np.maximum(0, t - a) * k / d)
def mix(*L):
    n = max(int(o * SR) + len(x) for o, x in L); y = np.zeros(n)
    for o, x in L: i = int(o * SR); y[i:i + len(x)] += x
    return y
def modi(F, d, a=.0008): t = t_(d); y = sum(g * np.sin(TAU * f * t + R.random() * 6) * np.exp(-t * k) for f, g, k in F); return y * np.minimum(1, t / a)     # corpo risonante: (frequenza, forza, smorzamento)
def sweep(f0, f1, d, curve=1): t = t_(d); q = (t / d) ** curve; f = f0 * (f1 / f0) ** q; return np.sin(TAU * np.cumsum(f) / SR)
def sala(x, d=1.2, w=.25, lo=5000): n = noise(d) * np.exp(-t_(d) * 5 / d); n = lp(n, lo, 1); n /= np.sqrt((n ** 2).sum()); w_ = fftconvolve(x, n)[:len(x) + len(n) // 2]; y = np.zeros(len(w_)); y[:len(x)] = x; return y + w * w_
def salva(nome, x, db=-3., kb=80, ciclo=False, ch=1):
    x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
    if not ciclo: n = min(len(x), 500); x[-n:] *= (np.linspace(1, 0, n) if x.ndim == 1 else np.linspace(1, 0, n)[:, None])
    f = A + nome + '.mp3'; os.makedirs(os.path.dirname(f), exist_ok=True); sf.write('/tmp/s.wav', x, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/s.wav', '-ac', str(ch), '-b:a', f'{kb}k', f], check=True)
# ------------------------------------------------------------------ effetti
def fx():
    F = {}; F['hover'] = modi([(1900, .5, 60), (2850, .25, 80)], .09); F['tic'] = modi([(3100, .5, 160), (5200, .3, 260)], .05) + .25 * hp(noise(.05), 4000) * env(int(.05 * SR), .0005, .01)
    F['tasto'] = mix((0, bp(noise(.05), 900, 4200) * env(int(.05 * SR), .0008, .02) * 1.4), (0, modi([(310, .9, 55), (740, .4, 90)], .14)), (.055, modi([(420, .35, 80), (2100, .2, 160)], .08)))
    F['scatto'] = mix((0, modi([(1500, .5, 140), (2600, .4, 200), (480, .4, 90)], .07)), (0, hp(noise(.02), 3000) * env(int(.02 * SR), .0004, .008) * .5)); F['cricchetto'] = mix(*[(i * .045, modi([(900 + 90 * i, .7, 90), (2300, .5, 150), (260, .5, 60)], .1)) for i in range(4)])
    F['leva'] = mix((0, bp(noise(.09), 300, 1800) * env(int(.09 * SR), .01, .05)), (.07, modi([(190, 1, 38), (430, .6, 60), (1150, .35, 120)], .25)), (.07, bp(noise(.03), 1500, 5000) * env(int(.03 * SR), .0005, .01) * .8))
    F['posa'] = mix((0, modi([(235, 1, 48), (610, .5, 80), (1280, .3, 140)], .2)), (0, bp(noise(.02), 800, 3500) * env(int(.02 * SR), .0004, .008))); F['presa'] = mix((0, bp(noise(.05), 1200, 5200) * env(int(.05 * SR), .004, .02) * .5), (.01, modi([(520, .4, 90), (980, .25, 120)], .1)))
    n = int(.26 * SR); u = np.linspace(0, 1, n); s = noise(.26); F['swish'] = sum(bp(s, f, f * 1.6) * np.exp(-((u - c) / .16) ** 2) for f, c in ((500, .25), (900, .42), (1600, .58), (2600, .72)))
    F['giusto'] = sala(mix((0, modi([(784, .8, 7), (1568, .25, 11), (2352, .1, 16)], .7)), (.09, modi([(1175, .8, 6), (2350, .25, 10), (3525, .08, 16)], .8))), .8, .2)
    P = [523.25, 659.25, 783.99, 1046.5, 1318.5, 1568]; F['vittoria'] = sala(mix(*[(i * .07, modi([(f, .7, 3.2), (2 * f, .25, 5), (3.01 * f, .1, 8)], 1.6)) for i, f in enumerate(P)], (.45, hp(noise(1.2), 6000) * env(int(1.2 * SR), .3, 1.0) * .05)), 1.6, .3)
    F['campana'] = sala(modi([(146, .5, .9), (293, 1, 1.1), (349, .7, 1.4), (440, .6, 1.7), (587, .8, 1.9), (880, .4, 2.6), (1318, .3, 4), (1960, .15, 6)], 4.2) + np.pad(bp(noise(.02), 1500, 7000) * env(int(.02 * SR), .0004, .008), (0, int(4.2 * SR) - int(.02 * SR))) * .4, 1.6, .25)
    n = int(.55 * SR); u = np.linspace(0, 1, n); F['salto'] = mix((0, sum(bp(noise(.55), f, f * 1.5) * np.exp(-((u - c) / .15) ** 2) for f, c in ((300, .2), (700, .36), (1500, .52), (3200, .66)))), (.0, sweep(160, 620, .4) * env(int(.4 * SR), .08, .35) * .35), (.34, modi([(82, 1, 16), (164, .4, 24)], .3)))
    n = int(1.5 * SR); r = lp(noise(1.5), 420, 2) * 2.2 + bp(noise(1.5), 700, 2200) * .35 * (R.random(n) > .5); F['pietra'] = sala(mix((0, r * np.minimum(1, np.minimum(np.linspace(0, 6, n), np.linspace(5, 0, n)))), (1.32, modi([(70, 1.6, 16), (130, 1, 22), (310, .5, 50)], .5))), .9, .2)
    F['ingranaggi'] = sala(mix((0, lp(noise(2.4), 260) * 1.2 * np.hanning(int(2.4 * SR))), *[(i * .115, modi([(330 + 40 * (i % 3), .5, 40), (890, .4, 70), (1720, .25, 110)], .16) * (.7 + .3 * R.random())) for i in range(20)]), .8, .2)
    n = int(3.2 * SR); u = np.linspace(0, 1, n); F['acqua'] = (bp(noise(3.2), 350, 1700) * (.7 + .3 * lp(noise(3.2), 9) * 14) + bp(noise(3.2), 1800, 6000) * .35) * np.minimum(1, u * 6) * np.minimum(1, (1 - u) * 3) + sum(np.pad(sweep(f, f * 1.7, .05) * np.hanning(int(.05 * SR)), (int(p * SR), n - int(p * SR) - int(.05 * SR))) * .16 for f, p in zip(R.uniform(350, 1200, 40), R.uniform(.1, 3.0, 40)))
    n = int(1.3 * SR); u = np.linspace(0, 1, n); F['fiammata'] = (lp(noise(1.3), 700) * 1.6 + bp(noise(1.3), 900, 3000) * .5) * (u ** .3) * np.exp(-u * 4.2) * (1 + .5 * np.sin(TAU * 21 * t_(1.3) + 3 * lp(noise(1.3), 4) * 20)); F['fiammata'][:int(.08 * SR)] *= np.linspace(0, 1, int(.08 * SR))
    n = int(1.4 * SR); F['sabbia'] = hp(noise(1.4), 2600) * np.hanning(n) * (.7 + .3 * np.abs(lp(noise(1.4), 40) * 8)); F['maglio'] = sala(mix((0, modi([(62, 2.0, 12), (118, 1.2, 18), (415, .7, 9), (987, .55, 8), (1630, .45, 10), (2710, .3, 13), (4120, .2, 18)], 1.3)), (0, noise(.03) * env(int(.03 * SR), .0004, .01) * 1.2)), 1.3, .28)
    F['treno'] = mix(*[(i * .20, bp(noise(.17), 500, 3600) * env(int(.17 * SR), .012, .13) * (1 if i % 2 == 0 else .7)) for i in range(9)], *[(i * .24 + .03, modi([(210, .6, 60), (1400, .3, 160)], .08)) for i in range(8)]); n = int(1.0 * SR); F['scivolo'] = mix((0, bp(noise(1.0), 260, 1500) * np.linspace(.3, 1, n) ** 1.5 * np.minimum(1, np.linspace(12, 0, n))), (.96, modi([(150, 1, 30), (320, .6, 45)], .3)))
    F['cancello'] = sala(mix((0, sum(sweep(f, f * .25, 1.0) * g for f, g in ((880, .4), (1320, .25), (442, .5))) * env(int(1.0 * SR), .02, .9)), (0, bp(noise(.3), 2000, 7000) * env(int(.3 * SR), .001, .2) * .4)), 1.2, .3); n = int(.55 * SR); F['turbina'] = (sweep(140, 420, .55, .6) * .5 + sweep(282, 830, .55, .6) * .25 + bp(noise(.55), 400, 2400) * .5) * np.hanning(n) + np.pad(modi([(520, .6, 60), (1300, .3, 100)], .1), (n - int(.1 * SR), 0))
    F['trasmetti'] = sala(sum(np.pad(sweep(700 + 260 * i, 1400 + 300 * i, .22) * np.hanning(int(.22 * SR)), (int(i * .16 * SR), int((3 - i) * .16 * SR))) for i in range(4)) * .5, 1.0, .35); n = int(1.0 * SR); F['nastro'] = (np.sign(np.sin(TAU * 58 * t_(1.0))) * .2 + lp(noise(1.0), 900) * .9) * np.minimum(1, np.minimum(np.linspace(0, 8, n), np.linspace(5, 0, n)))
    F['caveau'] = sala(mix(*[(i * .11, modi([(240 + 25 * i, .8, 45), (1100, .35, 90)], .15)) for i in range(7)], (.85, modi([(58, 1.6, 9), (97, 1.1, 12), (182, .5, 20)], 1.0)), (.9, lp(noise(1.6), 200) * 2.4 * np.hanning(int(1.6 * SR)))), 1.5, .3); n = int(.45 * SR); f = 320 + 130 * np.minimum(1, np.minimum(np.linspace(0, 5, n), np.linspace(5, 0, n))); ph = TAU * np.cumsum(f) / SR; F['servo'] = (np.sin(ph) * .4 + np.sin(2 * ph) * .25 + np.sin(5 * ph) * .1) * np.minimum(1, np.minimum(np.linspace(0, 12, n), np.linspace(12, 0, n)))
    for k, v in F.items(): salva('fx/' + k, v)
    print(len(F), 'effetti')
# ------------------------------------------------------------------ ambienti: 26 secondi che si richiudono su se stessi
D = 26.
def giro(x, d=D, f=2.0): n, m = int(d * SR), int(f * SR); y = x[:n].copy(); k = np.linspace(0, 1, m); y[:m] = y[:m] * np.sqrt(k) + x[n:n + m] * np.sqrt(1 - k); return y
def lento(d, f, lo=0., hi=1.): x = lp(noise(d), f, 2); x = (x - x.min()) / (x.max() - x.min()); return lo + (hi - lo) * x
def gocce(d, n, fa): y = np.zeros(int((d + 3) * SR))
def sparsi(d, n, crea):
    y = np.zeros(int((d + 2) * SR))
    for p in R.uniform(0, d - 1.5, n): x = crea(); i = int(p * SR); y[i:i + len(x)] += x[:len(y) - i]
    return y[:int((d + 2) * SR)]
def amb():
    L = D + 2; t = t_(L); N = len(t); st2 = lambda a, b: np.stack([a, b], 1); W = {}
    vento = lambda a, b, c=.12: lp(hp(noise(L), 80), a) * lento(L, c, .25, 1) + bp(noise(L), a * 1.2, b) * lento(L, c * 1.4, 0, .6) ** 2 * .5
    W['dune'] = (vento(420, 1500) + hp(noise(L), 3500) * lento(L, .3, 0, 1) ** 3 * .10, vento(380, 1400) + hp(noise(L), 3500) * lento(L, .3, 0, 1) ** 3 * .10)
    ron = lambda f: sum(np.sin(TAU * f * k * t + k) * g for k, g in ((1, .5), (2, .28), (3, .12), (5, .05))) * lento(L, .2, .6, 1); bip = lambda: modi([(R.choice([1318, 1568, 1760, 2093, 2637]), .5, 9)], .5) * .10
    W['core'] = (ron(54) * .5 + lp(noise(L), 220) * .5 + sparsi(D, 16, bip), ron(54.4) * .5 + lp(noise(L), 220) * .5 + sparsi(D, 16, bip))
    crep = lambda: bp(noise(.04), 900, 5000) * env(int(.04 * SR), .0004, .012) * R.uniform(.1, .9); mart = lambda: sala(modi([(610, .3, 9), (1480, .25, 12), (2550, .12, 18)], .8), 1.4, .8) * .10
    W['forgia'] = tuple(lp(noise(L), 130) * 2.6 * lento(L, .5, .5, 1) + bp(noise(L), 140, 420) * .6 * lento(L, 1.1, .2, 1) + sparsi(D, 150, crep) * .5 + sparsi(D, 5, mart) for _ in range(2))
    tic = np.zeros(N)
    for i in range(int(L * 2)): x = modi([(1650 if i % 2 else 1420, .4, 120), (3300, .2, 200)], .06); j = int(i * .5 * SR); tic[j:j + len(x)] += x[:N - j]
    W['officina'] = tuple(lp(noise(L), 160) * 1.3 + ron(48) * .35 + bp(noise(L), 300, 900) * .12 * lento(L, .4) + tic * .13 + sparsi(D, 4, lambda: sala(modi([(260, .5, 20), (720, .3, 30)], .5), 1.6, 1.0) * .25) for _ in range(2))
    gr = lambda f: (np.sin(TAU * f * t) * (np.sin(TAU * 27 * t) > .2) * (np.sin(TAU * .55 * t + f) > .35)); cam = lambda: modi([(R.choice([1046, 1175, 1397, 1568, 1760, 2093]), .5, 2.2)], 1.9) * .13
    W['labirinto'] = (vento(300, 900, .1) * .7 + lp(gr(4300) + .6 * gr(4720), 6000) * .022 + sparsi(D, 9, cam), vento(320, 950, .1) * .7 + lp(gr(4480) + .6 * gr(4900), 6000) * .022 + sparsi(D, 9, cam))
    goc = lambda: modi([(R.uniform(2200, 5200), .4, 130)], .05) * R.uniform(.1, .6); sir = np.sin(TAU * np.cumsum(620 + 160 * np.sin(TAU * .33 * t)) / SR) * np.exp(-((t - 14) / 3.5) ** 2) * .020
    W['citta'] = tuple(lp(noise(L), 240) * 1.7 * lento(L, .25, .5, 1) + bp(noise(L), 500, 1400) * .16 * lento(L, .3) + hp(noise(L), 3000) * .16 + sparsi(D, 320, goc) * .45 + sir for _ in range(2))
    def onde(p): e = sum(np.exp(-(((t - c - p) % D - 3) / 1.5) ** 2) * g for c, g in ((0, 1), (6.4, .8), (12.6, 1), (19.4, .75))); return bp(noise(L), 180, 1100) * (.25 + e) + hp(noise(L), 2200) * np.roll(e, int(.8 * SR)) * .28
    gab = lambda: sum(np.pad(sweep(1500, 950, .16) * np.hanning(int(.16 * SR)), (int(i * .22 * SR), int((3 - i) * .22 * SR))) for i in range(4)) * .05
    W['sandbox'] = (onde(0) + sparsi(D, 3, gab), onde(.35) + sparsi(D, 2, gab))
    for k, (a, b) in W.items(): salva('amb/' + k, st2(giro(a), giro(b)), db=-9 if k != 'dune' else -10, kb=72, ciclo=True, ch=2)
    print(len(W), 'ambienti')
# ------------------------------------------------------------------ musica: accordi lunghi, arpeggi pizzicati, basso. Ogni mondo ha scala, tempo e timbro suoi
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def pad(f, d, br=1400, v=1.):                                      # voci leggermente scordate, attacco lento
    t = t_(d); y = np.zeros((len(t), 2))
    for i, c in enumerate((-.0032, 0, .0035)):
        ph = TAU * f * (1 + c) * t + i * 2.1; s = sum(np.sin(ph * k) / k ** 1.35 for k in range(1, 9) if f * k < 9000); y[:, 0] += s * (1 - .35 * i / 2); y[:, 1] += s * (.65 + .35 * i / 2)
    e = np.minimum(1, t / 1.6) * np.minimum(1, (d - t) / 1.8); return np.stack([lp(y[:, c], br, 1) for c in (0, 1)], 1) * e[:, None] * .10 * v
def pizz(f, d=1.6, dur=.35, br=3200):                              # corda pizzicata (Karplus-Strong)
    n = int(d * SR); p = SR / f; N = int(p); b = lp(R.uniform(-1, 1, N), br, 1); y = np.zeros(n); y[:N] = b; g = 10 ** (-3 / (dur * 6 * f)); fr = p - N; a, c = g * (.5 + .5 * 0), g * .5
    m = n // N; buf = b.copy(); out = [b]
    for _ in range(m): buf = g * ((1 - fr * .5) * .5 * (buf + np.roll(buf, 1)) + fr * .5 * .5 * (np.roll(buf, 1) + np.roll(buf, 2))) + 0 * buf if False else g * .5 * (buf + np.roll(buf, 1)); out.append(buf)
    y = np.concatenate(out)[:n]; return y * np.minimum(1, np.linspace(6, 0, n)) * .5
def campanella(f, d=2.4): return modi([(f, .6, 2.4), (2.76 * f, .22, 5), (5.4 * f, .08, 9)], d, .002) * .35
def flauto(f, d): t = t_(d); v = 1 + .004 * np.sin(TAU * 5 * t) * np.minimum(1, t / .6); ph = TAU * np.cumsum(f * v) / SR; return (np.sin(ph) + .22 * np.sin(2 * ph) + .06 * np.sin(3 * ph) + bp(noise(d), f * .9, f * 2.4) * .06) * np.minimum(1, t / .09) * np.minimum(1, (d - t) / .16) * .22
def basso(f, d): t = t_(d); return (np.sin(TAU * f * t) + .35 * np.sin(TAU * 2 * f * t) * np.exp(-t * 3)) * np.minimum(1, t / .02) * np.exp(-t * 1.1) * np.minimum(1, (d - t) / .1) * .42
def onda_q(f, d, w=.5): t = t_(d); return lp(sum(np.sin(TAU * f * k * t) / k for k in range(1, 12, 2) if f * k < 9000), 2600, 1) * np.minimum(1, t / .004) * np.exp(-t * 5) * .22
def mus():
    # (bpm, accordi per battuta, arpeggio, melodia) - note MIDI
    M = {
        'core': dict(bpm=76, ch=[(50, 57, 60, 65), (46, 53, 58, 62), (53, 57, 60, 67), (48, 55, 60, 64)] * 4, arp='camp', passo=1, mel=[74, None, 77, 76, None, 72, 74, None, 81, None, 79, 77, 76, None, None, None], ms='onda', br=1200),
        'dune': dict(bpm=84, ch=[(50, 57, 62, 66), (50, 57, 62, 66), (51, 58, 63, 67), (50, 57, 62, 66), (55, 58, 62, 67), (51, 58, 63, 67), (48, 55, 60, 63), (50, 57, 62, 66)] * 2, arp='pizz', passo=.5, mel=[74, 75, 78, 79, None, 78, 75, 74, None, 70, 72, 74, None, None, 75, 74], ms='flauto', br=1000),
        'forgia': dict(bpm=66, ch=[(38, 45, 50, 53), (38, 45, 50, 53), (34, 46, 50, 53), (36, 43, 48, 52)] * 3, arp='basso', passo=1, mel=[62, None, None, 65, None, 64, None, 60, 62, None, None, None], ms='pad', br=700),
        'officina': dict(bpm=104, ch=[(48, 55, 60, 64), (45, 52, 57, 60), (53, 57, 60, 65), (43, 50, 55, 59), (48, 55, 60, 64), (52, 55, 59, 64), (53, 57, 60, 65), (43, 50, 55, 59)] * 3, arp='pizz', passo=.5, mel=[76, None, 79, 76, 72, None, 74, None, 77, 76, 74, None, 71, 72, 74, None], ms='camp', br=1600),
        'labirinto': dict(bpm=70, ch=[(45, 52, 59, 60), (41, 53, 57, 60), (43, 50, 57, 59), (40, 52, 55, 59)] * 4, arp='camp', passo=.75, mel=[84, None, None, 83, None, 79, None, 76, None, None, 81, None], ms='flauto', br=1300),
        'citta': dict(bpm=96, ch=[(45, 52, 57, 60), (41, 48, 57, 60), (48, 55, 60, 64), (43, 50, 59, 62)] * 5, arp='onda', passo=.5, mel=[76, None, 72, 74, None, 71, None, None, 72, None, 69, 71, None, None, None, None], ms='camp', br=1900),
        'sandbox': dict(bpm=80, ch=[(53, 60, 64, 69), (52, 59, 62, 67), (50, 57, 60, 65), (55, 59, 62, 65)] * 4, arp='pizz', passo=.5, mel=[81, None, 79, 77, None, 76, None, 72, 74, None, None, None], ms='flauto', br=1500)}
    STR = dict(pizz=lambda f, d: pizz(f, 1.7, .5), camp=lambda f, d: campanella(f), onda=onda_q, flauto=flauto, basso=basso, pad=lambda f, d: pad(f, d + 1.2, 900, 1.6).mean(1))
    for k, m in M.items():
        b = 60 / m['bpm']; bar = 4 * b; tot = bar * len(m['ch']); n = int(tot * SR); y = np.zeros((n + 6 * SR, 2)); r = np.random.default_rng(len(k) * 7)
        def metti(x, at, pan=0., g=1.):
            i = max(0, int(at * SR)); x = x[:len(y) - i]
            if x.ndim == 1: x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
            y[i:i + len(x)] += x * g
        for i, c in enumerate(m['ch']):
            T = i * bar
            for q in c: metti(pad(nota(q), bar + 1.6, m['br'], .85), T)
            metti(basso(nota(c[0] - 12), bar * .95), T, 0, .8); metti(basso(nota(c[0] - 12), b), T + 2.5 * b, 0, .45); seq = [c[1] + 12, c[2] + 12, c[3] + 12, c[2] + 12, c[1] + 24, c[3] + 12, c[2] + 12, c[3] + 12]; ps = m['passo']; q = 0
            while q * ps < 4 - 1e-6:
                if r.random() < .86 and not (m['arp'] == 'basso' and q % 2): metti(STR[m['arp']](nota(seq[(q + i) % len(seq)] - (24 if m['arp'] == 'basso' else 0)), b), T + q * ps * b + r.uniform(-.006, .006), r.uniform(-.6, .6), (.62 if q % 2 == 0 else .42) * r.uniform(.8, 1.1))
                q += 1
            if (i // 4) % 2 == 1 or k in ('dune', 'sandbox') and (i // 4) % 4 != 0:                         # la melodia entra un giro si' e uno no
                L_ = m['mel']; s0 = (i % 4) * 4
                for j in range(4):
                    v = L_[(s0 + j) % len(L_)]
                    if v: d = b * (1 + sum(1 for z in range(1, 3) if L_[(s0 + j + z) % len(L_)] is None and j + z < 5)); metti(STR[m['ms']](nota(v), d * .96), T + j * b, .15 if i % 2 else -.15, .55)
        w = np.stack([fftconvolve(y[:, c], (lambda h: h / np.sqrt((h ** 2).sum()))(lp(np.random.default_rng(c + 3).standard_normal(int(2.6 * SR)) * np.exp(-t_(2.6) * 2.3), 4200, 1)))[:len(y)] for c in (0, 1)], 1); y = y + w * .22; coda = y[n:]; y = y[:n]; y[:len(coda)] += coda; y = np.tanh(y / (np.percentile(np.abs(y), 99.7) + 1e-9) * .8); salva('mus/' + k, y, db=-6, kb=88, ciclo=True, ch=2); print(k, round(tot, 1), 's', flush=True)
if __name__ == '__main__':
    a = sys.argv[1:] or ['fx', 'amb', 'mus']
    for q in a: globals()[q]()
