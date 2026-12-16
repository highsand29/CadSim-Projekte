"""Drei Konzepte fuer die Mikrofonkapsel des Klapp-Knotens (CadQuery).

Alle drei Konzepte teilen denselben Innenteil ("Kapselkoerper"): Gehaeuse D16 aus ASA, Silikondichtung,
Mikrofonplatine D11,6 mit Bottom-Port-MEMS (3,5 x 2,65 x 1 mm, z. B. T5838 oder MSM261),
Schallkanal D1 durch die 2 mm dicke Stirnwand, ePTFE-Membran D7 in einer Senkung der Stirnwand.
Die Konzepte unterscheiden sich nur in der aufgeschnappten Frontkappe:

  A  Lochkappe mit Tropfkante   - Edelstahl/ASA-Kappe, 7 Loecher D0,8, Vorkammer 0,8 mm, Tropfschuerze 3,7 mm
  B  Windschutzhuelse mit Schaum - Huelse D30, Netzschaum (PU, 20 ppi) D26 x 8, Bodengitter, 6 Seitenfenster
  C  Sinterkuppel               - flache Kuppel D24 aus hydrophobem Sinter-PE (Wand 1,5), Traegerring

Einbaulage: Schallöffnung zeigt nach unten (-z). Masse in mm.
Ausgabe: kapsel_A.step, kapsel_B.step, kapsel_C.step (ein Koerper je Teil), kapsel_X_teile.txt,
kapseln_kennwerte.json (Luftvolumina und Flaechen fuer das Akustikmodell sim/kapsel_akustik.py).

Aufruf: python kapseln.py
"""
import json, math, os
import cadquery as cq

D = os.path.dirname(os.path.abspath(__file__))
V = cq.Vector

# ---------------- gemeinsame Masse
R_KO, H_KO = 8.0, 16.0          # Kapselkoerper aussen
R_BO, T_ST = 6.0, 2.0           # Bohrung innen, Stirnwand
R_PORT = 0.5                    # Schallkanal D1 in der Stirnwand
R_MEM, T_MEM = 3.5, 0.25        # ePTFE-Membran in Senkung (freie Flaeche D3 hinter Klebering)
R_PCB, T_PCB, R_PCBL = 5.8, 1.0, 0.4
T_DI = 0.5                      # Dichtung
WULST = (8.4, 4.0, 5.0)         # Schnappwulst r, z0, z1


def zyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def box(dx, dy, z0, z1, x=0.0, y=0.0):
    return cq.Solid.makeBox(dx, dy, z1 - z0, V(x - dx / 2, y - dy / 2, z0))


def ring_loecher(r_loch, z0, z1, ringe):
    """Lochbild: Mittelloch plus Ringe [(radius, anzahl), ...]."""
    s = zyl(r_loch, z0, z1)
    for rr, n in ringe:
        for k in range(n):
            a = 2 * math.pi * k / n
            s = s.fuse(zyl(r_loch, z0, z1, rr * math.cos(a), rr * math.sin(a)))
    return s


def kapselkoerper():
    t = {}
    ko = zyl(R_KO, 0, H_KO).cut(zyl(R_BO, T_ST, H_KO + 0.1)).cut(zyl(R_PORT, -0.1, T_ST + 0.1))
    ko = ko.cut(zyl(R_MEM, -0.1, T_MEM))                                   # Senkung fuer Membran
    ko = ko.fuse(zyl(WULST[0], WULST[1], WULST[2]).cut(zyl(R_KO - 0.5, WULST[1] - 0.1, WULST[2] + 0.1)))
    t["Kapselkoerper"] = ko
    t["Membran_ePTFE"] = zyl(R_MEM, 0, T_MEM).cut(zyl(R_PORT, -0.1, 0.0))  # Membran schliesst den Kanal
    z = T_ST
    t["Dichtung"] = zyl(R_PCB, z, z + T_DI).cut(zyl(R_PORT, z - 0.1, z + T_DI + 0.1)); z += T_DI
    t["Mikrofonplatine"] = zyl(R_PCB, z, z + T_PCB).cut(zyl(R_PCBL, z - 0.1, z + T_PCB + 0.1)); z += T_PCB
    t["MEMS_Mikrofon"] = box(3.5, 2.65, z, z + 1.0)
    t["Kabel"] = zyl(1.5, z, 32.0, x=4.0)
    t["Vergussdeckel"] = zyl(R_BO, 12.0, H_KO).cut(zyl(1.5, 11.9, H_KO + 0.1, x=4.0))
    return t


