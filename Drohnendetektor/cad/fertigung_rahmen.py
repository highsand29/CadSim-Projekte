"""Fertigungsdaten für das Funktionsmuster des Rahmen-Knotens (Stufe 1, BAUEN.md), Stand 21.12.2026.

Nimmt die Geometrie aus rahmenknoten.py (Standard: 3 Zellen) und macht daraus Fertigungsteile:
  - Rahmen (2 x baugleich): Biege-Schweißteil vom Metallbauer, Aluminium. Biegezeichnung mit allen Bohrungen.
    Die Scharnierlaschen sind in der Serie und im Muster aus Aluminium 8 mm (EN AW-6082), nicht aus Stahl:
    Stahl lässt sich nicht an das Aluminiumrohr schweißen.
  - Laschen und Firstkappe als Laserzuschnitt (DXF), Platte mit Bohrbild (DXF).
  - Druckteile: Rohreinsätze der Kapseln, Elektronikwanne mit Deckel, Haltedome, Akkuhalter, Plattenclips,
    Distanzböcke, Seilschellen, Fußkappen, Antennensattel.
Im CAD-Modell nur angedeutete Befestigungen werden hier für das Muster ausgeführt (Plattenclips statt Klemmstück,
Kabelbinderschlitze, Bolzen für die Seilösen, Fußkappen mit Zapfen, Antennensattel zum Aufclipsen).

Ausgabe in ../fertigung/:  stl/, step/, rahmen_laschen.dxf, firstkappe.dxf, platte.dxf, massblaetter.pdf,
teile_fertigung.csv.   Aufruf: python fertigung_rahmen.py   (CadQuery-Umgebung)
"""
import csv
import math
import os
import re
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
OUT = os.path.join(os.path.dirname(D), "fertigung")
for sub in ("stl", "step"):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
V = cq.Vector
EX, EY, EZ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ---------------------------------------------------------------- Modell laden (ohne Export)
sys.argv = [os.path.join(D, "rahmenknoten.py"), "--akku3"]
_export = cq.exporters.export
cq.exporters.export = lambda *a, **k: None
sys.path.insert(0, D)
_tl = os.path.join(D, "rahmenknoten_teile.txt")
_alt = open(_tl).read()            # Teileliste des Modells (6 Zellen) nicht überschreiben
K = runpy.run_path(os.path.join(D, "rahmenknoten.py"))
open(_tl, "w").write(_alt)
cq.exporters.export = _export
teile = K["teile"]
S, P_S, X_L, R_B, R_RO, W_RO, L_F = K["S"], K["P_S"], K["X_L"], K["R_B"], K["R_RO"], K["W_RO"], K["L_F"]
S_Q, S_PL0, Z_PLO, T_PL, L_PL = K["S_Q"], K["S_PL0"], K["Z_PLO"], K["T_PL"], K["L_PL"]
A_ACH, R_ACH, H_A, X_LASCHE = K["A_ACH"], K["R_ACH"], K["H_A"], K["X_LASCHE"]
KAPSELN, PHI_KAP, Z_ANK, T_FK = K["KAPSELN"], K["PHI_KAP"], K["Z_ANK"], K["T_FK"]
zyl_x, aussen, lok, platte_lok = K["zyl_x"], K["aussen"], K["lok"], K["platte_lok"]
wb, wl, wt, wa, ww = K["WANNE"]
y0w = -wa - wl
SPIEL = 0.2


def lok_inv(t):
    return t.translate(-P_S).rotate(V(0, 0, 0), EX, -45)


def platte_inv(t):
    return lok_inv(t).translate(V(0, S_PL0, -Z_PLO))


def auf_boden(t):
    bb = t.BoundingBox()
    return t.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


neu = {}      # name -> (welt-Form zur Kollisionsprüfung, Druckform)
ersetzt = set()

