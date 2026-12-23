"""Schaltplan Hauptplatine Rahmen-Knoten (Drohnendetektor), Entwurf V3 nach ELEKTRONIK.md.

Rev. C (Rahmen-Knoten): Solar 32 Wp / 12-V-Modul (Vmp ca. 18 V), Ladestrom ca. 3 A, Akku 3 oder 6 x LiFePO4 26650,
GNSS-Option (u-blox MAX-M10S, aktive Antenne in der Firstkappe) auf eigenem Blatt.

Erzeugt mit kisch.py ein KiCad-Projekt in hauptplatine/ (Schaltplan, PDF, ERC-Bericht, Netzliste, Stueckliste).
Aufruf: python hauptplatine.py

Stand: Entwurf. Pinnummern der ICs sind Platzhalter (Symbole nach Funktion, Nummern ausgeblendet), ausser
W25Q128JW (SOIC-8) und den Steckverbindern. Bauteilwerte sind Startwerte; vor dem Layout gegen die
Datenblaetter und die Referenzdesigns pruefen (siehe Hinweise auf den Blaettern).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kisch import *

PW, PO, IN, OUT, BI, PA, OC = "power_in", "power_out", "input", "output", "bidirectional", "passive", "open_collector"
HIN = "Pinnummern vorläufig – vor Layout gegen Datenblatt prüfen"

# ---------------------------------------------------------------- Symbole
BQ24650 = Sym("BQ24650", left=[("VCC", PW), ("MPPSET", IN), ("TS", IN), ("TERM_EN", IN), ("VREF", PO),
                               ("STAT1", OC), ("STAT2", OC), ("GND", PW)],
              right=[("REGN", PO), ("BTST", PA), ("HIDRV", OUT), ("PH", PA), ("LODRV", OUT), ("SRP", IN),
                     ("SRN", IN), ("VFB", IN)])
SCHUTZ = Sym("Schutz_1S_LiFePO4", left=[("VDD", PW), ("VSS", PW), ("VM", IN)], right=[("DO", OUT), ("CO", OUT)])
MAX17260 = Sym("MAX17260", left=[("BATT", PW), ("CSP", IN), ("CSN", IN), ("TH", IN), ("GND", PW)],
               right=[("REG", PO), ("SCL", IN), ("SDA", BI), ("ALRT", OC)])
TPS62840 = Sym("TPS62840", left=[("VIN", PW), ("EN", IN), ("MODE", IN), ("VSET", PA), ("GND", PW)],
               right=[("SW", PO), ("VOS", IN)])
TPS63900 = Sym("TPS63900", left=[("VIN", PW), ("EN", IN), ("CFG1", PA), ("CFG2", PA), ("CFG3", PA), ("SEL", IN),
                                 ("GND", PW)],
               right=[("LX1", PA), ("LX2", PA), ("VOUT", PO)])
TPS22917 = Sym("TPS22917", left=[("VIN", PW), ("ON", IN), ("GND", PW)], right=[("VOUT", PO), ("QOD", PA), ("CT", PA)])

PSOC = Sym("PSE833_PSoC_Edge_E83", left=[
    ("VBAT", PW), ("VDDD_1V8", PW), ("VDDA_1V8", PW), ("VDDIO_1V8", PW), ("VDDIO6_3V3", PW), ("VDDQ_SMIF_1V8", PW),
    ("VCCD", PO), ("VSW_BUCK", PA), ("VSS", PW),
    ("XRES", IN), ("SWDIO", BI), ("SWCLK", IN), ("SWO", OUT),
    ("ECO_IN", IN), ("ECO_OUT", OUT), ("WCO_IN", IN), ("WCO_OUT", OUT),
    ("SMIF_CLK", OUT), ("SMIF_CS", OUT), ("SMIF_IO0", BI), ("SMIF_IO1", BI), ("SMIF_IO2", BI), ("SMIF_IO3", BI),
    ("P8.0 SCB0_SCL", BI), ("P8.1 SCB0_SDA", BI)],
    right=[
    ("P14.1 PDM0_CLK", OUT), ("P14.4 PDM0_DATA", IN), ("P8.2 PDM2_CLK", OUT), ("P8.4 PDM2_DATA", IN),
    ("P9.2 PDM4_CLK", OUT), ("P9.3 PDM4_DATA", IN),
    ("P16/17 LORA_SCK", OUT), ("P16/17 LORA_MOSI", OUT), ("P16/17 LORA_MISO", IN), ("P16/17 LORA_NSS", OUT),
    ("P16/17 LORA_BUSY", IN), ("P16/17 LORA_DIO1", IN), ("P16/17 LORA_NRST", OUT),
    ("P16/17 ESP_TX", OUT), ("P16/17 ESP_RX", IN), ("P16/17 ESP_EN", OUT), ("P16/17 ESP_BOOT", OUT),
    ("P16/17 FK_TX", OUT), ("P16/17 FK_RX", IN), ("P16/17 FK_EN", OUT), ("P16/17 FK_IRQ", IN),
    ("GPIO EN_ESP", OUT), ("GPIO EN_FK", OUT), ("GPIO EN_MIC12", OUT), ("GPIO EN_MIC34", OUT),
    ("GPIO EN_MIC56", OUT), ("GPIO EN_PIEZO", OUT), ("GPIO HEIZ_EN", OUT), ("GPIO LADESPERRE", OUT),
    ("GPIO NTC_EN", OUT), ("GPIO CHG_STAT1", IN), ("GPIO CHG_STAT2", IN), ("GPIO GAUGE_ALRT", IN),
    ("GPIO IMU_INT", IN), ("TCPWM PIEZO_A", OUT), ("TCPWM PIEZO_B", OUT),
    ("P16/17 GNSS_TX", OUT), ("P16/17 GNSS_RX", IN), ("P16/17 GNSS_RST", OUT), ("GPIO EN_GNSS", OUT),
    ("TCPWM GNSS_PPS", IN),
    ("SAR ADC_VBAT", IN), ("SAR ADC_VSOL", IN), ("SAR ADC_NTC1", IN), ("SAR ADC_NTC2", IN), ("SAR ADC_NTC3", IN)])
W25Q = Sym("W25Q128JW", left=[("/CS", IN, "1"), ("CLK", IN, "6"), ("DI_IO0", BI, "5"), ("DO_IO1", BI, "2"),
                              ("/WP_IO2", BI, "3"), ("/HOLD_IO3", BI, "7")],
           right=[("VCC", PW, "8"), ("GND", PW, "4")], numbers=True)
TC2050 = conn(10, "TC2050_SWD", ["VTREF", "SWDIO", "GND", "SWCLK", "GND2", "SWO", "NC7", "NC8", "GNDDET", "nRESET"])
TPD4E = Sym("TPD4E05U06", left=[("IO1", PA), ("IO2", PA), ("IO3", PA), ("IO4", PA)], right=[("GND", PA)])
DRV8837 = Sym("DRV8837", left=[("VM", PW), ("VCC", PW), ("IN1", IN), ("IN2", IN), ("nSLEEP", IN), ("GND", PW)],
              right=[("OUT1", OUT), ("OUT2", OUT)])
SX1262 = Sym("SX1262", left=[("VBAT", PW), ("VBAT_IO", PW), ("GND", PW), ("XTA", IN), ("XTB", PA),
                             ("NSS", IN), ("SCK", IN), ("MOSI", IN), ("MISO", OUT), ("NRESET", IN)],
             right=[("DCC_SW", PO), ("VREG", PW), ("VR_PA", PO), ("RFO", OUT), ("RFI_P", IN), ("RFI_N", IN),
                    ("BUSY", OUT), ("DIO1", OUT), ("DIO2", OUT), ("DIO3", PO)])
LORA_HF = Sym("Anpassnetz_SX1262", left=[("RFO", PA), ("RFI_P", PA), ("RFI_N", PA), ("VR_PA", PA), ("ANT_SW", PA)],
              right=[("ANT", PA), ("GND", PA)], prefix="N")
TCXO = Sym("TCXO_32MHz", left=[("VCC", PW), ("GND", PW)], right=[("OUT", OUT)], prefix="Y")
ESP = Sym("ESP32-C3-MINI-1", left=[("3V3", PW), ("GND", PW), ("EN", IN)],
          right=[("TXD0", OUT), ("RXD0", IN), ("IO9_BOOT", IN), ("IO8", IN), ("IO2", IN)])
LSM = Sym("LSM303AGR", left=[("VDD", PW), ("VDD_IO", PW), ("GND", PW), ("C1", PA)],
          right=[("SCL", IN), ("SDA", BI), ("INT_XL1", OUT), ("INT_XL2", OUT), ("INT_MAG", OUT), ("CS_XL", IN),
                 ("CS_MAG", IN)])
NTC = Sym("NTC_10k", left=[("1", PA)], right=[("2", PA)], prefix="RT", kind="R")
MAXM10 = Sym("MAX-M10S", left=[("VCC", PW), ("V_IO", PW), ("V_BCKP", PW), ("GND", PW), ("RESET_N", IN),
                                ("EXTINT", IN)],
             right=[("TXD", OUT), ("RXD", IN), ("TIMEPULSE", OUT), ("VCC_RF", PO), ("RF_IN", IN), ("LNA_EN", OUT)])
GNSS_HF = Sym("Antennenspeisung_GNSS", left=[("VCC_RF", PA), ("RF_IN", PA)], right=[("ANT", PA), ("GND", PA)],
              prefix="N")
PIEZO = Sym("Piezo_12mm", left=[("1", PA)], right=[("2", PA)], prefix="LS", kind="C")

J_SOL = conn(2, "Conn_Solar", ["PLUS", "MINUS"])
J_AKKU = conn(5, "Conn_Akku", ["BAT_PLUS", "BAT_MINUS", "NTC1", "NTC2", "NTC_GND"])
J_HEIZ = conn(2, "Conn_Heizfolie", ["PLUS", "MINUS"])
J_MIC = conn(8, "Conn_Mikrofonpaar", ["VDD_A", "GND_A", "CLK_A", "DATA_A", "VDD_B", "GND_B", "CLK_B", "DATA_B"])
J_FK = conn(6, "Conn_Funkkopf", ["3V3", "GND", "TX", "RX", "EN", "IRQ"])
J_UFL = conn(2, "U.FL", ["SIG", "GND"])

n = {"R": 0, "C": 0, "L": 0, "D": 0, "Q": 0, "U": 0, "FB": 0, "F": 0, "Y": 0, "RT": 0, "#FLG": 0, "N": 0}


def nxt(p):
    n[p] += 1
    return f"{p}{n[p]}"


def r(val, a, b, fp="0402", note=""):
    return Part(nxt("R"), R, val, {"1": a, "2": b}, fp, note)


def c(val, a, b="GND", fp="0402", note=""):
    return Part(nxt("C"), C, val, {"1": a, "2": b}, fp, note)


def flag(net):
    return Part(nxt("#FLG"), FLAG, "PWR_FLAG", {"pwr": net})


# ---------------------------------------------------------------- Blatt 1: Energie
E = [
    Part("J1", J_SOL, "Solarmodul 32 Wp (12-V-Modul, Voc ≤ 24 V bei Frost)", {"PLUS": "SOL_RAW", "MINUS": "GND"}, "Federklemme 2-pol."),
    Part(nxt("F"), F, "3 A träge", {"1": "SOL_RAW", "2": "SOL_F"}, "1206"),
    Part(nxt("Q"), PMOS, "P-MOSFET 40 V (Verpolschutz)", {"G": "Q_VERPOL_G", "D": "SOL_F", "S": "VSOL"}, "SOT-23"),
    r("100k", "Q_VERPOL_G", "GND"),
    Part(nxt("D"), ZD, "Zener 10 V", {"A": "Q_VERPOL_G", "K": "VSOL"}, "SOD-323"),
    Part(nxt("D"), TVS, "SMBJ26A", {"A": "GND", "K": "VSOL"}, "SMB"),
    c("10µ/50V", "VSOL", fp="1210"), c("10µ/50V", "VSOL", fp="1210"),
    flag("VSOL"), flag("GND"),
    Part(nxt("U"), BQ24650, "BQ24650 (MPPT-Lader)", {
        "VCC": "VSOL", "MPPSET": "MPPSET", "TS": "CHG_TS", "TERM_EN": "CHG_VREF", "VREF": "CHG_VREF",
        "STAT1": "CHG_STAT1", "STAT2": "CHG_STAT2", "GND": "GND", "REGN": "CHG_REGN", "BTST": "CHG_BTST",
        "HIDRV": "CHG_HIDRV", "PH": "CHG_PH", "LODRV": "CHG_LODRV", "SRP": "CHG_SRP", "SRN": "VBAT",
        "VFB": "CHG_VFB"}, "VQFN-16 3,5×3,5", HIN),
    r("140k", "VSOL", "MPPSET", note="MPP-Spannung = 1,2 V·(1+140/10) = 18,0 V (12-V-Modul); am Modul einstellen"),
    r("10k", "MPPSET", "GND"),
    r("10k", "CHG_VREF", "CHG_TS", note="TS-Teiler: 50 % = Ladefenster frei"),
    r("10k", "CHG_TS", "GND"),
    Part(nxt("Q"), NMOS, "N-MOSFET 20 V (Ladesperre)", {"G": "LADESPERRE", "D": "CHG_TS", "S": "GND"}, "SOT-23",
         "zieht TS nach GND = Laden gesperrt (< +2 °C, > 45 °C)"),
    r("1M", "LADESPERRE", "GND", note="Standard: Laden frei, damit ein leerer Akku ohne MCU lädt"),
    c("1µ", "CHG_VREF"), c("1µ", "CHG_REGN"),
    r("100k", "V1V8", "CHG_STAT1"), r("100k", "V1V8", "CHG_STAT2"),
    Part(nxt("D"), D, "BAT54 (Bootstrap)", {"A": "CHG_REGN", "K": "CHG_BTST"}, "SOD-323"),
    c("100n", "CHG_BTST", "CHG_PH"),
    Part(nxt("Q"), NMOS, "N-MOSFET 40 V (High-Side)", {"G": "CHG_HIDRV", "D": "VSOL", "S": "CHG_PH"}, "PowerPAK SO-8"),
    Part(nxt("Q"), NMOS, "N-MOSFET 40 V (Low-Side)", {"G": "CHG_LODRV", "D": "CHG_PH", "S": "GND"}, "PowerPAK SO-8"),
    Part(nxt("L"), L, "10 µH / 5 A (Sättigung)", {"1": "CHG_PH", "2": "CHG_SRP"}, "5×5 mm"),
    r("13m", "CHG_SRP", "VBAT", fp="1206", note="Ladestrom-Messwiderstand, I_max = 40 mV/13 mΩ = 3,1 A (ca. 11 W)"),
    c("100n", "CHG_SRP", "VBAT"),
    c("10µ", "VBAT", fp="0805"), c("10µ", "VBAT", fp="0805"),
    r("71k5", "VBAT", "CHG_VFB", note="Ladeschluss 2,1 V·(1+71,5/100) = 3,60 V (1S LiFePO4)"),
    r("100k", "CHG_VFB", "GND"),
    # Akku, Schutz, Fuel Gauge
    Part("J2", J_AKKU, "Akku 3 oder 6 × LiFePO4 26650 parallel (32/63 Wh)", {
        "BAT_PLUS": "VBAT", "BAT_MINUS": "BAT_NEG", "NTC1": "ADC_NTC1", "NTC2": "ADC_NTC2", "NTC_GND": "GND"},
         "JST XH 5-pol.", "5. Pol: eigene NTC-Masse (bisher 4-pol. geplant)"),
    flag("VBAT"), flag("BAT_NEG"), flag("PROT_VDD"), flag("V1V8"),
    Part(nxt("U"), SCHUTZ, "Schutz-IC 1S LiFePO4", {"VDD": "PROT_VDD", "VSS": "BAT_NEG", "VM": "PROT_VM",
                                                     "DO": "PROT_DO", "CO": "PROT_CO"}, "SOT-23-6",
         "Typ mit LiFePO4-Schwellen wählen (z. B. ABLIC S-82xx-Serie, Variante prüfen); " + HIN),
    r("330", "VBAT", "PROT_VDD"), c("100n", "PROT_VDD", "BAT_NEG"),
    r("2k2", "PROT_VM", "GND"),
    Part(nxt("Q"), NMOS, "N-MOSFET 20 V ≥ 6 A (Entladen)", {"G": "PROT_DO", "D": "PROT_MID", "S": "BAT_NEG"}, "Dual-FET",
         "Q mit dem Ladeschalter als Dual-N-MOSFET (Rücken an Rücken)"),
    Part(nxt("Q"), NMOS, "N-MOSFET 20 V ≥ 6 A (Laden)", {"G": "PROT_CO", "D": "PROT_MID", "S": "BAT_SENSE"}, "Dual-FET"),
    r("10m", "BAT_SENSE", "GND", fp="0805", note="Strommessung Fuel Gauge"),
    Part(nxt("U"), MAX17260, "MAX17260 (Fuel Gauge)", {"BATT": "VBAT", "CSP": "GND", "CSN": "BAT_SENSE",
                                                         "TH": "GAUGE_TH", "GND": "GND", "REG": "GAUGE_REG",
                                                         "SCL": "I2C_SCL", "SDA": "I2C_SDA", "ALRT": "GAUGE_ALRT"},
         "TDFN-14", "LiFePO4-Modell (EZ-Konfig) prüfen, Kapazität 9,9 oder 19,8 Ah per Firmware; Polarität CSP/CSN nach Datenblatt; " + HIN),
    c("1µ", "GAUGE_REG"), c("100n", "VBAT"),
    r("10k", "GAUGE_REG", "GAUGE_TH", note="TH ungenutzt: fester Teiler, Temperatur kommt vom PSoC"),
    r("10k", "GAUGE_TH", "GND"),
    r("100k", "V1V8", "GAUGE_ALRT"),
    # Wandler
    Part(nxt("U"), TPS62840, "TPS62840 (1V8, immer an)", {"VIN": "VBAT", "EN": "VBAT", "MODE": "GND",
                                                           "VSET": "BUCK_VSET", "GND": "GND", "SW": "BUCK_SW",
                                                           "VOS": "V1V8"}, "WSON-6", HIN),
    r("VSET 1,8 V", "BUCK_VSET", "GND", note="Widerstandswert für 1,8 V aus Tabelle im Datenblatt"),
    Part(nxt("L"), L, "2,2 µH", {"1": "BUCK_SW", "2": "V1V8"}, "2016"),
    c("4µ7", "VBAT", fp="0603"), c("10µ", "V1V8", fp="0603"),
    Part(nxt("U"), TPS63900, "TPS63900 (3V3, immer an)", {
        "VIN": "VBAT", "EN": "VBAT", "CFG1": "BB_CFG1", "CFG2": "BB_CFG2", "CFG3": "BB_CFG3", "SEL": "GND",
        "GND": "GND", "LX1": "BB_LX1", "LX2": "BB_LX2", "VOUT": "V3V3"}, "WSON-10", HIN),
    r("CFG1", "BB_CFG1", "GND", note="CFG-Widerstände für 3,3 V und Strombegrenzung nach Datenblatt-Tabelle"),
    r("CFG2", "BB_CFG2", "GND"), r("CFG3", "BB_CFG3", "GND"),
    Part(nxt("L"), L, "2,2 µH", {"1": "BB_LX1", "2": "BB_LX2"}, "2520"),
    c("10µ", "VBAT", fp="0603"), c("22µ", "V3V3", fp="0805"),
    # Heizung
    Part("J3", J_HEIZ, "Heizfolie 1–2 W (unter den Zellen)", {"PLUS": "VBAT", "MINUS": "HEIZ_LOW"}, "JST PH 2-pol."),
    Part(nxt("Q"), NMOS, "N-MOSFET 20 V (Heizung)", {"G": "HEIZ_G", "D": "HEIZ_LOW", "S": "GND"}, "SOT-23"),
    r("100", "HEIZ_EN", "HEIZ_G"), r("100k", "HEIZ_G", "GND"),
    # Messteiler
    r("1M", "VSOL", "ADC_VSOL", note="Solarspannung, 24 V → 1,67 V"),
    r("75k", "ADC_VSOL", "GND"), c("100n", "ADC_VSOL"),
    r("1M", "VBAT", "ADC_VBAT", note="Akkuspannung, 3,6 V → 1,62 V"),
    r("820k", "ADC_VBAT", "GND"), c("100n", "ADC_VBAT"),
]

# Lastschalter
LS = []
for ref_on, vin, vout, wert in [("EN_ESP", "V3V3", "V3V3_ESP", "ESP32-C3"), ("EN_FK", "V3V3", "V3V3_FK", "Funkkopf"),
                                ("EN_MIC12", "V1V8", "V1V8_MIC12", "M1/M2"), ("EN_MIC34", "V1V8", "V1V8_MIC34", "M3/M4"),
                                ("EN_MIC56", "V1V8", "V1V8_MIC56", "M5/M6"), ("EN_PIEZO", "VBAT", "VBAT_PIEZO", "Piezo")]:
    LS += [Part(nxt("U"), TPS22917, f"TPS22917 ({wert})", {"VIN": vin, "ON": ref_on, "GND": "GND", "VOUT": vout,
                                                            "QOD": vout, "CT": "NC"}, "SOT-23-6", HIN),
           c("1µ", vout)]
E += LS

# ---------------------------------------------------------------- Blatt 2: Prozessor
P = [
    Part(nxt("U"), PSOC, "PSE833GMS2DBZQ3 (PSoC Edge E83)", {
        "VBAT": "VBAT", "VDDD_1V8": "V1V8", "VDDA_1V8": "V1V8", "VDDIO_1V8": "V1V8", "VDDIO6_3V3": "V3V3",
        "VDDQ_SMIF_1V8": "V1V8", "VCCD": "MCU_VCCD", "VSW_BUCK": "MCU_VSW", "VSS": "GND",
        "XRES": "MCU_XRES", "SWDIO": "SWDIO", "SWCLK": "SWCLK", "SWO": "SWO",
        "ECO_IN": "ECO_IN", "ECO_OUT": "ECO_OUT", "WCO_IN": "WCO_IN", "WCO_OUT": "WCO_OUT",
        "SMIF_CLK": "QSPI_CLK", "SMIF_CS": "QSPI_CS", "SMIF_IO0": "QSPI_IO0", "SMIF_IO1": "QSPI_IO1",
        "SMIF_IO2": "QSPI_IO2", "SMIF_IO3": "QSPI_IO3", "P8.0 SCB0_SCL": "I2C_SCL", "P8.1 SCB0_SDA": "I2C_SDA",
        "P14.1 PDM0_CLK": "PDM_CLK12", "P14.4 PDM0_DATA": "MIC12_DAT", "P8.2 PDM2_CLK": "PDM_CLK34",
        "P8.4 PDM2_DATA": "MIC34_DAT", "P9.2 PDM4_CLK": "PDM_CLK56", "P9.3 PDM4_DATA": "MIC56_DAT",
        "P16/17 LORA_SCK": "LORA_SCK", "P16/17 LORA_MOSI": "LORA_MOSI", "P16/17 LORA_MISO": "LORA_MISO",
        "P16/17 LORA_NSS": "LORA_NSS", "P16/17 LORA_BUSY": "LORA_BUSY", "P16/17 LORA_DIO1": "LORA_DIO1",
        "P16/17 LORA_NRST": "LORA_NRST", "P16/17 ESP_TX": "ESP_RXD", "P16/17 ESP_RX": "ESP_TXD",
        "P16/17 ESP_EN": "ESP_EN", "P16/17 ESP_BOOT": "ESP_BOOT", "P16/17 FK_TX": "FK_TX", "P16/17 FK_RX": "FK_RX",
        "P16/17 FK_EN": "FK_EN", "P16/17 FK_IRQ": "FK_IRQ",
        "GPIO EN_ESP": "EN_ESP", "GPIO EN_FK": "EN_FK", "GPIO EN_MIC12": "EN_MIC12", "GPIO EN_MIC34": "EN_MIC34",
        "GPIO EN_MIC56": "EN_MIC56", "GPIO EN_PIEZO": "EN_PIEZO", "GPIO HEIZ_EN": "HEIZ_EN",
        "GPIO LADESPERRE": "LADESPERRE", "GPIO NTC_EN": "NTC_EN", "GPIO CHG_STAT1": "CHG_STAT1",
        "GPIO CHG_STAT2": "CHG_STAT2", "GPIO GAUGE_ALRT": "GAUGE_ALRT", "GPIO IMU_INT": "IMU_INT",
        "TCPWM PIEZO_A": "PIEZO_A", "TCPWM PIEZO_B": "PIEZO_B", "SAR ADC_VBAT": "ADC_VBAT",
        "SAR ADC_VSOL": "ADC_VSOL", "SAR ADC_NTC1": "ADC_NTC1", "SAR ADC_NTC2": "ADC_NTC2",
        "SAR ADC_NTC3": "ADC_NTC3", "P16/17 GNSS_TX": "GNSS_RXD", "P16/17 GNSS_RX": "GNSS_TXD",
        "P16/17 GNSS_RST": "GNSS_RST", "GPIO EN_GNSS": "EN_GNSS", "TCPWM GNSS_PPS": "GNSS_PPS"}, "BGA-220 0,5 mm",
         "Pins nach Funktion; Ballnummern und interne Regler (VCCD, Buck) nach Kit-Schaltplan KIT_PSE84_EVAL"),
    Part(nxt("L"), L, "2,2 µH (int. Buck)", {"1": "MCU_VSW", "2": "MCU_VCCD"}, "2016", "Wert nach Kit-Schaltplan"),
    c("4µ7", "MCU_VCCD", fp="0603"),
    c("10µ", "VBAT", fp="0603"), c("100n", "VBAT"),
    c("10µ", "V1V8", fp="0603"), c("100n", "V1V8"), c("100n", "V1V8"), c("100n", "V1V8"), c("100n", "V1V8"),
    c("4µ7", "V3V3", fp="0603"), c("100n", "V3V3"),
    r("10k", "V1V8", "MCU_XRES"), c("100n", "MCU_XRES"),
    Part(nxt("Y"), Yq, "24 MHz", {"1": "ECO_IN", "2": "ECO_OUT"}, "2016"),
    c("12p", "ECO_IN"), c("12p", "ECO_OUT"),
    Part(nxt("Y"), Yq, "32,768 kHz", {"1": "WCO_IN", "2": "WCO_OUT"}, "2012"),
    c("6p8", "WCO_IN"), c("6p8", "WCO_OUT"),
    Part(nxt("U"), W25Q, "W25Q128JWSIQ (1,8 V)", {"/CS": "QSPI_CS", "CLK": "QSPI_CLK", "DI_IO0": "QSPI_IO0",
                                                   "DO_IO1": "QSPI_IO1", "/WP_IO2": "QSPI_IO2",
                                                   "/HOLD_IO3": "QSPI_IO3", "VCC": "V1V8", "GND": "GND"}, "SOIC-8"),
    r("10k", "V1V8", "QSPI_CS"), c("100n", "V1V8"),
    Part("J10", TC2050, "Tag-Connect TC2050 (SWD)", {"VTREF": "V1V8", "SWDIO": "SWDIO", "GND": "GND",
                                                     "SWCLK": "SWCLK", "GND2": "GND", "SWO": "SWO", "NC7": "NC",
                                                     "NC8": "NC", "GNDDET": "GND", "nRESET": "MCU_XRES"},
         "TC2050-IDC-NL Pads"),
]

# ---------------------------------------------------------------- Blatt 3: Audio
A = []
for k, (paar, j) in enumerate([("12", "J4"), ("34", "J5"), ("56", "J6")]):
    v, clk, dat = f"V1V8_MIC{paar}", f"MIC{paar}_CLK", f"MIC{paar}_DAT"
    A += [
        Part(j, J_MIC, f"Mikrofone M{paar[0]}/M{paar[1]}", {"VDD_A": v, "GND_A": "GND", "CLK_A": clk, "DATA_A": dat,
                                                            "VDD_B": v, "GND_B": "GND", "CLK_B": clk, "DATA_B": dat},
             "JST GH 2×4 (2 Kabel je 4 Adern)", "Mikrofon A: LR=GND, B: LR=VDD auf der Kapselplatine"),
        r("33", f"PDM_CLK{paar}", clk, note="nahe am Prozessor"),
        Part(nxt("U"), TPD4E, "TPD4E05U06 (ESD)", {"IO1": clk, "IO2": dat, "IO3": v, "IO4": "NC", "GND": "GND"},
             "USON-10", HIN),
        c("1µ", v), c("100n", v),
    ]
A += [
    Part(nxt("U"), DRV8837, "DRV8837 (Piezo Gegentakt)", {"VM": "VBAT_PIEZO", "VCC": "V1V8", "IN1": "PIEZO_A",
                                                           "IN2": "PIEZO_B", "nSLEEP": "EN_PIEZO", "GND": "GND",
                                                           "OUT1": "PIEZO_OP", "OUT2": "PIEZO_ON"}, "WSON-8", HIN),
    c("1µ", "VBAT_PIEZO"), c("100n", "V1V8"),
    r("100k", "PIEZO_A", "GND"), r("100k", "PIEZO_B", "GND"),
    # Serienwiderstände dämpfen den Umladestrom in C0 des Piezos (SPICE: spice/piezo.py, 1,5 A -> 0,13 A, -0,3 dB Schall)
    Part("R50", R, "22", {"1": "PIEZO_OP", "2": "PIEZO_P"}, "0603", "Dämpfung Umladestrom, spice/piezo.py"),
    Part("R51", R, "22", {"1": "PIEZO_ON", "2": "PIEZO_N"}, "0603", "Dämpfung Umladestrom, spice/piezo.py"),
    Part("LS1", PIEZO, "Piezo 12 mm, ca. 4 kHz", {"1": "PIEZO_P", "2": "PIEZO_N"}, "J9 Lötpads", "ca. 7 Vss an VBAT"),
]

# ---------------------------------------------------------------- Blatt 4: Funk, Sensoren, Funkkopf
FS = [
    Part(nxt("U"), SX1262, "SX1262 (LoRa)", {
        "VBAT": "V3V3", "VBAT_IO": "V3V3", "GND": "GND", "XTA": "LORA_XTA", "XTB": "NC",
        "NSS": "LORA_NSS", "SCK": "LORA_SCK", "MOSI": "LORA_MOSI", "MISO": "LORA_MISO", "NRESET": "LORA_NRST",
        "DCC_SW": "LORA_DCC", "VREG": "LORA_VREG", "VR_PA": "LORA_VRPA", "RFO": "LORA_RFO", "RFI_P": "LORA_RFIP",
        "RFI_N": "LORA_RFIN", "BUSY": "LORA_BUSY", "DIO1": "LORA_DIO1", "DIO2": "LORA_ANTSW",
        "DIO3": "LORA_TCXO_VCC"}, "QFN-24 4×4", HIN),
    Part(nxt("L"), L, "15 µH (DC-DC)", {"1": "LORA_DCC", "2": "LORA_VREG"}, "0805"),
    c("470n", "LORA_VREG"), flag("LORA_VREG"), c("10µ", "V3V3", fp="0603"), c("100n", "V3V3"),
    Part(nxt("N"), LORA_HF, "Anpassnetz 868 MHz", {"RFO": "LORA_RFO", "RFI_P": "LORA_RFIP", "RFI_N": "LORA_RFIN",
                                                    "VR_PA": "LORA_VRPA", "ANT_SW": "LORA_ANTSW", "ANT": "LORA_ANT",
                                                    "GND": "GND"}, "diskret",
         "Bauteile und Werte nach Semtech-Referenzdesign SX1262 (868 MHz, 14 dBm), HF-Schalter an DIO2"),
    Part(nxt("Y"), TCXO, "TCXO 32 MHz 1,8 V", {"VCC": "LORA_TCXO_VCC", "GND": "GND", "OUT": "LORA_TCXO_OUT"}, "2016"),
    r("220", "LORA_TCXO_OUT", "LORA_TCXO_RC"),
    c("10p", "LORA_TCXO_RC", "LORA_XTA"),
    Part("J8", J_UFL, "U.FL LoRa-Antenne", {"SIG": "LORA_ANT", "GND": "GND"}, "U.FL"),
    Part(nxt("U"), ESP, "ESP32-C3-MINI-1 (Remote ID)", {"3V3": "V3V3_ESP", "GND": "GND", "EN": "ESP_EN",
                                                         "TXD0": "ESP_TXD", "RXD0": "ESP_RXD", "IO9_BOOT": "ESP_BOOT",
                                                         "IO8": "ESP_IO8", "IO2": "ESP_IO2"}, "Modul",
         "Antennenbereich am Platinenrand freihalten"),
    r("10k", "V3V3_ESP", "ESP_EN"), c("1µ", "ESP_EN"),
    r("10k", "V3V3_ESP", "ESP_BOOT"), r("10k", "V3V3_ESP", "ESP_IO8"), r("10k", "V3V3_ESP", "ESP_IO2"),
    c("10µ", "V3V3_ESP", fp="0603"), c("100n", "V3V3_ESP"),
    Part(nxt("U"), LSM, "LSM303AGR (Lage, Nord)", {"VDD": "V1V8", "VDD_IO": "V1V8", "GND": "GND", "C1": "IMU_C1",
                                                    "SCL": "I2C_SCL", "SDA": "I2C_SDA", "INT_XL1": "IMU_INT",
                                                    "INT_XL2": "NC", "INT_MAG": "NC", "CS_XL": "V1V8",
                                                    "CS_MAG": "V1V8"}, "LGA-12", "> 3 cm Abstand zu Akku und Stromschleifen; " + HIN),
    c("100n", "IMU_C1"), c("100n", "V1V8"),
    r("4k7", "V1V8", "I2C_SCL"), r("4k7", "V1V8", "I2C_SDA"),
    # NTC-Teiler (schaltbar ueber NTC_EN)
    r("10k 0,1 %", "NTC_EN", "ADC_NTC1", note="NTC1 an der kältesten Zelle (über J2)"),
    r("10k 0,1 %", "NTC_EN", "ADC_NTC2", note="NTC2 an der wärmsten Zelle (über J2)"),
    r("10k 0,1 %", "NTC_EN", "ADC_NTC3"),
    Part(nxt("RT"), NTC, "NTC 10k B3435 (Platine)", {"1": "ADC_NTC3", "2": "GND"}, "0402"),
    c("100n", "ADC_NTC1"), c("100n", "ADC_NTC2"), c("100n", "ADC_NTC3"),
    # Funkkopf
    Part("J7", J_FK, "Funkkopf", {"3V3": "V3V3_FK", "GND": "GND", "TX": "FK_TX_J", "RX": "FK_RX_J", "EN": "FK_EN_J",
                                  "IRQ": "FK_IRQ_J"}, "JST GH 6-pol."),
    r("47", "FK_TX", "FK_TX_J"), r("47", "FK_RX", "FK_RX_J"), r("47", "FK_EN", "FK_EN_J"), r("47", "FK_IRQ", "FK_IRQ_J"),
    Part(nxt("U"), TPD4E, "TPD4E05U06 (ESD Funkkopf)", {"IO1": "FK_TX_J", "IO2": "FK_RX_J", "IO3": "FK_EN_J",
                                                         "IO4": "FK_IRQ_J", "GND": "GND"}, "USON-10", HIN),
    r("100k", "FK_IRQ_J", "GND"),
    c("10µ", "V3V3_FK", fp="0603"),
]

# ---------------------------------------------------------------- Blatt 5: GNSS (Option, Bestückungsvariante)
n["R"] = 51            # R50/R51 sind fest vergeben (Piezo)
G = [
    Part(nxt("U"), TPS22917, "TPS22917 (GNSS)", {"VIN": "V3V3", "ON": "EN_GNSS", "GND": "GND", "VOUT": "V3V3_GNSS",
                                                  "QOD": "V3V3_GNSS", "CT": "NC"}, "SOT-23-6", HIN),
    r("100k", "EN_GNSS", "GND", note="GNSS standardmäßig aus"),
    Part(nxt("U"), MAXM10, "u-blox MAX-M10S (GNSS)", {
        "VCC": "V3V3_GNSS", "V_IO": "V3V3_GNSS", "V_BCKP": "V1V8", "GND": "GND", "RESET_N": "GNSS_RST",
        "EXTINT": "NC", "TXD": "GNSS_TXD", "RXD": "GNSS_RXD", "TIMEPULSE": "GNSS_PPS", "VCC_RF": "GNSS_VCCRF",
        "RF_IN": "GNSS_RFIN", "LNA_EN": "NC"}, "LGA-18 9,7×10,1",
         "V_BCKP an 1V8 (immer an): Uhr und Bahndaten bleiben erhalten, schneller Neustart; " + HIN),
    c("10µ", "V3V3_GNSS", fp="0603"), c("100n", "V3V3_GNSS"), c("100n", "V1V8"),
    r("10k", "V3V3_GNSS", "GNSS_RST"),
    r("1k", "GNSS_PPS", "GND", note="hält PPS bei abgeschaltetem Modul auf Low"),
    Part(nxt("N"), GNSS_HF, "Speisung aktive Antenne", {"VCC_RF": "GNSS_VCCRF", "RF_IN": "GNSS_RFIN",
                                                        "ANT": "GNSS_ANT", "GND": "GND"}, "diskret",
         "Bias-T (10 Ω, 27 nH, 47 pF) und ESD-Diode nach Integrationshandbuch MAX-M10S"),
    Part("J11", J_UFL, "U.FL GNSS-Antenne (Firstkappe)", {"SIG": "GNSS_ANT", "GND": "GND"}, "U.FL",
         "aktive Patchantenne 25 mm in der Firstkappe, Kabel ca. 0,6 m"),
]

NOTE = ["ENTWURF – Pinnummern der ICs sind Platzhalter (Pins nach Funktion benannt); vor dem Layout gegen Datenblätter prüfen.",
        "Netze mit gleichem Namen sind verbunden (Labels an den Pinenden). Werte sind Startwerte (ELEKTRONIK.md, Abschnitte 2–7)."]
blaetter = [
    Sheet("Energie", "energie.kicad_sch", E, NOTE + ["Solar 32 Wp → MPPT-Lader BQ24650 (3 A) → VBAT (1S LiFePO4, 3 oder 6 × 26650 parallel) → 1V8/3V3 immer an, Lastschalter für Verbraucher."]),
    Sheet("Prozessor", "prozessor.kicad_sch", P, NOTE + ["PSoC Edge E83 mit QSPI-Flash, Quarzen und SWD. Port P16/P17 (VDDIO6) mit 3,3 V für LoRa, ESP32 und Funkkopf; übrige IO 1,8 V."]),
    Sheet("Audio", "audio.kicad_sch", A, NOTE + ["6 PDM-Mikrofone IM72D128VV01 in 3 Paaren (je Takt + Daten, LR auf der Kapselplatine), Prüflautsprecher."]),
    Sheet("Funk und Sensoren", "funk_sensoren.kicad_sch", FS, NOTE + ["LoRa SX1262 + TCXO, ESP32-C3 (Remote ID), Lage-/Nordsensor, NTC-Messung, Anschluss Funkkopf."]),
    Sheet("GNSS (Option)", "gnss.kicad_sch", G, NOTE + ["Bestückungsoption Wald/Nord: u-blox MAX-M10S, zeitweise eingeschaltet (GNSS.md); PPS für Zeitabgleich."]),
]

if __name__ == "__main__":
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hauptplatine")
    sch = write_project(D, "hauptplatine", "Drohnendetektor Hauptplatine", blaetter, rev="C (Entwurf)", date="2026-12-23",
                        company="Drohnendetektor Rahmen-Knoten",
                        comments=["Entwurf, nicht geprüft", "Pinnummern ICs vorläufig"])
    r1, r2, rpt = export(sch)
    print("PDF:", r1.returncode, r1.stderr.strip()[-200:])
    print(open(rpt).read()[-3000:])
    print("Bauteile:", stueckliste(blaetter, os.path.join(D, "hauptplatine_stueckliste.csv")))
