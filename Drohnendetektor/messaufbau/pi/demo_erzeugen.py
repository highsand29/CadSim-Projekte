"""Simulierter Drohnen-Überflug als 6-Kanal-WAV, zum Üben ohne Hardware: demo.wav und demo_wahr.csv.

Quadrokopter, 12 m/s von West nach Ost, 40 m nördlich, 30 m hoch. Laufzeiten, Doppler und 1/r-Abnahme sind enthalten;
Bodenreflexion, Wind und Streuung der Mikrofone nicht. Echte Aufnahmen sind schwieriger.
Aufruf: python demo_erzeugen.py [SNR in dB am nächsten Punkt, Vorgabe 3]"""
import csv
import json
import os
import sys
import wave

import numpy as np

import ddmess as dd

SEK, UEB = 24, 8
snr = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
mic = np.array(json.load(open(os.path.join(dd.HIER, "mikrofone.json")))["positionen_mm"]) / 1000
rng = np.random.default_rng(7)
ort = lambda t: np.stack([-144 + 12 * t, np.full_like(t, 40.0), np.full_like(t, 30.0)], -1)

# Quellsignal: 4 Rotoren mit Obertönen + Breitband, 1 s Vorlauf für die Schalllaufzeit
n = int((SEK + 1) * dd.FS)
t = np.arange(n) / dd.FS
s = np.zeros(n)
for _ in range(4):
    ph = 2 * np.pi * 180 * (1 + 0.03 * rng.uniform(-1, 1)) * t + 1.5 * np.sin(2 * np.pi * 0.3 * t + rng.uniform(0, 6))
    s += sum(np.sin(h * ph + rng.uniform(0, 6)) / h ** 0.7 for h in range(1, 15))
f = np.fft.rfftfreq(n, 1 / dd.FS)
b = (f > 300) & (f < 5000)
B = np.zeros(len(f), complex)
B[b] = (rng.standard_normal(b.sum()) + 1j * rng.standard_normal(b.sum())) / np.sqrt(f[b] / 1000)
S = np.fft.rfft(s)
S += B * np.sqrt(np.sum(abs(S[b]) ** 2) / np.sum(abs(B[b]) ** 2))
fein = np.fft.irfft(S, n * UEB) * UEB

te = np.arange(int(SEK * dd.FS)) / dd.FS                                   # Empfangszeit
x = np.empty((len(te), dd.KAN))
for m in range(dd.KAN):
    ts = te.copy()
    for _ in range(4):                                                     # Sendezeit: t - r/c
        ts = te - np.linalg.norm(ort(ts) - mic[m], axis=1) / dd.C
    x[:, m] = np.interp((ts + 1) * dd.FS * UEB, np.arange(n * UEB), fein) * 50 / np.linalg.norm(ort(ts) - mic[m], axis=1)
leist = lambda y: np.mean(np.abs(np.fft.rfft(y, axis=0)[(q := np.fft.rfftfreq(len(y), 1 / dd.FS)) > 300][: int(4700 * len(y) / dd.FS)]) ** 2)
mitte = slice(int(11.5 * dd.FS), int(12.7 * dd.FS))
w = rng.standard_normal(x.shape)
x += w * np.sqrt(leist(x[mitte]) / leist(w[mitte]) / 10 ** (snr / 10))
x = np.round(x / np.abs(x).max() * 2 ** 23 * 0.1).astype(np.int32)
with wave.open("demo.wav", "wb") as d:
    d.setnchannels(6), d.setsampwidth(3), d.setframerate(round(dd.FS))
    d.writeframes(dd.wav_bytes(x))
with open("demo_wahr.csv", "w", newline="") as d:
    c = csv.writer(d)
    c.writerow(["zeit_s", "azimut_grad", "elevation_grad", "entfernung_m"])
    for z in np.arange(0, SEK, 0.25):
        ts = z
        for _ in range(4):
            ts = z - np.linalg.norm(ort(np.array(ts))) / dd.C
        e = ort(np.array(ts))
        r = np.linalg.norm(e)
        c.writerow([z, round(np.degrees(np.arctan2(e[0], e[1])) % 360, 2), round(np.degrees(np.arcsin(e[2] / r)), 2), round(r, 1)])
print(f"demo.wav ({SEK} s, SNR {snr:+.0f} dB am nächsten Punkt) und demo_wahr.csv geschrieben")