# ---------------------------------------------------------------- Plattenclips (ersetzen die Klemmstücke)
# Ring um den Schenkel (aufschnappen, Öffnung nach außen), Lasche unter der Platte, M4 durch Platte und Lasche
Y_CLIP = (-170.0, -380.0)        # rahmen-lokal, zwischen den Querdrähten des Gitters
clip_loecher = []
for sx in (1, -1):
    for k, yc in enumerate(Y_CLIP):
        zl = K["zyl"]
        ring = zl(12.4, V(sx * X_L, yc + 8, 0), V(sx * X_L, yc - 8, 0)).cut(
            zl(R_RO + SPIEL, V(sx * X_L, yc + 9, 0), V(sx * X_L, yc - 9, 0)))
        ring = ring.cut(cq.Solid.makeBox(30, 20, 16, V(sx * X_L + (6 if sx > 0 else -36), yc - 10, -8)))  # Öffnung außen
        x0, x1 = sorted((sx * 227.0, sx * 258.0))
        tab = cq.Solid.makeBox(x1 - x0, 16, 4, V(x0, yc - 8, Z_PLO - T_PL - 4))
        clip = ring.fuse(tab).cut(zl(R_RO + SPIEL, V(sx * X_L, yc + 20, 0), V(sx * X_L, yc - 20, 0)))
        xl = sx * 240.0
        clip = clip.cut(cq.Solid.makeCylinder(2.25, 30, V(xl, yc, -20), EZ))
        clip_loecher.append((xl, yc + S_PL0))
        nm = f"Plattenclip_{'r' if sx > 0 else 'l'}{k + 1}"
        neu[nm] = (lok(clip.clean()), clip.clean().rotate(V(0, 0, 0), EX, 180))
for n in [n for n in teile if n.startswith("Plattenhalter_")]:
    ersetzt.add(n)

# ---------------------------------------------------------------- Distanzböcke mit Kabelbinderschlitz
for xd, tag in ((80.0, "r"), (-80.0, "l")):
    bock = cq.Solid.makeBox(20, 20, A_ACH - 0.2 - 5, V(xd - 10, -S_Q - 10, -A_ACH + 0.2)).cut(aussen)
    bock = bock.cut(cq.Solid.makeBox(5, 30, 2.2, V(xd - 2.5, -S_Q - 15, -15.0)))
    neu[f"Distanzbock_{tag}"] = (lok(bock), bock.rotate(V(0, 0, 0), EX, 180))
    ersetzt.update({f"Distanzbock_S{tag}", f"Distanzbock_N{tag}"})

# ---------------------------------------------------------------- Seilschellen mit Bolzenloch (M4 quer) für die Seilöse
for xs, tag in ((150.0, "r"), (-150.0, "l")):
    sch = teile[f"Seilschelle_S{tag}"]
    bb = sch.BoundingBox()
    zc = bb.zmin + 3.0
    sch = sch.cut(cq.Solid.makeCylinder(2.2, 30, V(xs - 15, (bb.ymin + bb.ymax) / 2, zc), EX))
    sch = sch.cut(cq.Solid.makeBox(4, 30, 2.2, V(xs - 2, bb.ymin - 5, bb.zmax - 2.2 + 0.01)))  # Kabelbinder (über dem Rohr nicht, nur Klemmrand)
    neu[f"Seilschelle_{tag}"] = (sch, sch)
    ersetzt.update({f"Seilschelle_S{tag}", f"Seilschelle_N{tag}"})

# ---------------------------------------------------------------- Fußkappen mit Zapfen ins Rohr
U_S = K["U_S"]
for sx, tag in ((1, "r"), (-1, "l")):
    kappe = teile[f"Fusskappe_S{tag}"]
    c = kappe.Center()
    p0 = V(c.x, c.y, T_FK)
    p0 = lok(cq.Vertex.makeVertex(sx * X_L, -(L_F - T_FK / S) , 0)).Center()
    zapfen = cq.Solid.makeCylinder(R_RO - W_RO - SPIEL, 25, p0, -U_S).cut(
        cq.Solid.makeBox(200, 200, 200, V(p0.x - 100, p0.y - 100, -200 + T_FK)))
    # Zapfen endet unter der senkrechten Ankerbohrung (sie schneidet das 45°-Rohr zwischen z = 11 und 39 mm)
    zapfen = zapfen.cut(cq.Solid.makeBox(200, 200, 200, V(p0.x - 100, p0.y - 100, 9.0)))
    fk = kappe.fuse(zapfen).clean()
    neu[f"Fusskappe_{tag}"] = (fk, fk)
    ersetzt.update({f"Fusskappe_S{tag}", f"Fusskappe_N{tag}"})

# ---------------------------------------------------------------- Antennensattel (Steg der Firstkappe, aufclipsen)
z_rt = P_S.z + R_RO
steg = cq.Solid.makeBox(30, 16, z_rt - (H_A - R_ACH - 4), V(-15, -8, H_A - R_ACH - 4))
steg = steg.cut(zyl_x(R_ACH + 0.1, -16, 16, 0, H_A)).cut(cq.Solid.makeBox(32, 8.8, 20, V(-16, -4.4, H_A - R_ACH - 10)))
for xn in (-10.0, 10.0):
    steg = steg.cut(cq.Solid.makeCylinder(1.6, 10, V(xn, 0, z_rt - 8), EZ))      # Gewindeeinsatz/Blechschraube 3,5
