"""Fertigungsdaten für das Funktionsmuster des Klapp-Knotens (Stufe 1, BAUEN.md).

Nimmt die Geometrie aus klappknoten.py und ergänzt Teile, die in der Serie angeformt oder geschweißt sind,
als Druckteile für das Muster:
  - Scharnierlager (3x), die über die Plattenoberkante greifen (Serie: Augen an die Platte angeformt)
  - Bügelkopf (2x): Auge um die Achse + Hülse für das Bügelrohr (Serie: geschweißt)
  - Fußecke (2x): verbindet Bügelrohr und Traverse (Serie: geschweißt)
Die Rohre werden nur gesägt und gebohrt, die Achse gesägt und mit M4-Gewinde versehen.

Ausgabe in ../fertigung/:
  stl/*.stl               Druckteile in Druckorientierung (mm)
  step/*.step             dieselben Teile als STEP
  platte.dxf, nordschild.dxf   Zuschnitt
  massblaetter.pdf        Ansichten je Druckteil + bemaßte Zeichnungen für Rohre, Achse, Platte
  teile_fertigung.csv     Teileliste mit Stückzahl, Verfahren, Werkstoff
Aufruf: python fertigung.py   (CadQuery-Umgebung)
"""
import csv
import io
import math
import os
import runpy
import sys

import cadquery as cq
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from cadquery.occ_impl.exporters.svg import getSVG

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(D), "fertigung", "klappknoten")
for sub in ("stl", "step"):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
V = cq.Vector

# ---------------------------------------------------------------- Geometrie des Knotens laden
sys.argv = [os.path.join(D, "klappknoten.py")]
_export = cq.exporters.export
cq.exporters.export = lambda *a, **k: None          # klappknoten.step nicht neu schreiben
sys.path.insert(0, D)
K = runpy.run_path(os.path.join(D, "klappknoten.py"))
cq.exporters.export = _export
teile = K["teile"]
H, BETA, D_BU, S = K["H"], K["BETA"], K["D_BU"], K["S"]
L_PL, T_PL, L_BU, R_RO, X_BU = K["L_PL"], K["T_PL"], K["L_BU"], K["R_RO"], K["X_BU"]
R_AUGE, R_ACHSE, X_ACHSE = K["R_AUGE"], K["R_ACHSE"], K["X_ACHSE"]
kapseln = K["kapseln"]
zyl_x = K["zyl_x"]
ACHSE = V(0, 0, H)

SPIEL = 0.2          # Passung Druckteil auf Rohr/Platte (FDM/MJF, Annahme)
R_BOHR = R_ACHSE + 0.15
R_HUELSE = 13.0
L_HUELSE = 40.0
L_KOPF = 18.0       # Hülse am Bügelkopf kürzer: Schildhalter sitzt 35 mm unter der Achse
S_ROHR0 = 15.0       # Rohranfang (Anschlag in der Hülse), Abstand von der Achse
S_FUSS = 15.0        # Rohrende vor dem Knotenpunkt an der Fußecke

neu = {}


def platte_inv(shape):
    """Welt -> Plattenkoordinaten (Umkehrung von platte_lok)."""
    return shape.translate(-ACHSE).rotate(V(0, 0, 0), V(1, 0, 0), -45)


def platte_lok(shape):
    return shape.rotate(V(0, 0, 0), V(1, 0, 0), 45).translate(ACHSE)


# ---------------------------------------------------------------- Scharnierlager (Plattenkoordinaten)
LOCH_Y = -24.0
platte_box = cq.Solid.makeBox(L_PL + 2, L_PL, T_PL + 2 * SPIEL, V(-L_PL / 2 - 1, -L_PL, -T_PL - SPIEL))


def scharnierlager(x0, x1):
    auge = zyl_x(R_AUGE, x0, x1)
    lasche = cq.Solid.makeBox(x1 - x0, 36, 4.0, V(x0, -36, 0))
    unten = cq.Solid.makeBox(x1 - x0, 20, 3.0, V(x0, -20, -T_PL - 3.0))   # Gegenlasche unter der Platte
    t = auge.fuse(lasche).fuse(unten).cut(platte_box).cut(zyl_x(R_BOHR, x0 - 1, x1 + 1))
    xm = 0.5 * (x0 + x1)
    for dx in ((-10, 10) if x1 - x0 >= 40 else (0,)):
        t = t.cut(cq.Solid.makeCylinder(2.25, 20, V(xm + dx, LOCH_Y, -12), V(0, 0, 1)))
    return t.clean()


