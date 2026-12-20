"""Funkkopf des Klapp-Knotens (Option, ELEKTRONIK.md Abschnitt 5): CAD-Entwurf mit CadQuery.

Aufbau (von unten):
- Sattel (ASA) auf dem mittleren Scharnierauge, 2 Schrauben M3 in Gewindeeinsaetze im Auge, abnehmbar fuer den Transport.
- Teller (ASA, Sechseck) mit Kabelverschraubung M12 (6-adriges Kabel + Koax zur Wanne) und Druckausgleichsmembran.
- Basisplatine (4 Lagen, Sechseck) auf 3 Domen: SP8T-Umschalter, Filter, SX1280, LNA, Pegeldetektor, Kopf-MCU, Stecker.
- 6 senkrechte Antennenplatinen (FR4 1,6 mm) im Sechseck, Aussenseite je ein Patch 2,4 GHz (29 x 29) und 5,8 GHz
  (12 x 12), Innenseite Massefläche; Patch-Mitte mit Kurzschlussstift (ESD-Ableitung).
- Deckplatine waagrecht mit Patch 2,4 GHz (Mitte, Loch fuer das Koax des LoRa-Stabs) und Patch 5,8 GHz.
- Radom (ASA ohne Russ, Wand 2 mm), oben Sockel fuer den LoRa-Stab (Radom D12, lambda/4 = 86 mm).
Masse sind Entwurfswerte (Annahmen); Patchmasse fuer FR4 (eps_r ca. 4,3) nach Faustformel, am Muster abstimmen.
Koordinaten wie klappknoten.py: Ursprung Boden unter der Achsmitte, z nach oben, Achse in x auf Hoehe H.

Aufruf: python funkkopf.py  -> funkkopf.step, funkkopf_teile.txt (Kopf auf dem Knoten, Weltkoordinaten)
"""
import os
import numpy as np
import cadquery as cq
from cadquery import Vector as V

# Knotenwerte (aus klappknoten.py)
L_PL, T_PL, R_AUGE = 500.0, 6.0, 10.0
H = L_PL * np.sqrt(0.5) + T_PL * np.sqrt(0.5)

# Kopfparameter (Annahmen)
B_ANT, H_ANT, T_PCB = 46.0, 66.0, 1.6     # Antennenplatine Breite, Hoehe, Dicke
P24, P58 = 29.0, 12.0                      # Patchkanten 2,4 / 5,8 GHz auf FR4
CU = 0.1                                   # Kupferdicke (Darstellung)
APO = B_ANT / 2 * np.sqrt(3)               # Abstand Mitte -> Aussenseite Antennenplatine (Sechseck)
SPALT_R, WAND = 1.5, 2.0                   # Luft zwischen Platine und Radom, Radomwand
APO_R = APO + SPALT_R + WAND               # Radom aussen
H_SATTEL = 8.0                             # Sattel ueber Augenoberkante
Z0 = H + R_AUGE + H_SATTEL                 # Oberkante Sattel = Unterkante Teller
T_TELLER = 5.0
Z_BASIS = Z0 + 12.0                        # Unterkante Basisplatine
Z_ANT = Z0 + 5.0                           # Unterkante Antennenplatinen (stehen auf dem Teller)
Z_DECK = Z_ANT + H_ANT                     # Unterkante Deckplatine
Z_RADOM = Z_DECK + T_PCB + 3.0             # Innenseite Radomdach
L_STAB = 90.0                              # LoRa-Stab (Radom D12) ueber dem Dach
# Ausrichtung: Flaechennormalen der Sektoren, 0 Grad = Sueden (-y, Richtung Platte), dann alle 60 Grad
SEKTOREN = [-90 + 60 * k for k in range(6)]


def sechseck(apo, z0, h):
    """Sechseckprisma mit Inkreisradius apo, Flaechennormalen bei SEKTOREN."""
    r = apo / np.cos(np.radians(30))
    pts = [(r * np.cos(np.radians(a + 30)), r * np.sin(np.radians(a + 30))) for a in SEKTOREN]
    return cq.Workplane("XY").polyline(pts).close().extrude(h).val().translate(V(0, 0, z0))


def am_sektor(shape, winkel):
    """Teil in Sektorkoordinaten (x tangential, y radial nach aussen, z hoch) auf den Sektor drehen."""
    return shape.rotate(V(0, 0, 0), V(0, 0, 1), winkel - 90)


def box(dx, dy, dz, x, y, z):
    """Quader mit Mittelpunkt (x, y) und Unterkante z."""
    return cq.Solid.makeBox(dx, dy, dz, V(x - dx / 2, y - dy / 2, z))