steg = steg.cut(cq.Solid.makeCylinder(3.5, 12, V(0, 0, z_rt - 10), EZ))           # SMA-Buchse / Kabel
neu["Antennensattel"] = (steg, steg.rotate(V(0, 0, 0), EX, 180))

# ---------------------------------------------------------------- Teile direkt aus dem Modell
kapseln = K["kapseln"]
kapseln.L_EIN = 44.0
ein, _ = kapseln.rohrkapsel(r_i=R_RO - W_RO, r_a=R_RO, rohr=False, tropfring=False)
neu["Rohreinsatz"] = (None, ein["Rohreinsatz"])
for n in ("Elektronikwanne", "Wannendeckel", "Akkuhalter") + tuple(f"Haltedom_{k}" for k in range(1, 5)):
    neu[n] = (teile[n], platte_inv(teile[n]))

# Wannenbefestigung wie fertigung.py: Dome mit D4,5 (M4 durch Platte und Dom in den Deckel), Deckel D4,5 und D3,4,
# Eckdome der Wanne mit Gewindeeinsatz M3
dom_xy = [(sx * (wb / 2 - 15), y0w + 15 + sy * (wl - 30)) for sx in (-1, 1) for sy in (0, 1)]
ecken = [(sx * (wb / 2 - 8), y0w + wl / 2 + sy * (wl / 2 - 8)) for sx in (-1, 1) for sy in (-1, 1)]
for k in range(1, 5):
    w_, t = neu[f"Haltedom_{k}"]
    x, y = dom_xy[k - 1]
    neu[f"Haltedom_{k}"] = (w_, t.cut(cq.Solid.makeCylinder(2.25, 200, V(x, y, -100), EZ)))
w_, deckel = neu["Wannendeckel"]
for x, y in dom_xy:
    deckel = deckel.cut(cq.Solid.makeCylinder(2.25, 200, V(x, y, -100), EZ))
for x, y in ecken:
    deckel = deckel.cut(cq.Solid.makeCylinder(1.7, 200, V(x, y, -100), EZ))
neu["Wannendeckel"] = (w_, deckel)
w_, wanne = neu["Elektronikwanne"]
bb = wanne.BoundingBox()
for x, y in ecken:
    dom = cq.Solid.makeBox(14, 14, bb.zmax - bb.zmin - ww, V(x - 7, y - 7, bb.zmin + ww))
    dom = dom.intersect(cq.Solid.makeBox(wb, wl, 200, V(-wb / 2, y0w, bb.zmin)))
    wanne = wanne.fuse(dom).cut(cq.Solid.makeCylinder(2.0, 12, V(x, y, bb.zmax - 12), EZ))
# Kabeldurchführung D12 im Deckel unter dem Plattendurchbruch (Kabel von den Kapseln und der Antenne)
KABEL_XY = (0.0, y0w + wl - 20)
w2, deckel = neu["Wannendeckel"]
neu["Wannendeckel"] = (w2, deckel.cut(cq.Solid.makeCylinder(6.0, 200, V(KABEL_XY[0], KABEL_XY[1], -100), EZ)))
neu["Elektronikwanne"] = (w_, wanne.clean())

# ---------------------------------------------------------------- Kollisionsprüfung im Zusammenbau
pruef = {n: t for n, t in teile.items() if n not in ersetzt and not n.startswith("Firstkappe")}
kollision = []
for n, (tw, _) in neu.items():
    if tw is None or n in ("Elektronikwanne", "Wannendeckel", "Akkuhalter") or n.startswith("Haltedom"):
        continue
    for m, o in pruef.items():
        bb1, bb2 = tw.BoundingBox(), o.BoundingBox()
        if bb1.xmax < bb2.xmin or bb2.xmax < bb1.xmin or bb1.ymax < bb2.ymin or bb2.ymax < bb1.ymin \
                or bb1.zmax < bb2.zmin or bb2.zmax < bb1.zmin:
            continue
        v = tw.intersect(o).Volume()
        if v > 0.5:
            kollision.append(f"{n} / {m}: {v:.1f} mm3")

# ---------------------------------------------------------------- Druckteile exportieren
ANZ = {"Rohreinsatz": 6, "Distanzbock_r": 2, "Distanzbock_l": 2, "Seilschelle_r": 2, "Seilschelle_l": 2,
       "Fusskappe_r": 2, "Fusskappe_l": 2}
