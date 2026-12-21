"""CAD-Modell des Rahmen-Knotens: zweite Bauform des Klapp-Knotens (Vorgabe Alex 20.12.2026).
Einheit mm, z nach oben, Ursprung am Boden unter der Mitte der Scharnierachse. Solarseite nach -y (Sueden).

Aufbau
- Zwei baugleiche Rahmen aus Rohr D20 x 1,5 (Aluminium EN AW-6060, real gebogen): U-Buegel um die Platte, die
  offenen Rohrenden sind die Fuesse; Querstrebe D20 an der Plattenunterkante. Der Nordrahmen ist der um 180 Grad um
  die Hochachse gedrehte Suedrahmen (gleiches Teil, gleiche Bohrungen).
- Scharnier: je Rahmen 2 Laschen (Flachstahl 8 mm) am Firstrohr, versetzt (Sued x = +200/-180, Nord gespiegelt), Achse
  D10 Edelstahl. Abstandsscharnier (Aenderung 20.12.2026, Stapelbarkeit): die Achse liegt A_ACH = 46 mm innen
  senkrecht unter dem Firstrohr. Zugeklappt liegen die Rahmen parallel im Abstand 2*A_ACH (Rohrachsen) und schliessen
  die Wanne zwischen sich ein; beide Aussenseiten des Pakets sind Rohrrahmen -> stapelbar. Je Rahmen 2 Distanzboecke
  an der Querstrebe stuetzen das Paket unten ab (Bock auf Bock, baugleich).
- Firstkappe: Blechstreifen ueber dem Spalt zwischen den Firstrohren, auf der Achse gesteckt, traegt die LoRa-Antenne;
  wird zum Transport mit der Antenne abgenommen.
- Plattentraeger 500 x 500 x 6 im Suedrahmen, Oberseite 3 mm unter der Rohrmitte, Ecken am First ausgerundet
  (Biegeradius des Rahmens). Solarmodul, Elektronikwanne (hinterlueftet) wie klappknoten.py.
- Schutzgitter ueber dem Solarmodul: Edelstahl-Drahtgitter 2 mm, Masche 50 mm, in der Rahmenebene (Gitter liegt
  innerhalb der Rohrhuelle: Oberkante 3 mm unter der Rohroberkante). Verschattung ca. 8 %.
- Regenhaube: Blech am oberen Ende des Lueftungsspalts ueber der Wanne (ersetzt die Regenblende am Buegel, die beim
  Zuklappen mit der Wanne kollidieren wuerde). Die Luft tritt an den Seiten des Spalts aus.
- 6 Rohrkapseln (Konzept D) in den Rahmenschenkeln, keine Kapsel steht ueber die Rohrhuelle hinaus: je Rahmen 2 unten (Stopfenspitze Z_PORT ueber Boden) und 1 oben im rechten Schenkel
  unterhalb des Bogens. Stopfen aussen der Rohrkontur angepasst (0,3 mm ueber der Rohrwand). Oeffnung um PHI_KAP aus der untersten Rohrlinie nach aussen gedreht (zugeklappt frei).
- Fussplatten mit Loch fuer je einen Erdanker an allen 4 Rohrenden; Spreizseil (Edelstahl) zwischen den
  Querstreben haelt den Oeffnungswinkel von 90 Grad (Rahmen druecken unter Last nach aussen -> Seil auf Zug).
- LoRa-Antenne auf einem Sattel auf der Achsmitte, steckbar (einziges Teil ueber dem Rahmen).
Vereinfachungen: Platte voll statt verrippt, Befestigung Platte-Rahmen (Blindnietmuttern im Rohr) nicht modelliert,
keine Kabel (laufen im Rohr zur Achse und durch die Platte in die Wanne).
Aufruf: python rahmenknoten.py [--zu]   (--zu: Transportzustand ohne Antenne, Anker und Seil)"""
import sys, os
import numpy as np
import cadquery as cq
from cadquery import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kapseln  # noqa: E402

