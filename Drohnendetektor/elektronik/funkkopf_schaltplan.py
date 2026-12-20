"""Schaltplan Funkkopf (Funkpeilung 2,4/5,8 GHz) und Kapselplatine, Entwurf nach ELEKTRONIK.md Abschnitt 5 und 3.

Erzeugt mit kisch.py die KiCad-Projekte funkkopf/ und kapsel/ (Schaltplan, PDF, ERC, Netzliste, Stueckliste).
Aufruf: python funkkopf_schaltplan.py

Aufbau Funkkopf: 7 Sektorantennen je Band (6 seitlich + 1 oben) auf SP8T-Umschalter (Eingang 8 = 50-Ohm-Abschluss
fuer den Rauschboden); 2,4 GHz: SAW-Filter -> SX1280 als Pegelempfaenger; 5,8 GHz: Bandpass -> 2 LNA -> AD8317;
Kopf-MCU STM32G031 tastet den Detektor ab, schaltet die Antennen und meldet ueber UART an die Hauptplatine.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kisch import *

PW, PO, IN, OUT, BI, PA = "power_in", "power_out", "input", "output", "bidirectional", "passive"
HIN = "Pinnummern vorläufig – vor Layout gegen Datenblatt prüfen"

SP8T = Sym("SKY13418-485LF", left=[(f"RF{i}", PA) for i in range(1, 9)] + [("GND", PW)],
           right=[("RFC", PA), ("V1", IN), ("V2", IN), ("V3", IN), ("VDD", PW)])
PATCH = Sym("Patchantenne", left=[("FEED", PA)], right=[("GND", PA)], prefix="AE")
SAW = Sym("SAW_2400-2483", left=[("IN", PA), ("GND", PA)], right=[("OUT", PA)], prefix="FL")
BPF = Sym("BPF_5725-5875", left=[("IN", PA), ("GND", PA)], right=[("OUT", PA)], prefix="FL")
ANP = Sym("Anpassung", left=[("IN", PA), ("GND", PA)], right=[("OUT", PA)], prefix="N")
SX1280 = Sym("SX1280", left=[("VBAT", PW), ("VBAT_IO", PW), ("GND", PW), ("XTA", PA), ("XTB", PA), ("NSS", IN),
                             ("SCK", IN), ("MOSI", IN), ("MISO", OUT), ("NRESET", IN)],
             right=[("RFIO", PA), ("DCC_SW", PO), ("VREG", PW), ("VR_PA", PO), ("BUSY", OUT), ("DIO1", OUT),
                    ("DIO2", OUT), ("DIO3", OUT)])
LNA = Sym("BGAU1A10", left=[("RFIN", PA), ("VCC", PW), ("PON", IN), ("GND", PW)], right=[("RFOUT", PA)])
AD8317 = Sym("AD8317", left=[("INHI", PA), ("INLO", PA), ("VPOS", PW), ("COMM", PW)],
             right=[("VOUT", OUT), ("VSET", IN), ("CLPF", PA), ("TADJ", PA)])
MCU = Sym("STM32G031K8", left=[("VDD", PW), ("VSS", PW), ("NRST", IN), ("PA13 SWDIO", BI), ("PA14 SWCLK", IN),
                               ("PA0 ADC_IN0", IN), ("PA1 ADC_IN1", IN), ("PA2 USART2_TX", OUT),
                               ("PA3 USART2_RX", IN), ("PA15 IRQ", OUT)],
          right=[("PA4 SPI1_NSS", OUT), ("PA5 SPI1_SCK", OUT), ("PA6 SPI1_MISO", IN), ("PA7 SPI1_MOSI", OUT),
                 ("PB0 SX_BUSY", IN), ("PB1 SX_DIO1", IN), ("PA8 SX_NRESET", OUT),
                 ("PB3 SEL24_0", OUT), ("PB4 SEL24_1", OUT), ("PB5 SEL24_2", OUT),
                 ("PB6 SEL58_0", OUT), ("PB7 SEL58_1", OUT), ("PB8 SEL58_2", OUT), ("PB9 EN_58", OUT)])
TPS22917 = Sym("TPS22917", left=[("VIN", PW), ("ON", IN), ("GND", PW)], right=[("VOUT", PO), ("QOD", PA), ("CT", PA)])
J_HB = conn(6, "Conn_Hauptplatine", ["3V3", "GND", "RX", "TX", "NRST", "IRQ"])
J_SWD = conn(6, "TC2030_SWD", ["VCC", "SWDIO", "NRST", "SWCLK", "GND", "SWO"])

n = {}


def nxt(p):
    n[p] = n.get(p, 0) + 1
    return f"{p}{n[p]}"


def r(val, a, b, fp="0402", note=""):
    return Part(nxt("R"), R, val, {"1": a, "2": b}, fp, note)


def c(val, a, b="GND", fp="0402", note=""):
    return Part(nxt("C"), C, val, {"1": a, "2": b}, fp, note)


def flag(net):
    return Part(nxt("#FLG"), FLAG, "PWR_FLAG", {"pwr": net})


SEKT = ["S1", "S2", "S3", "S4", "S5", "S6", "OBEN"]

# ---------------------------------------------------------------- Blatt 1: Antennen und Umschalter
ANT = []
for band, cdc, sel, sw in [("24", "10p", "SEL24", "SW24"), ("58", "2p2", "SEL58", "SW58")]:
    for i, s in enumerate(SEKT):
        ANT += [Part(nxt("AE"), PATCH, f"Patch {'2,4' if band == '24' else '5,8'} GHz {s}",
                     {"FEED": f"ANT{band}_{s}", "GND": "GND"},
                     "Antennenplatine" if s != "OBEN" else "Deckplatine",
                     "Koax/Mikrostreifen zur Basisplatine, Längen je Band gleich"),
                c(cdc, f"ANT{band}_{s}", f"{sw}_RF{i+1}", note="DC-Sperre")]
    ANT += [c(cdc, f"{sw}_RF8", f"{sw}_TERM", note="DC-Sperre"),
            r("49,9 (HF-Abschluss)", f"{sw}_TERM", "GND", note="Referenzeingang: Rauschboden"),
            Part(nxt("U"), SP8T, f"SKY13418-485LF ({'2,4' if band == '24' else '5,8'} GHz)", {
                **{f"RF{i}": f"{sw}_RF{i}" for i in range(1, 9)}, "GND": "GND", "RFC": f"{sw}_RFC",
                "V1": f"{sel}_0", "V2": f"{sel}_1", "V3": f"{sel}_2", "VDD": "V3V3"}, "QFN-20 4×4",
                 "Steuerpegel/VDD gegen Datenblatt prüfen (ggf. 1,8-V-Variante); " + HIN),
            c("100n", "V3V3"),
            c(cdc, f"{sw}_RFC", f"{sw}_OUT", note="DC-Sperre")]

# ---------------------------------------------------------------- Blatt 2: Empfaenger
RX = [
    Part(nxt("FL"), SAW, "SAW-Bandpass 2400–2483,5 MHz", {"IN": "SW24_OUT", "GND": "GND", "OUT": "RX24_SAW"},
         "1,4×1,1", "unterdrückt LTE B7/B40"),
    Part(nxt("N"), ANP, "Anpassung SX1280 RFIO", {"IN": "RX24_SAW", "GND": "GND", "OUT": "SX_RFIO"}, "diskret",
         "nach Semtech-Referenzdesign SX1280 (nur Empfang, kein PA-Zweig)"),
    Part(nxt("U"), SX1280, "SX1280 (Pegelempfänger 2,4 GHz)", {
        "VBAT": "V3V3", "VBAT_IO": "V3V3", "GND": "GND", "XTA": "SX_XTA", "XTB": "SX_XTB", "NSS": "SX_NSS",
        "SCK": "SX_SCK", "MOSI": "SX_MOSI", "MISO": "SX_MISO", "NRESET": "SX_NRESET", "RFIO": "SX_RFIO",
        "DCC_SW": "SX_DCC", "VREG": "SX_VREG", "VR_PA": "NC", "BUSY": "SX_BUSY", "DIO1": "SX_DIO1",
        "DIO2": "NC", "DIO3": "NC"}, "QFN-24 4×4", "RSSI je Kanal, ELRS-Pakete; " + HIN),
    Part(nxt("Y"), Yq, "52 MHz", {"1": "SX_XTA", "2": "SX_XTB"}, "2016", "Lastkapazität intern (Datenblatt)"),
    Part(nxt("L"), L, "15 µH (DC-DC)", {"1": "SX_DCC", "2": "SX_VREG"}, "0805"),
    c("470n", "SX_VREG"), flag("SX_VREG"), c("10µ", "V3V3", fp="0603"), c("100n", "V3V3"),
    # 5,8 GHz
    Part(nxt("FL"), BPF, "Bandpass 5725–5875 MHz", {"IN": "SW58_OUT", "GND": "GND", "OUT": "RX58_BPF"},
         "LTCC 2,0×1,25"),
    Part(nxt("U"), LNA, "BGAU1A10 (LNA 1)", {"RFIN": "LNA1_IN", "VCC": "V3V3_58", "PON": "V3V3_58", "GND": "GND",
                                              "RFOUT": "LNA1_OUT"}, "TSNP-6", "Anpassung/DC-Sperren nach Datenblatt; " + HIN),
    c("1p5", "RX58_BPF", "LNA1_IN", note="DC-Sperre"),
    c("1p5", "LNA1_OUT", "LNA2_IN", note="DC-Sperre"),
    Part(nxt("U"), LNA, "BGAU1A10 (LNA 2)", {"RFIN": "LNA2_IN", "VCC": "V3V3_58", "PON": "V3V3_58", "GND": "GND",
                                              "RFOUT": "LNA2_OUT"}, "TSNP-6", HIN),
    c("1p5", "LNA2_OUT", "DET_INHI", note="DC-Sperre"),
    Part(nxt("U"), AD8317, "AD8317 (Log-Detektor)", {"INHI": "DET_INHI", "INLO": "DET_INLO", "VPOS": "V3V3_58",
                                                       "COMM": "GND", "VOUT": "DET58", "VSET": "DET58",
                                                       "CLPF": "DET_CLPF", "TADJ": "DET_TADJ"}, "LFCSP-8 2×3",
         "Messbetrieb (VOUT=VSET); " + HIN),
    r("52,3", "DET_INHI", "DET_INLO", note="Eingangsabschluss nach Datenblatt"),
    c("1p5", "DET_INLO", note="AC-Masse INLO"),
    c("offen", "DET_CLPF", note="Videobandbreite: ohne C ca. 10 MHz, für 2 MS/s ggf. 10–22 pF"),
    r("TADJ", "DET_TADJ", "GND", note="Temperaturabgleich bei 5,8 GHz nach Datenblatt"),
    c("1µ", "V3V3_58"), c("100n", "V3V3_58"), c("100n", "V3V3_58"),
    r("100", "DET58", "ADC_DET58"), c("1n", "ADC_DET58", note="Antialiasing"),
]

# ---------------------------------------------------------------- Blatt 3: MCU und Versorgung
M = [
    Part("J1", J_HB, "Kabel zur Hauptplatine (J7)", {"3V3": "V3V3_IN", "GND": "GND", "RX": "UART_RX_J",
                                                     "TX": "UART_TX_J", "NRST": "NRST_J", "IRQ": "IRQ_J"},
         "JST GH 6-pol.", "Kabel durch die Kabelverschraubung M12"),
    flag("V3V3_IN"), flag("GND"),
    Part(nxt("FB"), FB, "Ferrit 600 Ω@100 MHz", {"1": "V3V3_IN", "2": "V3V3"}, "0603"),
    c("10µ", "V3V3_IN", fp="0603"), c("10µ", "V3V3", fp="0603"), flag("V3V3"),
    Part(nxt("D"), TVS, "ESD 3,3 V", {"A": "GND", "K": "V3V3_IN"}, "SOD-882"),
    r("47", "UART_RX_J", "UART_RX"), r("47", "UART_TX", "UART_TX_J"), r("47", "IRQ", "IRQ_J"),
    r("1k", "NRST_J", "NRST", note="Hauptplatine hält den Kopf im Reset (EN)"),
    r("10k", "V3V3", "NRST"), c("100n", "NRST"),
    Part(nxt("U"), MCU, "STM32G031K8 (Kopf-MCU)", {
        "VDD": "V3V3", "VSS": "GND", "NRST": "NRST", "PA13 SWDIO": "SWDIO", "PA14 SWCLK": "SWCLK",
        "PA0 ADC_IN0": "ADC_DET58", "PA1 ADC_IN1": "ADC_TEMP", "PA2 USART2_TX": "UART_TX", "PA3 USART2_RX": "UART_RX",
        "PA15 IRQ": "IRQ", "PA4 SPI1_NSS": "SX_NSS", "PA5 SPI1_SCK": "SX_SCK", "PA6 SPI1_MISO": "SX_MISO",
        "PA7 SPI1_MOSI": "SX_MOSI", "PB0 SX_BUSY": "SX_BUSY", "PB1 SX_DIO1": "SX_DIO1", "PA8 SX_NRESET": "SX_NRESET",
        "PB3 SEL24_0": "SEL24_0", "PB4 SEL24_1": "SEL24_1", "PB5 SEL24_2": "SEL24_2", "PB6 SEL58_0": "SEL58_0",
        "PB7 SEL58_1": "SEL58_1", "PB8 SEL58_2": "SEL58_2", "PB9 EN_58": "EN_58"}, "LQFP-32",
         "ADC 2,5 MS/s; Portnamen nach Funktion gewählt, Zuordnung mit CubeMX prüfen; " + HIN),
    c("4µ7", "V3V3", fp="0603"), c("100n", "V3V3"), c("100n", "V3V3"),
    Part(nxt("RT"), Sym("NTC_10k", left=[("1", PA)], right=[("2", PA)], prefix="RT", kind="R"), "NTC 10k (Kopf)",
         {"1": "ADC_TEMP", "2": "GND"}, "0402", "Temperaturgang der Antennenpegel"),
    r("10k 0,1 %", "V3V3", "ADC_TEMP"),
    Part("J2", J_SWD, "Tag-Connect TC2030 (SWD)", {"VCC": "V3V3", "SWDIO": "SWDIO", "NRST": "NRST", "SWCLK": "SWCLK",
                                                   "GND": "GND", "SWO": "NC"}, "TC2030-IDC-NL Pads"),
    Part(nxt("U"), TPS22917, "TPS22917 (5,8-GHz-Kette)", {"VIN": "V3V3", "ON": "EN_58", "GND": "GND",
                                                          "VOUT": "V3V3_58", "QOD": "V3V3_58", "CT": "NC"},
         "SOT-23-6", "5,8-GHz-Kette nur während der Messfenster an (115 mW); " + HIN),
    r("100k", "EN_58", "GND"),
]

NOTE = ["ENTWURF – Pinnummern der ICs sind Platzhalter (Pins nach Funktion benannt); vor dem Layout gegen Datenblätter prüfen.",
        "Netze mit gleichem Namen sind verbunden. HF-Leitungen 50 Ω, Anpassungen nach Referenzdesigns (ELEKTRONIK.md, Abschnitt 5)."]
FK = [
    Sheet("Antennen und Umschalter", "antennen.kicad_sch", ANT, NOTE + [
        "Je Band 7 Patches (6 Sektoren + oben) an SP8T; Eingang 8 = 50-Ω-Abschluss (Rauschboden). Umschalten je Antenne ca. 50 µs."]),
    Sheet("Empfänger", "empfaenger.kicad_sch", RX, NOTE + [
        "2,4 GHz: SAW → SX1280 (RSSI, ca. 1,6 MHz Bandbreite).  5,8 GHz: Bandpass → 2 × BGAU1A10 → AD8317 → ADC der Kopf-MCU."]),
    Sheet("MCU und Versorgung", "mcu_versorgung.kicad_sch", M, NOTE + [
        "STM32G031: Antennenwahl, Abtastung, Merkmale; UART 1 Mbit/s zur Hauptplatine. Versorgung 3V3 über Lastschalter der Hauptplatine."]),
]

# ---------------------------------------------------------------- Kapselplatine
MIC = Sym("IM72D128VV01", left=[("VDD", PW, "2"), ("GND", PW, "5"), ("LR", IN, "4")],
          right=[("DATA", OUT, "1"), ("CLOCK", IN, "3")], numbers=True)
JP3 = Sym("Loetbruecke_3", left=[("A_GND", PA, "1"), ("MITTE", PA, "2")], right=[("B_VDD", PA, "3")], prefix="JP",
          numbers=True)
J_KAP = conn(4, "Conn_Kapsel", ["VDD", "GND", "CLK", "DATA"])
n.clear()
KAP = [
    Part(nxt("U"), MIC, "IM72D128VV01", {"VDD": "VDD", "GND": "GND", "LR": "LR", "DATA": "DATA", "CLOCK": "CLK"},
         "PG-LLGA-5-3 (4×3 mm)", "Schallöffnung nach Datenblatt, Platinenloch unter der Öffnung"),
    c("100n", "VDD"), c("1µ", "VDD"),
    Part(nxt("JP"), JP3, "LR-Wahl", {"A_GND": "GND", "MITTE": "LR", "B_VDD": "VDD"}, "Lötbrücke 3-pol.",
         "Mikrofon A eines Paars: GND (linker Kanal), B: VDD"),
    Part("J1", J_KAP, "Kabel zur Hauptplatine", {"VDD": "VDD", "GND": "GND", "CLK": "CLK", "DATA": "DATA"},
         "Lötpads", "4 Adern geschirmt, Schirm an GND"),
    flag("VDD"), flag("GND"),
]
KAPSEL = [Sheet("Kapselplatine", "kapsel_mic.kicad_sch", KAP, [
    "ENTWURF – Kapselplatine Ø12 mm, 2 Lagen, je Mikrofon eine (6 Stück je Knoten).",
    "Pinnummern IM72D128VV01 nach Datenblatt (1 DATA, 2 VDD, 3 CLOCK, 4 LR, 5 GND)."], paper="A4")]

if __name__ == "__main__":
    B = os.path.dirname(os.path.abspath(__file__))
    for proj, title, sheets in [("funkkopf", "Drohnendetektor Funkkopf", FK), ("kapsel", "Drohnendetektor Kapselplatine", KAPSEL)]:
        D = os.path.join(B, proj)
        sch = write_project(D, proj, title, sheets, rev="A (Entwurf)", company="Drohnendetektor Klapp-Knoten",
                            comments=["Entwurf, nicht geprüft", "Pinnummern ICs vorläufig"])
        r1, r2, rpt = export(sch)
        txt = open(rpt).read()
        print(proj, "PDF", r1.returncode, "|", txt.strip().splitlines()[-1])
        if "Errors 0  Warnings 0" not in txt:
            print(txt[-2500:])
        print("Bauteile:", stueckliste(sheets, os.path.join(D, f"{proj}_stueckliste.csv")))