WERKSTOFF = {"Plattenclip": "PA12 (MJF) oder PETG/ASA, zäh (Schnappring)",
             "Distanzbock": "ASA oder PA12; mit Kabelbinder an die Querstrebe",
             "Seilschelle": "PA12 (MJF) oder ASA, 100 % Füllung; Kabelbinder um Rohr, Bolzen M4 × 25 für die Seilöse",
             "Fusskappe": "TPU 95A",
             "Antennensattel": "ASA; klipst auf die Achse, Firstkappe mit 2 Blechschrauben 3,5",
             "Rohreinsatz": "ASA oder PA12 (MJF); O-Ringe, Membran, Mikrofon, Verguss nach KAPSELN.md",
             "Elektronikwanne": "PA12 (MJF), Bauraum 345 × 225 mm nötig; danach dicht lackieren",
             "Wannendeckel": "ASA oder PA12", "Akkuhalter": "ASA (3 Zellen 26650; für 6 Zellen zweimal drucken)",
             "Haltedom": "ASA"}


def werkstoff(n):
    for k, v in WERKSTOFF.items():
        if k in n:
            return v
    return "ASA"


druck = {n: auf_boden(t) for n, (_, t) in neu.items()}
for n, t in druck.items():
    ANZ.setdefault(n, 1)
    cq.exporters.export(t, os.path.join(OUT, "stl", f"{n}.stl"), tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(t, os.path.join(OUT, "step", f"{n}.step"))

# ---------------------------------------------------------------- Rahmenmaße (Biegezeichnung)
L_FIRST = 2 * (X_L - R_B)                       # gerades Firstrohr zwischen den Bögen
L_SCH = L_F - R_B                                # gerader Schenkel ab Bogenende bis Rohrachse am Boden
s_fuss = L_F - T_FK / S                          # Rohrachse an der Schnittebene der Füße
s_ank = L_F - Z_ANK / S
L_QUER = 2 * X_L - 2 * R_RO                     # Querstrebe zwischen den Schenkeln (Sattelschnitt)
L_GESTRECKT = L_FIRST + 2 * (math.pi / 2 * R_B) + 2 * (s_fuss - R_B)
kap_s = {nm: s for nm, sx, s in KAPSELN}

# Spreizseil: Abstand der Bolzen Süd/Nord
bs = neu["Seilschelle_r"][0].BoundingBox()
L_SEIL = 2 * abs((bs.ymin + bs.ymax) / 2)

# ---------------------------------------------------------------- DXF: Lasche, Firstkappe, Platte
las = (cq.Workplane("XY").center(0, -A_ACH / 2).rect(16, A_ACH).extrude(8)
       .union(cq.Workplane("XY").center(0, -A_ACH).circle(R_ACH + 5).extrude(8))
       .cut(cq.Workplane("XY").circle(R_RO).extrude(8))
       .cut(cq.Workplane("XY").center(0, -A_ACH).circle(R_ACH + 0.1).extrude(8)))
cq.exporters.export(las.section(4), os.path.join(OUT, "rahmen_laschen.dxf"))
B_KAPPE = 2 * abs(P_S.y) + 24
fk = cq.Workplane("XY").rect(430, B_KAPPE).extrude(1.5)
FK_LOCH = [(0, 0, 6.5, "SMA-Buchse Antenne"), (-112.5, 0, 5.0, "GNSS-Kabel (Option)"),
           (-10, 0, 3.6, "Blechschraube"), (10, 0, 3.6, "Blechschraube")]
for x, y, d, _ in FK_LOCH:
    fk = fk.faces(">Z").workplane(origin=(0, 0, 0)).center(x, y).hole(d)
cq.exporters.export(fk.section(0.75), os.path.join(OUT, "firstkappe.dxf"))

locher = [(x, y, 4.5, "Plattenclip M4") for x, y in clip_loecher]
locher += [(x, y, 4.5, "Haltedom M4") for x, y in dom_xy]
locher += [(KABEL_XY[0], KABEL_XY[1], 12.0, "Kabel")]
locher += [(x, -42.0, 4.0, "Blindniet Regenhaube") for x in (-150.0, 0.0, 150.0)]
pl2 = cq.Workplane("XY").rect(L_PL, L_PL).extrude(T_PL)
for x, y, d, _ in locher:
    pl2 = pl2.faces(">Z").workplane(origin=(0, 0, 0)).center(x, y + L_PL / 2).hole(d)
pl_bb = platte_inv(teile["Plattentraeger"])
cq.exporters.export(cq.Workplane().add(pl_bb).section(-T_PL / 2) if False else pl2.section(T_PL / 2),
                    os.path.join(OUT, "platte.dxf"))

zuschnitt = [
    ("Rahmen", 2, f"Biege-Schweißteil Aluminium (baugleich Süd/Nord): Rohr 20 × 1,5 EN AW-6060 T66, U-Bügel "
     f"(Firstrohr {L_FIRST:.0f} mm gerade, 2 Bögen 90° R {R_B:.0f}, Schenkel), Füße waagerecht geschnitten (45° zur "
     f"Rohrachse), Querstrebe Rohr 20 × 1,5 ca. {L_QUER:.0f} mm mit Sattelschnitt eingeschweißt, 2 Laschen Al 8 mm "
     f"(EN AW-6082) angeschweißt; 3 Kapselbohrungen D10,2, 2 Ankerbohrungen D6,5, 1 Kabelbohrung D8 – Maße Blatt 1"),
    ("Lasche", 4, "Aluminium 8 mm EN AW-6082 T6, Laserzuschnitt nach rahmen_laschen.dxf (2 je Rahmen)"),
    ("Scharnierachse", 1, "Edelstahl-Rundstab D10 h9, 1.4305, Länge 430 mm, beide Enden Gewinde M5 × 12 axial "
     "(Scheibe D20 + Schraube M5 × 10 als Sicherung)"),
    ("Plattenträger", 1, f"Platte {L_PL:.0f} × {L_PL:.0f} × {T_PL:.0f} mm (Alu-Verbund 6 mm oder PP), Ecken am First "
     f"R {R_B - R_RO - 2:.0f} ausgerundet, Bohrungen nach platte.dxf"),
    ("Firstkappe", 1, f"Alu-Blech 1,5 mm, {430} × {B_KAPPE:.0f} mm, 4 Bohrungen nach firstkappe.dxf"),
    ("Regenhaube", 1, f"Alu-Blech 1,5 mm, Z-Kantteil {wb + 30:.0f} mm lang: Flansch 15 mm (an die Plattenunterseite, "
     "3 Blindniete), Steg 73 mm, unterer Schenkel 12,5 mm zur Wanne hin"),
    ("Schutzgitter", 1, "Edelstahl-Schweißgitter Masche 50 × 50 mm, Draht 2 mm, Zuschnitt ca. 520 × 520 mm, an den "
     "Rahmen anschweißen (Serie) bzw. mit Edelstahl-Bindedraht anbinden (Muster). Entfällt im Muster mit "
     "gerahmtem Standardmodul"),
    ("Spreizseil", 2, f"Edelstahlseil D4 mit 2 Pressösen, Abstand der Ösenmitten {L_SEIL:.0f} mm (Seillänge auf "
     "Maß beim Aufstellen prüfen); eine Öse über einen Schnellverschluss/Karabiner zum Aushängen"),
]

with open(os.path.join(OUT, "teile_fertigung.csv"), "w", newline="") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["Teil", "Anzahl", "Verfahren", "Werkstoff / Ausführung", "Abmessungen (Druckorientierung) mm", "Datei"])
    for n, t in druck.items():
        bb = t.BoundingBox()
        w.writerow([n, ANZ[n], "3D-Druck", werkstoff(n), f"{bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f}", f"stl/{n}.stl"])
    datei = {"Lasche": "rahmen_laschen.dxf", "Plattenträger": "platte.dxf", "Firstkappe": "firstkappe.dxf"}
    for n, k, txt in zuschnitt:
        w.writerow([n, k, "Metallbau/Zuschnitt", txt, "", datei.get(n, "massblaetter.pdf")])


