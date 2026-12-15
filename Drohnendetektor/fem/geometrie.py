"""Mittelflaechen des Sensorkopfs (Scheibe) fuer die Schalenrechnung, mm.
V1: ebene Ringscheibe r 40..160 (Solarlaminat), innen eingespannt (Mastklemme).
V2: wie V1 + Randschuerze (Zylinder r 160, 30 mm nach unten), 8 radiale Rippen (25 mm hoch) und Nabenkragen
    (Zylinder r 40, 30 mm), alles PA6-GF30 3 mm; eingespannt am Nabenkragen.
V3: wie V2 mit Nabe r 60 und Rippen 35 mm.
V4: Nabe r 60, Rippen 50 mm; in v4.yaml Nabe 5 mm und Rippen 4 mm dick."""
import sys
import cadquery as cq
import numpy as np

def ring(ri, ro):
    return cq.Workplane("XY").add(cq.Face.makeFromWires(cq.Wire.makeCircle(ro, cq.Vector(0,0,0), cq.Vector(0,0,1)),
                                                     [cq.Wire.makeCircle(ri, cq.Vector(0,0,0), cq.Vector(0,0,1))]))

def zyl(r, h):
    return cq.Workplane("XY").add(cq.Workplane("XY").add(cq.Solid.makeCylinder(r, h, cq.Vector(0, 0, -h))).faces("not %PLANE").vals())

def rippen(ri, ro, h, n=8):
    fs = []
    for k in range(n):
        a = 2 * np.pi * k / n + np.pi / n   # zwischen den Mikrofonen (Mics bei 0/90/180/270 Grad)
        d = cq.Vector(np.cos(a), np.sin(a), 0)
        p = [d * ri, d * ro, d * ro + cq.Vector(0, 0, -h), d * ri + cq.Vector(0, 0, -h)]
        fs.append(cq.Face.makeFromWires(cq.Wire.makePolygon(p, close=True)))
    return cq.Workplane("XY").add(fs)

def export(wp, name):
    cq.exporters.export(cq.Compound.makeCompound(wp.vals()), name)

for v, ri, hr in [("v1", 40, 0), ("v2", 40, 25), ("v3", 60, 35), ("v4", 60, 50)]:
    export(ring(ri, 160), f"{v}_platte.step")
    export(zyl(ri, 30), f"{v}_nabe.step")   # Klemmkragen fuer den Mast (alle Varianten)
    if hr:
        export(zyl(160, 30), f"{v}_schuerze.step")
        export(rippen(ri, 160, hr), f"{v}_rippen.step")
print("ok")
