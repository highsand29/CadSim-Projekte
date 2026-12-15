"""CAD-Modell des Klapp-Knotens (A-Rahmen) fuer das akustische Drohnendetektor-Netz. Einheit mm, z nach oben,
Ursprung: Boden unter der Mitte der Scharnierachse (First). Platte zeigt nach -y (Sueden), Stuetzbuegel nach +y.

Aufbau
- Plattentraeger 500 x 500 x 6 (Spritzguss ASA, vereinfacht als Vollplatte; real verrippt), 45 Grad geneigt,
  Unterkante liegt auf dem Boden. Drei Scharnieraugen an der Oberkante (Ecken und Mitte).
- Solarmodul 340 x 250 x 3,2 (Glas-Glas-Kleinmodul ca. 10 Wp), oben auf der Platte, 40 mm unter dem First.
- Stuetzbuegel: 2 Rohre D20 (real Alu 20x1,5 oder GFK) + Fusstraverse D20, Scharnieraugen aussen an der Achse.
  Buegellaenge 520 mm (etwas laenger als die Platte, damit die Traverse beim Zuklappen hinter der Plattenkante liegt);
  Oeffnungswinkel am First dadurch ca. 93 Grad.
- Scharnierachse D8 (Edelstahl) durch alle Augen; Firstkappen auf den Achsenden sichern die Achse und tragen M1/M2.
- Spreizbaender (je Seite, Edelstahl 20 x 15, real zweiteilig mit Knickgelenk) halten den Oeffnungswinkel.
- Elektronikwanne 240 x 200 x 45 unter der Platte (oberer Bereich, vor Regen und Schnee geschuetzt), darin
  Hauptplatine mit STM32U5, SX1262, ESP32-C3, 3 x LiFePO4 18650, Pruef-Lautsprecher (Piezo) ueber Schallloch.
- LoRa-Antenne: senkrechtes Radom D12 x 120 auf dem mittleren Scharnierauge (hoechster Punkt, Rundstrahler),
  steckbar zum Transport.
- 6 Mikrofonkapseln (Gehaeuse mit Mikrofonplatine und Schallkanal nach aussen):
  M1/M2 Firstkappen (Wecker, T5838), M3/M4 Plattenseitenkanten, M5/M6 Buegelrohre aussen;
  M3-M6 auf F_UNTEN der Laenge vom First (Standard 2/3 -> ca. 12 cm ueber Boden).
- 2 Erdanker unter der Fusstraverse, 2 durch Bohrungen nahe der Plattenunterkante (Abheben bei Suedwind).
Vereinfachungen: Platte voll statt verrippt (real ca. 0,6 kg statt 1,6 kg), Spreizbaender als Block,
keine Kabel, keine Dichtungen/Membranen, Kapseln an den Buegelrohren mit Sattel am Rohr.
Aufruf: python klappknoten.py [--zu]  (--zu: zugeklappter Transportzustand, ohne Antenne/Anker/Spreizbaender)"""
import sys, os
import numpy as np
import cadquery as cq
from cadquery import Vector as V

# ---------------- Parameter (Quelle: Vorgabe Alex 15.12.2026 bzw. Annahme)
L_PL = 500.0      # Plattenkante (Vorgabe)
T_PL = 6.0        # Plattendicke (Annahme)
L_BU = 520.0      # Buegellaenge (Vorgabe ca. 500; 520 fuer Klappbarkeit)
R_RO = 10.0       # Rohrradius Buegel/Traverse (Annahme D20)
R_AUGE, R_ACHSE = 10.0, 4.0   # Scharnierauge / Achse (Annahme)
X_BU = 280.0      # Mitte Buegelrohr in x (Platte bis 250, Auge des Buegels 250..290; Rohr 270..290 laesst
                  # beim Zuklappen Platz fuer die Kapseln M3/M4 an der Plattenkante bis x = 264)
F_UNTEN = 2 / 3   # Lage M3-M6 entlang Platte/Buegel (Ergebnis mikrofone_klapp.py)
MODUL = (340.0, 250.0, 3.2, 40.0)  # Breite, Laenge, Dicke, Abstand vom First (Annahme 10 Wp)
WANNE = (240.0, 200.0, 45.0, 60.0, 3.0)  # Breite, Laenge, Tiefe, Abstand vom First, Wand (Annahme)
ZU = "--zu" in sys.argv