# ---------------------------------------------------------------- Maßblätter
def svg_bild(t, richtung, ax, titel):
    svg = getSVG(t, {"width": 420, "height": 300, "marginLeft": 20, "marginTop": 20, "projectionDir": richtung,
                     "showAxes": False, "showHidden": True, "strokeWidth": 0.6})
    gruppen = re.findall(r'<g[^>]*stroke="rgb\((\d+),(\d+),(\d+)\)"[^>]*>(.*?)</g>', svg, flags=re.S)
    for r, g, b, inhalt in gruppen:
        farbe = (int(r) / 255, int(g) / 255, int(b) / 255)
        for d in re.findall(r'd="([^"]+)"', inhalt):
            xs, ys = [], []
            for cmd, x, y in re.findall(r'([ML])\s*([-\d.e]+)\s*,?\s*([-\d.e]+)', d):
                if cmd == "M" and xs:
                    ax.plot(xs, ys, color=farbe, lw=0.6 if farbe[0] == 0 else 0.4, ls="-" if farbe[0] == 0 else "--")
                    xs, ys = [], []
                xs.append(float(x)); ys.append(float(y))
            if xs:
                ax.plot(xs, ys, color=farbe, lw=0.6 if farbe[0] == 0 else 0.4, ls="-" if farbe[0] == 0 else "--")
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(titel, fontsize=8)


