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
- Elektronikwanne 240 x 200 x 45 mit eigenem Deckel, hinterlueftet 20 mm unter der Platte an 4 Haltedomen
  (oberer Bereich, vor Regen und Schnee geschuetzt; Deckel mit Reflexfolie, darunter 7 mm PE-Schaum), darin
  Hauptplatine mit STM32U5, SX1262, ESP32-C3, 3 x LiFePO4 18650 auf Schaumunterlage mit Heizfolie und 2 NTC,
  Pruef-Lautsprecher (Piezo) ueber Schallloch. Auslegung: THERMIK.md.
- LoRa-Antenne: senkrechtes Radom D12 x 120 auf dem mittleren Scharnierauge (hoechster Punkt, Rundstrahler),
  steckbar zum Transport.
- 6 Rohrkapseln nach KAPSELN.md, Konzept D (Einsatz mit O-Ringen im Rahmenrohr, ePTFE-Membran, Infineon
  IM72D128VV01; aussen sichtbar nur ein Sinterstopfen D10 aus russstabilisiertem PE, 150 um, 1,5 mm Ueberstand),
  Oeffnung PHI_KAP = 40 Grad aus der untersten Rohrlinie gedreht, Geometrie aus kapseln.rohrkapsel:
  M1/M2 in den Firstkappen (Hohlkappe D24 auf den Achsenden, Endstopfen), M3/M4 in Kapselstutzen D20 an den
  Plattenseitenkanten (an die Platte angeformt), M5/M6 in den Buegelrohren mit Tropfring darueber;
  M3-M6 so hoch, dass die Stopfenspitze Z_PORT ueber dem Boden liegt.
- Wetterschutz Elektronik: Wanne mit umlaufender Dichtung gegen den eigenen Deckel, Druckausgleichselement (ePTFE) im
  Wannenboden; Regenblende (SCHILD) zwischen den Buegelrohren oben am Buegel (s 15-180 mm, Rohrebene), liegt
  zugeklappt ueber dem Solarmodul; --grosses-schild: bisheriges grosses Nordschild (s 90-430, 65 mm nach innen).
