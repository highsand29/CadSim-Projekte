"""Stapelbild: 3 zugeklappte Rahmen-Knoten flach gestapelt (Solarseite oben). Aufruf: python stapel.py
Ausgabe: ansichten_rahmen/09_stapel.png und 10_stapel_seite.png"""
import os
import numpy as np
import pyvista as pv
from ansichten_basis import lade, farbe

D = os.path.dirname(os.path.abspath(__file__))
zu = lade("rahmenknoten_zu")
netze = [(n, m.rotate_x(-45, point=(0, 0, 0), inplace=False)) for n, m in zu]
z0 = min(m.bounds[4] for _, m in netze)
dicke = max(m.bounds[5] for n, m in netze) - z0
netze = [(n, m.translate((0, 0, -z0), inplace=False)) for n, m in netze]
print(f"Paketdicke {dicke:.1f} mm")
for datei, pos, titel in (("09_stapel.png", (1300, -1500, 900), f"3 Knoten gestapelt, Paket {dicke:.0f} mm"),
                          ("10_stapel_seite.png", (2000, 0, 0), "Stapel von der Seite: nur Rohr auf Rohr")):
    p = pv.Plotter(off_screen=True, window_size=(1600, 1100))
    p.set_background("white", top="#dbe7f3")
    for k in range(3):
        for n, m in netze:
            p.add_mesh(m.translate((0, 0, k * (dicke + 0.5)), inplace=False), color=farbe(n), smooth_shading=True)
    ziel = (0, -150, 1.5 * dicke)
    p.camera_position = [tuple(np.array(ziel) + np.array(pos)), ziel, (0, 0, 1)]
    if "seite" in datei:
        p.camera.zoom(1.6)
    p.enable_anti_aliasing("ssaa")
    p.add_text(titel, position="upper_left", font_size=12, color="black")
    p.screenshot(os.path.join(D, "ansichten_rahmen", datei)); p.close()
