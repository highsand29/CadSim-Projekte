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
         ("Sinterstopfen", "#1a1a1a"), ("Membran", "#00bcd4"), ("Tropfring", "#333333"), ("O_Ring", "#000000"),
         ("Rohreinsatz", "#ff9896"), ("Verguss", "#ff9896"), ("Firstkappe", "#e6a0a0"), ("Distanzbock", "#2b2b2b"), ("GNSS", "#d4af37"), ("Kapselstutzen", "#e6a0a0"),
         ("Endstopfen", "#e6a0a0"),
         ("Nordschild", "#9467bd"), ("Schildhalter", "#7f6aa0"), ("Wannendichtung", "#000000"),
         ("Druckausgleich", "#00bcd4"), ("Elektronikwanne", "#2ca02c"), ("Wannendeckel", "#5fbf5f"),
         ("Haltedom", "#5fbf5f"), ("Reflexfolie", "#b0b0b0"), ("Daemmung", "#f2d64b"), ("Akkuunterlage", "#f2d64b"),
         ("Heizfolie", "#ff7f0e"), ("NTC", "#e377c2"), ("Akku", "#8c564b"),
         ("Rahmen", "#9aa4ad"), ("Fusskappe", "#222222"), ("Schutzgitter", "#6b6b6b"), ("Regenhaube", "#8c8c8c"),
         ("Spreizseil", "#555555"), ("", "#17becf")]


INNEN = ("Rohreinsatz", "O_Ring_1", "O_Ring_2", "Verguss", "Membran", "_Dichtung", "Mikrofonplatine", "MEMS",
         "Akku", "Hauptplatine")   # in Detailansichten verdeckt, nicht zeichnen (Malalgorithmus von matplotlib)


def farbe(n):
    return next(c for k, c in FARBE if k in n)


def lade(name):
    namen = [re.split(r"\s+", l.strip())[1] for l in open(os.path.join(D, f"{name}_teile.txt"))]
    shp = cq.importers.importStep(os.path.join(D, f"{name}.step")).val()
    sol = shp.Solids()
    return list(zip(namen, sol)) if len(sol) == len(namen) else [(namen[0] if i == 0 else f"teil{i}", s) for i, s in enumerate(sol)]


def zeichne(ax, teile, elev, azim, titel, durchsicht=False, zoom=None):
    polys, cols = [], []
    for n, s in teile:
        v, t = s.tessellate(0.5, 0.3)
        P = np.array([[p.x, p.y, p.z] for p in v])
        if zoom is not None:
            bb = s.BoundingBox(); m, r = zoom
            if bb.xmax < m[0] - r or bb.xmin > m[0] + r or bb.ymax < m[1] - r or bb.ymin > m[1] + r or bb.zmax < m[2] - r or bb.zmin > m[2] + r:
                continue
            if any(k in n for k in INNEN):
                continue
            s = s.intersect(cq.Solid.makeBox(2 * r, 2 * r, 2 * r, cq.Vector(m[0] - r, m[1] - r, m[2] - r)))
            if not s.Solids():
                continue
            v, t = s.tessellate(0.1, 0.2)
            P = np.array([[p.x, p.y, p.z] for p in v])
        c = matplotlib.colors.to_rgba(farbe(n), 0.25 if durchsicht and n in ("Plattentraeger", "Solarmodul", "Nordschild") else 1.0)
        polys += [P[list(k)] for k in t]; cols += [c] * len(t)
    ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolor=(0, 0, 0, 0.08), linewidth=0.1))
    if zoom is None:
        ax.set_xlim(-370, 370); ax.set_ylim(-380, 420); ax.set_zlim(-150, 500); ax.set_box_aspect((740, 800, 650))
    else:
        m, r = zoom
        ax.set_xlim(m[0] - r, m[0] + r); ax.set_ylim(m[1] - r, m[1] + r); ax.set_zlim(m[2] - r, m[2] + r); ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev, azim); ax.set_title(titel, fontsize=10)
    ax.set_xlabel("x [mm]"); ax.set_ylabel("y [mm] (Sued = -y)"); ax.set_zlabel("z [mm]")