def teile():
    t = {}
    # ---------------- Sattel auf dem Auge
    sattel = box(44, 28, R_AUGE + H_SATTEL, 0, 0, H).cut(cq.Solid.makeCylinder(R_AUGE + 0.2, 60, V(-30, 0, H), V(1, 0, 0)))
    for x in (-14, 14):
        sattel = sattel.cut(cq.Solid.makeCylinder(1.7, 40, V(x, 0, H), V(0, 0, 1)))
    t["Sattel"] = sattel.clean()
    for x in (-14, 14):
        t[f"Schraube_M3_{'r' if x > 0 else 'l'}"] = cq.Solid.makeCylinder(1.5, H_SATTEL + 6, V(x, 0, H + R_AUGE - 4), V(0, 0, 1)) \
            .fuse(cq.Solid.makeCylinder(2.75, 3, V(x, 0, Z0 - 3.1), V(0, 0, 1)))
    # Senkungen fuer die Schraubenkoepfe im Sattel
    for x in (-14, 14):
        t["Sattel"] = t["Sattel"].cut(cq.Solid.makeCylinder(2.9, 3.2, V(x, 0, Z0 - 3.1), V(0, 0, 1)))
    # ---------------- Teller mit Durchfuehrungen
    teller = sechseck(APO_R, Z0, T_TELLER)
    kv = V(0, 30, Z0)          # Kabelverschraubung M12 (Nordseite, weg von der Platte)
    teller = teller.cut(cq.Solid.makeCylinder(6.0, 10, kv - V(0, 0, 2), V(0, 0, 1)))
    teller = teller.cut(cq.Solid.makeCylinder(4.0, 10, V(-26, -12, Z0 - 2), V(0, 0, 1)))   # Membran
    for x in (-14, 14):
        teller = teller.cut(cq.Solid.makeCylinder(2.9, 10, V(x, 0, Z0 - 2), V(0, 0, 1)))  # Zugang Schrauben
    # 3 Dome fuer die Basisplatine
    for a in (30, 150, 270):
        p = V(28 * np.cos(np.radians(a)), 28 * np.sin(np.radians(a)), Z0 + T_TELLER)
        teller = teller.fuse(cq.Solid.makeCylinder(3, Z_BASIS - Z0 - T_TELLER, p, V(0, 0, 1)))
    t["Teller"] = teller.clean()
    t["Kabelverschraubung_M12"] = cq.Solid.makeCylinder(6.0, 16, kv - V(0, 0, 11), V(0, 0, 1)) \
        .fuse(sechseck(7.5, Z0 - 5, 5).translate(V(kv.x, kv.y, 0))).cut(cq.Solid.makeCylinder(2.8, 30, kv - V(0, 0, 15), V(0, 0, 1)))
    t["Druckausgleichsmembran"] = cq.Solid.makeCylinder(5.0, 0.6, V(-26, -12, Z0 + T_TELLER), V(0, 0, 1))
    # ---------------- Basisplatine mit Bauteilen
    basis = sechseck(APO - T_PCB - 0.3, Z_BASIS, T_PCB)
    basis = basis.cut(cq.Solid.makeCylinder(3.2, 10, V(0, 0, Z_BASIS - 2), V(0, 0, 1)))       # Koax-Durchfuehrung
    for a in (30, 150, 270):
        basis = basis.cut(cq.Solid.makeCylinder(1.6, 10, V(28 * np.cos(np.radians(a)), 28 * np.sin(np.radians(a)), Z_BASIS - 2), V(0, 0, 1)))
    t["Basisplatine"] = basis
    zo = Z_BASIS + T_PCB
    bauteile = {   # Name: (dx, dy, dz, x, y)
        "SP8T_24_SKY13418": (2.0, 2.0, 0.6, -9, 10),
        "SP8T_58_SKY13418": (2.0, 2.0, 0.6, -9, -10),
        "SAW_2400": (2.0, 1.6, 0.8, -3, 12),
        "SX1280": (4.0, 4.0, 0.9, 5, 13),
        "Quarz_52MHz": (2.0, 1.6, 0.6, 5, 19),
        "BPF_5800": (3.2, 1.6, 1.0, -3, -12),
        "LNA1_BGAU1A10": (1.1, 0.7, 0.4, 1.5, -12),
        "LNA2_BGAU1A10": (1.1, 0.7, 0.4, 4.5, -12),
        "Detektor_AD8317": (3.0, 2.0, 0.85, 9, -12),
        "Kopf_MCU_STM32G031": (4.0, 4.0, 0.6, 16, 0),
        "Lastschalter_58": (1.5, 1.5, 0.6, 10, -18),
        "Regler_Filter": (3.0, 2.5, 1.0, 22, -8),
    }
    for n, (dx, dy, dz, x, y) in bauteile.items():
        t[f"BT_{n}"] = box(dx, dy, dz, x, y, zo)
    # Stecker JST GH 6-polig auf der Unterseite, Kabel nach unten
    t["Stecker_GH6"] = box(10.0, 4.3, 4.0, 0, 26, Z_BASIS - 4.0)
    # ---------------- Antennenplatinen (Sektor-Koordinaten: x tangential, y radial)
    for k, w in enumerate(SEKTOREN):
        yr = APO - T_PCB          # Innenseite der Platine
        pcb = cq.Solid.makeBox(B_ANT - 2.0, T_PCB, H_ANT, V(-(B_ANT - 2.0) / 2, yr, Z_ANT))
        masse = cq.Solid.makeBox(B_ANT - 4.0, CU, H_ANT - 4, V(-(B_ANT - 4.0) / 2, yr - CU, Z_ANT + 2))
        z24 = Z_ANT + 24.0
        z58 = Z_ANT + H_ANT - 12.0
        p24 = cq.Solid.makeBox(P24, CU, P24, V(-P24 / 2, APO, z24 - P24 / 2))
        p58 = cq.Solid.makeBox(P58, CU, P58, V(-P58 / 2, APO, z58 - P58 / 2))
        t[f"Antennenplatine_S{k+1}"] = am_sektor(pcb, w)
        t[f"Masseflaeche_S{k+1}"] = am_sektor(masse, w)
        t[f"Patch24_S{k+1}"] = am_sektor(p24, w)
        t[f"Patch58_S{k+1}"] = am_sektor(p58, w)
    # ---------------- Deckplatine mit Patches nach oben
    deck = sechseck(APO - 0.3, Z_DECK, T_PCB).cut(cq.Solid.makeCylinder(3.2, 10, V(0, 0, Z_DECK - 2), V(0, 0, 1)))
    t["Deckplatine"] = deck
    zd = Z_DECK + T_PCB
    t["Patch24_oben"] = box(P24, P24, CU, 0, 0, zd).cut(cq.Solid.makeCylinder(3.5, 2, V(0, 0, zd - 0.5), V(0, 0, 1)))
    t["Patch58_oben"] = box(P58, P58, CU, 0, 26, zd)
    # ---------------- Koaxrohr LoRa (Basis -> Dach)
    zk = Z_BASIS + T_PCB
    t["Koaxfuehrung"] = cq.Solid.makeCylinder(3.0, Z_DECK - zk, V(0, 0, zk), V(0, 0, 1)) \
        .fuse(cq.Solid.makeCylinder(4.5, 1.0, V(0, 0, zk), V(0, 0, 1))) \
        .fuse(cq.Solid.makeCylinder(4.5, 1.0, V(0, 0, Z_DECK - 1.0), V(0, 0, 1))) \
        .cut(cq.Solid.makeCylinder(1.5, Z_DECK - zk + 4, V(0, 0, zk - 2), V(0, 0, 1)))
    # ---------------- Radom
    aussen = sechseck(APO_R, Z0 + T_TELLER, Z_RADOM + WAND - Z0 - T_TELLER)
    innen = sechseck(APO_R - WAND, Z0 + T_TELLER - 1, Z_RADOM - Z0 - T_TELLER + 1)
    radom = aussen.cut(innen)
    radom = radom.fuse(cq.Solid.makeCylinder(8, 6, V(0, 0, Z_RADOM + WAND), V(0, 0, 1)))  # Stabsockel
    radom = radom.cut(cq.Solid.makeCylinder(3.0, 20, V(0, 0, Z_RADOM - 4), V(0, 0, 1)))
    t["Radom"] = radom.clean()
    t["LoRa_Stab"] = cq.Solid.makeCylinder(6, L_STAB, V(0, 0, Z_RADOM + WAND + 6), V(0, 0, 1))
    return t


