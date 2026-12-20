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
    for i, (nm, ort) in enumerate([("M1/M2", "Firstkappen"), ("M3/M4", "Plattenstutzen"), ("M5/M6", "Bügelrohre")]):
        y = 5.9 - i * 1.25
        box(ax, 0.2, y, 2.1, 0.9, f"{nm}  {ort}\n2 × IM72D128VV01\nKapselplatine, 1 µF, 33 Ω", "mik", 7)
        pfeil(ax, 2.3, y + 0.45, 4.0, 5.0 - i * 0.35, "", "#1f5f9f")
        ax.text(2.45, y + 0.12, f"PDM{2*i}: CLK + DATA (L/R)", fontsize=6.5, color="#1f5f9f")
    ax.text(1.25, 2.85, "Kabel 4-adrig geschirmt\n0,3–0,8 m, TVS am Wannenstecker", fontsize=7, ha="center")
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
    box(ax, 8.6, 2.95, 2.2, 1.05, "LSM303AGR\nBeschl. + Magnetometer\n2 × NTC Akku, NTC Platine", "sens", 7)
    pfeil(ax, 7.6, 3.5, 8.6, 3.45, "I²C, ADC")
    box(ax, 11.1, 2.95, 1.7, 1.05, "Piezo-Prüf-\nlautsprecher\n2–6 kHz\n(PWM-Brücke)", "sens", 7)
    pfeil(ax, 7.6, 2.8, 11.9, 2.95)
    ax.text(10.4, 2.72, "TCPWM", fontsize=6.5)
    # Energie
    box(ax, 8.6, 0.35, 1.6, 1.4, "Solarmodul\n10 Wp\n(Vmp ≈ 6 V)", "energie", 7.5)
    box(ax, 10.4, 0.35, 1.2, 1.4, "MPPT-\nLader\nLiFePO4\n+ Schutz", "energie", 7)
    box(ax, 11.8, 0.35, 1.1, 1.4, "3 × LiFePO4\n18650\n≈ 14 Wh\n+ Heizfolie", "energie", 7)
    pfeil(ax, 10.2, 1.05, 10.4, 1.05)
    pfeil(ax, 11.6, 1.05, 11.8, 1.05)
    box(ax, 8.6, 1.9, 4.3, 0.65, "VBAT 2,8–3,6 V → TPS62840: 1V8 immer an (CPU, Mikrofone, Sensoren)\n"
        "TPS63900: 3V3 immer an (SX1262, Fuel Gauge)\nLastschalter: ESP32, je Mikrofonpaar, Heizung", "energie", 6.5)
    pfeil(ax, 8.6, 2.2, 7.6, 2.65, "", "#8a6d00")
    ax.set_title("Knotenelektronik Klapp-Knoten (schematisch)", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "elektronik_block.png"), dpi=130)


if __name__ == "__main__":
    main()
