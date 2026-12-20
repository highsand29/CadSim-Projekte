"""Peilgenauigkeit (Cramer-Rao-Schranke, Freifeld) der Mikrofonanordnung: Klapp-Knoten (klappknoten.py) gegen
Rahmen-Knoten (rahmenknoten.py). Positionen = Mitte der MEMS-Mikrofone aus den CAD-Teilelisten.
Gleiche Bedingungen wie mikrofone_klapp.py Teil A: SNR -10 dB je Mikrofon, Drohnenspektrum, Azimut 0-355, Elevation 0-60.
Ausgabe: ergebnisse/rahmen_vergleich.md. Aufruf: python rahmen_vergleich.py"""
import os, re
from itertools import combinations
import numpy as np
import geometrien_aufloesung as ga
from mikrofone_klapp import kenn

HIER = os.path.dirname(os.path.abspath(__file__))


def mics(name):
    P = []
    for l in open(os.path.join(HIER, "..", "cad", f"{name}_teile.txt")):
        if "MEMS_Mikrofon" in l:
            v = [float(x) for x in re.findall(r"-?\d+\.\d+", l.split("bbox")[1])]
            P.append([(v[0] + v[1]) / 2, (v[2] + v[3]) / 2, (v[4] + v[5]) / 2])
    return np.array(P) / 1000.0


A, E = np.meshgrid(np.arange(0, 360, 5.0), np.arange(0, 61, 5.0), indexing="ij")
AZ, EL = A.ravel(), E.ravel()
f, snr = ga.spektren(-10)
z = ["| Bauform | Apertur max. [cm] | Höhenspanne [cm] | σ Azimut | σ Elevation | σ El. am Horizont | "
     "schlechtester Einzelausfall (Az / El) | schlechtester Doppelausfall (Az / El) |", "|---|---|---|---|---|---|---|---|"]
for titel, name in (("Klapp-Knoten (bisher)", "klappknoten"), ("Rahmen-Knoten (neu)", "rahmenknoten")):
    p = mics(name); M = len(p)
    ap = max(np.linalg.norm(a - b) for a, b in combinations(p, 2))
    k = kenn(p, AZ, EL, f, snr)
    e1 = max((kenn(np.delete(p, [i], 0), AZ, EL, f, snr) for i in range(M)), key=lambda v: v[1])
    e2 = max((kenn(np.delete(p, list(c), 0), AZ, EL, f, snr) for c in combinations(range(M), 2)), key=lambda v: v[1])
    z.append(f"| {titel} | {ap*100:.0f} | {(p[:,2].max()-p[:,2].min())*100:.0f} | {k[0]:.3f}° | {k[1]:.3f}° | {k[2]:.3f}° | "
             f"{e1[0]:.3f}° / {e1[1]:.3f}° | {e2[0]:.3f}° / {e2[1]:.3f}° |")
txt = ("# Peilgenauigkeit: Klapp-Knoten gegen Rahmen-Knoten\n\nCramer-Rao-Schranke (Freifeld, ohne Bodenreflexion), "
       "SNR −10 dB je Mikrofon, Median über Azimut 0–355° und Elevation 0–60°. Erzeugt von `sim/rahmen_vergleich.py`.\n\n"
       + "\n".join(z) + "\n")
open(os.path.join(HIER, "..", "ergebnisse", "rahmen_vergleich.md"), "w").write(txt)
print(txt)