# ---------------- Parameter
L_PL, T_PL = 500.0, 6.0      # Platte (wie klappknoten.py)
R_RO, W_RO = 10.0, 1.5       # Rahmenrohr D20 x 1,5
X_L = 262.0                  # Schenkelachse (Platte bis 250, 2 mm Luft)
R_B = 40.0                   # Biegeradius am First (2 D)
S_PL0 = 12.0                 # Plattenoberkante ab Firstrohrmitte (entlang Rahmen)
S_Q = S_PL0 + L_PL + R_RO    # Querstrebe an der Plattenunterkante
L_F = 610.0                  # Schenkellaenge ab Firstrohrmitte bis Boden (Rohrachse trifft z = 0)
C_ACH = 0.0                  # Achse entlang Rahmen auf Hoehe des Firstrohrs (sonst steht das Auge zugeklappt ueber)
A_ACH = 46.0                 # Achse innen unter der Rohrachse; 2*A_ACH = Rohrachsabstand zugeklappt (Wanne passt dazwischen)
R_ACH = 5.0                  # Achse D10
Z_PLO = -3.0                 # Plattenoberseite ueber Rohrmitte (Rahmen-lokal)
Z_PORT = 120.0               # Stopfenspitze der unteren Kapseln ueber Boden (wie klappknoten.py)
S_OBEN = 85.0                # obere Kapsel: Abstand vom Firstrohr entlang Schenkel (unter dem Bogen)
PHI_KAP = 60.0               # Oeffnung aus der untersten Rohrlinie nach aussen
X_LASCHE = (200.0, -180.0)   # Laschen des Suedrahmens (Nordrahmen gespiegelt)
MASCHE, D_DR = 50.0, 2.0     # Schutzgitter
MODUL = (470.0, 440.0, 3.2, 30.0)   # Platte voll belegt, ca. 32 Wp (PUFFER.md, 21.12.2026)
WANNE = (340.0, 220.0, 45.0, 60.0, 3.0)  # flach und gross: Akku neben der Platine
N_ZELL = 3 if "--akku3" in sys.argv else 6   # LiFePO4 26650: Standard 3, Wald 6
SPALT = 20.0
ZU = "--zu" in sys.argv

S = np.sqrt(0.5)
H_A = S * (L_F + C_ACH - A_ACH)                  # Achshoehe (Rohrachse trifft bei s = L_F den Boden)
U_S, N_S = V(0, -S, -S), V(0, -S, S)             # Suedrahmen: entlang (abwaerts), Normale aussen
ACHSE = V(0, 0, H_A)
P_S = ACHSE + U_S * C_ACH + N_S * A_ACH           # Firstrohrmitte Sued (Ursprung Rahmen-lokal)
EX, EY, EZ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)


def lok(shape):
    """Rahmen-lokal (x quer, y = -s entlang Rahmen abwaerts negativ, z Normale aussen) -> Welt, Suedrahmen."""
    return shape.rotate(V(0, 0, 0), EX, 45).translate(P_S)


def nord(shape):
    """Suedrahmen-Welt -> Nordrahmen (180 Grad um die Hochachse); zugeklappt zusaetzlich um die Achse gedreht."""
    s = shape.rotate(V(0, 0, 0), EZ, 180)
    return s.rotate(ACHSE, ACHSE + EX, -90) if ZU else s


def platte_lok(shape):
    """Koordinaten wie klappknoten.platte_lok (Plattenoberseite z = 0, Oberkante y = 0) -> Welt."""
    return lok(shape.translate(V(0, -S_PL0, Z_PLO)))


def zyl(r, p0, p1):
    d = p1 - p0
    return cq.Solid.makeCylinder(r, d.Length, p0, d.normalized())


def zyl_x(r, x0, x1, y=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, x1 - x0, V(x0, y, z), EX)


def rohr_pfad(r):
    """U-Buegel als Volumen mit Radius r (lokal): Schenkel bei x = +-X_L, Bogen R_B, Firstrohr bei y = 0."""
    k = []
    for sx in (1, -1):
        k.append(zyl(r, V(sx * X_L, -R_B, 0), V(sx * X_L, -L_F - 30, 0)))
        tor = cq.Solid.makeTorus(R_B, r, V(sx * (X_L - R_B), -R_B, 0), EZ)
        quad = cq.Solid.makeBox(R_B + r + 1, R_B + r + 1, 2 * r + 2, V(sx * (X_L - R_B) - (0 if sx > 0 else R_B + r + 1), -R_B, -r - 1))
        k.append(tor.intersect(quad))
    k.append(zyl_x(r, -(X_L - R_B), X_L - R_B))
    out = k[0]
    for s_ in k[1:]:
        out = out.fuse(s_)
    return out


teile = {}

