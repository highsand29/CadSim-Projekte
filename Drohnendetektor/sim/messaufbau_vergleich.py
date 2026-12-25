"""Messaufbau Stufe 0: 6 gegen 4 Mikrofone und günstige I2S-Mikrofone gegen IM72D128. -> ergebnisse/messaufbau.md"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import doa_pipeline as dp
import reichweite_empa as re_

FAELLE = {"6 Mikrofone": [1, 1, 1, 1, 1, 1], "4: M1, M2 oben, M4, M5 unten (Tetraeder)": [1, 1, 0, 1, 1, 0],
          "4: M3 bis M6, alle unten (eben)": [0, 0, 1, 1, 1, 1]}
SNR = [-15, -12, -9, -6, 0]


def eins(a):
    name, snr = a
    return name, dp.studie([snr], 1.0, n_mc=40, kal_us=10.0, aktiv=np.array(FAELLE[name], bool), seed=7)[0]


if __name__ == "__main__":
    L = ["# Messaufbau Stufe 0: Mikrofonzahl und Mikrofontyp", "",
         "Erzeugt von `sim/messaufbau_vergleich.py`. Rahmengeometrie, 1 s Mittelung, 10 µs Restfehler je Mikrofon (ca. 3 mm),",
         "unkorreliertes Rauschen, 40 Zufallsrichtungen je Punkt (Elevation 5–60°). RMS ohne Ausreißer (> 10°).", "",
         "| Mikrofone | SNR dB | Azimut ° | Elevation ° | Ausreißer |", "|---|---|---|---|---|"]
    with ProcessPoolExecutor() as ex:
        for name, r in ex.map(eins, [(n, s) for n in FAELLE for s in SNR]):
            L.append(f"| {name} | {r[0]:+d} | {r[1]:.2f} | {r[2]:.2f} | {100 * r[3]:.0f} % |")
    L += ["", "Detektionsreichweite wie `mikrofonwahl.md` (Drohne 0,76 kg, 50 m hoch, Empa-Quellmodell, m, gerechnet):", "",
          "| Mikrofon | Anzahl | Nacht, 30 dB(A) | Tag, 40 dB(A) |", "|---|---|---|---|"]
    for mic, s in (("INMP441 (61 dB)", 61), ("ICS-43434 (65 dB)", 65), ("IM72D128 (71,5 dB)", 71.5)):
        for n in (4, 6):
            re_.rauschen_terz.__defaults__ = (94.0 - s,)
            r = [re_.reichweiten("SSE_763g", 50.0, la, korr_dB=10 * np.log10(n))["B5"] for la in (30, 40)]
            L.append(f"| {mic} | {n} | {r[0]:.0f} | {r[1]:.0f} |")
    t = "\n".join(L) + "\n"
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ergebnisse", "messaufbau.md"), "w").write(t)
    print(t)