- 2 Erdanker unter der Fusstraverse, 2 durch Bohrungen nahe der Plattenunterkante (Abheben bei Suedwind).
Vereinfachungen: Platte voll statt verrippt (real ca. 0,6 kg statt 1,6 kg), Spreizbaender als Block,
keine Kabel (Kapselkabel laufen real durch Rohr, Stutzen bzw. hohle Achse), Kapseln ohne Kabelstueck.
Aufruf: python klappknoten.py [--zu] [--ohne-schild | --grosses-schild]  (--zu: Transportzustand, ohne Antenne/Anker/Spreizbaender)"""
import sys, os
import numpy as np
import cadquery as cq
from cadquery import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kapseln  # noqa: E402  Kapselkonzept C

# ---------------- Parameter (Quelle: Vorgabe Alex 15.12.2026 bzw. Annahme)
L_PL = 500.0      # Plattenkante (Vorgabe)
T_PL = 6.0        # Plattendicke (Annahme)
L_BU = 520.0      # Buegellaenge (Vorgabe ca. 500; 520 fuer Klappbarkeit)
R_RO = 10.0       # Rohrradius Buegel/Traverse (Annahme D20)
R_AUGE, R_ACHSE = 10.0, 4.0   # Scharnierauge / Achse (Annahme)
X_BU = 300.0      # Mitte Buegelrohr in x (Platte bis 250, Auge des Buegels 250..310; Rohr 290..310 laesst
                  # beim Zuklappen Platz fuer die Kapseln M3/M4 neben der Plattenkante bis x = 275)
X_ACHSE = 310.0   # halbe Achslaenge
Z_PORT = 120.0    # Hoehe der Kuppelspitze M3-M6 ueber Boden (Ergebnis mikrofone_klapp.py: ca. 12 cm)
X_KP = 263.0      # Kapselachse M3/M4 (neben der Plattenkante, Kuppel r = 12 -> 251..275)
NORDSCHILD = "--ohne-schild" not in sys.argv
# halbe Breite, Beginn/Ende entlang Buegel ab Achse, Versatz nach innen (Rohrachse -> Platte), Dicke.
# Standard: kleine Regenblende in der Rohrebene oben am Buegel (sim/schlagregen.py: haelt 80-100 % des Schlagregens
# von Norden von der Wanne ab); --grosses-schild: bisheriges grosses Nordschild (schuetzt die Wanne kaum vor Regen)
SCHILD = (240.0, 90.0, 430.0, 65.0, 3.0) if "--grosses-schild" in sys.argv else (240.0, 15.0, 180.0, 12.0, 3.0)
MODUL = (340.0, 250.0, 3.2, 40.0)  # Breite, Laenge, Dicke, Abstand vom First (Annahme 10 Wp)
WANNE = (240.0, 200.0, 45.0, 60.0, 3.0)  # Breite, Laenge, Tiefe, Abstand vom First, Wand (Annahme)
SPALT = 20.0      # Hinterlueftungsspalt Platte -> Wannendeckel (THERMIK.md)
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

# ---------------- Elektronikwanne: eigene, dichte Einheit mit Deckel, hinterlueftet (THERMIK.md)
# Die Wanne haengt an 4 Domen mit SPALT Luft unter der Platte (Spalt rundum offen, Kaminzug entlang der Platte);
# Deckeloberseite mit Reflexfolie (niedrige Emission), unter dem Deckel 7 mm PE-Schaum. Akku auf 5 mm
# Schaumunterlage mit Heizfolie (1-2 W aus Solarueberschuss, Ladefreigabe ab +2 Grad an der kaeltesten Zelle).
wb, wl, wt, wa, ww = WANNE
T_DI = 2.0                                     # umlaufende Dichtung (EPDM/Silikon) zwischen Wanne und Deckel
T_DE = 3.0                                     # Wannendeckel
z_de = -T_PL - SPALT                           # Deckeloberseite
z_di = z_de - T_DE                             # Deckelunterseite = Dichtung oben
z0 = z_di - wt                                 # Wannenboden aussen (Tiefe wt unter dem Deckel)
y0w = -wa - wl
teile["Reflexfolie"] = platte_lok(cq.Solid.makeBox(wb - 10, wl - 10, 0.5, V(-wb / 2 + 5, y0w + 5, z_de)))
teile["Wannendeckel"] = platte_lok(cq.Solid.makeBox(wb, wl, T_DE, V(-wb / 2, y0w, z_di)))
for k, (sx, sy) in enumerate([(-1, 0), (1, 0), (-1, 1), (1, 1)]):     # Haltedome (Schraubdome) Platte -> Deckel
    x, y = sx * (wb / 2 - 15), y0w + 15 + sy * (wl - 30)
    teile[f"Haltedom_{k+1}"] = platte_lok(cq.Solid.makeCylinder(6, SPALT - 0.5, V(x, y, z_de + 0.5), V(0, 0, 1)))
rahmen = cq.Solid.makeBox(wb, wl, T_DI, V(-wb / 2, y0w, z_di - T_DI))
rahmen = rahmen.cut(cq.Solid.makeBox(wb - 2 * ww, wl - 2 * ww, T_DI + 1, V(-wb / 2 + ww, y0w + ww, z_di - T_DI - 0.5)))
teile["Wannendichtung"] = platte_lok(rahmen)
teile["Daemmung_PE_Schaum"] = platte_lok(cq.Solid.makeBox(wb - 2 * ww, wl - 2 * ww, 7.0,
                                                          V(-wb / 2 + ww, y0w + ww, z_di - 7.0)))
wanne = cq.Solid.makeBox(wb, wl, wt - T_DI, V(-wb / 2, y0w, z0))
wanne = wanne.cut(cq.Solid.makeBox(wb - 2 * ww, wl - 2 * ww, wt, V(-wb / 2 + ww, y0w + ww, z0 + ww)))
# Druckausgleichselement (ePTFE, z. B. Schraubelement M12) im Wannenboden, an der tiefsten Stelle (Kondensat)
dae = cq.Solid.makeCylinder(7, 6, V(-60, y0w + 25, z0 - 6), V(0, 0, 1))
teile["Druckausgleich_ePTFE"] = platte_lok(dae)
wanne = wanne.cut(cq.Solid.makeCylinder(3, ww + 1, V(60, y0w + 60, z0 - 0.5), V(0, 0, 1)))  # Schallloch
teile["Elektronikwanne"] = platte_lok(wanne)
zb = z0 + ww                                   # Innenboden
yb = y0w + ww
zo = z_di - 7.0 - 7.0                          # Platinenoberseite (Bauteile zum Deckel hin, 7 mm unter dem Schaum)
pcb = cq.Solid.makeBox(wb - 20, wl - 20, 1.6, V(-wb / 2 + 10, yb + 7, zo - 1.6))
teile["Hauptplatine"] = platte_lok(pcb)
for k, (x, y) in enumerate([(-wb / 2 + 15, yb + 12), (wb / 2 - 15, yb + 12), (-wb / 2 + 15, yb + wl - 2 * ww - 12),
                            (wb / 2 - 15, yb + wl - 2 * ww - 12)]):
    teile[f"Abstandsbolzen_{k+1}"] = platte_lok(cq.Solid.makeCylinder(3, (zo - 1.6) - zb, V(x, y, zb), V(0, 0, 1)))
for name, (x, y, dx, dy, dz) in {"STM32U5": (-30, yb + 90, 12, 12, 1.6), "SX1262_LoRa": (25, yb + 90, 10, 10, 1.2),
                                  "ESP32C3_Modul": (-60, yb + 150, 18, 13, 3.0), "MPPT_Lader": (40, yb + 150, 8, 8, 1.2)}.items():
    teile[name] = platte_lok(cq.Solid.makeBox(dx, dy, dz, V(x, y, zo)))
T_UL = 5.0                                     # Schaumunterlage unter dem Akku
T_HF = 0.3                                     # Heizfolie (Polyimid) zwischen Unterlage und Akkuhalter
teile["Akkuunterlage_Schaum"] = platte_lok(cq.Solid.makeBox(61, 3 * 22 + 6, T_UL, V(-93, yb + 25 - 14, zb)))
teile["Heizfolie"] = platte_lok(cq.Solid.makeBox(55, 3 * 22, T_HF, V(-90, yb + 25 - 11, zb + T_UL)))
za = zb + T_UL + T_HF
akkus = [cq.Solid.makeCylinder(9.2, 65, V(-95, yb + 25 + 22 * k, za + 9.2), V(1, 0, 0)) for k in range(3)]
halter = cq.Solid.makeBox(55, 3 * 22, 9.2, V(-90, yb + 25 - 11, za))
for a_ in akkus:
    halter = halter.cut(a_)
teile["Akkuhalter"] = platte_lok(halter)
for k, a_ in enumerate(akkus):
    teile[f"Akku_LiFePO4_18650_{k+1}"] = platte_lok(a_)
# NTC an den Zellenden: kaelteste Zelle (wannenbodennah, Ladefreigabe) und waermste (Ladesperre ueber 45 Grad)
for nm, k in (("NTC_Zelle_kalt", 0), ("NTC_Zelle_warm", 2)):
    teile[nm] = platte_lok(cq.Solid.makeBox(4, 3, 3, V(-99, yb + 25 + 22 * k - 1.5, za + 9.2 - 1.5)))
teile["Pruef_Lautsprecher"] = platte_lok(cq.Solid.makeCylinder(13.5, 2.5, V(60, y0w + 60, zb), V(0, 0, 1)))

# ---------------- Scharnierachse
teile["Scharnierachse"] = zyl_x(R_ACHSE, -X_ACHSE, X_ACHSE, 0, H)

# ---------------- Stuetzbuegel (2 Rohre + Fusstraverse + Augen), hohl D20 x 1,5
fuss = []
bu = None
for sx in (1, -1):
    p0 = V(sx * X_BU, 0, H)
    rohr = cq.Solid.makeCylinder(R_RO, L_BU, p0, D_BU)
    auge = zyl_x(R_AUGE, min(sx * 250, sx * X_ACHSE), max(sx * 250, sx * X_ACHSE), 0, H)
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

# ---------------- Mikrofone: Rohrkapseln (Konzept D, kapseln.rohrkapsel), im Rahmen integriert
# Einsatz mit Mikrofon liegt im Rohr, nur der Sinterstopfen D10 schaut 1,5 mm aus einer Bohrung in der Rohrwand.
# Oeffnung PHI_KAP Grad aus der untersten Rohrlinie gedreht (dort sammelt sich Regenwasser und tropft ab),
# an den Schraegrohren zusaetzlich ein Tropfring oberhalb.
PHI_KAP = 40.0


def kapsel_d(nm, mitte, achse, oeffnung, r_i, r_a, l_ein, tropfring=False):
    """Rohrkapsel mit Einsatzmitte 'mitte', Rohrachse 'achse', Oeffnungsrichtung 'oeffnung' (Einheitsvektoren)."""
    kapseln.L_EIN = l_ein
    t, _ = kapseln.rohrkapsel(r_i=r_i, r_a=r_a, rohr=False, tropfring=tropfring)
    loc = cq.Location(cq.Plane(origin=mitte, xDir=achse, normal=-oeffnung))
    return {f"{nm}_{n}": s.moved(loc) for n, s in t.items()}


def kippen(unten, seite, phi=PHI_KAP):
    """Oeffnungsrichtung: von der untersten Rohrlinie 'unten' um phi zur Seite 'seite' gedreht."""
    return unten * np.cos(np.radians(phi)) + seite * np.sin(np.radians(phi))


EX, EY, EZ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
# M1/M2: Firstkappe = Hohlkappe D24 auf dem Achsende (Wand 2), Einsatz innen, Endstopfen aussen
R_FK, L_FK = 12.0, 46.0
for sx, nm in ((1, "M1"), (-1, "M2")):
    x0, x1 = sorted((sx * X_ACHSE, sx * (X_ACHSE + L_FK)))
    kappe = zyl_x(R_FK, x0, x1, 0, H)
    xi0, xi1 = sorted((sx * (X_ACHSE + 4), sx * (X_ACHSE + L_FK)))
    kappe = kappe.cut(zyl_x(R_FK - 2, xi0, xi1 + (1 if sx > 0 else -1), 0, H))
    xm = sx * (X_ACHSE + 4 + 1 + 17)
    oe = kippen(-EZ, -EY)
    kappe = kappe.cut(cq.Solid.makeCylinder(kapseln.R_ST + 0.1, 20, V(xm, 0, H), oe))   # Bohrung D10,2
    teile[f"{nm}_Firstkappe"] = kappe
    xe0, xe1 = sorted((sx * (X_ACHSE + L_FK - 4), sx * (X_ACHSE + L_FK)))
    teile[f"{nm}_Endstopfen"] = zyl_x(R_FK - 2, xe0, xe1, 0, H)
    teile.update(kapsel_d(nm, V(xm, 0, H), EX * sx, oe, R_FK - 2, R_FK, 34.0))
# M3/M4: Kapselstutzen D20 an der Plattenseitenkante (an die Platte angeformt), Achse x, Oeffnung nach Sueden-unten
platte_voll = platte_lok(cq.Solid.makeBox(L_PL, L_PL, T_PL, V(-L_PL / 2, -L_PL, -T_PL)))
oe_p = kippen(-EZ, -EY)
z_st = Z_PORT - (10.0 + kapseln.UEBER) * oe_p.z    # Stutzenachse so, dass die Kuppelspitze auf Z_PORT liegt
y_st = (z_st + 10 + 4) + T_PL / S - H           # Plattenunterseite 4 mm ueber dem Stutzen (z = H + y - T_PL/S)
X_ST = (240.0, 281.0)
for sx, nm in ((1, "M3"), (-1, "M4")):
    x0, x1 = sorted((sx * X_ST[0], sx * X_ST[1]))
    st = zyl_x(10, x0, x1, y_st, z_st)
    steg = cq.Solid.makeBox(x1 - x0, 14, (H + y_st - 7) - z_st, V(x0, y_st - 7, z_st))
    st = st.fuse(steg).cut(platte_voll)
    xi0, xi1 = sorted((sx * (X_ST[0] + 5), sx * (X_ST[1] + 1)))
    st = st.cut(zyl_x(8.5, xi0, xi1, y_st, z_st))
    xm = sx * (X_ST[0] + 5 + 1 + 15)
    st = st.cut(cq.Solid.makeCylinder(kapseln.R_ST + 0.1, 20, V(xm, y_st, z_st), oe_p))
    teile[f"{nm}_Kapselstutzen"] = st.clean()
    xe0, xe1 = sorted((sx * (X_ST[1] - 3), sx * X_ST[1]))
    teile[f"{nm}_Endstopfen"] = zyl_x(8.5, xe0, xe1, y_st, z_st)
    teile.update(kapsel_d(nm, V(xm, y_st, z_st), EX * sx, oe_p, 8.5, 10.0, 30.0))
# M5/M6: im Buegelrohr, Oeffnung von der untersten Rohrlinie um PHI_KAP nach aussen gedreht, Tropfring darueber
n_unten = V(0, -np.sin(np.radians(BETA)), -np.cos(np.radians(BETA)))
BOHRUNGEN_BUEGEL = []
for sx, nm in ((1, "M5"), (-1, "M6")):
    oe = kippen(n_unten, EX * sx)
    s_b = (H - (Z_PORT - (10.0 + kapseln.UEBER) * oe.z)) / np.sin(np.radians(BETA))
    pm = V(sx * X_BU, 0, H) + D_BU * s_b
    BOHRUNGEN_BUEGEL.append(cq.Solid.makeCylinder(kapseln.R_ST + 0.1, 20, pm, oe))
    for n, t in kapsel_d(nm, pm, D_BU, oe, 8.5, 10.0, 44.0, tropfring=True).items():
        teile[n] = t
TEILE_BUEGEL = [n for n in teile if n.startswith(("M5_", "M6_"))]


teile["Stuetzbuegel"] = auf_buegel(bu.cut(BOHRUNGEN_BUEGEL[0]).cut(BOHRUNGEN_BUEGEL[1]).clean())
for n in TEILE_BUEGEL:
    teile[n] = auf_buegel(teile[n])


def buegel_lok(shape):
    """Buegelkoordinaten (x quer, y entlang Buegel, z Normale: + aussen, - innen) -> Welt."""
    return auf_buegel(shape.rotate(V(0, 0, 0), V(1, 0, 0), -BETA).translate(ACHSE))


# ---------------- Nordschild (optional): Platte zwischen den Buegelrohren, nach innen versetzt, mit 4 Haltern
if NORDSCHILD:
    hb, s0, s1, d, ts = SCHILD
    teile["Nordschild"] = buegel_lok(cq.Solid.makeBox(2 * hb, s1 - s0, ts, V(-hb, s0, -d - ts)))
    for sx in (1, -1):
        rohr_lok = cq.Solid.makeCylinder(R_RO, L_BU, V(sx * X_BU, 0, 0), V(0, 1, 0))
        for k, sy in enumerate((s0 + 20, s1 - 40)):
            senk = cq.Solid.makeBox(16, 20, d, V(sx * X_BU - 8, sy, -d)).cut(rohr_lok)
            xa, xb_ = sorted((sx * (hb - 15), sx * (X_BU + 8)))
            quer = cq.Solid.makeBox(xb_ - xa, 20, 6, V(xa, sy, -d))
            teile[f"Schildhalter_{'r' if sx > 0 else 'l'}{k+1}"] = buegel_lok(senk.fuse(quer).cut(rohr_lok).clean())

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
    if n.endswith("_MEMS_Mikrofon"):
        c = teile[n].Center()
        print(f"  {n:12s} x {c.x:7.1f}  y {c.y:7.1f}  z {c.z:7.1f}")
