"""Funkkopf und Kapselplatine als Schaltplan mit Linien (Rev. B): gleiche Netzliste wie funkkopf_schaltplan.py,
feste Platzierung, Leitungen per Router (linien.py), Pruefung der KiCad-Netzliste gegen die Soll-Netzliste.
Aufruf: python funkkopf_linien.py  ->  funkkopf_linien/, kapsel_linien/
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import funkkopf_schaltplan as FKS
from kisch import Sym
from linien import Plan, write_project, verify

PA, IN, OUT, BI, PW, PO = "passive", "input", "output", "bidirectional", "power_in", "power_out"
ANT, RX, MCU = FKS.FK
KAP = FKS.KAPSEL[0]

# Symbolvarianten (gleiche Pinnamen, andere Anordnung) fuer einen Signalfluss von links nach rechts
SX_V = Sym("SX1280_R", left=[("RFIO", PA), ("XTA", PA), ("XTB", PA), ("VBAT", PW), ("VBAT_IO", PW), ("GND", PW)],
           right=[("NSS", IN), ("SCK", IN), ("MOSI", IN), ("MISO", OUT), ("NRESET", IN), ("BUSY", OUT),
                  ("DIO1", OUT), ("DIO2", OUT), ("DIO3", OUT), ("DCC_SW", PO), ("VREG", PW), ("VR_PA", PO)])
for prt in RX.parts:
    if prt.ref == "U3":
        prt.sym = SX_V

POWER_FK = {"GND", "V3V3", "V3V3_58", "V3V3_IN"}


def antennen():
    p = Plan(ANT, "A3")
    for band, (x0, u, c8, r1, c9, c10) in enumerate([(0, "U1", "C8", "R1", "C9", "C10"),
                                                      (200.66, "U2", "C18", "R2", "C19", "C20")]):
        for k in range(7):
            ae, cc = f"AE{band * 7 + k + 1}", f"C{band * 10 + k + 1}"
            y = 53.34 + k * 15.24
            p.at(ae, x0 + 30.48, y, 180)
            p.h(cc, x0 + 66.04, y)
        p.at(u, x0 + 127.0, 83.82)
        p.h(c8, x0 + 88.9, 167.64, links=f"SW{'24' if band == 0 else '58'}_RF8")
        p.v(r1, x0 + 101.6, 180.34)
        p.caprow([c9], x0 + 154.94, 124.46)
        p.h(c10, x0 + 162.56, 83.82, links=f"SW{'24' if band == 0 else '58'}_RFC")
    return p


def empfaenger():
    p = Plan(RX, "A3")
    # 2,4 GHz
    p.at("FL1", 45.72, 63.5)
    p.at("N1", 93.98, 63.5)
    p.at("U3", 160.02, 63.5)
    p.v("Y1", 124.46, 83.82)
    p.h("L1", 213.36, 106.68, links="SX_DCC")
    p.v("C21", 228.6, 119.38, oben="SX_VREG")
    p.at("#FLG1", 241.3, 104.14, 0)
    p.caprow(["C22", "C23"], 88.9, 101.6)
    # 5,8 GHz
    p.at("FL2", 33.02, 162.56)
    p.h("C24", 63.5, 162.56, links="RX58_BPF")
    p.at("U4", 99.06, 162.56)
    p.h("C25", 132.08, 162.56, links="LNA1_OUT")
    p.at("U5", 167.64, 162.56)
    p.h("C26", 200.66, 162.56, links="LNA2_OUT")
    p.at("U6", 246.38, 162.56)
    p.v("R3", 218.44, 182.88, oben="DET_INHI")
    p.v("C27", 218.44, 205.74, oben="DET_INLO")
    p.v("C28", 287.02, 187.96, oben="DET_CLPF")
    p.v("R4", 299.72, 187.96, oben="DET_TADJ")
    p.h("R5", 304.8, 157.48, links="DET58")
    p.v("C32", 320.04, 175.26, oben="ADC_DET58")
    p.caprow(["C29", "C30", "C31"], 101.6, 205.74)
    return p


def mcu():
    p = Plan(MCU, "A3")
    p.at("J1", 22.86, 83.82, 180)
    p.at("#FLG2", 50.8, 106.68, 180)
    p.at("#FLG3", 63.5, 106.68, 0)
    p.h("FB1", 63.5, 124.46, links="V3V3_IN")
    p.caprow(["C33", "C34"], 45.72, 139.7)
    p.at("#FLG4", 88.9, 116.84, 180)
    p.v("D1", 33.02, 139.7, oben="V3V3_IN")
    for k, (r, l) in enumerate([("R8", "IRQ_J"), ("R9", "NRST_J"), ("R7", "UART_TX_J"), ("R6", "UART_RX_J")]):
        p.h(r, 76.2, 55.88 + k * 7.62, links=l)
    p.v("R10", 129.54, 50.8, oben="V3V3")
    p.v("C35", 116.84, 101.6, oben="NRST")
    p.at("U7", 205.74, 60.96)
    p.caprow(["C36", "C37", "C38"], 132.08, 162.56)
    p.v("R11", 157.48, 99.06, oben="V3V3")
    p.v("RT1", 157.48, 121.92, oben="ADC_TEMP")
    p.at("J2", 129.54, 132.08, 180)
    p.at("U8", 287.02, 154.94)
    p.v("R12", 259.08, 172.72, oben="EN_58")
    return p


def kapsel():
    p = Plan(KAP, "A4")
    p.at("J1", 33.02, 71.12, 180)
    p.at("U1", 116.84, 63.5)
    p.at("JP1", 116.84, 101.6)
    p.caprow(["C1", "C2"], 160.02, 76.2)
    p.at("#FLG1", 63.5, 101.6, 180)
    p.at("#FLG2", 76.2, 101.6, 0)
    return p


def bauen(name, title, plans, power, D):
    sch, log = write_project(D, name, title, plans, power, company="Drohnendetektor Klapp-Knoten",
                             comments=["Entwurf, nicht geprüft", "Pinnummern ICs vorläufig"])
    print("\n".join(log))
    subprocess.run(["kicad-cli", "sch", "export", "pdf", "-o", os.path.join(D, f"{name}.pdf"), sch], capture_output=True)
    rpt = os.path.join(D, f"{name}_erc.rpt")
    subprocess.run(["kicad-cli", "sch", "erc", "--severity-all", "-o", rpt, sch], capture_output=True)
    net = os.path.join(D, f"{name}.net")
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "-o", net, sch], capture_output=True)
    txt = open(rpt).read()
    print(name, txt.strip().splitlines()[-1])
    if "Errors 0  Warnings 0" not in txt:
        print(txt[:3000])
    fehlt, zuviel, ns, ni = verify(net, plans)
    print(f"{name}: Netzlistenvergleich Soll {ns}, KiCad {ni}, fehlend {len(fehlt)}, abweichend {len(zuviel)}")
    for s in fehlt[:8]:
        print("  Soll nicht gefunden:", sorted(s))
    for s in zuviel[:8]:
        print("  KiCad zusätzlich:  ", sorted(s))
    return not fehlt and not zuviel


if __name__ == "__main__":
    B = os.path.dirname(os.path.abspath(__file__))
    ok1 = bauen("funkkopf", "Drohnendetektor Funkkopf", [antennen(), empfaenger(), mcu()], POWER_FK,
                os.path.join(B, "funkkopf_linien"))
    ok2 = bauen("kapsel", "Drohnendetektor Kapselplatine", [kapsel()], {"GND", "VDD"}, os.path.join(B, "kapsel_linien"))
    print("OK" if ok1 and ok2 else "FEHLER")