for nm, (x0, x1) in (("Scharnierlager_rechts", (L_PL / 2 - 40, L_PL / 2)),
                     ("Scharnierlager_mitte", (-20.0, 20.0)),
                     ("Scharnierlager_links", (-L_PL / 2, -L_PL / 2 + 40))):
    neu[nm] = ("platte", scharnierlager(x0, x1))

# ---------------------------------------------------------------- Bügelkopf und Fußecke (Weltkoordinaten)
fuss = [V(sx * X_BU, 0, H) + D_BU * L_BU for sx in (1, -1)]


def huelse(p0, d, s0, s1, voll_bis):
    """Hülse um ein Rohr D20 entlang d ab Punkt p0: außen R_HUELSE von s0..s1, innen ab voll_bis offen."""
    aus = cq.Solid.makeCylinder(R_HUELSE, s1 - s0, p0 + d * s0, d)
    inn = cq.Solid.makeCylinder(R_RO + SPIEL, s1 - voll_bis + 1, p0 + d * voll_bis, d)
    return aus, inn


for sx, nm in ((1, "rechts"), (-1, "links")):
    xa, xb = sorted((sx * (L_PL / 2 + 0.5), sx * X_ACHSE))
    auge = zyl_x(R_AUGE, xa, xb, 0, H)
    p0 = V(sx * X_BU, 0, H)
    aus, inn = huelse(p0, D_BU, 0, S_ROHR0 + L_KOPF, S_ROHR0)
    # Freiraum für die Firstkappe (D24 auf dem Achsende) und Querbohrung D4,5 für einen Stift durch Hülse und Rohr
    xk0, xk1 = sorted((sx * (X_ACHSE - 0.5), sx * (X_ACHSE + 60)))
    quer = cq.Solid.makeCylinder(2.25, 40, p0 + D_BU * (S_ROHR0 + L_KOPF / 2) + V(-20, 0, 0), V(1, 0, 0))
    kopf = (auge.fuse(aus).cut(inn).cut(zyl_x(R_BOHR, xa - 1, xb + 1, 0, H))
            .cut(zyl_x(12.5, xk0, xk1, 0, H)).cut(quer).clean())
    neu[f"Buegelkopf_{nm}"] = ("welt", kopf)
    pf = fuss[0] if sx > 0 else fuss[1]
    kern = cq.Solid.makeSphere(R_HUELSE, pf, angleDegrees1=-90, angleDegrees2=90)
    a1, i1 = huelse(pf, -D_BU, 0, S_FUSS + L_HUELSE, S_FUSS)
    dq = V(-sx, 0, 0)
    a2, i2 = huelse(pf, dq, 0, S_FUSS + L_HUELSE, S_FUSS)
    ecke = kern.fuse(a1).fuse(a2).cut(i1).cut(i2)
    ecke = ecke.cut(cq.Solid.makeBox(200, 200, 50, V(pf.x - 100, pf.y - 100, -50)))   # unten flach auf Boden
    neu[f"Fussecke_{nm}"] = ("welt", ecke.clean())

# ---------------------------------------------------------------- Teile aus dem Modell
for n in ("M1_Firstkappe", "M2_Firstkappe"):
    sx = 1 if n.startswith("M1") else -1
    x0 = sx * X_ACHSE
    k = teile[n].cut(cq.Solid.makeCylinder(2.15, 10, V(x0 - sx * 2, 0, H), V(sx, 0, 0)))  # M4-Schraube in die Achse
    neu[n] = ("welt", k)
for n in ("M1_Endstopfen", "M2_Endstopfen", "M3_Kapselstutzen", "M4_Kapselstutzen", "M3_Endstopfen", "M4_Endstopfen",
          "M5_Tropfring", "M6_Tropfring"):
    neu[n] = ("welt", teile[n])
