"""Renderings für das Investoren-Dossier (pyvista, offscreen, ohne Beschriftung).
Aufruf (CadQuery-Umgebung): python render_dossier.py  ->  bilder/r_*.png"""
import os, sys
import numpy as np
import pyvista as pv

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, "..", "cad"))
from ansichten_basis import lade  # noqa: E402

OUT = os.path.join(D, "bilder")
os.makedirs(OUT, exist_ok=True)
H = 500 * np.sqrt(0.5) + 6 * np.sqrt(0.5)

FARBEN = [("Solarmodul", "#16264d"), ("Plattentraeger", "#d8d5ce"), ("Stuetzbuegel", "#b9c0c7"),
          ("Scharnierachse", "#6b7075"), ("Spreizband", "#3b3f44"), ("Erdanker", "#3b3f44"),
          ("Firstkappe", "#30353a"), ("Kapselstutzen", "#30353a"), ("Endstopfen", "#30353a"),
          ("Sinterstopfen", "#111111"), ("Tropfring", "#222222"), ("Nordschild", "#4a5058"),
          ("Schildhalter", "#30353a"), ("Elektronikwanne", "#5b6168"), ("Wannendeckel", "#6b7178"),
          ("Haltedom", "#6b7178"), ("Radom", "#ecebe6"), ("LoRa_Stab", "#222222"), ("Sattel", "#30353a"),
          ("Schraube", "#b8b8b8"), ("", "#808080")]
SICHTBAR = ("Solarmodul", "Plattentraeger", "Stuetzbuegel", "Scharnierachse", "Spreizband", "Erdanker", "Firstkappe",
            "Kapselstutzen", "Endstopfen", "Sinterstopfen", "Tropfring", "Nordschild", "Schildhalter",
            "Elektronikwanne", "Wannendeckel", "Haltedom", "Radom", "LoRa_Stab", "Sattel", "Schraube", "Kabelverschraubung")


def farbe(n):
    return next(c for k, c in FARBEN if k in n)


def zellraster():
    """Zellraster auf dem Solarmodul (Plattenkoordinaten -> Welt)."""
    b, l, t, a = 340.0, 250.0, 3.2, 40.0
    c45 = np.sqrt(0.5)
    def w(X, Y, Z=t + 0.4):
        return [X, Y * c45 - Z * c45, Y * c45 + Z * c45 + H]
    linien = []
    for k in range(1, 6):
        X = -b / 2 + k * b / 6
        linien.append((w(X, -a), w(X, -a - l)))
    for k in range(1, 4):
        Y = -a - k * l / 4
        linien.append((w(-b / 2, Y), w(b / 2, Y)))
    return linien


def szene(netze, datei, pos, ziel, zoom=1.0, boden=True, size=(2000, 1400)):
    p = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    p.set_background("#f4f6f8", top="#dfe7ee")
    p.add_light(pv.Light(position=(1500, -2000, 2500), focal_point=(0, 0, 0), intensity=0.85))
    p.add_light(pv.Light(position=(-2000, 1500, 1200), focal_point=(0, 0, 0), intensity=0.35))
    p.add_light(pv.Light(light_type="headlight", intensity=0.25))
    for n, m in netze:
        if not any(k in n for k in SICHTBAR):
            continue
        p.add_mesh(m, color=farbe(n), smooth_shading=True, specular=0.35 if "Solarmodul" in n else 0.2,
                   specular_power=30, ambient=0.15, diffuse=0.85)
    for a, b in zellraster():
        p.add_mesh(pv.Line(a, b), color="#4d6390", line_width=2)
    if boden:
        p.add_mesh(pv.Plane(center=(0, 0, -0.5), direction=(0, 0, 1), i_size=40000, j_size=40000),
                   color="#c9d3c0", ambient=0.4, diffuse=0.6)
    c = np.array(ziel)
    p.camera_position = [tuple(c + np.array(pos)), tuple(c), (0, 0, 1)]
    p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    p.screenshot(os.path.join(OUT, datei))
    p.close()
    print(datei)


kn = [(n, m) for n, m in lade("klappknoten") if n != "LoRa_Antenne"]
fk = lade("funkkopf")
szene(kn + fk, "r_hero.png", (1150, -1500, 650), (0, 30, 200), zoom=1.05)
szene(kn + fk, "r_nord.png", (-1100, 1500, 750), (0, 40, 180), zoom=1.05)
szene(kn + fk, "r_giebel.png", (1900, -150, 260), (0, 40, 200), zoom=1.15)
zu = lade("klappknoten_zu")
szene(zu, "r_zu.png", (900, -1100, 1300), (0, -150, 60), zoom=1.1)
