#!/usr/bin/env python3
"""Registra le battute di Nibble con Kokoro (voci sintetiche, licenza Apache 2.0), in italiano e in inglese.
Uso: python3 tools/voci.py battute.json kokoro-v1.0.onnx voices-v1.0.bin      (battute.json = [[italiano, english], ...])"""
import sys, json, os, hashlib, re, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/audio/voci'); os.makedirs(out, exist_ok=True); k = Kokoro(sys.argv[2], sys.argv[3]); idx = {}
IT = [('XNOR', 'ics nor'), ('NAND', 'nend'), ('AND', 'end'), ('XOR', 'ics or'), ('NOR', 'nor'), ('NOT', 'not'), ('OR', 'or'), ('NaN', 'nan'), ('IP', 'ipì'), ('Nibble', 'Nìbbol'), ('nibble', 'nìbbol'), ('Booth', 'Buut'), ('byte', 'bait'), ('clock', 'cloc'), ('little endian', 'lìttol èndian'), ('hardware', 'àrduer'), ('Arduino', 'Arduìno'), ('F', 'effe'), ('B', 'bi'), ('overflow', 'overflóu')]
EN = [('XNOR', 'ex nor'), ('XOR', 'ex or'), ('NaN', 'nan'), ('IP', 'I P')]
def detto(t, en):
    for a, b in (EN if en else IT): t = re.sub(rf'\b{a}\b', b, t)
    return t
for riga in json.load(open(sys.argv[1])):
    for en, t in enumerate(riga):
        key = ('en|' if en else 'it|') + t; h = hashlib.md5(key.encode()).hexdigest()[:10]; f = f'{out}/{h}.mp3'; p = 1.07
        if not os.path.exists(f):
            a, sr = k.create(detto(t, en), voice='af_heart' if en else 'if_sara', speed=(1.02 if en else 1.04) / p, lang='en-us' if en else 'it'); a = a / (np.abs(a).max() + 1e-6) * .9; sf.write('/tmp/v.wav', a, sr)
            # un po' piu' acuta e con una piccola risonanza: e' la voce di un robottino, ma si capisce tutto
            fx = f'asetrate={int(sr * p)},aresample=44100,highpass=f=130,equalizer=f=2600:t=q:w=1.1:g=2.5,aecho=0.85:0.35:11:0.16,silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-17:TP=-1.5'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/v.wav', '-af', fx, '-ar', '44100', '-ac', '1', '-b:a', '56k', f], check=True)
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout); idx[key] = [h, round(d, 2)]; json.dump(idx, open(f'{out}/indice.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(idx), 'battute', round(sum(v[1] for v in idx.values())), 'secondi')