for n in ("Elektronikwanne", "Wannendeckel"):
    neu[n] = ("platte", platte_inv(teile[n]))
for k in range(1, 5):
    neu[f"Haltedom_{k}"] = ("platte", platte_inv(teile[f"Haltedom_{k}"]))
for n in [n for n in teile if n.startswith("Schildhalter_")]:
    neu[n] = ("welt", teile[n])

# Rohreinsätze in eigenen Koordinaten (Achse x, Tasche nach +z)
kapseln.L_EIN = 34.0
ein_k, _ = kapseln.rohrkapsel(r_i=10.0, r_a=12.0, rohr=False)
kapseln.L_EIN = 30.0
ein_s, _ = kapseln.rohrkapsel(r_i=8.5, r_a=10.0, rohr=False)
kapseln.L_EIN = 44.0
ein_b, _ = kapseln.rohrkapsel(r_i=8.5, r_a=10.0, rohr=False)
neu_einsatz = {"Rohreinsatz_Firstkappe": (ein_k["Rohreinsatz"], 2), "Rohreinsatz_Stutzen": (ein_s["Rohreinsatz"], 2),
               "Rohreinsatz_Buegel": (ein_b["Rohreinsatz"], 2)}

# Befestigung Wanne: 4 Haltedome mit Durchgangsbohrung D4,5 (M4 durch Platte und Dom in den Deckel),
# Deckel mit 4 x D4,5 an den Domen und 4 x D3,4 an den Ecken (Deckel -> Eckdome der Wanne, Gewindeeinsatz M3)
wb, wl, wt, wa, ww = K["WANNE"]
y0w = -wa - wl
dom_xy = [(sx * (wb / 2 - 15), y0w + 15 + sy * (wl - 30)) for sx in (-1, 1) for sy in (0, 1)]
ecken = [(sx * (wb / 2 - 8), y0w + wl / 2 + sy * (wl / 2 - 8)) for sx in (-1, 1) for sy in (-1, 1)]
for k in range(1, 5):
    kind, t = neu[f"Haltedom_{k}"]
    x, y = dom_xy[k - 1]
    neu[f"Haltedom_{k}"] = (kind, t.cut(cq.Solid.makeCylinder(2.25, 200, V(x, y, -100), V(0, 0, 1))))
kind, deckel = neu["Wannendeckel"]
for x, y in dom_xy:
    deckel = deckel.cut(cq.Solid.makeCylinder(2.25, 200, V(x, y, -100), V(0, 0, 1)))
for x, y in ecken:
    deckel = deckel.cut(cq.Solid.makeCylinder(1.7, 200, V(x, y, -100), V(0, 0, 1)))
neu["Wannendeckel"] = (kind, deckel)
kind, wanne = neu["Elektronikwanne"]
bb = wanne.BoundingBox()
for x, y in ecken:
    dom = cq.Solid.makeBox(14, 14, bb.zmax - bb.zmin - ww, V(x - 7, y - 7, bb.zmin + ww))
    dom = dom.intersect(cq.Solid.makeBox(wb, wl, 200, V(-wb / 2, y0w, bb.zmin)))
    wanne = wanne.fuse(dom).cut(cq.Solid.makeCylinder(2.0, 12, V(x, y, bb.zmax - 12), V(0, 0, 1)))  # Einsatz M3
neu["Elektronikwanne"] = (kind, wanne.clean())

# ---------------------------------------------------------------- Kollisionsprüfung im Zusammenbau
def welt(kind, t):
    return platte_lok(t) if kind == "platte" else t


achse = zyl_x(R_ACHSE, -X_ACHSE, X_ACHSE, 0, H)
platte_w = platte_lok(cq.Solid.makeBox(L_PL, L_PL, T_PL, V(-L_PL / 2, -L_PL, -T_PL)))
rohre = []
for sx in (1, -1):
    p0 = V(sx * X_BU, 0, H)
    rohre.append(cq.Solid.makeCylinder(R_RO, L_BU - S_ROHR0 - S_FUSS, p0 + D_BU * S_ROHR0, D_BU))