auf = lade("klappknoten"); zu = lade("klappknoten_zu")
fig = plt.figure(figsize=(22, 11))
zeichne(fig.add_subplot(2, 4, 1, projection="3d"), auf, 22, -60, "aufgeklappt, von Sueden (Solarseite)")
zeichne(fig.add_subplot(2, 4, 2, projection="3d"), auf, 18, 60, "aufgeklappt, von Norden (Regenblende, Buegel)")
zeichne(fig.add_subplot(2, 4, 3, projection="3d"), auf, 0, 0, "Seitenansicht (von +x)", durchsicht=True)
zeichne(fig.add_subplot(2, 4, 4, projection="3d"), zu, 25, 50, "zugeklappt (Transport)")
zeichne(fig.add_subplot(2, 4, 5, projection="3d"), auf, -35, -70, "Detail M1: Firstkappe von unten", zoom=((334, -3, 352), 28))
zeichne(fig.add_subplot(2, 4, 6, projection="3d"), auf, -35, -25, "Detail M3: Kapselstutzen an der Plattenkante, von unten",
        zoom=((265, -212, 128), 28))
zeichne(fig.add_subplot(2, 4, 7, projection="3d"), auf, -30, -35, "Detail M5: im Buegelrohr, Tropfring darueber",
        zoom=((304, 245, 135), 32))
ax8 = fig.add_subplot(2, 4, 8); ax8.imshow(plt.imread(os.path.join(D, "rohrkapsel.png"))[620:1340, 0:980]); ax8.axis("off")
ax8.set_title("Laengsschnitt Rohrkapsel (rohrkapsel.png)", fontsize=10)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=c, label=k or "Elektronik (Platine, Bauteile)") for k, c in FARBE], loc="lower center", ncol=9, fontsize=9)
fig.suptitle("Klapp-Knoten: Platte 500 x 500 mm, Stuetzbuegel 520 mm, 6 Rohrkapseln im Rahmen (nur Sinterstopfen D10 sichtbar), Regenblende Nord (violett)")
fig.tight_layout(rect=(0, 0.05, 1, 0.97))
fig.savefig(os.path.join(D, "klappknoten.png"), dpi=110)


# ---------------- Schnitt durch die Elektronikwanne (plattenlokal, quer zur Achse durch den Akku)
def schnitt(teile, x_s, fenster):
    """Schnitt bei x = x_s in plattenlokalen Koordinaten (y entlang der Platte, z Normale), gefuellte Flaechen."""
    S = np.sqrt(0.5)
    H = 500 * S + 6 * S
    fig2, ax = plt.subplots(figsize=(13, 6.5))
    scheibe = cq.Solid.makeBox(0.2, 2000, 2000, cq.Vector(x_s - 0.1, -1000, -1000))
    for n, s_ in teile:
        lok = s_.translate(cq.Vector(0, 0, -H)).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -45)
        bb = lok.BoundingBox()
        if bb.xmin > x_s or bb.xmax < x_s or bb.zmin > fenster[3] or bb.zmax < fenster[2] \
                or bb.ymin > fenster[1] or bb.ymax < fenster[0]:
            continue
        cut = lok.intersect(scheibe)
        for f in cut.Faces():
            if abs(f.normalAt().x) < 0.99:
                continue
            pts = [w.positionAt(t) for w in [f.outerWire()] for t in np.linspace(0, 1, 200)]
            P = np.array([[p.y, p.z] for p in pts])
            ax.fill(P[:, 0], P[:, 1], color=farbe(n), ec="k", lw=0.3)
    ax.set_xlim(fenster[0], fenster[1]); ax.set_ylim(fenster[2], fenster[3]); ax.set_aspect("equal")
    ax.set_xlabel("entlang der Platte [mm] (0 = First)"); ax.set_ylabel("senkrecht zur Platte [mm] (0 = Plattenoberseite)")
    return fig2, ax


fig2, ax = schnitt(auf, -62.0, (-280, -40, -90, 15))
for txt, (y, z) in {"Solarmodul": (-150, 7), "Plattentraeger": (-275, -3), "Luftspalt 20 mm, rundum offen": (-150, -14),
                    "Reflexfolie + Wannendeckel": (-243, -25), "PE-Schaum 7 mm": (-200, -33),
                    "Platine": (-150, -45), "Akku 3 x 18650 im Halter": (-205, -57), "Heizfolie (orange), Schaum 5 mm": (-170, -68),
                    "Druckausgleich ePTFE": (-243, -84)}.items():
    ax.annotate(txt, (y, z), fontsize=8, ha="left", va="center", bbox=dict(fc="white", ec="none", alpha=0.7, pad=1))
ax.set_title("Elektronikwanne hinterlueftet: Schnitt quer zur Scharnierachse bei x = -62 mm (durch den Akku)", fontsize=10)
fig2.tight_layout()
fig2.savefig(os.path.join(D, "wanne_schnitt.png"), dpi=130)
print("ok")
