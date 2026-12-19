"""3D-Ansichten des Klapp-Knotens aus mehreren Winkeln (pyvista/VTK, Offscreen-Rendering mit verdeckten Flaechen).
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
OUT = os.path.join(D, "ansichten")
os.makedirs(OUT, exist_ok=True)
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


def bild(netze, datei, pos, titel, ziel=None, zoom=1.0, boden=True):
    p = pv.Plotter(off_screen=True, window_size=(1600, 1200))
    p.set_background("white", top="#dbe7f3")
    for n, m in netze:
        p.add_mesh(m, color=farbe(n), smooth_shading=True, specular=0.25, specular_power=20,
                   metallic=0.0, show_edges=False)
    if boden:
        p.add_mesh(pv.Plane(center=(0, 20, -1), direction=(0, 0, 1), i_size=1400, j_size=1400),
                   color="#a8c48a", opacity=0.55)
    c = ziel or (0, 20, 180)
    p.camera_position = [tuple(np.array(c) + np.array(pos)), c, (0, 0, 1)]
    p.camera.zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    p.add_text(titel, position="upper_left", font_size=12, color="black")
    p.screenshot(os.path.join(OUT, datei))
    p.close()


auf, zu = lade("klappknoten"), lade("klappknoten_zu")
A = []  # (datei, titel)
for datei, pos, titel, kw in [
    ("01_sued_ost.png", (900, -1300, 700), "Von Suedosten (Solarseite)", {}),
    ("02_sued_west.png", (-1000, -1200, 500), "Von Suedwesten", {}),
    ("03_nord_ost.png", (1000, 1300, 600), "Von Nordosten (Buegel, Regenblende)", {}),
    ("04_nord_west.png", (-1100, 1100, 450), "Von Nordwesten", {}),
    ("05_giebel_ost.png", (1600, 0, 150), "Von Osten (Giebelseite)", {}),
    ("06_sued_frontal.png", (0, -1700, 400), "Von Sueden, frontal", {}),
    ("07_oben.png", (1, 0, 1900), "Von oben", {"ziel": (0, 20, 0)}),
    ("08_unten_innen.png", (500, 350, -900), "Von unten in das Dreieck (Wanne, Kapseln)", {"boden": False}),
    ("09_detail_first.png", (260, -420, 120), "Detail First: Firstkappe M1, Antenne, Scharnier",
     {"ziel": (230, -20, 320), "zoom": 0.75}),
    ("10_detail_m5.png", (380, -160, -260), "Detail M5 im Buegelrohr mit Tropfring (von unten)",
     {"ziel": (300, 250, 130), "zoom": 1.0, "boden": False}),
]:
    bild(auf, datei, pos, titel, **kw); A.append((datei, titel))
for datei, pos, titel in [("11_zu_oben.png", (900, -900, 1000), "Zugeklappt (Transport), Solarseite"),
                          ("12_zu_unten.png", (-900, -300, -800), "Zugeklappt, Unterseite")]:
    bild(zu, datei, pos, titel, ziel=(0, -180, 170), boden=False); A.append((datei, titel))

fig, axs = plt.subplots(3, 4, figsize=(24, 13.5))
for ax, (datei, titel) in zip(axs.ravel(), A):
    ax.imshow(plt.imread(os.path.join(OUT, datei))); ax.axis("off")
fig.suptitle("Klapp-Knoten Drohnendetektor: 3D-Ansichten (Stand 19.12.2026)", fontsize=16)
fig.tight_layout(); fig.savefig(os.path.join(D, "ansichten.png"), dpi=90)
print("ok")