rohre.append(zyl_x(R_RO, -X_BU + S_FUSS, X_BU - S_FUSS, fuss[0].y, fuss[0].z))
pruef = {"Achse": achse, "Platte": platte_w, **{f"Rohr_{i}": r for i, r in enumerate(rohre)}}
kollision = []
namen = list(neu)
for n in namen:
    tw = welt(*neu[n])
    for m, o in pruef.items():
        v = tw.intersect(o).Volume()
        if v > 1.0:
            kollision.append(f"{n} / {m}: {v:.1f} mm3")
for i, a in enumerate(namen):
    for b in namen[i + 1:]:
        v = welt(*neu[a]).intersect(welt(*neu[b])).Volume()
        if v > 1.0:
            kollision.append(f"{a} / {b}: {v:.1f} mm3")


# ---------------------------------------------------------------- Druckorientierung
def drehe_achse_z(t, d):
    """Dreht die Achse d auf +z und legt das Teil auf z = 0."""
    d = np.array(d, float) / np.linalg.norm(d)
    ax = np.cross(d, [0, 0, 1.0])
    if np.linalg.norm(ax) > 1e-9:
        ang = math.degrees(math.acos(np.clip(d[2], -1, 1)))
        t = t.rotate(V(0, 0, 0), V(*ax), ang)
    elif d[2] < 0:
        t = t.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    return t


def auf_boden(t):
    bb = t.BoundingBox()
    return t.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


druck = {}
for n, (kind, t) in neu.items():
    if n.startswith("Scharnierlager"):
        t = t.rotate(V(0, 0, 0), V(0, 1, 0), 90)          # Augenachse senkrecht, Laschen stehen
    elif n.startswith("Buegelkopf"):
        t = drehe_achse_z(t, (-D_BU.x, -D_BU.y, -D_BU.z))  # Hülse nach unten, Auge oben
        t = t.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    elif n.startswith("Fussecke"):
        pass                                             # flache Unterseite liegt bereits unten
    elif n in ("Wannendeckel",):
        t = t.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    elif n.startswith(("M1_", "M2_", "M3_Endstopfen", "M4_Endstopfen", "M5_", "M6_")):
        bbx = t.BoundingBox()
        t = drehe_achse_z(t, (1, 0, 0)) if bbx.xlen >= max(bbx.ylen, bbx.zlen) - 1e-6 else t
    druck[n] = auf_boden(t)
for n, (t, _) in neu_einsatz.items():
    druck[n] = auf_boden(t)

ANZ = {n: 1 for n in druck}
ANZ.update({n: c for n, (_, c) in neu_einsatz.items()})
WERKSTOFF = {"Scharnierlager": "ASA oder PA12 (MJF), 100 % Füllung um die Bohrung",
             "Buegelkopf": "PA12 (MJF) oder ASA, Wand >= 3 mm",
             "Fussecke": "PA12 (MJF) oder ASA",
             "Rohreinsatz": "ASA (Serie), Muster: PA12 / ASA",
             "Tropfring": "TPU 95A",
             "Elektronikwanne": "ASA, Muster PA12 (MJF), danach dicht lackieren",
             "Wannendeckel": "ASA",
             "Haltedom": "ASA", "Schildhalter": "ASA",
             "Firstkappe": "ASA", "Endstopfen": "ASA oder TPU", "Kapselstutzen": "ASA (an die Platte geklebt, 2K-Epoxid)"}


def werkstoff(n):
    for k, v in WERKSTOFF.items():
        if k in n:
            return v
    return "ASA"


