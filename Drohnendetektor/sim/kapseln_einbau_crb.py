"""Vergleich Cramer-Rao-Peilgenauigkeit: Mikrofonpositionen vor und nach dem Einbau der Kapseln C
(cad/klappknoten.py, Kapsel C bzw. Rohrkapsel D). Ausgabe: ergebnisse/kapseln_einbau_crb.md"""
import os
from itertools import combinations
import numpy as np
import mikrofone_klapp as mk
import geometrien_aufloesung as ga

ALT = mk.pos(mk.SAETZE["6 (G, P, B je 2)"])
NEU = np.array([[0.338, 0, 0.334], [-0.338, 0, 0.334], [0.263, -0.203, 0.1275], [-0.263, -0.203, 0.1275],
                [0.323, 0.229, 0.1275], [-0.323, 0.229, 0.1275]])  # MEMS-Positionen Kapsel C (Stand 16.12.)
ROHR = np.array([[0.332, -0.003, 0.354], [-0.332, -0.003, 0.354], [0.261, -0.208, 0.1265], [-0.261, -0.208, 0.1265],
                 [0.302, 0.2555, 0.1248], [-0.302, 0.2555, 0.1248]])  # Rohrkapseln D, Ausgabe klappknoten.py

A, E = np.meshgrid(np.arange(0, 360, 5.0), np.arange(0, 61, 5.0), indexing="ij")
AZ, EL = A.ravel(), E.ravel()
f, snr = ga.spektren(-10)
L = ["| Anordnung | sigma Az / El, intakt [deg] | sigma El. am Horizont | schlechtester Doppelausfall Az / El |", "|---|---|---|---|"]
for name, p in (("bisher (Kapseln waagrecht, 2/3 Laenge)", ALT), ("Kapseln C senkrecht", NEU),
                ("Rohrkapseln D im Rahmen", ROHR)):
    k = mk.kenn(p, AZ, EL, f, snr)
    e2 = max((mk.kenn(np.delete(p, list(c), 0), AZ, EL, f, snr) for c in combinations(range(6), 2)), key=lambda v: v[1])
    L.append(f"| {name} | {k[0]:.3f} / {k[1]:.3f} | {k[2]:.3f} | {e2[0]:.3f} / {e2[1]:.3f} |")
txt = "\n".join(["# Peilgenauigkeit vor/nach Kapseleinbau (CRB, SNR -10 dB, Elevation 0-60 Grad, Median)", ""] + L)
open(os.path.join(mk.OUT, "kapseln_einbau_crb.md"), "w").write(txt + "\n"); print(txt)
