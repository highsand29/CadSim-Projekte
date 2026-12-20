"""3D-Ansichten des Rahmen-Knotens (rahmenknoten.py), Offscreen mit pyvista. Farben wie render.py.
Aufruf: python rahmen_ansichten.py (nach rahmenknoten.py und rahmenknoten.py --zu).
Ausgabe: ansichten_rahmen/<name>.png und rahmenknoten_ansichten.png (Uebersicht)."""
import os
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ansichten_basis import lade, farbe

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "ansichten_rahmen")
os.makedirs(OUT, exist_ok=True)


def bild(netze, datei, pos, titel, ziel=(0, 0, 220), zoom=1.0, boden=True):
    p = pv.Plotter(off_screen=True, window_size=(1600, 1200))
    p.set_background("white", top="#dbe7f3")
    for n, m in netze:
        p.add_mesh(m, color=farbe(n), smooth_shading=True, specular=0.25, specular_power=20)
    if boden:
        p.add_mesh(pv.Plane(center=(0, 0, -1), direction=(0, 0, 1), i_size=1600, j_size=1600), color="#a8c48a", opacity=0.55)
    p.camera_position = [tuple(np.array(ziel) + np.array(pos)), ziel, (0, 0, 1)]
    p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    p.add_text(titel, position="upper_left", font_size=12, color="black")
    p.screenshot(os.path.join(OUT, datei))
    p.close()


auf, zu = lade("rahmenknoten"), lade("rahmenknoten_zu")
A = []
for datei, pos, titel, kw in [
    ("01_sued_ost.png", (1000, -1400, 750), "Von Suedosten (Solarseite mit Schutzgitter)", {}),
    ("02_nord_west.png", (-1100, 1300, 600), "Von Nordwesten (Nordrahmen)", {}),
    ("03_giebel_ost.png", (1800, 0, 120), "Von Osten (Giebelseite)", {}),
    ("04_unten_innen.png", (500, 300, -1000), "Von unten in das Dreieck (Wanne, Spreizseil)", {"boden": False}),
    ("05_detail_first.png", (300, -380, 200), "Detail First: Laschen, Achse, obere Kapsel M1",
     {"ziel": (200, -40, 400), "zoom": 1.0}),
    ("06_detail_fuss.png", (350, -420, 120), "Detail Fuss: Kapsel M3, Fusskappe, Erdanker",
     {"ziel": (262, -380, 90), "zoom": 1.0}),
]:
    bild(auf, datei, pos, titel, **kw); A.append((datei, titel))
for datei, pos, titel in [("07_zu_solar.png", (900, -900, 1100), "Zugeklappt (Transport), Solarseite"),
                          ("08_zu_unten.png", (-900, 300, -700), "Zugeklappt, Unterseite (Nordrahmen)")]:
    bild(zu, datei, pos, titel, ziel=(0, -230, 220), boden=False); A.append((datei, titel))

fig, axs = plt.subplots(2, 4, figsize=(24, 9.5))
for ax, (datei, titel) in zip(axs.ravel(), A):
    ax.imshow(plt.imread(os.path.join(OUT, datei))); ax.axis("off")
fig.suptitle("Rahmen-Knoten: 3D-Ansichten (Stand 20.12.2026)", fontsize=16)
fig.tight_layout(); fig.savefig(os.path.join(D, "rahmenknoten_ansichten.png"), dpi=90)
print("ok")