# ---------------- Rahmen (lokal), Bohrungen fuer Kapseln, Laschen
z_boden = lambda s: S * (L_F - s)                 # Hoehe der Rohrachse bei s  # noqa: E731
aussen = rohr_pfad(R_RO).fuse(zyl_x(R_RO, -X_L, X_L, -S_Q))
innen = rohr_pfad(R_RO - W_RO).fuse(zyl_x(R_RO - W_RO, -X_L + R_RO - W_RO, X_L - R_RO + W_RO, -S_Q))
rahmen = aussen.cut(innen)
# Fuesse: Rohrenden waagerecht auf z = 3 (Oberseite Fusskappe) abschneiden. Ebene z_welt = 3 in Rahmen-lokal:
# z_welt = S*L_F + S*y + S*z  ->  Halbraum y + z < -s_fuss
T_FK = 3.0
s_fuss = L_F - T_FK / S
cut = cq.Solid.makeBox(2000, 2000, 2000, V(-1000, -1000, -2000)).rotate(V(0, 0, 0), EX, -45).translate(V(0, -s_fuss, 0))
rahmen = rahmen.cut(cut)

# Kapseln: unten (Stopfenspitze auf Z_PORT) in beiden Schenkeln, oben im rechten Schenkel (x > 0)
def kippen(unten, seite, phi=PHI_KAP):
    return unten * np.cos(np.radians(phi)) + seite * np.sin(np.radians(phi))


def kapsel_d(nm, mitte, achse, oeffnung, l_ein):
    kapseln.L_EIN = l_ein
    t, _ = kapseln.rohrkapsel(r_i=R_RO - W_RO, r_a=R_RO, rohr=False, tropfring=False)
    loc = cq.Location(cq.Plane(origin=mitte, xDir=achse, normal=-oeffnung))
    return {f"{nm}_{n}": s.moved(loc) for n, s in t.items()}


KAPSELN = []   # (name, sx, s)
r_tip = R_RO + kapseln.UEBER
for sx, nm in ((1, "u_r"), (-1, "u_l")):
    oe = kippen(-EZ, EX * sx)
    # Stopfenspitze: z_welt = S*(L_F - s) + S*(r_tip*oe.z)  (oe ohne y-Anteil)
    s = L_F - Z_PORT / S + r_tip * oe.z
    KAPSELN.append((nm, sx, s))
KAPSELN.append(("o_r", 1, S_OBEN))
kap_lok = {}
for nm, sx, s in KAPSELN:
    oe = kippen(-EZ, EX * sx)
    pm = V(sx * X_L, -s, 0)
    rahmen = rahmen.cut(cq.Solid.makeCylinder(kapseln.R_ST + 0.1, 20, pm, oe))
    kap_lok[nm] = kapsel_d(nm, pm, -EY, oe, 44.0)
    # Stopfen aussen der Rohrkontur angepasst (Sinterteil mit zylindrischer Stirn, 0,3 mm ueber der Rohrwand)
    for k_st, dr in ((f"{nm}_Sinterstopfen", 0.3), (f"{nm}_O_Ring_Stopfen", 0.0)):
        kap_lok[nm][k_st] = kap_lok[nm][k_st].intersect(zyl(R_RO + dr, V(sx * X_L, 0, 0), V(sx * X_L, -L_F, 0)))

# Scharnierlaschen: Band vom Firstrohr zur Achse (lokal y = C_ACH, z = -10), Auge D18 mit Bohrung D8,2
ach_lok = V(0, C_ACH, -A_ACH)
for xl in X_LASCHE:
    p0, p1 = V(xl - 4, 0, 0), V(xl - 4, ach_lok.y, ach_lok.z)
    d = (p1 - p0).normalized()
    band = cq.Solid.makeBox(8, (p1 - p0).Length, 16, V(0, 0, -8))
    band = band.rotate(V(0, 0, 0), EX, float(np.degrees(np.arctan2(d.z, d.y)))).translate(p0)
    las = band.fuse(zyl_x(R_ACH + 5, xl - 4, xl + 4, ach_lok.y, ach_lok.z))
    las = las.cut(zyl_x(R_RO - W_RO, xl - 5, xl + 5)).cut(zyl_x(R_ACH, xl - 5, xl + 5, ach_lok.y, ach_lok.z))
    rahmen = rahmen.fuse(las)

teile["Rahmen_Sued"] = lok(rahmen.clean())
teile["Rahmen_Nord"] = nord(lok(rahmen.clean()))
for nm, t in kap_lok.items():
    for n, s in t.items():
        teile[f"KS_{n}"] = lok(s)
        teile[f"KN_{n}"] = nord(lok(s))