for n, t in druck.items():
    cq.exporters.export(t, os.path.join(OUT, "stl", f"{n}.stl"), tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(t, os.path.join(OUT, "step", f"{n}.step"))

# ---------------------------------------------------------------- Maße für Zuschnitt und Bohren
s_b = {}
n_unten = V(0, -math.sin(math.radians(BETA)), -math.cos(math.radians(BETA)))
for sx, nm in ((1, "M5"), (-1, "M6")):
    oe = K["kippen"](n_unten, V(sx, 0, 0))
    s = (H - (K["Z_PORT"] - (10.0 + kapseln.UEBER) * oe.z)) / math.sin(math.radians(BETA))
    s_b[nm] = s - S_ROHR0                                  # ab Rohranfang
L_BUEGELROHR = L_BU - S_ROHR0 - S_FUSS
L_TRAVERSE = 2 * X_BU - 2 * S_FUSS
L_ACHSE = 2 * X_ACHSE
pa = V(0, -250 * S + 3 * S, H - 250 * S - 3 * S)
pb = V(0, 0, H) + D_BU * 250
L_SPREIZ = (pb - pa).Length

zuschnitt = [
    ("Bügelrohr", 2, f"Alu-Rundrohr 20 × 1,5 EN AW-6060 T66, Länge {L_BUEGELROHR:.0f} mm, "
     f"Querbohrung D4,5 bei {L_KOPF/2:.0f} mm vom oberen Ende (quer zur Achse, Stift zum Bügelkopf), "
     f"1 Bohrung D10,2 bei {s_b['M5']:.0f} mm vom oberen Ende (M5 rechts, M6 links gespiegelt), 40° aus der "
     "untersten Rohrlinie nach außen gedreht; Kanten entgraten"),
    ("Traverse", 1, f"Alu-Rundrohr 20 × 1,5, Länge {L_TRAVERSE:.0f} mm, 2 Bohrungen D6,5 senkrecht bei ±200 mm "
     "von der Mitte (Erdanker)"),
    ("Scharnierachse", 1, f"Edelstahl-Rundstab D8 h9, 1.4305, Länge {L_ACHSE:.0f} mm, beide Enden M4 × 12 Gewinde, "
     "Kabelbohrung entfällt im Muster (Kabel M1/M2 außen entlang der Achse im Schrumpfschlauch)"),
    ("Plattenträger", 1, f"Platte {L_PL:.0f} × {L_PL:.0f} × {T_PL:.0f} mm (Alu-Verbund 6 mm oder PP), "
     "6 Bohrungen D4,5 für die Scharnierlager, 2 Bohrungen D6,5 für die Erdanker, 4 Bohrungen D4,5 für die "
     "Haltedome, Durchbruch D12 für die Kabel (DXF)"),
    ("Nordschild", 1, "Hohlkammerplatte PP 3 mm, 480 × 165 mm, 4 Bohrungen D4,5 (DXF), optional"),
    ("Spreizband", 2, f"Gurtband 15 mm mit Klemmschnalle oder Stahlseil D2 mit Ösen, Abstand der Anlenkpunkte "
     f"{L_SPREIZ:.0f} mm (Muster; Serie: Klappband mit Raste, noch zu konstruieren)"),
]

# ---------------------------------------------------------------- DXF Platte und Nordschild
pl2 = cq.Workplane("XY").rect(L_PL, L_PL).extrude(T_PL)
locher = []
for xm in (L_PL / 2 - 20, 0.0, -L_PL / 2 + 20):
    locher += [(xm - 10, LOCH_Y + L_PL / 2, 4.5), (xm + 10, LOCH_Y + L_PL / 2, 4.5)]
locher += [(x, -330 + L_PL / 2, 6.5) for x in (-200, 200)]
locher += [(x, y + L_PL / 2, 4.5) for x, y in dom_xy]
locher += [(-30, y0w + wl - 20 + L_PL / 2, 12.0)]
for x, y, d in locher:
    pl2 = pl2.faces(">Z").workplane(origin=(0, 0, 0)).center(x, y).hole(d)
cq.exporters.export(pl2.section(T_PL / 2), os.path.join(OUT, "platte.dxf"))
ns = cq.Workplane("XY").rect(480, 165).extrude(3)
for x in (-1, 1):
    for y in (-1, 1):
        ns = ns.faces(">Z").workplane(origin=(0, 0, 0)).center(x * 225, y * 52).hole(4.5)
cq.exporters.export(ns.section(1.5), os.path.join(OUT, "nordschild.dxf"))

# ---------------------------------------------------------------- Teileliste
with open(os.path.join(OUT, "teile_fertigung.csv"), "w", newline="") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["Teil", "Anzahl", "Verfahren", "Werkstoff / Ausführung", "Abmessungen (Druckorientierung) mm", "Datei"])
    for n, t in druck.items():
        bb = t.BoundingBox()
        w.writerow([n, ANZ[n], "3D-Druck", werkstoff(n), f"{bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f}", f"stl/{n}.stl"])
    for n, k, txt in zuschnitt:
        w.writerow([n, k, "Zuschnitt/Bohren", txt, "", "platte.dxf" if n == "Plattenträger" else
                    ("nordschild.dxf" if n == "Nordschild" else "massblaetter.pdf")])


