"""Mittelflaechen eines pyramidenfoermigen Sensorkopfs fuer die Schalenrechnung, mm.
Grundflaeche Quadrat 280 x 280 mm (~ gleiche Flaeche wie Scheibe D 320), Spitze in der Mitte.
4 Dreiecksflaechen (Solarlaminat), Bodenplatte (PA6-GF30) mit Loch r 60, Nabenkragen r 60, 30 mm nach unten.
P35: Neigung 35 Grad (Hoehe 98 mm), P50: Neigung 50 Grad (Hoehe 167 mm). Geschlossener Kasten."""
import cadquery as cq
import numpy as np

B = 140.0

def export(fs, name):
    cq.exporters.export(cq.Compound.makeCompound(fs), name)

for v, w in [("p35", 35), ("p50", 50)]:
    H = B * np.tan(np.radians(w))
    c = [cq.Vector(B, B, 0), cq.Vector(-B, B, 0), cq.Vector(-B, -B, 0), cq.Vector(B, -B, 0)]
    top = cq.Vector(0, 0, H)
    faces = [cq.Face.makeFromWires(cq.Wire.makePolygon([c[k], c[(k + 1) % 4], top], close=True)) for k in range(4)]
    export(faces, f"{v}_flaechen.step")
    sq = cq.Wire.makePolygon(c, close=True)
    hole = cq.Wire.makeCircle(60, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
    export([cq.Face.makeFromWires(sq, [hole])], f"{v}_boden.step")
    cyl = cq.Solid.makeCylinder(60, 30, cq.Vector(0, 0, -30))
    export([f for f in cq.Workplane().add(cyl).faces("not %PLANE").vals()], f"{v}_nabe.step")
    print(v, "H =", round(H, 1))

# Variante mit Rippen (p35r/p50r): 4 senkrechte Rippen in den Diagonalebenen unter den Pyramidenkanten,
# von der Nabe (r 60, ab z -30) bis zur Ecke, oben an der Kante, unten an der Bodenplatte.
for v, w in [("p35r", 35), ("p50r", 50)]:
    H = B * np.tan(np.radians(w)); R = B * np.sqrt(2)
    fs = []
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2
        d = cq.Vector(np.cos(a), np.sin(a), 0)
        ze = H * (1 - 60 / R)
        p = [d * 60 + cq.Vector(0, 0, -30), d * R, d * 60 + cq.Vector(0, 0, ze)]
        fs.append(cq.Face.makeFromWires(cq.Wire.makePolygon(p, close=True)))
    export(fs, f"{v}_rippen.step")
    print(v, "Rippen ok")