def blatt_teil(pdf, n, t):
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.suptitle(f"Maßblatt: {n}   (Funktionsmuster Rahmen-Knoten, Entwurf – keine Fertigungszeichnung mit Toleranzen)",
                 fontsize=11)
    bb = t.BoundingBox()
    for i, (rd, tt) in enumerate((((0, 0, 1), "Draufsicht (Druckbett unten)"), ((0, -1, 0), "Vorderansicht"),
                                   ((1, 0, 0), "Seitenansicht"), ((-1.75, 1.1, 1.2), "Isometrie"))):
        ax = fig.add_subplot(2, 2, i + 1)
        try:
            svg_bild(t, rd, ax, tt)
        except Exception as e:  # noqa
            ax.text(0.5, 0.5, f"Ansicht nicht erzeugt: {e}", ha="center"); ax.axis("off")
    fig.text(0.02, 0.02, f"Hüllmaße in Druckorientierung: {bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f} mm   |   "
             f"Anzahl: {ANZ[n]}   |   {werkstoff(n)}   |   stl/{n}.stl   |   {t.Volume() / 1000:.1f} cm³", fontsize=8)
    pdf.savefig(fig); plt.close(fig)


def bem(ax, p0, p1, txt, off=(0, 0), fs=8):
    ax.annotate("", p0, p1, arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], txt, ha="center", va="center", fontsize=fs,
            bbox=dict(fc="white", ec="none", pad=0.5))


def blatt_rahmen(pdf):
    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    fig.suptitle("Blatt 1: Rahmen (2 × baugleich), Biege-Schweißteil Aluminium – Ansicht auf die Rahmenebene von außen, "
                 "Maße an der Rohrachse in mm", fontsize=10)
    # Rohrachse: Firstrohr y = 0, Schenkel x = ±X_L, Bögen R_B; Darstellung y nach unten = entlang Schenkel
    th = np.linspace(0, np.pi / 2, 30)
    for sx in (1, -1):
        xc = sx * (X_L - R_B)
        ax.plot(xc + sx * R_B * np.sin(th), -R_B + R_B * np.cos(th), "k", lw=1.2)
        ax.plot([sx * X_L] * 2, [-R_B, -s_fuss], "k", lw=1.2)
        ax.plot([sx * X_L - 10, sx * X_L + 10], [-s_fuss + 10, -s_fuss - 10], "k", lw=1.5)   # Fußschnitt (Andeutung)
        ax.add_patch(plt.Circle((sx * X_L, -s_ank), 6, fill=False, lw=1))
        ax.text(sx * X_L + sx * 14, -s_ank, f"D6,5 bei s = {s_ank:.0f}\n(senkrecht aufgestellt:\n45° zur Rohrachse)",
                fontsize=6.5, ha="left" if sx > 0 else "right", va="center")
    ax.plot([-(X_L - R_B), X_L - R_B], [0, 0], "k", lw=1.2)
    ax.plot([-X_L + R_RO, X_L - R_RO], [-S_Q, -S_Q], "k", lw=1.2)
    for xl in X_LASCHE:
        ax.add_patch(plt.Rectangle((xl - 4, -8), 8, 16, color="tab:blue", alpha=0.6))
        ax.text(xl, 14, f"Lasche x = {xl:+.0f}", ha="center", fontsize=7, color="tab:blue")
    for nm, sx, s in KAPSELN:
        ax.add_patch(plt.Circle((sx * X_L, -s), 5.1, fill=False, lw=1, color="tab:red"))
        ax.text(sx * X_L - sx * 14, -s, f"Kapsel D10,2\ns = {s:.1f}", fontsize=7, color="tab:red",
                ha="right" if sx > 0 else "left", va="center")
    ax.add_patch(plt.Circle((20, 0), 4, fill=False, lw=1, color="tab:green"))
    ax.text(60, -40, "Kabelbohrung D8 bei x = +20,\nInnenseite (zur Achse)", fontsize=7, color="tab:green", ha="center")
    bem(ax, (-(X_L - R_B), 40), (X_L - R_B, 40), f"Firstrohr gerade {L_FIRST:.0f}")
    bem(ax, (-X_L, 70), (X_L, 70), f"Schenkelachsen {2 * X_L:.0f}  (außen {2 * X_L + 2 * R_RO:.0f})")
    bem(ax, (X_L + 120, 0), (X_L + 120, -s_fuss), f"s bis Fußschnitt\n{s_fuss:.0f}", off=(0, 0))
    bem(ax, (-X_L - 120, 0), (-X_L - 120, -S_Q), f"Querstrebe\ns = {S_Q:.0f}")
    ax.text(0, -S_Q + 14, f"Querstrebe Rohr 20 × 1,5, ca. {L_QUER:.0f} lang, Sattelschnitt R10, eingeschweißt", ha="center",
            fontsize=7)
    ax.text(0, -300, (f"Bögen 90°, R {R_B:.0f} (2 D) an der Rohrachse\n"
                      f"Gestreckte Länge bis Fußschnitt ca. {L_GESTRECKT:.0f} mm (plus Zugabe zum Biegen)\n"
                      f"s = Abstand entlang der Rohrachse von der Firstrohrachse.\n"
                      f"Kapselbohrungen radial, aus der Innenseite (Richtung Gegenrahmen) um {PHI_KAP:.0f}°\n"
                      "seitlich nach außen gedreht; Stopfen schaut schräg nach unten-außen.\n"
                      "Obere Kapsel nur im rechten Schenkel (x > 0). Der Nordrahmen ist dasselbe Teil.\n"
                      "Fußschnitt: Ebene waagerecht im aufgestellten Zustand = 45° zur Rohrachse;\n"
                      "die Rohrachse trifft die Schnittebene bei s = %.0f.\n"
                      "Laschen: Lage nach rahmen_laschen.dxf, senkrecht zur Rahmenebene nach innen,\n"
                      "Bohrung D10,1 für die Achse %.0f mm unter der Firstrohrachse. Beide Laschen\n"
                      "eines Rahmens fluchtend bohren/reiben (Achse D10 h9)." % (s_fuss, A_ACH)),
            ha="center", va="center", fontsize=7.5, bbox=dict(fc="#f6f6f6", ec="#999"))
    ax.set_xlim(-480, 480); ax.set_ylim(-s_fuss - 40, 95); ax.set_aspect("equal"); ax.axis("off")
    pdf.savefig(fig); plt.close(fig)


