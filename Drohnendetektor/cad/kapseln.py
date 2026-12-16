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


def export(name, teile):
    asm = cq.Compound.makeCompound(list(teile.values()))
    cq.exporters.export(cq.Workplane().add(asm), os.path.join(D, f"{name}.step"))
    with open(os.path.join(D, f"{name}_teile.txt"), "w") as f:
        for i, (n, s) in enumerate(teile.items()):
            for k, _ in enumerate(s.Solids()):
                f.write(f"{i:2d} {n}\n")


if __name__ == "__main__":
    kennwerte = {}
    for name, fn in [("kapsel_A", konzept_a), ("kapsel_B", konzept_b), ("kapsel_C", konzept_c)]:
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