# Fusskappen (EPDM, 3 mm, in der Rohrhuelle) und Ankerbohrung D6,5 senkrecht durch das Rohr, Achse 25 mm ueber Boden;
# Erdanker D6 mit Kopf steckt senkrecht durch das Rohr (nichts steht seitlich ueber)
Z_ANK = 25.0
for sx in (1, -1):
    tag = 'r' if sx > 0 else 'l'
    lang = lok(cq.Solid.makeCylinder(R_RO, 80, V(sx * X_L, -L_F + 40, 0), -EY))
    kappe = lang.intersect(cq.Solid.makeBox(100, 2000, T_FK, V(sx * X_L - 50, -1000, 0)))
    teile[f"Fusskappe_S{tag}"] = kappe
    teile[f"Fusskappe_N{tag}"] = nord(kappe)
    pa = lok(cq.Vertex.makeVertex(sx * X_L, -(L_F - Z_ANK / S), 0)).Center()
    bohr = cq.Solid.makeCylinder(3.0, 60, V(pa.x, pa.y, pa.z - 30), EZ)
    teile["Rahmen_Sued"] = teile["Rahmen_Sued"].cut(bohr)
    if not ZU:
        pin = cq.Solid.makeCylinder(3, 150 + pa.z + 23, V(pa.x, pa.y, -150), EZ).fuse(
            cq.Solid.makeCylinder(7, 3, V(pa.x, pa.y, pa.z + 23), EZ))
        teile[f"Erdanker_S{tag}"] = pin
        teile[f"Erdanker_N{tag}"] = nord(pin)
teile["Rahmen_Nord"] = nord(teile["Rahmen_Sued"])
# Distanzboecke (PA-Klemmbock 20 x 20) innen an der Querstrebe; zugeklappt Bock auf Bock in der Mitte (z = -A_ACH)
for xd in (80.0, -80.0):
    bock = cq.Solid.makeBox(20, 20, A_ACH - 0.2 - 5, V(xd - 10, -S_Q - 10, -A_ACH + 0.2)).cut(aussen)
    tag = 'r' if xd > 0 else 'l'
    teile[f"Distanzbock_S{tag}"] = lok(bock)
    teile[f"Distanzbock_N{tag}"] = nord(lok(bock))

# Achse D8 durch alle Laschen
teile["Scharnierachse"] = zyl_x(R_ACH, -215, 215, 0, H_A)

# ---------------- Platte (Ecken am First ausgerundet), Modul, Gitter
pl = cq.Solid.makeBox(L_PL, L_PL, T_PL, V(-L_PL / 2, -L_PL, -T_PL))
for sx in (1, -1):   # Platten-Koordinaten: Rahmen-lokal y_pl = y + S_PL0; Bogenmitte bei y_pl = -R_B + S_PL0
    xc, yc = sx * (X_L - R_B), -R_B + S_PL0
    ecke = cq.Solid.makeBox(40, 40, T_PL + 2, V(xc if sx > 0 else xc - 40, yc, -T_PL - 1))
    pl = pl.cut(ecke.cut(cq.Solid.makeCylinder(R_B - R_RO - 2, T_PL + 4, V(xc, yc, -T_PL - 2), EZ)))
teile["Plattentraeger"] = platte_lok(pl)
for sx in (1, -1):              # 4 Plattenhalter (Klemmstueck zwischen Plattenkante und Schenkel, Blindniet ins Rohr)
    for yk in (-150.0, -400.0):
        x0, x1 = sorted((sx * 250.0, sx * X_L))
        ph = cq.Solid.makeBox(x1 - x0, 30, T_PL, V(x0, yk - 15, Z_PLO - T_PL)).cut(aussen)
        teile[f"Plattenhalter_{'r' if sx > 0 else 'l'}{1 if yk > -200 else 2}"] = lok(ph)
b, l, t, a = MODUL
teile["Solarmodul"] = platte_lok(cq.Solid.makeBox(b, l, t, V(-b / 2, -a - l, 0)))
gitter = None
z_g = 4.0   # untere Drahtlage (Mitte), Rahmen-lokal; obere Lage 1,8 mm hoeher (Kreuzungen verschweisst)
for k in range(1, 11):          # Draehte quer (x), Enden an den Schenkeln angeschweisst
    w = zyl_x(D_DR / 2, -X_L, X_L, -50.0 * k + 5, z_g)
    gitter = w if gitter is None else gitter.fuse(w)
for k in range(10):             # Draehte laengs (y), Enden an Firstrohr und Querstrebe
    x = -225 + 50.0 * k
    gitter = gitter.fuse(cq.Solid.makeCylinder(D_DR / 2, S_Q, V(x, -S_Q, z_g + 0.9 * D_DR), EY))