def blatt_klein(pdf):
    fig, axs = plt.subplots(2, 2, figsize=(11.69, 8.27))
    fig.suptitle("Blatt 2: Lasche, Firstkappe, Achse, Spreizseil (Maße in mm)", fontsize=11)
    ax = axs[0, 0]
    th = np.linspace(0, 2 * np.pi, 80)
    ax.plot([-8, -8, 8, 8], [0, -A_ACH, -A_ACH, 0], "k", lw=1)
    ax.plot((R_ACH + 5) * np.cos(th), -A_ACH + (R_ACH + 5) * np.sin(th), "k", lw=1)
    ax.plot(R_RO * np.cos(th), R_RO * np.sin(th), "k--", lw=0.8)
    ax.plot((R_ACH + 0.1) * np.cos(th), -A_ACH + (R_ACH + 0.1) * np.sin(th), "k", lw=1)
    bem(ax, (25, 0), (25, -A_ACH), f"{A_ACH:.0f}")
    ax.text(0, 14, "Sattel R10 (Rohr D20)", ha="center", fontsize=8)
    ax.text(0, -A_ACH - 16, "Bohrung D10,1 · Breite 16 · Dicke 8 · Auge R10\nAl EN AW-6082 T6, 4 Stück", ha="center",
            fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-45, 45); ax.set_ylim(-80, 25); ax.axis("off"); ax.set_title("Lasche", fontsize=9)
    ax = axs[0, 1]
    ax.add_patch(plt.Rectangle((-215, -B_KAPPE / 2), 430, B_KAPPE, fill=False, lw=1))
    for x, y, d, t in FK_LOCH:
        ax.add_patch(plt.Circle((x, y), d / 2, fill=False))
        dy, txt = {0: (22, f"D{d:g} {t}, x = 0"), -112.5: (-22, f"D{d:g} {t}, x = {x:g}"),
                   -10: (-22, "D3,6 x = −10"), 10: (-34, "D3,6 x = +10")}[x]
        ax.text(x, y + dy, txt, fontsize=6, ha="center")
    bem(ax, (-215, -B_KAPPE / 2 - 12), (215, -B_KAPPE / 2 - 12), "430")
    bem(ax, (232, -B_KAPPE / 2), (232, B_KAPPE / 2), f"{B_KAPPE:.0f}")
    ax.set_aspect("equal"); ax.set_xlim(-240, 260); ax.set_ylim(-90, 80); ax.axis("off")
    ax.set_title("Firstkappe Alu 1,5 (Antennensattel darunter mit 2 Blechschrauben)", fontsize=9)
    ax = axs[1, 0]
    ax.add_patch(plt.Rectangle((0, -5), 430, 10, fill=False, lw=1))
    bem(ax, (0, -16), (430, -16), "430")
    ax.text(215, 14, "Edelstahl 1.4305, D10 h9; beide Enden Gewinde M5 × 12 axial; Scheibe D20 + M5 × 10", ha="center",
            fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-20, 450); ax.set_ylim(-40, 40); ax.axis("off"); ax.set_title("Scharnierachse", fontsize=9)
    ax = axs[1, 1]
    ax.plot([0, L_SEIL], [0, 0], "k", lw=1.5)
    for x in (0, L_SEIL):
        ax.add_patch(plt.Circle((x, 0), 8, fill=False, lw=1.2))
    bem(ax, (0, -20), (L_SEIL, -20), f"{L_SEIL:.0f} (Ösenmitte zu Ösenmitte)")
    ax.text(L_SEIL / 2, 18, "Edelstahlseil D4, 2 Pressösen; 2 Stück; eine Seite mit Karabiner zum Aushängen", ha="center",
            fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-30, L_SEIL + 30); ax.set_ylim(-60, 60); ax.axis("off")
    ax.set_title("Spreizseil", fontsize=9)
    pdf.savefig(fig); plt.close(fig)