S = np.sqrt(0.5)
H = L_PL * S + T_PL * S                       # Firsthoehe: Plattenunterkante auf dem Boden
BETA = np.degrees(np.arcsin((H - R_RO) / L_BU))  # Neigung Buegel gegen Boden (Traverse liegt auf)
D_BU = V(0, np.cos(np.radians(BETA)), -np.sin(np.radians(BETA)))
OEFFNUNG = 45 + (90 - BETA)
ACHSE = V(0, 0, H)


def platte_lok(shape):
    """Plattenkoordinaten (X quer, Y vom First abwaerts negativ, Z Normale nach oben) -> Welt."""
    return shape.rotate(V(0, 0, 0), V(1, 0, 0), 45).translate(ACHSE)


def zyl_x(r, x0, x1, y=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def kapsel(r, laenge, port=1.0):
    """Mikrofonkapsel entlang +x ab x = 0: Gehaeuse (hohl, Wand 2), Mikrofonplatine innen an der Stirnwand,
    Schallkanal D2 in der Stirnwand. Rueckgabe (gehaeuse, mikrofon)."""
    aussen = zyl_x(r, 0, laenge)
    innen = zyl_x(r - 2, 2, laenge - 2)
    kanal = zyl_x(port, laenge - 2.5, laenge + 0.5)
    geh = aussen.cut(innen).cut(kanal)
    mic = zyl_x(r - 3, laenge - 3.6, laenge - 2)  # Mikrofonplatine 1,6 mm an der Stirnwand innen
    return geh, mic


def auf_buegel(shape):
    """Aufgeklappter Buegel bzw. zugeklappt (um die Achse auf die Plattenebene gedreht)."""
    if not ZU:
        return shape
    # Buegelrichtung liegt bei -BETA, Plattenrichtung bei -135 Grad (Winkel in der y-z-Ebene ab +y)
    return shape.rotate(ACHSE, ACHSE + V(1, 0, 0), BETA - 135.0)


teile = {}

# ---------------- Plattentraeger mit Scharnieraugen
pl = cq.Solid.makeBox(L_PL, L_PL, T_PL, V(-L_PL / 2, -L_PL, -T_PL))
for x0, x1 in [(-L_PL / 2, -L_PL / 2 + 40), (-20, 20), (L_PL / 2 - 40, L_PL / 2)]:
    pl = pl.fuse(zyl_x(R_AUGE, x0, x1))
pl = pl.cut(zyl_x(R_ACHSE, -L_PL / 2 - 1, L_PL / 2 + 1))
# Schallloch fuer den Pruef-Lautsprecher bleibt in der Wanne; Kabeldurchfuehrung vereinfacht weggelassen
teile["Plattentraeger"] = platte_lok(pl.clean())

# ---------------- Solarmodul
b, l, t, a = MODUL
teile["Solarmodul"] = platte_lok(cq.Solid.makeBox(b, l, t, V(-b / 2, -a - l, 0)))

# ---------------- Elektronikwanne (offen zur Platte), Inhalt
wb, wl, wt, wa, ww = WANNE
z0 = -T_PL - wt
wanne = cq.Solid.makeBox(wb, wl, wt, V(-wb / 2, -wa - wl, z0))
wanne = wanne.cut(cq.Solid.makeBox(wb - 2 * ww, wl - 2 * ww, wt - ww, V(-wb / 2 + ww, -wa - wl + ww, z0 + ww)))
wanne = wanne.cut(cq.Solid.makeCylinder(3, ww + 1, V(60, -wa - wl + 60, z0 - 0.5), V(0, 0, 1)))  # Schallloch
teile["Elektronikwanne"] = platte_lok(wanne)
zb = z0 + ww                                   # Innenboden
yb = -wa - wl + ww
pcb = cq.Solid.makeBox(wb - 20, wl - 20, 1.6, V(-wb / 2 + 10, yb + 7, -T_PL - 14 - 1.6))
teile["Hauptplatine"] = platte_lok(pcb)
for k, (x, y) in enumerate([(-wb / 2 + 15, yb + 12), (wb / 2 - 15, yb + 12), (-wb / 2 + 15, yb + wl - 2 * ww - 12),
                            (wb / 2 - 15, yb + wl - 2 * ww - 12)]):
    teile[f"Abstandsbolzen_{k+1}"] = platte_lok(cq.Solid.makeCylinder(3, (-T_PL - 14 - 1.6) - zb, V(x, y, zb), V(0, 0, 1)))
zo = -T_PL - 14                                # Platinenoberseite (zur Platte hin)
for name, (x, y, dx, dy, dz) in {"STM32U5": (-30, yb + 90, 12, 12, 1.6), "SX1262_LoRa": (25, yb + 90, 10, 10, 1.2),
                                  "ESP32C3_Modul": (-60, yb + 150, 18, 13, 3.0), "MPPT_Lader": (40, yb + 150, 8, 8, 1.2)}.items():
    teile[name] = platte_lok(cq.Solid.makeBox(dx, dy, dz, V(x, y, zo)))
akkus = [cq.Solid.makeCylinder(9.2, 65, V(-95, yb + 25 + 22 * k, zb + 9.2), V(1, 0, 0)) for k in range(3)]
halter = cq.Solid.makeBox(55, 3 * 22, 9.2, V(-90, yb + 25 - 11, zb))
for a_ in akkus:
    halter = halter.cut(a_)
teile["Akkuhalter"] = platte_lok(halter)
for k, a_ in enumerate(akkus):
    teile[f"Akku_LiFePO4_18650_{k+1}"] = platte_lok(a_)
teile["Pruef_Lautsprecher"] = platte_lok(cq.Solid.makeCylinder(13.5, 2.5, V(60, -wa - wl + 60, zb), V(0, 0, 1)))

# ---------------- Scharnierachse
teile["Scharnierachse"] = zyl_x(R_ACHSE, -290, 290, 0, H)

# ---------------- Stuetzbuegel (2 Rohre + Fusstraverse + Augen), hohl D20 x 1,5
fuss = []
bu = None
for sx in (1, -1):
    p0 = V(sx * X_BU, 0, H)
    rohr = cq.Solid.makeCylinder(R_RO, L_BU, p0, D_BU)
    auge = zyl_x(R_AUGE, min(sx * 250, sx * 290), max(sx * 250, sx * 290), 0, H)
    teil = rohr.fuse(auge)
    bu = teil if bu is None else bu.fuse(teil)
    fuss.append(p0 + D_BU * L_BU)
trav = zyl_x(R_RO, -X_BU - R_RO, X_BU + R_RO, fuss[0].y, fuss[0].z)
bu = bu.fuse(trav)
for sx, pf in zip((1, -1), fuss):
    bu = bu.cut(cq.Solid.makeCylinder(R_RO - 1.5, L_BU - R_RO, V(sx * X_BU, 0, H) + D_BU * R_AUGE, D_BU))
bu = bu.cut(zyl_x(R_RO - 1.5, -X_BU, X_BU, fuss[0].y, fuss[0].z))
bu = bu.cut(zyl_x(R_ACHSE, -X_BU - 25, X_BU + 25, 0, H))
teile["Stuetzbuegel"] = auf_buegel(bu.clean())

# ---------------- Mikrofone
# M1/M2 Firstkappen auf den Achsenden (D24, aussen an den Buegelaugen), Wecker-Mikrofone T5838
for sx, nm in ((1, "M1"), (-1, "M2")):
    geh, mic = kapsel(12, 25)
    if sx < 0:
        geh = geh.mirror("YZ"); mic = mic.mirror("YZ")
    teile[f"{nm}_Firstkappe"] = geh.translate(V(sx * 290, 0, H))
    teile[f"{nm}_Mikrofon"] = mic.translate(V(sx * 290, 0, H))
# M3/M4 an den Plattenseitenkanten
for sx, nm in ((1, "M3"), (-1, "M4")):
    geh, mic = kapsel(8, 14)
    if sx < 0:
        geh = geh.mirror("YZ"); mic = mic.mirror("YZ")
    pos = V(sx * L_PL / 2, -F_UNTEN * L_PL, -T_PL / 2)
    teile[f"{nm}_Kapsel"] = platte_lok(geh.translate(pos))
    teile[f"{nm}_Mikrofon"] = platte_lok(mic.translate(pos))
# M5/M6 aussen an den Buegelrohren
for sx, nm in ((1, "M5"), (-1, "M6")):
    geh, mic = kapsel(8, 14 + R_RO)
    if sx < 0:
        geh = geh.mirror("YZ"); mic = mic.mirror("YZ")
    pc = V(0, 0, H) + D_BU * (F_UNTEN * L_PL)
    pos = V(sx * X_BU, pc.y, pc.z)
    rohr_voll = cq.Solid.makeCylinder(R_RO, L_BU, V(sx * X_BU, 0, H), D_BU)
    geh = geh.translate(pos).cut(rohr_voll)   # Sattel: Kapsel liegt flaechig am Rohr an, Kabel durchs Rohr
    teile[f"{nm}_Kapsel"] = auf_buegel(geh)
    teile[f"{nm}_Mikrofon"] = auf_buegel(mic.translate(pos))

if not ZU:
    # ---------------- LoRa-Antenne auf dem mittleren Scharnierauge
    ant = cq.Solid.makeCylinder(6, 120 + R_AUGE, V(0, 0, H), V(0, 0, 1)).cut(zyl_x(R_AUGE, -20, 20, 0, H))
    teile["LoRa_Antenne"] = ant  # Sattel auf dem mittleren Scharnierauge
    # ---------------- Spreizbaender (je Seite, zwischen Plattenkante x=250 und Buegelrohr innen)
    for sx in (1, -1):
        s = 250.0
        pa = V(0, -s * S + 3 * S, H - s * S - 3 * S)            # Plattenkante, Mitte Dicke
        pb = V(0, 0, H) + D_BU * s
        zm = 0.5 * (pa.z + pb.z)
        x0 = 250 if sx > 0 else -(X_BU - R_RO)
        teile[f"Spreizband_{'rechts' if sx > 0 else 'links'}"] = cq.Solid.makeBox(X_BU - R_RO - 250, pb.y - pa.y, 15, V(x0, pa.y, zm - 7.5))
    # ---------------- Erdanker unter der Traverse
    for x in (-200, 200):
        anker = cq.Solid.makeCylinder(3, 150 + fuss[0].z, V(x, fuss[0].y, -150), V(0, 0, 1))
        teile[f"Erdanker_{'r' if x > 0 else 'l'}"] = anker.cut(zyl_x(R_RO, -X_BU - R_RO, X_BU + R_RO, fuss[0].y, fuss[0].z))
    # 2 Erdanker durch die Platte nahe der Unterkante (Wind von Sueden hebt die 45-Grad-Platte an)
    for x in (-200, 200):
        stift = cq.Solid.makeCylinder(3, 190, V(x, -330, -150), V(0, 0, 1))
        teile["Plattentraeger"] = teile["Plattentraeger"].cut(stift)
        teile[f"Erdanker_Platte_{'r' if x > 0 else 'l'}"] = stift

# ---------------- Export
out = os.path.dirname(os.path.abspath(__file__))
name = "klappknoten_zu" if ZU else "klappknoten"
namen = list(teile)
solids, snamen = [], []
for n in namen:  # ein Eintrag je Volumenkoerper (z. B. Akkuhalter besteht aus mehreren Stuecken)
    for so in teile[n].Solids():
        solids.append(so); snamen.append(n)
comp = cq.Compound.makeCompound(solids)
cq.exporters.export(comp, os.path.join(out, f"{name}.step"))
with open(os.path.join(out, f"{name}_teile.txt"), "w") as fh:
    for i, (n, so) in enumerate(zip(snamen, solids)):
        bb = so.BoundingBox()
        fh.write(f"{i+1:2d} {n:28s} V = {so.Volume()/1000:9.1f} cm3  bbox x {bb.xmin:7.1f}..{bb.xmax:7.1f}  "
                 f"y {bb.ymin:7.1f}..{bb.ymax:7.1f}  z {bb.zmin:7.1f}..{bb.zmax:7.1f}\n")
bb = comp.BoundingBox()
print(f"{name}: {len(namen)} Teile, {len(solids)} Volumenkoerper, H = {H:.1f} mm, Buegelneigung {BETA:.1f} Grad, Oeffnung am First {OEFFNUNG:.1f} Grad")
print(f"Huelle x {bb.xmin:.0f}..{bb.xmax:.0f}, y {bb.ymin:.0f}..{bb.ymax:.0f}, z {bb.zmin:.0f}..{bb.zmax:.0f} mm")
# Mikrofonpositionen (Mitte Mikrofonplatine) fuer die Akustik-Skripte
for n in namen:
    if n.endswith("_Mikrofon"):
        c = teile[n].Center()
        print(f"  {n:12s} x {c.x:7.1f}  y {c.y:7.1f}  z {c.z:7.1f}")
