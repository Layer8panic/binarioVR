#!/usr/bin/env python3
"""Prepara i panorami 8K: li ruota, regola l'esposizione, misura il sole e li comprime in KTX2.
Uso: python3 tools/cieli.py CARTELLA_HDRI CARTELLA_LAVORO USCITA [mondi...]"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/mondi')
SRC, WORK, OUT = sys.argv[1:4]; ONLY = set(sys.argv[4:])
from cuoci import agx, oetf
# mondo: (file, azimut del sole in gradi (0 = davanti, + = destra), irradianza orizzontale voluta, bilanciamento, saturazione, guadagno dello sfondo rispetto al sole, contrasto locale)
S = {
 'dune':       ('goegap_8k',                      -128, 4.3,  (1.05, 1.0, .93), .92, 2.6, 0),
 'forgia':     ('industrial_sunset_puresky_8k',     20, 1.7,  (1.7, .80, .50),  1.1, 1, 0),
 'officina':   ('kloofendal_8k',                    70, 6.6,  (1.04, 1.0, .94), .9, 1.3, 0),
 'labirinto':  ('qwantani_night_puresky_8k',       150, .46,  (.62, .82, 1.35), 1.2, 1, 1),
 'sandbox':    ('citrus_orchard_road_puresky_8k',   28, 3.7,  (1.03, .99, 1.02), 1.25, 1, 0),
}
def pulisci(a):                               # cielo notturno: via la grana del sensore, restano le stelle (e il file pesa la meta')
    out = np.empty_like(a); H = a.shape[0]
    for y in range(0, H, 384):
        y0, y1 = max(0, y - 48), min(H, y + 432); f = a[y0:y1].astype(np.float32); f = np.concatenate([f[:, -48:], f, f[:, :48]], 1)
        b = .35 * cv2.GaussianBlur(f, (0, 0), 3.0) + .65 * cv2.GaussianBlur(f, (0, 0), 1.6); d = f - b; m = d.max(2); sg = cv2.GaussianBlur(np.minimum(np.abs(d).max(2), 60) ** 2, (0, 0), 9) ** .5
        lo, hi = np.maximum(8, 1.15 * sg), np.maximum(20, 2.3 * sg); k = np.clip((m - lo) / (hi - lo), 0, 1); k = k * k * (3 - 2 * k); k = cv2.max(k, cv2.GaussianBlur(k, (0, 0), .7))[..., None]; r = (b + d * k * 1.18)[y - y0:, 48:-48][:384]
        out[y:y + r.shape[0]] = np.clip(r + .5, 0, 255).astype(np.uint8)
    return out
info = {}
for w, (f, az, E, wb, sat, bgk, loc) in S.items():
    if ONLY and w not in ONLY: continue
    a = cv2.imread(f'{SRC}/{f}.hdr', cv2.IMREAD_UNCHANGED)[..., ::-1]; h, W = a.shape[:2]; s = cv2.resize(a, (1024, 512), interpolation=cv2.INTER_AREA)
    lum = s @ np.array([.2126, .7152, .0722]); el = (.5 - (np.arange(512) + .5) / 512) * np.pi; dw = np.cos(el) * (2 * np.pi / 1024) * (np.pi / 512); k = np.unravel_index(cv2.GaussianBlur(lum[:256].astype(np.float32), (0, 0), 2).argmax(), (256, 1024)); us = (k[1] + .5) / 1024
    sh = int(round(((.25 + az / 360) - us) * W)); a = np.roll(a, sh, 1); s = np.roll(s, int(round(sh / W * 1024)), 1); lum = np.roll(lum, int(round(sh / W * 1024)), 1); k = (k[0], int(((.25 + az / 360) % 1) * 1024))
    Eh = float((lum[:256] * (np.sin(el[:256]) * dw[:256])[:, None]).sum()); g = E / Eh; a = np.clip(a * np.array(wb, np.float32) * g, 0, None); s = s * np.array(wb) * g
    if loc:                                   # stelle e Via Lattea: contrasto locale nella meta' alta
        b = cv2.resize(cv2.GaussianBlur(cv2.resize(a, (1024, 512), interpolation=cv2.INTER_AREA), (0, 0), 14, borderType=cv2.BORDER_REFLECT), (W, h), interpolation=cv2.INTER_CUBIC); r = np.clip((h * .47 - np.arange(h)) / (h * .1), 0, 1)[:, None, None].astype(np.float32); a = np.clip(b * (1 - .35 * r) + (a - b) * (1 + 2.6 * r), 0, None); del b
    if sat != 1: l = a @ np.array([.2126, .7152, .0722], np.float32); a = np.clip(l[..., None] + (a - l[..., None]) * sat, 0, None)
    # sole: energia sopra la soglia intorno al picco
    ys, xs = np.mgrid[0:512, 0:1024]; near = (np.abs(ys - k[0]) < 14) & (np.minimum(np.abs(xs - k[1]), 1024 - np.abs(xs - k[1])) < 14 / max(.2, np.cos(el[k[0]]))); L = s @ np.array([.2126, .7152, .0722]); base = np.median(L[near]) * 2; m = near & (L > base); Es = (s * m[..., None] * dw[:, None, None]).sum((0, 1)); e = el[k[0]]; t = np.radians(az)
    if bgk != 1:                              # sfondo piu' chiaro senza bruciare la luce diretta
        a *= bgk
    info[w] = dict(sunDir=[float(np.sin(t) * np.cos(e)), float(np.sin(e)), float(-np.cos(t) * np.cos(e))], sunE=[float(x) for x in Es], elev=float(np.degrees(e)))
    mm = cv2.GaussianBlur(cv2.dilate(m.astype(np.float32), np.ones((5, 5))), (0, 0), 1.5); mm = cv2.resize(mm, (4096, 2048), interpolation=cv2.INTER_LINEAR)[..., None]; lo = cv2.resize(a, (4096, 2048), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{WORK}/{w}.hdr', (lo * (1 - mm) + lo * mm / bgk)[..., ::-1].astype(np.float32))
    o = np.empty((h, W, 3), np.uint8); r = np.random.default_rng(1)
    for y in range(0, h, 512): o[y:y + 512] = np.clip(oetf(agx(a[y:y + 512])) * 255 + r.random((min(512, h - y), W, 1), np.float32), 0, 255).astype(np.uint8)
    if loc: o[:2304] = pulisci(o[:2304])
    cv2.imwrite(f'{WORK}/{w}_8k.png', o[:2304][::-1, :, ::-1]   # sotto -11 gradi il cielo e' sempre coperto dalla scena
        , [cv2.IMWRITE_PNG_COMPRESSION, 1]); cv2.imwrite(f'{WORK}/{w}.jpg', cv2.resize(o, (1600, 800), interpolation=cv2.INTER_AREA)[..., ::-1]); del a
    print(w, 'E', round(Eh, 4), 'guadagno', round(g, 4), info[w], flush=True)
    j = f'{WORK}/cieli.json'; d = json.load(open(j)) if os.path.exists(j) else {}; d.update(info); json.dump(d, open(j, 'w'), indent=1)
def cielo_hub():                              # l'Hub usa lo stesso cielo del labirinto a meta' misura: si vede solo attraverso la cupola
    q = cv2.resize(cv2.imread(f'{WORK}/labirinto_8k.png'), (4096, 1152), interpolation=cv2.INTER_AREA).astype(np.float32); b = cv2.GaussianBlur(q, (0, 0), 1.6); cv2.imwrite(f'{WORK}/core_8k.png', np.clip(b + (q - b) * 1.35 + .5, 0, 255).astype(np.uint8))
if '--ktx' in sys.argv or os.environ.get('KTX'):
    if not ONLY or 'labirinto' in ONLY: cielo_hub(); S['core'] = None; ONLY and ONLY.add('core')
    for w in S:
        if ONLY and w not in ONLY: continue
        subprocess.run(['toktx', '--t2', '--genmipmap', '--threads', '2', '--assign_oetf', 'srgb', '--assign_primaries', 'bt709', '--encode', 'uastc', '--uastc_quality', '1', '--uastc_rdo_l', '1.2', '--uastc_rdo_d', '4096', '--zcmp', '19', f'{OUT}/{w}.ktx2', f'{WORK}/{w}_8k.png'], check=True); print(w, os.path.getsize(f'{OUT}/{w}.ktx2') / 1e6, 'MB', flush=True)