def blatt_platte(pdf):
    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    fig.suptitle("Blatt 3: Plattenträger 500 × 500 × 6 (Draufsicht, First oben). Koordinaten (x | y) in mm von der "
                 "Mitte / von der Oberkante", fontsize=10)
    ax.add_patch(plt.Rectangle((-L_PL / 2, -L_PL), L_PL, L_PL, fill=False, lw=1.2))
    for x, y, d, t in locher:
        ax.add_patch(plt.Circle((x, y), d / 2, fill=False, lw=1))
        ax.text(x + 6, y + 4, f"D{d:g} {t}\n({x:.0f} | {y:.0f})", fontsize=6.5)
    mb, ml, mt_, ma = K["MODUL"]
    ax.add_patch(plt.Rectangle((-mb / 2, -ma - ml), mb, ml, fill=False, lw=0.8, ls="--", color="tab:blue"))
    ax.text(0, -ma - ml + 12, f"Solarmodul {mb:.0f} × {ml:.0f} (oben, Serie: Laminat geklebt)", ha="center",
            color="tab:blue", fontsize=8)
    ax.add_patch(plt.Rectangle((-wb / 2, y0w), wb, wl, fill=False, lw=0.8, ls=":", color="tab:red"))
    ax.text(0, y0w + 10, f"Elektronikwanne {wb:.0f} × {wl:.0f} (unten, 20 mm Luftspalt)", ha="center", color="tab:red",
            fontsize=8)
    ax.text(0, -485, f"Ecken am First (oben) R {R_B - R_RO - 2:.0f} ausgerundet (Biegeradius des Rahmens)", ha="center",
            fontsize=8)
    ax.set_xlim(-280, 280); ax.set_ylim(-520, 20); ax.set_aspect("equal"); ax.grid(alpha=0.2)
    pdf.savefig(fig); plt.close(fig)


with PdfPages(os.path.join(OUT, "massblaetter.pdf")) as pdf:
    blatt_rahmen(pdf)
    blatt_klein(pdf)
    blatt_platte(pdf)
    for n, t in druck.items():
        blatt_teil(pdf, n, t)

print(f"{len(druck)} Druckteile, {sum(ANZ.values())} Stück; Zuschnitt/Metallbau {len(zuschnitt)} Positionen")
print(f"Firstrohr {L_FIRST:.0f}, Fussschnitt s {s_fuss:.0f}, Anker s {s_ank:.0f}, Querstrebe {L_QUER:.0f}, gestreckt "
      f"{L_GESTRECKT:.0f}, Seil {L_SEIL:.0f}, Kapseln {kap_s}")
print("Kollisionen:", kollision if kollision else "keine")
for n, t in druck.items():
    bb = t.BoundingBox()
    print(f"  {n:22s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  {t.Volume() / 1000:6.1f} cm3  x{ANZ[n]}")