def nut(teil):
    """Nut fuer den Schnappwulst in einer Kappe mit Bohrung R_KO."""
    return teil.cut(zyl(WULST[0] + 0.05, WULST[1], WULST[2]))


# ---------------- A: Lochkappe mit Tropfkante
def konzept_a():
    t = kapselkoerper()
    r_vk, h_vk, t_pl, r_sch = 4.5, 0.8, 0.5, 7.5
    z_pl = -h_vk                                         # Unterseite Vorkammer
    k = zyl(9.5, z_pl - t_pl - 3.7, 6.0)
    k = k.cut(zyl(R_KO, 0.0, 6.1))                       # Sitz des Kapselkoerpers
    k = k.cut(zyl(r_vk, z_pl, 0.01))                     # Vorkammer
    k = k.cut(zyl(r_sch, z_pl - t_pl - 3.8, z_pl - t_pl))  # Tropfschuerze innen
    k = k.cut(ring_loecher(0.4, z_pl - t_pl - 0.1, z_pl + 0.1, [(2.2, 6)]))
    t["Lochkappe"] = nut(k)
    luft = {"V_vorkammer_mm3": math.pi * r_vk ** 2 * h_vk,
            "loecher": {"n": 7, "r_mm": 0.4, "l_mm": t_pl}}
    return t, luft


# ---------------- B: Windschutzhuelse mit Netzschaum
def konzept_b():
    t = kapselkoerper()
    r_au, r_sch, z_bo, t_bo = 15.0, 13.0, -10.5, 1.5
    z_sp = -1.0                                          # Distanzring zwischen Schaum und Kapsel
    h = zyl(r_au, z_bo, 6.0)
    h = h.cut(zyl(R_KO, 0.0, 6.1))
    h = h.cut(zyl(4.5, z_sp, 0.01))                      # Vorkammer im Distanzring
    h = h.cut(zyl(r_sch, z_bo + t_bo, z_sp))             # Schaumraum
    h = h.cut(ring_loecher(1.25, z_bo - 0.1, z_bo + t_bo + 0.1, [(4.5, 6), (9.0, 12)]))
    for k in range(6):                                   # Seitenfenster
        a = 360.0 * k / 6
        f = box(6.0, 5.0, -8.0, -2.5, x=r_sch + 1.0)    # radial durch die Wand
        h = h.cut(f.rotate(V(0, 0, 0), V(0, 0, 1), a))
    t["Windschutzhuelse"] = nut(h)
    t["Netzschaum"] = zyl(r_sch, z_bo + t_bo, z_sp)
    v_schaum = math.pi * r_sch ** 2 * (z_sp - z_bo - t_bo)
    luft = {"V_vorkammer_mm3": math.pi * 4.5 ** 2 * 1.0,
            "V_schaum_mm3": v_schaum, "schaum_dicke_mm": z_sp - z_bo - t_bo, "schaum_r_mm": r_sch,
            "A_einlass_mm2": 19 * math.pi * 1.25 ** 2 + 6 * 5.0 * 9.0}
    return t, luft


# ---------------- C: Sinterkuppel
def konzept_c():
    t = kapselkoerper()
    a, h_o, w = 12.0, 3.5, 1.5                           # Basisradius aussen, Stich aussen, Wandstaerke
    zc = (a ** 2 - h_o ** 2) / (2 * h_o)                 # Kugelmittelpunkt ueber der Basis
    R_o, R_i = zc + h_o, zc + h_o - w
    r_ib = math.sqrt(R_i ** 2 - zc ** 2)                 # Innenradius der Kuppel an der Basis
    zk = lambda R, r: zc - math.sqrt(R ** 2 - r ** 2)    # Kugelflaeche z(r)
    prof = (cq.Workplane("XZ").moveTo(0, -R_o + zc)
            .threePointArc((a / 2, zk(R_o, a / 2)), (a, 0)).lineTo(r_ib, 0)
            .threePointArc((r_ib / 2, zk(R_i, r_ib / 2)), (0, zk(R_i, 0))).close())
    t["Sinterkuppel"] = prof.revolve(360, (0, 0, 0), (0, 1, 0)).val()
    tr = zyl(a, 0.0, 6.0).cut(zyl(R_KO, -0.1, 6.1))
    t["Kuppeltraeger"] = nut(tr)
    h_i = R_i - zc
    luft = {"V_vorkammer_mm3": math.pi * h_i ** 2 * (3 * R_i - h_i) / 3,
            "A_sinter_mm2": 2 * math.pi * (R_o + R_i) / 2 * (h_o + h_i) / 2,
            "sinter_dicke_mm": w, "kuppel": {"R_aussen": R_o, "R_innen": R_i, "stich_innen": h_i, "r_innen_basis": r_ib}}
    return t, luft


