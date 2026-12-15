"""Bilder des Klapp-Knotens aus den STEP-Dateien (Farben nach Baugruppe). Aufruf: python render.py"""
import os, re
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

D = os.path.dirname(os.path.abspath(__file__))
FARBE = [("Solarmodul", "#1f3b73"), ("Plattentraeger", "#c9c9c9"), ("Stuetzbuegel", "#9aa4ad"), ("Scharnierachse", "#555555"),
         ("Spreizband", "#777777"), ("Erdanker", "#555555"), ("Antenne", "#e0a000"), ("Mikrofon", "#d62728"),
         ("Kapsel", "#ff9896"), ("Firstkappe", "#ff9896"), ("Elektronikwanne", "#2ca02c"), ("Akku", "#8c564b"),
         ("", "#17becf")]


def farbe(n):
    return next(c for k, c in FARBE if k in n)


def lade(name):
    namen = [re.split(r"\s+", l.strip())[1] for l in open(os.path.join(D, f"{name}_teile.txt"))]
    shp = cq.importers.importStep(os.path.join(D, f"{name}.step")).val()
    sol = shp.Solids()
    return list(zip(namen, sol)) if len(sol) == len(namen) else [(namen[0] if i == 0 else f"teil{i}", s) for i, s in enumerate(sol)]


def zeichne(ax, teile, elev, azim, titel, durchsicht=False):
    polys, cols = [], []
    for n, s in teile:
        v, t = s.tessellate(0.5, 0.3)
        P = np.array([[p.x, p.y, p.z] for p in v])
        c = matplotlib.colors.to_rgba(farbe(n), 0.25 if durchsicht and n in ("Plattentraeger", "Solarmodul") else 1.0)
        polys += [P[list(k)] for k in t]; cols += [c] * len(t)
    ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolor=(0, 0, 0, 0.08), linewidth=0.1))
    ax.set_xlim(-350, 350); ax.set_ylim(-380, 420); ax.set_zlim(-150, 500)
    ax.set_box_aspect((700, 800, 650)); ax.view_init(elev, azim); ax.set_title(titel, fontsize=10)
    ax.set_xlabel("x [mm]"); ax.set_ylabel("y [mm] (Sued = -y)"); ax.set_zlabel("z [mm]")


auf = lade("klappknoten"); zu = lade("klappknoten_zu")
fig = plt.figure(figsize=(15, 11))
zeichne(fig.add_subplot(2, 2, 1, projection="3d"), auf, 22, -60, "aufgeklappt, von Sueden (Solarseite)")
zeichne(fig.add_subplot(2, 2, 2, projection="3d"), auf, 18, 60, "aufgeklappt, von Norden (Elektronikwanne, Buegel)")
zeichne(fig.add_subplot(2, 2, 3, projection="3d"), auf, 0, 0, "Seitenansicht (von +x)", durchsicht=True)
zeichne(fig.add_subplot(2, 2, 4, projection="3d"), zu, 25, 50, "zugeklappt (Transport, ohne Antenne/Anker/Spreizbaender)")
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=c, label=k or "Elektronik (Platine, Bauteile)") for k, c in FARBE], loc="lower center", ncol=7, fontsize=9)
fig.suptitle("Klapp-Knoten: Platte 500 x 500 mm, Stuetzbuegel 520 mm, 6 Mikrofone (rot), LoRa-Antenne (gelb)")
fig.tight_layout(rect=(0, 0.05, 1, 0.97))
fig.savefig(os.path.join(D, "klappknoten.png"), dpi=110)
print("ok")