gitter = gitter.cut(aussen)
teile["Schutzgitter"] = lok(gitter.clean())

# ---------------- Elektronikwanne (wie klappknoten.py)
wb, wl, wt, wa, ww = WANNE
T_DI, T_DE = 2.0, 3.0
z_de = -T_PL - SPALT
z_di = z_de - T_DE
z0 = z_di - wt
y0w = -wa - wl
teile["Reflexfolie"] = platte_lok(cq.Solid.makeBox(wb - 10, wl - 10, 0.5, V(-wb / 2 + 5, y0w + 5, z_de)))
teile["Wannendeckel"] = platte_lok(cq.Solid.makeBox(wb, wl, T_DE, V(-wb / 2, y0w, z_di)))
for k, (sx, sy) in enumerate([(-1, 0), (1, 0), (-1, 1), (1, 1)]):
    x, y = sx * (wb / 2 - 15), y0w + 15 + sy * (wl - 30)
    teile[f"Haltedom_{k+1}"] = platte_lok(cq.Solid.makeCylinder(6, SPALT - 0.5, V(x, y, z_de + 0.5), EZ))
rah = cq.Solid.makeBox(wb, wl, T_DI, V(-wb / 2, y0w, z_di - T_DI))
rah = rah.cut(cq.Solid.makeBox(wb - 2 * ww, wl - 2 * ww, T_DI + 1, V(-wb / 2 + ww, y0w + ww, z_di - T_DI - 0.5)))
teile["Wannendichtung"] = platte_lok(rah)
teile["Daemmung_PE_Schaum"] = platte_lok(cq.Solid.makeBox(wb - 2 * ww, wl - 2 * ww, 7.0, V(-wb / 2 + ww, y0w + ww, z_di - 7.0)))
wanne = cq.Solid.makeBox(wb, wl, wt - T_DI, V(-wb / 2, y0w, z0))
wanne = wanne.cut(cq.Solid.makeBox(wb - 2 * ww, wl - 2 * ww, wt, V(-wb / 2 + ww, y0w + ww, z0 + ww)))
teile["Druckausgleich_ePTFE"] = platte_lok(cq.Solid.makeCylinder(7, 6, V(-60, y0w + 25, z0 - 6), EZ))
wanne = wanne.cut(cq.Solid.makeCylinder(3, ww + 1, V(130, -230, z0 - 0.5), EZ))
teile["Elektronikwanne"] = platte_lok(wanne)
zb, yb = z0 + ww, y0w + ww
zo = z_di - 14.0
teile["Hauptplatine"] = platte_lok(cq.Solid.makeBox(220, 90, 1.6, V(-110, -160, zo - 1.6)))
for k, (x, y) in enumerate([(-100, -80), (100, -80), (-100, -150), (100, -150)]):
    teile[f"Abstandsbolzen_{k+1}"] = platte_lok(cq.Solid.makeCylinder(3, (zo - 1.6) - zb, V(x, y, zb), EZ))
for name, (x, y, dx, dy, dz) in {"PSoC_Edge": (-30, -125, 12, 12, 1.6), "SX1262_LoRa": (25, -125, 10, 10, 1.2),
                                  "ESP32C3_Modul": (-90, -150, 18, 13, 3.0), "MPPT_Lader": (60, -150, 10, 10, 1.4)}.items():
    teile[name] = platte_lok(cq.Solid.makeBox(dx, dy, dz, V(x, y, zo)))
# Akku: N_ZELL x LiFePO4 26650 liegend quer, auf 5 mm Schaum und Heizfolie, neben (unter) der Platine
R_Z, L_Z, B_Z = 13.1, 65.5, 27.0
xa = B_Z * N_ZELL / 2
teile["Akkuunterlage_Schaum"] = platte_lok(cq.Solid.makeBox(2 * xa + 6, 72, 5.0, V(-xa - 3, -249, zb)))
teile["Heizfolie"] = platte_lok(cq.Solid.makeBox(2 * xa, 66, 0.3, V(-xa, -246, zb + 5.0)))
za = zb + 5.3
akkus = [cq.Solid.makeCylinder(R_Z, L_Z, V(-xa + B_Z * (k + 0.5), -246 + 0.25, za + R_Z), EY) for k in range(N_ZELL)]
halter = cq.Solid.makeBox(2 * xa, 66, R_Z, V(-xa, -246, za))
for a_ in akkus:
    halter = halter.cut(a_)
