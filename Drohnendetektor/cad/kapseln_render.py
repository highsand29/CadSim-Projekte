"""Bilder der drei Kapselkonzepte: 3D-Ansicht, 3D-Halbschnitt, 2D-Schnitt mit Beschriftung.
Aufruf: python kapseln_render.py  (nach kapseln.py). Ausgabe: kapseln_3d.png, kapseln_schnitt.png"""
import os, re
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

D = os.path.dirname(os.path.abspath(__file__))
FARBE = {"Kapselkoerper": "#9e9e9e", "Membran_ePTFE": "#00bcd4", "Dichtung": "#212121", "Mikrofonplatine": "#2e7d32",
         "MEMS_Mikrofon": "#d62728", "Kabel": "#ef6c00", "Vergussdeckel": "#616161", "Lochkappe": "#b0bec5",
         "Windschutzhuelse": "#cfd8dc", "Netzschaum": "#fdd835", "Sinterkuppel": "#d7b98e", "Kuppeltraeger": "#b0bec5"}
TEXT = {"Kapselkoerper": "Kapselkoerper ASA", "Membran_ePTFE": "ePTFE-Membran (IP67)", "Dichtung": "Silikondichtung",
        "Mikrofonplatine": "Mikrofonplatine", "MEMS_Mikrofon": "MEMS-Mikrofon (Bottom-Port)", "Kabel": "Kabel",
        "Vergussdeckel": "Verguss/Deckel", "Lochkappe": "Lochkappe (7 x D0,8) mit Tropfkante",
        "Windschutzhuelse": "Huelse mit Gitter + Seitenfenstern", "Netzschaum": "Netzschaum PU 20 ppi",
        "Sinterkuppel": "Sinterkuppel PE, hydrophob", "Kuppeltraeger": "Kuppeltraeger (Schnappring)"}
NUMMER = {n: i + 1 for i, n in enumerate(FARBE)}
TITEL = {"A": "A  Lochkappe mit Tropfkante", "B": "B  Windschutzhuelse mit Schaum", "C": "C  Sinterkuppel"}


def lade(k):
    namen = [re.split(r"\s+", l.strip())[1] for l in open(os.path.join(D, f"kapsel_{k}_teile.txt"))]
    sol = cq.importers.importStep(os.path.join(D, f"kapsel_{k}.step")).val().Solids()
    assert len(sol) == len(namen), (k, len(sol), len(namen))
    return list(zip(namen, sol))


def zeichne3d(ax, teile, elev, azim, halb=False):
    polys, cols = [], []
    weg = cq.Solid.makeBox(100, 50, 100, cq.Vector(-50, -50, -50))  # y < 0 entfernen
    for n, s in teile:
        if halb:
            s = s.cut(weg)
            if not s.Solids():
                continue
        v, t = s.tessellate(0.05, 0.2)
        P = np.array([[p.x, p.y, p.z] for p in v])
        polys += [P[list(k)] for k in t]; cols += [FARBE[n]] * len(t)
    ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolor=(0, 0, 0, 0.06), linewidth=0.1))
    ax.set_xlim(-15, 15); ax.set_ylim(-15, 15); ax.set_zlim(-13, 33); ax.set_box_aspect((32, 32, 46))
    ax.view_init(elev, azim); ax.set_axis_off()


def schnitt(ax, k, teile):
    ebene = cq.Face.makePlane(200, 200, basePnt=(0, 0, 0), dir=(0, 1, 0))
    marken = {}
    NUMMER = {n: i + 1 for i, (n, _) in enumerate(teile)}
    for n, s in teile:
        for f in s.intersect(ebene).Faces():
            v, t = f.tessellate(0.01, 0.1)
            P = np.array([[p.x, p.z] for p in v])
            ax.add_collection(PolyCollection([P[list(i)] for i in t], facecolors=FARBE[n], edgecolors=FARBE[n],
                                             linewidths=0.2, zorder=1))
            for e in f.Edges():
                q = np.array([[p.x, p.z] for p in (e.positionAt(u) for u in np.linspace(0, 1, 24))])
                ax.plot(q[:, 0], q[:, 1], "k-", lw=0.35)
            # Markenpunkt: Schwerpunkt des groessten Dreiecks auf der rechten Haelfte
            tri = [P[list(i)] for i in t]
            tri = [q for q in tri if q[:, 0].mean() > 0.3] or tri
            q = max(tri, key=lambda q: abs((q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])))
            m = q.mean(axis=0)
            if n not in marken:
                marken[n] = m
    for n, m in marken.items():
        nr = NUMMER[n]
        ax.text(m[0], m[1], str(nr), fontsize=7, ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="circle,pad=0.15", fc="white", ec="k", lw=0.5))
    for i, n in enumerate(sorted(marken, key=lambda n: NUMMER[n])):
        ax.text(19, 30 - 3.6 * i, f"{NUMMER[n]}  {TEXT[n]}", fontsize=8, va="center")
    ax.annotate("", xy=(0, -2.5 if k != "B" else -17), xytext=(0, -24),
                arrowprops=dict(arrowstyle="-|>", color="#1565c0", lw=1.5))
    ax.text(0.8, -23, "Schall / Wetter\nvon unten", color="#1565c0", fontsize=7)
    ax.plot([-15, -5], [30, 30], "k-", lw=2); ax.text(-15, 31, "10 mm", fontsize=7)
    ax.set_xlim(-17, 50); ax.set_ylim(-26, 34); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(TITEL[k] + "  (Schnitt y = 0)", fontsize=10)


if __name__ == "__main__":
    alle = {k: lade(k) for k in "ABC"}
    fig = plt.figure(figsize=(14, 11))
    for i, k in enumerate("ABC"):
        a1 = fig.add_subplot(2, 3, i + 1, projection="3d"); zeichne3d(a1, alle[k], -40, -55)
        a1.set_title(TITEL[k] + "\nAnsicht von schraeg unten", fontsize=10)
        a2 = fig.add_subplot(2, 3, i + 4, projection="3d"); zeichne3d(a2, alle[k], 12, -70, halb=True)
        a2.set_title("Halbschnitt", fontsize=10)
    fig.suptitle("Mikrofonkapseln: drei Konzepte, gleicher Innenteil (Kapselkoerper D16, Membran, Platine, MEMS)")
    fig.tight_layout(); fig.savefig(os.path.join(D, "kapseln_3d.png"), dpi=120)

    fig, axs = plt.subplots(1, 3, figsize=(17, 6.2))
    for ax, k in zip(axs, "ABC"):
        schnitt(ax, k, alle[k])
    fig.suptitle("Querschnitte im Massstab 1:1 zueinander (Einbaulage: Schalloeffnung nach unten)")
    fig.tight_layout(); fig.savefig(os.path.join(D, "kapseln_schnitt.png"), dpi=140)
    print("ok")
