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
S2 = np.sqrt(0.5)
P_S = np.array([0.0, -46 * S2, 610 * S2])      # Firstrohrmitte Sued (rahmenknoten.py, Abstandsscharnier)

FARBEN = [("Solarmodul", "#16264d"), ("Plattentraeger", "#d8d5ce"), ("Rahmen", "#b9c0c7"), ("Schutzgitter", "#8d949b"),
          ("Plattenhalter", "#30353a"), ("Scharnierachse", "#6b7075"), ("Spreizseil", "#3b3f44"), ("Seilschelle", "#30353a"),
          ("Erdanker", "#3b3f44"), ("Fusskappe", "#222222"), ("Distanzbock", "#30353a"), ("Firstkappe", "#4a5058"),
          ("LoRa_Antenne", "#222222"), ("GNSS", "#30353a"), ("Sinterstopfen", "#111111"), ("Regenhaube", "#5b6168"),
          ("Elektronikwanne", "#5b6168"), ("Wannendeckel", "#6b7178"), ("Haltedom", "#6b7178"), ("", "#808080")]
SICHTBAR = ("Solarmodul", "Plattentraeger", "Rahmen", "Schutzgitter", "Plattenhalter", "Scharnierachse", "Spreizseil",
            "Seilschelle", "Erdanker", "Fusskappe", "Distanzbock", "Firstkappe", "LoRa_Antenne", "GNSS", "Sinterstopfen",
            "Regenhaube", "Elektronikwanne", "Wannendeckel", "Haltedom")


def farbe(n):
    return next(c for k, c in FARBEN if k in n)


def zellraster(zu=False):
    """Zellraster auf dem Solarmodul 470 x 440 (a = 30), Plattenkoordinaten -> Welt (wie rahmenknoten.platte_lok)."""
    if zu:
        return []
    b, l, t, a = 470.0, 440.0, 3.2, 30.0
    def w(X, Y, Z=t + 0.3):
        y, z = Y - 12.0, Z - 3.0
        return list(np.array([X, y * S2 - z * S2, y * S2 + z * S2]) + P_S)
    linien = [(w(-b / 2 + k * b / 6, -a), w(-b / 2 + k * b / 6, -a - l)) for k in range(1, 6)]
    linien += [(w(-b / 2, -a - k * l / 6), w(b / 2, -a - k * l / 6)) for k in range(1, 6)]
    return linien


def szene(netze, datei, pos, ziel, zoom=1.0, boden=True, size=(2000, 1400), zu=False):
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
    for a, b in zellraster(zu):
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


if __name__ == "__main__":
    kn = lade("rahmenknoten")
    szene(kn, "r_hero.png", (1150, -1500, 650), (0, 0, 200), zoom=1.05)
    szene(kn, "r_nord.png", (-1100, 1500, 750), (0, 0, 180), zoom=1.05)
    szene(kn, "r_giebel.png", (1900, -150, 260), (0, 0, 200), zoom=1.15)
    zu = lade("rahmenknoten_zu")
    szene(zu, "r_zu.png", (900, -1100, 1300), (0, -200, 150), zoom=1.1, zu=True)
    # Stapel: 3 zugeklappte Knoten flach (Solarseite oben)
    st = [(n, m.rotate_x(-45, point=(0, 0, 0), inplace=False)) for n, m in zu]
    z0 = min(m.bounds[4] for _, m in st)
    st = [(n, m.translate((0, 0, -z0), inplace=False)) for n, m in st]
    d = max(m.bounds[5] for _, m in st) + 0.5
    stapel = [(n, m.translate((0, 0, k * d), inplace=False)) for k in range(3) for n, m in st]
    szene(stapel, "r_stapel.png", (1300, -1500, 900), (0, -150, 170), zoom=1.15, zu=True)