# ---------------- D: Rohrkapsel (Einsatz im Rahmenrohr, nur der Sinterstopfen schaut heraus)
# Lokale Koordinaten: Rohrachse = x, Oeffnung nach -z, Rohr Innenradius r_i, Aussenradius r_a.
R_ST, R_STI, UEBER = 5.0, 2.2, 1.5     # Sinterstopfen D10, Vorkammer D4,4 (klein: kurze Laufzeit), Ueberstand
L_EIN = 44.0                           # Laenge des Einsatzes entlang der Rohrachse


def zyl_x(r, x0, x1, y=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def rohrkapsel(r_i=8.5, r_a=10.0, rohr=True, tropfring=False):
    """Konzept D: Einsatz (ASA) mit 2 O-Ringen im Rohr, radiale Tasche mit Membran, Dichtung, Mikrofonplatine,
    vergossen; Sinterstopfen D10 wird von aussen durch eine Bohrung D10,2 in der Rohrwand eingedrueckt (O-Ring,
    tauschbar). Die Vorkammer ist nur ueber den Stopfen offen, gegen das Rohrinnere dicht (keine Rohrresonanz).
    Rueckgabe (teile, luft); 'Rohrstueck' nur zur Darstellung (rohr=True)."""
    t = {}
    r_e = r_i - 0.1                                     # Einsatz mit 0,1 mm Spiel
    z_w = -r_i                                          # Rohrinnenwand unten
    z_sw0, z_sw1 = -r_i + 2.0, -r_i + 3.5               # Stirnwand der Tasche (1,5 mm), aussen Membran
    z_tip = -r_a - UEBER
    ein = zyl_x(r_e, -L_EIN / 2, L_EIN / 2)
    for xo in (-L_EIN / 2 + 4, L_EIN / 2 - 6):          # O-Ring-Nuten
        ein = ein.cut(zyl_x(r_e + 1, xo, xo + 2.0).cut(zyl_x(r_e - 1.2, xo - 1, xo + 3)))
    ein = ein.cut(zyl(R_ST, z_w - 1, z_sw0))             # Sitz des Stopfens (Presssitz)
    ein = ein.cut(zyl(R_PORT, z_sw0 - 0.1, z_sw1 + 0.1))  # Schallkanal D1
    ein = ein.cut(zyl(R_MEM, z_sw0 - 0.1, z_sw0 + T_MEM))  # Senkung fuer Membran
    ein = ein.cut(zyl(R_BO, z_sw1, r_e + 1))            # Tasche von oben fuer Platine + Verguss
    ein = ein.cut(box(L_EIN / 2 + 1, 3.4, 2.0, r_e + 1, x=L_EIN / 4 + 0.5))  # Kabelkanal zum Rohrende
    t["Rohreinsatz"] = ein
    for k, xo in enumerate((-L_EIN / 2 + 4, L_EIN / 2 - 6)):
        t[f"O_Ring_{k+1}"] = zyl_x(r_e + 0.1, xo, xo + 2.0).cut(zyl_x(r_e - 1.2, xo - 1, xo + 3))
    t["Membran_ePTFE"] = zyl(R_MEM, z_sw0, z_sw0 + T_MEM).cut(zyl(R_PORT, z_sw0 - 0.1, z_sw0 + T_MEM + 0.1))
    z = z_sw1
    t["Dichtung"] = zyl(R_PCB, z, z + T_DI).cut(zyl(R_PORT, z - 0.1, z + T_DI + 0.1)); z += T_DI
    t["Mikrofonplatine"] = zyl(R_PCB, z, z + T_PCB).cut(zyl(R_PCBL, z - 0.1, z + T_PCB + 0.1)); z += T_PCB
    t["MEMS_Mikrofon"] = box(3.5, 2.65, z, z + 1.0)
    t["Verguss"] = zyl(R_BO, z + 1.0, r_e).cut(box(3.5, 2.65, z, z + 1.0)).intersect(zyl_x(r_e, -L_EIN, L_EIN))
    # Sinterstopfen: Becher D10 (Presssitz im Einsatz), aussen flache Kuppel (Stich UEBER), Innenraum = Vorkammer;
    # O-Ring in einer Nut des Stopfens dichtet gegen die Rohrbohrung (kein Wasser in den Ringspalt)
    a, h = R_ST, UEBER
    Rk = (a ** 2 + h ** 2) / (2 * h)
    zk = -r_a + Rk - h                                  # Kugelmittelpunkt
    huelle = zyl(R_ST, -r_a, z_sw0).fuse(cq.Solid.makeSphere(Rk, V(0, 0, zk), angleDegrees1=-90).intersect(zyl(a, z_tip - 0.1, -r_a)))
    innen = zyl(R_STI, -r_a, z_sw0 + 0.1).fuse(
        cq.Solid.makeSphere(Rk - 1.5, V(0, 0, zk), angleDegrees1=-90).intersect(zyl(R_STI, z_tip, -r_a + 0.01)))
    z_or = (-r_a, -r_i)                                 # O-Ring in der Rohrwand
    st = huelle.cut(innen).cut(zyl(R_ST + 1, z_or[0] + 0.3, z_or[1] - 0.2).cut(zyl(R_ST - 0.6, -20, 0)))
    t["Sinterstopfen"] = st.clean()
    t["O_Ring_Stopfen"] = zyl(R_ST + 0.1, z_or[0] + 0.3, z_or[1] - 0.2).cut(zyl(R_ST - 0.6, -20, 0))
    v_vk = huelle.Volume() - t["Sinterstopfen"].Volume() - t["O_Ring_Stopfen"].intersect(huelle).Volume()
    if rohr:
        ro = zyl_x(r_a, -L_EIN / 2 - 10, L_EIN / 2 + 10).cut(zyl_x(r_i, -L_EIN, L_EIN))
        ro = ro.cut(zyl(R_ST + 0.1, -r_a - 1, -r_i + 0.5))    # Bohrung D10,2
        t["Rohrstueck"] = ro
    if tropfring:                                        # EPDM-Ring auf dem Rohr oberhalb der Oeffnung
        t["Tropfring"] = zyl_x(r_a + 3, -L_EIN / 2 - 2, -L_EIN / 2 + 2).cut(zyl_x(r_a, -L_EIN, L_EIN))
    a_ex = math.pi * (a ** 2 + h ** 2)                  # Kugelkappe aussen (frei liegende Sinterflaeche)
    a_in = math.pi * R_STI ** 2                         # Querschnitt der Vorkammer (innen wirksame Flaeche)
    luft = {"V_vorkammer_mm3": v_vk, "A_sinter_mm2": 0.5 * (a_ex + a_in), "A_sinter_aussen_mm2": a_ex, "sinter_dicke_mm": 1.5,
            "durchmesser_mm": 2 * R_ST, "rohr_r_innen_mm": r_i, "rohr_r_aussen_mm": r_a}
    return t, luft


def export(name, teile):
    asm = cq.Compound.makeCompound(list(teile.values()))
    cq.exporters.export(cq.Workplane().add(asm), os.path.join(D, f"{name}.step"))
    with open(os.path.join(D, f"{name}_teile.txt"), "w") as f:
        for i, (n, s) in enumerate(teile.items()):
            for k, _ in enumerate(s.Solids()):
                f.write(f"{i:2d} {n}\n")


if __name__ == "__main__":
    kennwerte = {}
    for name, fn in [("kapsel_A", konzept_a), ("kapsel_B", konzept_b), ("kapsel_C", konzept_c),
                     ("kapsel_D", lambda: rohrkapsel(tropfring=True))]:
        teile, luft = fn()
        export(name, teile)
        bb = cq.Compound.makeCompound(list(teile.values())).BoundingBox()
        luft["huelle_mm"] = [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)]
        luft["V_teile_mm3"] = {n: round(s.Volume(), 1) for n, s in teile.items()}
        kennwerte[name] = luft
        print(name, {k: v for k, v in luft.items() if k != "V_teile_mm3"})
    # gemeinsamer Rueckraum hinter der Membran: Kanal Stirnwand, Dichtung, Platinenloch, Mikrofon-Vorvolumen (1 mm3 Annahme)
    kennwerte["rueckraum"] = {"kanal": [R_PORT, T_ST - T_MEM], "dichtung": [R_PORT, T_DI], "platine": [R_PCBL, T_PCB],
                              "V_mems_mm3": 1.0, "r_membran_frei_mm": 1.5}
    json.dump(kennwerte, open(os.path.join(D, "kapseln_kennwerte.json"), "w"), indent=1)
