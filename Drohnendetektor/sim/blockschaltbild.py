"""Blockschaltbild der Knotenelektronik -> ergebnisse/elektronik_block.png (schematisch)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")

FARBEN = {"mik": "#cfe3f5", "cpu": "#f5d9b8", "funk": "#d8ecd0", "energie": "#f3e5a6", "sens": "#e3d5f0", "ext": "#eeeeee"}


def box(ax, x, y, w, h, text, art, fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=FARBEN[art], ec="#444", lw=1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def pfeil(ax, x0, y0, x1, y1, text="", farbe="#333", fs=6.5, **kw):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=farbe, lw=1.1, **kw))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.12, text, fontsize=fs, ha="center", color=farbe)


def main():
    fig, ax = plt.subplots(figsize=(13, 7.5))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.5)
    ax.axis("off")
    # Mikrofone
    for i, (nm, ort) in enumerate([("M1/M2", "oben im Bogen"), ("M3/M4", "Südrahmen unten"), ("M5/M6", "Nordrahmen unten")]):
        y = 5.9 - i * 1.25
        box(ax, 0.2, y, 2.1, 0.9, f"{nm}  {ort}\n2 × IM72D128VV01\nKapselplatine, 1 µF, 33 Ω", "mik", 7)
        pfeil(ax, 2.3, y + 0.45, 4.0, 5.0 - i * 0.35, "", "#1f5f9f")
        ax.text(2.45, y + 0.12, f"PDM{2*i}: CLK + DATA (L/R)", fontsize=6.5, color="#1f5f9f")
    ax.text(1.25, 2.75, "Kabel 4-adrig geschirmt im Rohr\n0,5–1,5 m, TVS am Wannenstecker", fontsize=7, ha="center")
    box(ax, 0.2, 0.4, 3.4, 1.9, "Funkkopf (Option) auf dem First\n6 + 1 Patch-Antennen 2,4 / 5,8 GHz\n"
        "2 × SP8T, SX1280 (2,4 GHz), LNA + Pegeldetektor (5,8 GHz)\nKopf-MCU Cortex-M0+\n"
        "Kabel 5-adrig: 3V3, GND, UART, EN", "funk", 7)
    pfeil(ax, 3.6, 1.6, 4.0, 2.9, "", "#2e7d32")
    ax.text(3.0, 2.45, "UART 1 Mbit/s", fontsize=6.5, color="#2e7d32")
    # Prozessor
    box(ax, 4.0, 2.6, 3.6, 3.4,
        "PSoC Edge E83\nPSE833GMS2DBZQ3 (BGA-220)\n\nLP-Bereich (immer an):\nCM33 50–70 MHz, NNLite\n6 × PDM/PCM, 1 MB SRAM\n"
        "\nHP-Bereich (nur bei Ereignis):\nCM55 Helium 140 MHz\nEthos-U55, 2 MB SRAM\n\nSecure Enclave (Schlüssel)", "cpu", 7.5)
    box(ax, 4.3, 0.6, 1.5, 0.9, "QSPI-NOR\n128 Mbit 1,8 V\nFirmware ×2, Audio", "ext", 7)
    pfeil(ax, 5.05, 1.5, 5.05, 2.6, "SMIF")
    box(ax, 6.0, 0.6, 1.5, 0.9, "Quarze\n24 MHz + 32,768 kHz", "ext", 7)
    # Funk
    box(ax, 8.6, 5.6, 2.2, 1.1, "LoRa SX1262 + TCXO\n868 MHz, 14 dBm\nLoRaWAN 1.0.4 Kl. A", "funk", 7.5)
    box(ax, 11.3, 5.6, 1.5, 1.1, "λ/4-Stab\nam First\n(Koax U.FL)", "ext", 7)
    pfeil(ax, 7.6, 5.4, 8.6, 6.0, "SPI + BUSY/DIO1")
    pfeil(ax, 10.8, 6.15, 11.3, 6.15)
    box(ax, 8.6, 4.2, 2.2, 1.1, "ESP32-C3-MINI-1\nRemote-ID-Empfang\nWLAN + BLE 5 (LR)\nEinrichtung per App", "funk", 7)
    pfeil(ax, 7.6, 4.7, 8.6, 4.75, "UART, EN")
    # Sensoren
    box(ax, 8.6, 2.95, 2.2, 1.05, "LSM303AGR, 3 × NTC\nGNSS MAX-M10S (Option,\nAntenne in der Firstkappe)", "sens", 7)
    pfeil(ax, 7.6, 3.5, 8.6, 3.45, "I²C, ADC")
    box(ax, 11.1, 2.95, 1.7, 1.05, "Piezo-Prüf-\nlautsprecher\n2–6 kHz\n(PWM-Brücke)", "sens", 7)
    pfeil(ax, 7.6, 2.8, 11.9, 2.95)
    ax.text(10.4, 2.72, "TCPWM", fontsize=6.5)
    # Energie
    box(ax, 8.6, 0.35, 1.6, 1.4, "Solarmodul\n32 Wp\n(Vmp ≈ 18 V)", "energie", 7.5)
    box(ax, 10.4, 0.35, 1.2, 1.4, "MPPT-\nLader 3 A\nLiFePO4\n+ Schutz", "energie", 7)
    box(ax, 11.8, 0.35, 1.1, 1.4, "3 / 6 × LiFePO4\n26650\n32 / 63 Wh\n+ Heizfolie", "energie", 7)
    pfeil(ax, 10.2, 1.05, 10.4, 1.05)
    pfeil(ax, 11.6, 1.05, 11.8, 1.05)
    box(ax, 8.6, 1.9, 4.3, 0.65, "VBAT 2,8–3,6 V → TPS62840: 1V8 immer an (CPU, Mikrofone, Sensoren)\n"
        "TPS63900: 3V3 immer an (SX1262, Fuel Gauge)\nLastschalter: ESP32, je Mikrofonpaar, GNSS, Heizung", "energie", 6.5)
    pfeil(ax, 8.6, 2.2, 7.6, 2.65, "", "#8a6d00")
    ax.set_title("Knotenelektronik Rahmen-Knoten (schematisch)", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "elektronik_block.png"), dpi=130)
    plt.close(fig)
    funkkopf()
    station()


def funkkopf():
    fig, ax = plt.subplots(figsize=(13, 6))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6)
    ax.axis("off")
    box(ax, 0.2, 3.3, 2.0, 2.2, "7 × Patch 2,4 GHz\n(6 Sektoren à 60°\n+ 1 nach oben)\nKurzschlussstift Mitte\n= ESD-Ableitung", "ext", 7)
    box(ax, 0.2, 0.5, 2.0, 2.2, "7 × Patch 5,8 GHz\n(gleiche Richtungen)\nKurzschlussstift Mitte", "ext", 7)
    box(ax, 2.8, 3.8, 1.6, 1.2, "SP8T\nSKY13418\n7 Antennen\n+ 50-Ω-Referenz", "funk", 7)
    box(ax, 2.8, 1.0, 1.6, 1.2, "SP8T\nSKY13418\n7 Antennen\n+ 50-Ω-Referenz", "funk", 7)
    box(ax, 4.9, 3.8, 1.5, 1.2, "SAW-Bandpass\n2400–2483,5 MHz", "funk", 7)
    box(ax, 6.9, 3.8, 2.0, 1.2, "SX1280\nEmpfang 1,6 MHz breit\nRSSI, Kanalsprung\n(erkennt auch ELRS 2,4)", "funk", 7)
    box(ax, 4.9, 1.0, 1.5, 1.2, "Bandpass\n5725–5875 MHz", "funk", 7)
    box(ax, 6.9, 1.0, 2.0, 1.2, "2 × LNA BGAU1A10\n(je 5 mA, NF 1,6 dB)\n→ Pegeldetektor AD8317", "funk", 7)
    box(ax, 9.6, 2.0, 1.8, 2.2, "Kopf-MCU\nCortex-M0+\nADC ≥ 2 MS/s\nSPI, 6 GPIO\nUART", "cpu", 7.5)
    box(ax, 11.8, 2.4, 1.1, 1.4, "Hauptplatine\nPSoC Edge", "cpu", 7)
    for y in (4.4, 1.6):
        pfeil(ax, 2.2, y, 2.8, y)
        pfeil(ax, 4.4, y, 4.9, y)
        pfeil(ax, 6.4, y, 6.9, y)
    pfeil(ax, 8.9, 4.4, 9.6, 3.7, "SPI")
    pfeil(ax, 8.9, 1.6, 9.6, 2.5, "analog")
    pfeil(ax, 9.6, 3.0, 4.4, 3.0, "Schaltsignale 2 × 3 bit", "#555")
    pfeil(ax, 11.4, 3.1, 11.8, 3.1)
    ax.text(11.25, 3.85, "UART, EN, 3V3", fontsize=6.5)
    ax.text(6.5, 0.2, "LoRa-Stab (868 MHz) steht in der Mitte der oberen Patches; dort ist das Feld der Patch-Grundwelle null.",
            fontsize=7, ha="center")
    ax.set_title("Funkkopf (schematisch)", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "funkkopf_block.png"), dpi=130)
    plt.close(fig)


def station():
    fig, ax = plt.subplots(figsize=(13, 5.5))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    box(ax, 0.2, 3.0, 2.3, 1.9, "Antennenkreis 2,4 GHz\n8 Monopole, r = 7 cm\n+ Referenz in der Mitte", "ext", 7)
    box(ax, 0.2, 0.5, 2.3, 1.9, "Antennenkreis 5,8 GHz\n8 Monopole, r = 3 cm\n+ Referenz", "ext", 7)
    box(ax, 3.1, 1.6, 2.0, 2.3, "Umschaltmatrix\n2 × SP8T\n+ Kalibrier-\nrauschquelle\n+ LNA", "funk", 7)
    box(ax, 5.7, 1.6, 2.2, 2.3, "SDR, 2 kohärente\nEmpfangskanäle\n47 MHz–6 GHz\n(bladeRF-Klasse)\nKanal 1: Referenz\nKanal 2: umgeschaltet", "funk", 7)
    box(ax, 8.5, 1.6, 2.0, 2.3, "Rechner\n(Mini-PC / ARM)\nErkennung, Typ,\nPhasenpeilung,\nSpektrum", "cpu", 7)
    box(ax, 11.1, 3.3, 1.8, 1.4, "LoRa-Gateway\n8 Kanäle\n(gleicher Mast)", "funk", 7)
    box(ax, 11.1, 1.6, 1.8, 1.4, "GNSS + PPS\nZeit, Ort", "sens", 7)
    box(ax, 11.1, 0.1, 1.8, 1.2, "LTE / Ethernet\nzum Server", "ext", 7)
    box(ax, 3.1, 0.1, 4.8, 1.1, "Netzteil 230 V oder Solar 400–600 Wp + LiFePO4 1–2 kWh;\n15–25 W Dauerleistung", "energie", 7)
    pfeil(ax, 2.5, 3.9, 3.1, 3.3)
    pfeil(ax, 2.5, 1.5, 3.1, 2.2)
    pfeil(ax, 5.1, 2.75, 5.7, 2.75)
    pfeil(ax, 7.9, 2.75, 8.5, 2.75, "USB 3")
    pfeil(ax, 10.5, 3.3, 11.1, 4.0)
    pfeil(ax, 11.1, 2.3, 10.5, 2.5)
    pfeil(ax, 10.5, 2.0, 11.1, 0.7)
    ax.set_title("Funk-Peilstation am Gateway-Mast (schematisch)", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "peilstation_block.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