def main():
    t = teile()
    out = os.path.dirname(os.path.abspath(__file__))
    solids, namen = [], []
    for n, s in t.items():
        for so in s.Solids():
            solids.append(so); namen.append(n)
    comp = cq.Compound.makeCompound(solids)
    cq.exporters.export(comp, os.path.join(out, "funkkopf.step"))
    with open(os.path.join(out, "funkkopf_teile.txt"), "w") as fh:
        for i, (n, so) in enumerate(zip(namen, solids)):
            bb = so.BoundingBox()
            fh.write(f"{i+1:2d} {n:28s} V = {so.Volume()/1000:9.3f} cm3  bbox x {bb.xmin:7.1f}..{bb.xmax:7.1f}  "
                     f"y {bb.ymin:7.1f}..{bb.ymax:7.1f}  z {bb.zmin:7.1f}..{bb.zmax:7.1f}\n")
    bb = comp.BoundingBox()
    print(f"funkkopf: {len(t)} Teile, {len(solids)} Koerper; Huelle x {bb.xmin:.1f}..{bb.xmax:.1f}, "
          f"y {bb.ymin:.1f}..{bb.ymax:.1f}, z {bb.zmin:.1f}..{bb.zmax:.1f} ")
    print(f"Radom: Schluesselweite {2*APO_R:.1f} mm, Eckmass {2*APO_R/np.cos(np.radians(30)):.1f} mm, Hoehe Teller..Dach {Z_RADOM + WAND - Z0:.1f} mm")


if __name__ == "__main__":
    main()