# ---------------------------------------------------------------- Maßblätter (PDF)
def svg_bild(t, richtung, ax, titel):
    svg = getSVG(t, {"width": 420, "height": 300, "marginLeft": 20, "marginTop": 20, "projectionDir": richtung,
                     "showAxes": False, "showHidden": True, "strokeWidth": 0.6})
    import re
    from matplotlib.path import Path as MPath
    import matplotlib.patches as mpatches
    # Pfade aus dem SVG ziehen (sichtbar schwarz, verdeckt grau) und mit matplotlib zeichnen
    gruppen = re.findall(r'<g[^>]*stroke="rgb\((\d+),(\d+),(\d+)\)"[^>]*>(.*?)</g>', svg, flags=re.S)
    trafo = re.search(r'transform="scale\(([-\d.e]+),\s*([-\d.e]+)\)\s*translate\(([-\d.e]+),\s*([-\d.e]+)\)"', svg)
    for r, g, b, inhalt in gruppen:
        farbe = (int(r) / 255, int(g) / 255, int(b) / 255)
        for d in re.findall(r'd="([^"]+)"', inhalt):
            zahlen = re.findall(r'([ML])\s*([-\d.e]+)\s*,?\s*([-\d.e]+)', d)
            xs, ys = [], []
            for cmd, x, y in zahlen:
                if cmd == "M" and xs:
                    ax.plot(xs, ys, color=farbe, lw=0.6 if farbe[0] == 0 else 0.4, ls="-" if farbe[0] == 0 else "--")
                    xs, ys = [], []
                xs.append(float(x)); ys.append(float(y))
            if xs:
                ax.plot(xs, ys, color=farbe, lw=0.6 if farbe[0] == 0 else 0.4, ls="-" if farbe[0] == 0 else "--")
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(titel, fontsize=8)


def blatt_teil(pdf, n, t):
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.suptitle(f"Maßblatt: {n}   (Funktionsmuster, Entwurf – keine Fertigungszeichnung mit Toleranzen)", fontsize=11)
    bb = t.BoundingBox()
    for i, (rd, tt) in enumerate((((0, 0, 1), "Draufsicht (Druckbett unten)"), ((0, -1, 0), "Vorderansicht"),
                                   ((1, 0, 0), "Seitenansicht"), ((-1.75, 1.1, 1.2), "Isometrie"))):
        ax = fig.add_subplot(2, 2, i + 1)
        try:
            svg_bild(t, rd, ax, tt)
        except Exception as e:  # noqa
            ax.text(0.5, 0.5, f"Ansicht nicht erzeugt: {e}", ha="center"); ax.axis("off")
    txt = (f"Hüllmaße in Druckorientierung: {bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f} mm   |   Anzahl: {ANZ[n]}   |   "
           f"Werkstoff: {werkstoff(n)}   |   Datei: stl/{n}.stl, step/{n}.step   |   Volumen {t.Volume()/1000:.1f} cm³")
    fig.text(0.02, 0.02, txt, fontsize=8)
    pdf.savefig(fig); plt.close(fig)


