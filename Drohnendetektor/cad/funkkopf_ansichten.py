"""3D-Ansichten des Funkkopfs (pyvista, offscreen). Aufruf nach funkkopf.py und klappknoten.py:
python funkkopf_ansichten.py  ->  ansichten/fk_*.png und funkkopf_ansichten.png (Uebersicht)."""
import os
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ansichten_basis import lade, farbe as farbe_knoten

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "ansichten")
os.makedirs(OUT, exist_ok=True)

FK = [("Radom", "#e8e4da"), ("LoRa_Stab", "#2b2b2b"), ("Sattel", "#4a4a4a"), ("Schraube", "#b8b8b8"),
      ("Teller", "#5a5a5a"), ("Kabelverschraubung", "#202020"), ("Druckausgleich", "#f0f0f0"),
      ("Patch", "#d9a441"), ("Masseflaeche", "#c08a3a"), ("Antennenplatine", "#2f6b3a"),
      ("Deckplatine", "#2f6b3a"), ("Basisplatine", "#1f5a8a"), ("Koax", "#9a9a9a"),
      ("Stecker", "#f2f2f2"), ("BT_", "#2a2a2a")]


def farbe(n):
    for k, c in FK:
        if k in n:
            return c
    return farbe_knoten(n)


ZM = (0, 0, 420)


def bild(netze, datei, pos, titel, ziel=ZM, zoom=1.0, schnitt=False, ohne=(), aufsicht=False):
    p = pv.Plotter(off_screen=True, window_size=(1400, 1200))
    p.set_background("white", top="#dbe7f3")
    for n, m in netze:
        if any(o in n for o in ohne):
            continue
        if schnitt and n not in ("LoRa_Stab",):
            m = m.clip(normal=(0, -1, 0), origin=(0, 0.01, 0), crinkle=False)  # vordere Haelfte (y<0) weg
            if m.n_points == 0:
                continue
        p.add_mesh(m, color=farbe(n), smooth_shading=True, specular=0.25, show_edges=False,
                   opacity=0.35 if (n == "Radom" and aufsicht) else 1.0)
    c = np.array(ziel)
    p.camera_position = [tuple(c + np.array(pos)), tuple(c), (0, 0, 1)]
    p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    p.add_text(titel, position="upper_left", font_size=12, color="black")
    p.screenshot(os.path.join(OUT, datei))
    p.close()


fk = lade("funkkopf")
kn = [(n, m) for n, m in lade("klappknoten") if n != "LoRa_Antenne"]
A = []
for datei, pos, titel, kw in [
    ("fk_01_aussen.png", (260, -300, 150), "Funkkopf aussen (Radom ASA, LoRa-Stab)", {}),
    ("fk_02_ohne_radom.png", (260, -300, 170), "Ohne Radom: 6 Sektor-Antennenplatinen + Deckplatine",
     {"ohne": ("Radom",)}),
    ("fk_03_halbschnitt.png", (0, -420, 60), "Halbschnitt (Blick von Sueden)", {"schnitt": True}),
    ("fk_04_basis.png", (120, -150, 260), "Basisplatine (ohne Radom, Deckplatine, Antennen)",
     {"ohne": ("Radom", "Deckplatine", "_oben", "Antennenplatine", "Masseflaeche", "Patch24_S", "Patch58_S",
               "LoRa_Stab", "Koax"), "ziel": (0, 0, 392), "zoom": 1.3}),
    ("fk_05_unten.png", (200, 250, -250), "Von unten: Sattel, Kabelverschraubung, Membran",
     {"ziel": (0, 0, 380)}),
]:
    bild(fk, datei, pos, titel, **kw); A.append(datei)
bild(kn + fk, "fk_06_am_knoten.png", (900, -1200, 600), "Am Knoten auf dem mittleren Scharnierauge",
     ziel=(0, 20, 200)); A.append("fk_06_am_knoten.png")

fig, axs = plt.subplots(2, 3, figsize=(21, 12))
for ax, d in zip(axs.ravel(), A):
    ax.imshow(plt.imread(os.path.join(OUT, d))); ax.axis("off")
fig.suptitle("Funkkopf (Funkpeilung 2,4/5,8 GHz) – Entwurfsgeometrie, Stand 20.12.2026", fontsize=16)
fig.tight_layout(); fig.savefig(os.path.join(D, "funkkopf_ansichten.png"), dpi=90)
print("ok")