teile["Akkuhalter"] = platte_lok(halter)
for k, a_ in enumerate(akkus):
    teile[f"Akku_LiFePO4_26650_{k+1}"] = platte_lok(a_)
teile["Pruef_Lautsprecher"] = platte_lok(cq.Solid.makeCylinder(13.5, 2.5, V(130, -230, zb), EZ))
# Regenhaube: Blech 1,5 mm, Winkel vor dem oberen Spaltende (Platte -> 20 mm unter den Deckel), Breite Wanne + 30
hb = (wb + 30) / 2
haube = cq.Solid.makeBox(2 * hb, 1.5, SPALT + T_DE + T_DI + 48, V(-hb, y0w + wl + 12, -T_PL - (SPALT + T_DE + T_DI + 48)))
haube = haube.fuse(cq.Solid.makeBox(2 * hb, 12.5, 1.5, V(-hb, y0w + wl + 1, -T_PL - (SPALT + T_DE + T_DI + 48))))
teile["Regenhaube"] = platte_lok(haube)

# ---------------- im aufgestellten Zustand: Antenne, Spreizseil
if not ZU:
    z_rt = P_S.z + R_RO                      # Oberkante Firstrohre
    kappe = cq.Solid.makeBox(430, 2 * abs(P_S.y) + 24, 1.5, V(-215, -abs(P_S.y) - 12, z_rt))
    steg = cq.Solid.makeBox(30, 16, z_rt - (H_A - R_ACH - 4), V(-15, -8, H_A - R_ACH - 4)).cut(zyl_x(R_ACH, -16, 16, 0, H_A))
    teile["Firstkappe"] = kappe.fuse(steg)
    teile["LoRa_Antenne"] = cq.Solid.makeCylinder(6, 120, V(0, 0, z_rt + 1.5), EZ)
    teile["GNSS_Patch"] = cq.Solid.makeBox(25, 25, 4, V(-112.5, -12.5, z_rt + 1.5))   # Option (GNSS.md)
    for xs in (-150, 150):   # Seil D4 unter den Querstreben, Enden in Seilschellen
        tag = 'r' if xs > 0 else 'l'
        pq = lok(cq.Vertex.makeVertex(xs, -S_Q, 0)).Center()           # Querstrebe Sued (Mitte)
        z_u = pq.z - R_RO                                               # Unterkante Querstrebe
        sch = cq.Solid.makeBox(12, 16, 9, V(xs - 6, pq.y - 8, z_u - 6)).cut(
            cq.Solid.makeCylinder(R_RO, 100, V(xs - 50, pq.y, pq.z), EX))
        teile[f"Seilschelle_S{tag}"] = sch
        teile[f"Seilschelle_N{tag}"] = sch.rotate(V(0, 0, 0), EZ, 180).translate(V(2 * xs, 0, 0))
        teile[f"Spreizseil_{tag}"] = zyl(2.0, V(xs, pq.y + 8, z_u - 3), V(xs, -pq.y - 8, z_u - 3))

# ---------------- Export
out = os.path.dirname(os.path.abspath(__file__))
name = "rahmenknoten_zu" if ZU else "rahmenknoten"
solids, snamen = [], []
for n, sh in teile.items():
    for so in sh.Solids():
        solids.append(so); snamen.append(n)
comp = cq.Compound.makeCompound(solids)
cq.exporters.export(comp, os.path.join(out, f"{name}.step"))
with open(os.path.join(out, f"{name}_teile.txt"), "w") as fh:
    for i, (n, so) in enumerate(zip(snamen, solids)):
        bb = so.BoundingBox()
        fh.write(f"{i+1:3d} {n:34s} V = {so.Volume()/1000:9.1f} cm3  bbox x {bb.xmin:7.1f}..{bb.xmax:7.1f}  "
                 f"y {bb.ymin:7.1f}..{bb.ymax:7.1f}  z {bb.zmin:7.1f}..{bb.zmax:7.1f}\n")
bb = comp.BoundingBox()
print(f"{name}: {len(teile)} Teile, {len(solids)} Koerper, Achshoehe {H_A:.1f} mm")
print(f"Huelle x {bb.xmin:.0f}..{bb.xmax:.0f}, y {bb.ymin:.0f}..{bb.ymax:.0f}, z {bb.zmin:.0f}..{bb.zmax:.0f} mm")
for n in teile:
    if n.endswith("_MEMS_Mikrofon"):
        c = teile[n].Center()
        print(f"  {n:24s} x {c.x:7.1f}  y {c.y:7.1f}  z {c.z:7.1f}")
