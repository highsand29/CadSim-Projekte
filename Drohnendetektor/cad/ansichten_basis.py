"""Gemeinsame Funktionen der 3D-Ansichten (aus ansichten.py) aus mehreren Winkeln (pyvista/VTK, Offscreen-Rendering mit verdeckten Flaechen).
Farben wie render.py. Aufruf: python ansichten.py (nach klappknoten.py und klappknoten.py --zu).
Ausgabe: ansichten/<name>.png je Ansicht und ansichten.png (Uebersicht)."""
import ast, os, re
import numpy as np
import cadquery as cq
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = os.path.dirname(os.path.abspath(__file__))
_src = ast.parse(open(os.path.join(D, "render.py")).read())
FARBE = next(ast.literal_eval(n.value) for n in _src.body if isinstance(n, ast.Assign) and n.targets[0].id == "FARBE")


def farbe(n):
    return next(c for k, c in FARBE if k in n)


def lade(name):
    namen = [re.split(r"\s+", l.strip())[1] for l in open(os.path.join(D, f"{name}_teile.txt"))]
    sol = cq.importers.importStep(os.path.join(D, f"{name}.step")).val().Solids()
    assert len(sol) == len(namen)
    netze = []
    for n, s in zip(namen, sol):
        v, t = s.tessellate(0.15, 0.15)
        P = np.array([[p.x, p.y, p.z] for p in v])
        f = np.hstack([np.full((len(t), 1), 3), np.array(t)]).ravel()
        netze.append((n, pv.PolyData(P, f).compute_normals(split_vertices=True, feature_angle=35)))
    return netze


