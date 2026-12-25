"""Schaltplan Messaufbau Stufe 0 (Pico + 6 I2S-Mikrofone) -> messaufbau.kicad_sch, .pdf, .net, ERC."""
import os
import subprocess
import sys
B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(B, "..", "..", "elektronik"))
from kisch import FLAG, Part, R, C, Sheet, Sym, conn
from linien import Plan, verify, write_project

P = "passive"
PICO = Sym("Raspberry_Pi_Pico", left=[("3V3_OUT", P, "36"), ("GND", P, "3")],
           right=[(f"GP{g}", P, str(n)) for g, n in ((6, 9), (7, 10), (0, 1), (1, 2), (8, 11), (9, 12), (2, 4), (3, 5),
                                                     (10, 14), (11, 15), (4, 6), (5, 7))], prefix="U")
MIC = conn(5, "Kabel_Mikrofon", ["VMIC", "BCLK", "WS", "DOUT", "GND"], numbers=False)
nets = {"3V3_OUT": "V3V3_PICO", "GND": "GND"}
for m in range(6):
    nets[f"GP{m}"] = f"DATA{m + 1}"
for k in range(3):
    nets[f"GP{6 + 2 * k}"], nets[f"GP{7 + 2 * k}"] = f"BCLK_{k + 1}", f"WS_{k + 1}"
teile = [Part("U1", PICO, "Raspberry Pi Pico H", nets),
         Part("R19", R, "10", {"1": "V3V3_PICO", "2": "VMIC"}),
         Part("C1", C, "47µ/10V", {"1": "VMIC", "2": "GND"}), Part("C2", C, "100n", {"1": "VMIC", "2": "GND"}),
         Part("#FLG1", FLAG, "PWR_FLAG", {"pwr": "VMIC"}), Part("#FLG2", FLAG, "PWR_FLAG", {"pwr": "GND"})]
for m in range(6):
    k = m // 2 + 1
    teile += [Part(f"J{m + 1}", MIC, f"Mikrofon M{m + 1}", {"VMIC": "VMIC", "BCLK": f"BCLK_M{m + 1}", "WS": f"WS_M{m + 1}",
                                                           "DOUT": f"DATA{m + 1}", "GND": "GND"}),
              Part(f"R{2 * m + 1}", R, "68", {"1": f"BCLK_{k}", "2": f"BCLK_M{m + 1}"}),
              Part(f"R{2 * m + 2}", R, "68", {"1": f"WS_{k}", "2": f"WS_M{m + 1}"}),
              Part(f"R{13 + m}", R, "100k", {"1": f"DATA{m + 1}", "2": "GND"})]
blatt = Sheet("Sammelplatine", "sammelplatine.kicad_sch", teile, [
    "Am Mikrofonmodul: SEL (L/R) mit GND verbinden. Alle Mikrofone liefern den linken Kanal.",
    "Kabel: Netzwerkkabel Cat5e, höchstens 1 m. Je ein Adernpaar für BCLK+GND, WS+GND, DOUT+GND, VMIC+GND.",
    "Serienwiderstände 68 Ω dicht am Pico. Pico per Micro-USB an den Raspberry Pi 4 (Daten und Strom).",
    "Mikrofonmodule vertragen nur 3,3 V, nie an 5 V (VBUS) anschließen."])
p = Plan(blatt, "A3")
p.at("U1", 101.6, 116.84)
p.h("R19", 58.42, 71.12, links="VMIC")
p.caprow(["C1", "C2"], 33.02, 86.36)
p.at("#FLG1", 33.02, 119.38)
p.at("#FLG2", 50.8, 127.0, 180)
for m in range(6):
    y = 38.1 + 38.1 * m
    p.at(f"J{m + 1}", 340.36, y, 180)
    p.at(f"J{m + 1}", 340.36, y)
    p.h(f"R{2 * m + 1}", 264.16, y + 2.54, links=f"BCLK_{m // 2 + 1}")
    p.h(f"R{2 * m + 2}", 284.48, y + 5.08, links=f"WS_{m // 2 + 1}")
    p.v(f"R{13 + m}", 243.84, y + 17.78, oben=f"DATA{m + 1}")

if __name__ == "__main__":
    n = "messaufbau"
    sch, log = write_project(B, n, "Drohnendetektor Messaufbau Stufe 0", [p], {"GND", "VMIC"}, rev="A", date="2026-12-25",
                             company="Drohnendetektor", comments=["6 I2S-Mikrofone am Raspberry Pi Pico"])
    print("\n".join(log))
    for a in (["export", "pdf", "-o", f"{B}/{n}.pdf"], ["erc", "--severity-all", "-o", f"{B}/{n}_erc.rpt"],
              ["export", "netlist", "-o", f"{B}/{n}.net"]):
        subprocess.run(["kicad-cli", "sch", *a, sch], capture_output=True)
    print(open(f"{B}/{n}_erc.rpt").read()[-900:])
    fehlt, zuviel, ns, ni = verify(f"{B}/{n}.net", [p])
    print(f"Netzliste Soll {ns}, KiCad {ni}, fehlend {len(fehlt)}, abweichend {len(zuviel)}")
