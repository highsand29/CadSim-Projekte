"""Hauptplatine als Schaltplan mit Linien (Rev. C, Rahmen-Knoten): gleiche Netzliste wie hauptplatine.py, feste Platzierung,
Leitungen per Router (linien.py). Ausgabe: hauptplatine_linien/ (KiCad-Projekt, PDF, ERC, Netzliste) und
Pruefung der KiCad-Netzliste gegen die Soll-Netzliste.
Aufruf: python hauptplatine_linien.py
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hauptplatine as HP
from linien import Plan, write_project, verify

POWER = {"GND", "VSOL", "VBAT", "V1V8", "V3V3", "V3V3_ESP", "V3V3_FK", "V1V8_MIC12", "V1V8_MIC34", "V1V8_MIC56",
         "VBAT_PIEZO", "V3V3_GNSS"}
E, P, A, F, G = HP.blaetter


# ---------------------------------------------------------------- Symbolvarianten fuer bessere Lesbarkeit
from kisch import Sym
PA_, IN_, BI_, PW_ = "passive", "input", "bidirectional", "power_in"
_vari = {
    "Q1": Sym("Q_PMOS_DS", left=[("D", PA_), ("G", IN_)], right=[("S", PA_)], prefix="Q"),
    "U13": Sym("W25Q128JW_R", left=[("/HOLD_IO3", BI_, "7"), ("/WP_IO2", BI_, "3"), ("DO_IO1", BI_, "2"),
                                    ("DI_IO0", BI_, "5"), ("/CS", IN_, "1"), ("CLK", IN_, "6")],
               right=[("GND", PW_, "4"), ("VCC", PW_, "8")], numbers=True),
    "J10": Sym("TC2050_SWD_R", left=[(n, PA_, k) for n, k in [("NC8", "8"), ("NC7", "7"), ("GNDDET", "9"),
                                                                ("GND2", "5"), ("GND", "3"), ("VTREF", "1"),
                                                                ("SWO", "6"), ("SWCLK", "4"), ("SWDIO", "2"),
                                                                ("nRESET", "10")]], prefix="J", numbers=True),
}
for sh in HP.blaetter:
    for prt in sh.parts:
        if prt.ref in _vari:
            prt.sym = _vari[prt.ref]


# ---------------------------------------------------------------- Energie, aufgeteilt auf 2 Blaetter (A3)
from kisch import Sheet as _Sheet
_E1 = {"J1", "F1", "Q1", "R1", "D1", "D2", "C1", "C2", "#FLG1", "#FLG2", "U1", "R2", "R3", "R4", "R5", "Q2", "R6",
       "C3", "C4", "R7", "R8", "D3", "C5", "Q3", "Q4", "L1", "R9", "C6", "C7", "C8", "R10", "R11", "J2", "#FLG3",
       "#FLG4", "#FLG5", "U2", "R12", "C9", "R13", "Q5", "Q6", "R14", "U3", "C10", "C11", "R15", "R16", "R17"}
E1 = _Sheet("Solar, Laden, Akku", "energie_laden.kicad_sch", [x for x in E.parts if x.ref in _E1], E.notes[:2] + [
    "Solar 32 Wp → Verpolschutz → MPPT-Lader BQ24650 (3 A) → VBAT (1S LiFePO4, 3 oder 6 × 26650 parallel); Akkuschutz und Fuel Gauge."])
E2 = _Sheet("Wandler und Lastschalter", "energie_wandler.kicad_sch", [x for x in E.parts if x.ref not in _E1],
            E.notes[:2] + ["1V8 (TPS62840) und 3V3 (TPS63900) immer an; Lastschalter für Verbraucher, Heizung, Messteiler."])


def energie1():
    p = Plan(E1, "A3")
    # Solareingang mit Verpolschutz
    p.at("J1", 22.86, 53.34, 180)
    p.h("F1", 43.18, 53.34, links="SOL_RAW")
    p.at("Q1", 68.58, 53.34)
    p.v("R1", 53.34, 68.58, oben="Q_VERPOL_G")
    p.h("D1", 68.58, 68.58, links="Q_VERPOL_G")
    for k, r in enumerate(["D2", "C1", "C2"]):
        p.v(r, 91.44 + k * 10.16, 63.5, oben="VSOL")
    p.at("#FLG1", 124.46, 50.8, 180)
    p.at("#FLG2", 137.16, 50.8, 0)
    # MPPT-Lader
    p.at("U1", 195.58, 88.9)
    p.v("R2", 157.48, 66.04, oben="VSOL")
    p.v("R3", 157.48, 86.36, oben="MPPSET")
    p.v("C3", 170.18, 119.38, oben="CHG_VREF")
    p.v("R4", 157.48, 119.38, oben="CHG_VREF")
    p.v("R5", 157.48, 137.16, oben="CHG_TS")
    p.at("Q2", 137.16, 132.08)
    p.v("R6", 119.38, 144.78, oben="LADESPERRE")
    p.v("R7", 101.6, 96.52, oben="V1V8")
    p.v("R8", 114.3, 96.52, oben="V1V8")
    p.v("C4", 215.9, 66.04, oben="CHG_REGN")
    p.h("D3", 231.14, 73.66, links="CHG_REGN")
    p.v("C5", 246.38, 81.28, oben="CHG_BTST")
    p.at("Q3", 271.78, 76.2)
    p.at("Q4", 271.78, 116.84)
    p.h("L1", 299.72, 96.52, links="CHG_PH")
    p.h("R9", 322.58, 96.52, links="CHG_SRP")
    p.h("C6", 322.58, 83.82, links="CHG_SRP")
    p.caprow(["C7", "C8"], 345.44, 111.76)
    p.v("R10", 220.98, 121.92, oben="VBAT")
    p.v("R11", 220.98, 139.7, oben="CHG_VFB")
    # Akku, Schutz, Fuel Gauge
    p.at("J2", 22.86, 205.74, 180)
    p.at("#FLG3", 45.72, 223.52, 180)
    p.at("#FLG4", 45.72, 172.72, 0)
    p.at("#FLG5", 66.04, 172.72, 0)
    p.at("U2", 91.44, 190.5)
    p.v("R12", 76.2, 175.26, oben="VBAT")
    p.v("C9", 66.04, 200.66, oben="PROT_VDD")
    p.v("R13", 78.74, 213.36, oben="PROT_VM")
    p.at("Q5", 124.46, 190.5)
    p.at("Q6", 124.46, 210.82)
    p.v("R14", 147.32, 228.6, oben="BAT_SENSE")
    p.at("U3", 200.66, 205.74)
    p.v("C10", 233.68, 190.5, oben="GAUGE_REG")
    p.v("C11", 172.72, 185.42, oben="VBAT")
    p.v("R15", 175.26, 233.68, oben="GAUGE_REG")
    p.v("R16", 175.26, 251.46, oben="GAUGE_TH")
    p.v("R17", 243.84, 228.6, oben="V1V8")
    return p


def energie2():
    p = Plan(E2, "A3")
    p.at("U4", 63.5, 50.8)
    p.v("R18", 40.64, 71.12, oben="BUCK_VSET")
    p.h("L2", 88.9, 50.8, links="BUCK_SW")
    p.caprow(["C12", "C13"], 58.42, 81.28)
    p.at("#FLG6", 101.6, 76.2, 180)
    p.at("U5", 63.5, 116.84)
    p.v("R19", 25.4, 147.32, oben="BB_CFG1")
    p.v("R20", 33.02, 147.32, oben="BB_CFG2")
    p.v("R21", 40.64, 147.32, oben="BB_CFG3")
    p.h("L3", 88.9, 109.22, links="BB_LX1")
    p.caprow(["C14", "C15"], 63.5, 154.94)
    # Heizung und Messteiler
    p.at("J3", 25.4, 195.58, 180)
    p.h("R22", 45.72, 213.36, links="HEIZ_EN")
    p.at("Q7", 71.12, 213.36)
    p.v("R23", 58.42, 228.6, oben="HEIZ_G")
    for k, (ra, rb, cc) in enumerate([("R24", "R25", "C16"), ("R26", "R27", "C17")]):
        x = 116.84 + k * 38.1
        p.v(ra, x, 195.58, oben="VSOL" if k == 0 else "VBAT")
        p.v(rb, x, 220.98)
        p.v(cc, x + 15.24, 220.98)
    # Lastschalter
    refs = [("U6", "C18"), ("U7", "C19"), ("U8", "C20"), ("U9", "C21"), ("U10", "C22"), ("U11", "C23")]
    for k, (u, c) in enumerate(refs):
        x, y = 172.72 + (k % 3) * 78.74, 60.96 + (k // 3) * 55.88
        p.at(u, x, y)
        p.v(c, x + 7.62, y + 22.86)
    return p


# ---------------------------------------------------------------- Prozessor (A3)
def prozessor():
    p = Plan(P, "A3")
    p.at("U12", 271.78, 48.26)
    p.h("L4", 180.34, 63.5, links="MCU_VSW")
    p.v("C24", 193.04, 73.66, oben="MCU_VCCD")
    p.caprow(["C25", "C26", "C27", "C28", "C29", "C30", "C31", "C32", "C33"], 25.4, 66.04)
    p.at("J10", 106.68, 154.94, 180)
    p.v("R28", 152.4, 119.38, oben="V1V8")
    p.v("C34", 162.56, 147.32, oben="MCU_XRES")
    p.v("Y1", 182.88, 167.64)
    p.v("C35", 172.72, 185.42, oben="ECO_IN")
    p.v("C36", 193.04, 185.42, oben="ECO_OUT")
    p.v("Y2", 210.82, 167.64)
    p.v("C37", 203.2, 185.42, oben="WCO_IN")
    p.v("C38", 223.52, 185.42, oben="WCO_OUT")
    p.at("U13", 254.0, 200.66 + 12.7, 180)
    p.v("R29", 279.4, 172.72, oben="V1V8")
    p.v("C39", 223.52, 223.52, oben="V1V8")
    return p


# ---------------------------------------------------------------- Audio (A3)
def audio():
    p = Plan(A, "A3")
    for k, (j, r, u, c1, c2) in enumerate([("J4", "R30", "U14", "C40", "C41"), ("J5", "R31", "U15", "C42", "C43"),
                                           ("J6", "R32", "U16", "C44", "C45")]):
        y = 50.8 + k * 63.5
        p.at(j, 175.26, y, 180)
        p.h(r, 76.2, y + 2.54 * 2)
        p.at(u, 124.46, y + 22.86)
        p.v(c1, 205.74, y + 7.62)
        p.v(c2, 215.9, y + 7.62)
    p.at("U17", 304.8, 66.04)
    p.caprow(["C46", "C47"], 279.4, 101.6)
    p.v("R33", 266.7, 86.36, oben="PIEZO_A")
    p.v("R34", 256.54, 86.36, oben="PIEZO_B")
    p.h("R50", 330.2, 63.5)
    p.h("R51", 330.2, 73.66)
    p.v("LS1", 358.14, 76.2, oben="PIEZO_P")
    return p


# ---------------------------------------------------------------- Funk und Sensoren (A3)
def funk():
    p = Plan(F, "A3")
    p.at("U18", 101.6, 66.04)
    p.h("L5", 132.08, 55.88, links="LORA_DCC")
    p.v("C48", 147.32, 66.04, oben="LORA_VREG")
    p.at("#FLG7", 154.94, 53.34, 0)
    p.caprow(["C49", "C50"], 40.64, 104.14)
    p.at("N1", 172.72, 76.2)
    p.at("J8", 218.44, 76.2)
    p.at("Y3", 91.44, 111.76)
    p.h("R35", 114.3, 119.38, links="LORA_TCXO_OUT")
    p.h("C51", 129.54, 127.0, links="LORA_TCXO_RC")
    p.at("U19", 101.6, 172.72)
    p.v("R36", 66.04, 162.56, oben="V3V3_ESP")
    p.v("C52", 66.04, 190.5, oben="ESP_EN")
    p.v("R37", 134.62, 157.48, oben="V3V3_ESP")
    p.v("R38", 144.78, 157.48, oben="V3V3_ESP")
    p.v("R39", 154.94, 157.48, oben="V3V3_ESP")
    p.caprow(["C53", "C54"], 81.28, 213.36)
    p.at("U20", 233.68, 160.02)
    p.v("C55", 203.2, 185.42, oben="IMU_C1")
    p.caprow(["C56"], 215.9, 205.74)
    p.v("R40", 276.86, 144.78, oben="V1V8")
    p.v("R41", 287.02, 144.78, oben="V1V8")
    for k, (r, c) in enumerate([("R42", "C57"), ("R43", "C58"), ("R44", "C59")]):
        x = 314.96 + k * 30.48
        p.v(r, x, 55.88, oben="NTC_EN")
        p.v(c, x + 12.7, 81.28)
    p.v("RT1", 375.92, 104.14, oben="ADC_NTC3")
    p.at("J7", 391.16, 200.66)
    for k, r in enumerate(["R45", "R46", "R47", "R48"]):
        p.h(r, 312.42, 190.5 + k * 7.62, links=["FK_TX", "FK_RX", "FK_EN", "FK_IRQ"][k])
    p.at("U21", 345.44, 236.22)
    p.v("R49", 368.3, 241.3, oben="FK_IRQ_J")
    p.v("C60", 370.84, 175.26, oben="V3V3_FK")
    return p


# ---------------------------------------------------------------- GNSS-Option (A3)
def gnss():
    p = Plan(G, "A3")
    p.at("U22", 76.2, 60.96)
    p.v("R52", 45.72, 83.82, oben="EN_GNSS")
    p.at("U23", 182.88, 106.68)
    p.caprow(["C61", "C62"], 109.22, 91.44)
    p.v("C63", 137.16, 142.24, oben="V1V8")
    p.v("R53", 124.46, 160.02, oben="V3V3_GNSS")
    p.v("R54", 241.3, 157.48, oben="GNSS_PPS")
    p.at("N2", 279.4, 116.84)
    p.at("J11", 335.28, 116.84)
    return p


if __name__ == "__main__":
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hauptplatine_linien")
    plans = [energie1(), energie2(), prozessor(), audio(), funk(), gnss()]
    sch, log = write_project(D, "hauptplatine", "Drohnendetektor Hauptplatine", plans, POWER,
                             company="Drohnendetektor Rahmen-Knoten", rev="C (Entwurf)", date="2026-12-23",
                             comments=["Entwurf, nicht geprüft", "Pinnummern ICs vorläufig"])
    print("\n".join(log))
    pdf = os.path.join(D, "hauptplatine.pdf")
    subprocess.run(["kicad-cli", "sch", "export", "pdf", "-o", pdf, sch], capture_output=True)
    rpt = os.path.join(D, "hauptplatine_erc.rpt")
    subprocess.run(["kicad-cli", "sch", "erc", "--severity-all", "-o", rpt, sch], capture_output=True)
    net = os.path.join(D, "hauptplatine.net")
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "-o", net, sch], capture_output=True)
    txt = open(rpt).read()
    print(txt.strip().splitlines()[-1])
    if "Errors 0  Warnings 0" not in txt:
        print(txt[:4000])
    fehlt, zuviel, ns, ni = verify(net, plans)
    print(f"Netzlistenvergleich: Soll {ns} Netze, KiCad {ni} Netze, fehlend {len(fehlt)}, abweichend {len(zuviel)}")
    for s in fehlt[:10]:
        print("  Soll nicht gefunden:", sorted(s))
    for s in zuviel[:10]:
        print("  KiCad zusätzlich:  ", sorted(s))
