#!/usr/bin/env python3
"""Prepara le texture del gioco a partire da foto CC0 (Poly Haven, ambientCG) e le comprime in KTX2.
Uso: python3 tools/textures.py CARTELLA_FOTO CARTELLA_LAVORO USCITA [nomi...]
Per ogni materiale produce: nome_c (colore), nome_n (rilievo), nome_a (R=occlusione G=ruvidita B=metallo)."""
import sys, os, subprocess, glob, tempfile, numpy as np, cv2
SRC, WORK, OUT = sys.argv[1:4]; ONLY = set(sys.argv[4:]); os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
# nome: (cartella, px colore, px rilievo, saturazione, (guadagno r,g,b), gamma, metallo, scala ruvidita)
M = {
 'arenaria':  ('sandblock', 2048, 1024, .62, (1.24, 1.08, .88), .80, 0, 1.0),
 'mattoni_s': ('wsand',     2048, 1024, .95, (1.06, .98, .82), 1.0, 0, 1.0),
 'travertino':('trav',      2048, 512,  .85, (1.02, .97, .90), 1.05, 0, 1.1),
 'calcare':   ('rconc',     2048, 1024, .70, (.98, .93, .86), 1.15, 0, 1.0),
 'sabbia':    ('sand80',    2048, 1024, .80, (1.12, 1.05, .98), .92, 0, 1.0),
 'roccia':    ('rock30',    2048, 1024, .75, (1.0, .92, .88), .95, 0, 1.0),
 'basalto':   ('rock35',    2048, 1024, .35, (1.35, 1.15, 1.05), .85, 0, 1.0),
 'lastre':    ('mplate',    2048, 1024, .80, (1.0, .98, .96), .95, 1, .9),
 'ruggine':   ('rust',      2048, 1024, .75, (.62, .55, .50), 1.1, .6, 1.0),
 'mattone':   ('medbrick',  2048, 1024, .90, (.95, .92, .90), 1.0, 0, 1.0),
 'mattone_f': ('facbrick',  2048, 1024, .95, (.95, .90, .86), 1.05, 0, 1.0),
 'cemento':   ('confloor',  2048, 1024, .8,  (1.35, 1.32, 1.28), .92, 0, .9),
 'assi':      ('planks',    2048, 1024, .95, (1.05, .98, .90), .95, 0, .95),
 'legno':     ('woodfloor', 2048, 1024, 1.1, (1.25, 1.10, .95), .92, 0, .85),
 'marmo':     ('marble12',  2048, 512,  .8,  (1.0, 1.0, 1.02), 1.0, 0, .8),
 'marmo_n':   ('marble6',   2048, 512,  .9,  (1.0, 1.0, 1.08), 1.0, 0, .7),
 'mosaico':   ('tiles79',   2048, 1024, .55, (.80, .84, .98), 1.0, 0, .8),
 'intonaco':  ('bconc',     2048, 1024, .35, (1.0, 1.02, 1.08), .9, 0, .95),
 'asfalto':   ('asphalt',   2048, 1024, .5,  (.9, .95, 1.05), 1.0, 0, .8),
 'spazzolato':('metal9',    1024, 512,  .3,  (1.55, 1.55, 1.55), .8, 1, 1.0),
 'verniciato':('pmetal',    2048, 1024, 0,   (1.25, 1.25, 1.25), 1.0, .2, 1.0),
}
def rd(d, k, gray=False):
    f = [x for x in glob.glob(f'{SRC}/{d}/{k}.*')]
    if not f: return None
    a = cv2.imread(f[0], cv2.IMREAD_GRAYSCALE if gray else cv2.IMREAD_COLOR); return a
def fit(a, n): return a if a.shape[0] == n else cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA if a.shape[0] > n else cv2.INTER_CUBIC)
def ktx(img, name, mode, srgb, q=190):
    with tempfile.TemporaryDirectory() as t:
        cv2.imwrite(t + '/a.png', img[::-1])                                     # riga 0 in basso: niente flip a runtime
        a = ['toktx', '--t2', '--genmipmap', '--threads', '2', '--assign_oetf', 'srgb' if srgb else 'linear', '--assign_primaries', 'bt709' if srgb else 'none']
        a += ['--encode', 'etc1s', '--clevel', '2', '--qlevel', str(q)] if mode == 'etc1s' else ['--encode', 'uastc', '--uastc_quality', '1', '--uastc_rdo_l', '1.8', '--uastc_rdo_d', '8192', '--zcmp', '19']
        subprocess.run(a + [f'{OUT}/{name}.ktx2', t + '/a.png'], check=True)
    return os.path.getsize(f'{OUT}/{name}.ktx2') / 1e6
if __name__ == '__main__':
    tot = 0
    for k, (d, nc, nn, sat, gain, gam, met, rk) in M.items():
        if ONLY and k not in ONLY: continue
        c = fit(rd(d, 'c'), nc).astype(np.float32) / 255; g = c.mean(2, keepdims=True)
        c = np.clip((g + (c - g) * sat) * np.array(gain[::-1], np.float32), 0, 1) ** gam; c = (c * 255 + .5).astype(np.uint8)
        n = fit(rd(d, 'n'), nn); arm = rd(d, 'arm'); na = 1024
        if arm is not None: arm = fit(arm, na)
        else:
            r = fit(rd(d, 'r', True), na); ao = rd(d, 'ao', True); ao = fit(ao, na) if ao is not None else np.full_like(r, 255); arm = np.dstack([np.zeros_like(r), r, ao])
        arm = arm.copy(); arm[..., 0] = int(met * 255); arm[..., 1] = np.clip(arm[..., 1].astype(np.float32) * rk, 0, 255).astype(np.uint8)
        cv2.imwrite(f'{WORK}/{k}_c.jpg', fit(c, 1024), [1, 92]); cv2.imwrite(f'{WORK}/{k}_n.jpg', fit(n, 1024), [1, 92])
        s = [ktx(c, k + '_c', 'etc1s', True, 210), ktx(n, k + '_n', 'uastc', False), ktx(arm, k + '_a', 'etc1s', False, 128)]; tot += sum(s)
        print(k, 'c %.2f n %.2f a %.2f MB' % tuple(s), 'colore medio', (cv2.mean(c)[2::-1]), flush=True)
    print('totale %.1f MB' % tot)
