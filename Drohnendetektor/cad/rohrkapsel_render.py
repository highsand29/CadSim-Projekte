"""Bilder der Rohrkapsel (Konzept D, kapseln.rohrkapsel): Ansicht von unten, Halbschnitt, Laengs- und Querschnitt.
Aufruf: python rohrkapsel_render.py (nach kapseln.py). Ausgabe: rohrkapsel.png"""
import os
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import kapseln_render as kr

D = os.path.dirname(os.path.abspath(__file__))
FARBE = {"Rohrstueck": "#b0bec5", "Tropfring": "#37474f", "Rohreinsatz": "#757575", "O_Ring_1": "#212121",
         "O_Ring_2": "#212121", "Membran_ePTFE": "#00bcd4", "Dichtung": "#424242", "Mikrofonplatine": "#2e7d32",
         "MEMS_Mikrofon": "#d62728", "Verguss": "#9e9e9e", "Sinterstopfen": "#4e342e", "O_Ring_Stopfen": "#000000"}
TEXT = {"Rohrstueck": "Rahmenrohr Alu 20 x 1,5, Bohrung D10,2", "Tropfring": "Tropfring EPDM (Schraegrohr)",
        "Rohreinsatz": "Rohreinsatz ASA (Tasche, Kabelkanal)", "O_Ring_1": "O-Ringe Einsatz (Ringspalt dicht)",
        "O_Ring_2": "", "Membran_ePTFE": "ePTFE-Membran (IP67)", "Dichtung": "Silikondichtung",
        "Mikrofonplatine": "Mikrofonplatine", "MEMS_Mikrofon": "MEMS-Mikrofon (Bottom-Port)", "Verguss": "Verguss",
        "Sinterstopfen": "Sinterstopfen PE schwarz D10, 100 um", "O_Ring_Stopfen": "O-Ring Stopfen / Rohrbohrung"}
kr.FARBE.update(FARBE)


def schnitt2d(ax, teile, normal, achsen, titel, fenster):
    ebene = cq.Face.makePlane(300, 300, basePnt=(0, 0, 0), dir=normal)
    marken = {}
    for n, s in teile:
        for f in s.intersect(ebene).Faces():
            v, t = f.tessellate(0.01, 0.1)
            P = np.array([[getattr(p, achsen[0]), p.z] for p in v])
            ax.add_collection(PolyCollection([P[list(i)] for i in t], facecolors=FARBE[n], edgecolors=FARBE[n],
                                             linewidths=0.2, zorder=1))
            for e in f.Edges():
                q = np.array([[getattr(p, achsen[0]), p.z] for p in (e.positionAt(u) for u in np.linspace(0, 1, 24))])
                ax.plot(q[:, 0], q[:, 1], "k-", lw=0.3)
            tri = [P[list(i)] for i in t]
            q = max(tri, key=lambda q: abs((q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])))
            marken.setdefault(n, q.mean(axis=0))
    nr = {n: i + 1 for i, n in enumerate(FARBE)}
    for n, m in marken.items():
        ax.text(m[0], m[1], str(nr[n]), fontsize=6.5, ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="circle,pad=0.12", fc="white", ec="k", lw=0.4))
    ax.annotate("", xy=(0, -11.6), xytext=(0, -20), arrowprops=dict(arrowstyle="-|>", color="#1565c0", lw=1.4))
    ax.text(0.8, -19.5, "Schall", color="#1565c0", fontsize=7)
    ax.plot([fenster[0] + 1, fenster[0] + 6], [fenster[3] - 1.5] * 2, "k-", lw=2)
    ax.text(fenster[0] + 1, fenster[3] - 0.8, "5 mm", fontsize=7)
    ax.set_xlim(fenster[0], fenster[1]); ax.set_ylim(fenster[2], fenster[3]); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titel, fontsize=10)
    return nr


if __name__ == "__main__":
    teile = kr.lade("D")
    fig = plt.figure(figsize=(15, 10.5))
    a1 = fig.add_subplot(2, 2, 1, projection="3d")
    kr.zeichne3d(a1, teile, -35, -60)
    a1.set_xlim(-32, 32); a1.set_ylim(-32, 32); a1.set_zlim(-20, 14); a1.set_box_aspect((64, 64, 34))
    a1.set_title("Ansicht von schraeg unten: nur der Sinterstopfen schaut aus dem Rohr", fontsize=10)
    a2 = fig.add_subplot(2, 2, 2, projection="3d")
    kr.zeichne3d(a2, teile, 15, -65, halb=True)
    a2.set_xlim(-32, 32); a2.set_ylim(-32, 32); a2.set_zlim(-20, 14); a2.set_box_aspect((64, 64, 34))
    a2.set_title("Halbschnitt", fontsize=10)
    a3 = fig.add_subplot(2, 2, 3)
    nr = schnitt2d(a3, teile, (0, 1, 0), "x", "Laengsschnitt (Rohrachse waagrecht)", (-33, 33, -21, 14))
    a4 = fig.add_subplot(2, 2, 4)
    schnitt2d(a4, teile, (1, 0, 0), "y", "Querschnitt durch die Oeffnung", (-16, 46, -21, 14))
    for i, n in enumerate(n for n in FARBE if TEXT[n]):
        a4.text(14, 12 - 2.6 * i, f"{nr[n]}  {TEXT[n]}", fontsize=7.5, va="center")
    fig.suptitle("Konzept D: Rohrkapsel im Rahmenrohr D20 x 1,5 (Einsatz mit O-Ringen, Sinterstopfen von aussen tauschbar)")
    fig.tight_layout(); fig.savefig(os.path.join(D, "rohrkapsel.png"), dpi=130)
    print("ok")
