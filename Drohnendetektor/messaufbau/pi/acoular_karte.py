"""Schallkarte mit Acoular: woher kommt der Schall auf einer Ebene in Drohnenhöhe? Ein Zeitabschnitt einer WAV-Aufnahme.

  python acoular_karte.py demo.wav --zeit 12 --hoehe 30        (Zeit in s, Höhe in m; Terz- bis Breitband 500-4000 Hz)"""
import argparse
import json
import os

import acoular as ac
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import ddmess as dd

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("wav")
ap.add_argument("--zeit", type=float, default=12)
ap.add_argument("--dauer", type=float, default=0.5)
ap.add_argument("--hoehe", type=float, default=30)
a = ap.parse_args()
ac.config.global_caching = "none"
cfg = json.load(open(os.path.join(dd.HIER, "mikrofone.json")))
w = dd.Wav(a.wav)
w.lesen(int(a.zeit * dd.FS))
x = w.lesen(int(a.dauer * dd.FS)) / 2 ** 23
g = ac.RectGrid(x_min=-150, x_max=150, y_min=-150, y_max=150, z=a.hoehe, increment=3)
b = ac.BeamformerBase(
    freq_data=ac.PowerSpectra(source=ac.TimeSamples(data=x - x.mean(0), sample_freq=dd.FS), block_size=1024, overlap="50%", window="Hanning"),
    steer=ac.SteeringVector(grid=g, mics=ac.MicGeom(pos_total=np.array(cfg["positionen_mm"]).T / 1000), env=ac.Environment(c=dd.C)),
    r_diag=True)                                          # Diagonale weglassen: unterdrückt Eigenrauschen und Wind
p = 0
fr = b.freq_data.fftfreq()
for i in np.where((fr > 500) & (fr < 4000))[0]:           # jede Frequenz gleich gewichten
    m = b.synthetic(fr[i], 0)
    p = p + m / (m.max() + 1e-30)
i, j = np.unravel_index(np.argmax(p), p.shape)
X, Y = -150 + 3 * i, -150 + 3 * j
print(f"Maximum bei x = {X} m (Ost), y = {Y} m (Nord), Azimut {np.degrees(np.arctan2(X, Y)) % 360:.0f}°")
fig, ax = plt.subplots(figsize=(7, 6), constrained_layout=True)
q = ax.imshow(10 * np.log10(p.T / p.max()), origin="lower", extent=(-151.5, 151.5, -151.5, 151.5), vmin=-6, vmax=0, cmap="Blues")
ax.plot(0, 0, "k^", label="Mikrofone")
ax.plot(X, Y, "o", mfc="none", mec="#f47230", mew=2, ms=12, label="Maximum")
ax.set(xlabel="Ost [m]", ylabel="Nord [m]", title=f"t = {a.zeit:g} s, Ebene in {a.hoehe:g} m Höhe")
ax.legend()
fig.colorbar(q, label="dB")
aus = os.path.splitext(a.wav)[0] + f"_karte_{a.zeit:g}s.png"
fig.savefig(aus, dpi=130)
print(aus)