def blatt_rohre(pdf):
    fig, axs = plt.subplots(3, 1, figsize=(11.69, 8.27))
    fig.suptitle("Zuschnitt Rohre und Achse (Maße in mm)", fontsize=12)
    def rohr(ax, L, d, titel, bohr=()):
        ax.add_patch(plt.Rectangle((0, -d / 2), L, d, fill=False, lw=1.2))
        ax.annotate("", (0, -d), (L, -d), arrowprops=dict(arrowstyle="<->", lw=0.8))
        ax.text(L / 2, -d - 9, f"{L:.0f}", ha="center", fontsize=9)
        for x, txt in bohr:
            ax.add_patch(plt.Circle((x, 0), 5.1 if "10,2" in txt else (2.25 if "4,5" in txt else 3.25), fill=False, lw=1))
            ax.annotate("", (0, d), (x, d), arrowprops=dict(arrowstyle="<->", lw=0.6))
            ax.text(x / 2, d + 4, f"{x:.0f}", ha="center", fontsize=8)
            ax.text(x, -d / 2 - 2, txt, ha="center", va="top", fontsize=7)
        ax.set_xlim(-20, L + 20); ax.set_ylim(-d - 25, d + 25); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(titel, fontsize=9, loc="left")
    rohr(axs[0], L_BUEGELROHR, 20, f"Bügelrohr 20 × 1,5, 2 Stück (oberes Ende links). Bohrung D10,2 für die Rohrkapsel, "
         f"40° aus der untersten Rohrlinie nach außen", [(L_KOPF / 2, "D4,5 quer"), (s_b["M5"], "D10,2")])
    rohr(axs[1], L_TRAVERSE, 20, "Traverse 20 × 1,5, 1 Stück. Bohrungen D6,5 senkrecht durch (Erdanker)",
         [(L_TRAVERSE / 2 - 200, "D6,5"), (L_TRAVERSE / 2 + 200, "D6,5")])
    rohr(axs[2], L_ACHSE, 8, "Scharnierachse D8 h9, Edelstahl 1.4305, 1 Stück. Beide Enden Gewinde M4 × 12 (Firstkappen)")
    pdf.savefig(fig); plt.close(fig)


def blatt_platte(pdf):
    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    fig.suptitle("Plattenträger 500 × 500 × 6 (Draufsicht von oben, First oben). Maße in mm vom First / von der Mitte", fontsize=11)
    ax.add_patch(plt.Rectangle((-L_PL / 2, -L_PL), L_PL, L_PL, fill=False, lw=1.2))
    for x, y, d in locher:
        yy = y - L_PL / 2
        ax.add_patch(plt.Circle((x, yy), d / 2, fill=False, lw=1))
        ax.text(x + 6, yy + 4, f"D{d:g}\n({x:.0f} | {yy:.0f})", fontsize=7)
    mb, ml, mt_, ma = K["MODUL"]
    ax.add_patch(plt.Rectangle((-mb / 2, -ma - ml), mb, ml, fill=False, lw=0.8, ls="--", color="tab:blue"))
    ax.text(0, -ma - ml / 2, f"Solarmodul {mb:.0f} × {ml:.0f} (oben aufgeklebt)", ha="center", color="tab:blue", fontsize=9)
    ax.add_patch(plt.Rectangle((-wb / 2, y0w), wb, wl, fill=False, lw=0.8, ls=":", color="tab:red"))
    ax.text(0, y0w + 10, f"Elektronikwanne {wb:.0f} × {wl:.0f} (unten)", ha="center", color="tab:red", fontsize=9)
    ax.set_xlim(-280, 280); ax.set_ylim(-520, 20); ax.set_aspect("equal"); ax.grid(alpha=0.2)
    pdf.savefig(fig); plt.close(fig)


with PdfPages(os.path.join(OUT, "massblaetter.pdf")) as pdf:
    blatt_rohre(pdf)
    blatt_platte(pdf)
    for n, t in druck.items():
        blatt_teil(pdf, n, t)

print(f"{len(druck)} Druckteile, {sum(ANZ.values())} Stück; Zuschnitt {len(zuschnitt)} Positionen")
print(f"Bügelrohr {L_BUEGELROHR:.0f} mm, Bohrung M5/M6 bei {s_b['M5']:.0f}/{s_b['M6']:.0f} mm; Traverse {L_TRAVERSE:.0f} mm; "
      f"Achse {L_ACHSE:.0f} mm; Spreizband {L_SPREIZ:.0f} mm")
print("Kollisionen:", kollision if kollision else "keine")
for n, t in druck.items():
    bb = t.BoundingBox()
    print(f"  {n:26s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  {t.Volume()/1000:6.1f} cm3  x{ANZ[n]}")
