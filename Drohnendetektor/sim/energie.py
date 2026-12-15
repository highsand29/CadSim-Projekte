"""Energiebudget Schlaf-/Aktivmodus und Batterie-/Solarauslegung.

Alle Stromwerte sind Datenblatt-/Herstellerangaben oder Annahmen (Spalte 'Quelle') und muessen am
Prototyp gemessen werden.
"""
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")

# (Bezeichnung, mW, Quelle)
SCHLAF = [
    ("1x PDM-MEMS (T5838 Low-Power 130 uA @1,8 V)", 0.130 * 1.8, "TDK Datenblatt/PR"),
    ("MCU Stop 2 Grundlast (STM32U5)", 0.005 * 3.3, "Datenblatt ~5 uA"),
    ("ADF/MDF + Taktquelle + LPDMA in Stop (Annahme 150 uA)", 0.150 * 3.3, "Annahme, messen"),
    ("Merkmalsauswertung 1x/250 ms: FFT 1024 + Harmonischenkamm, ~0,3 Mzyklen/s", 0.3 * 0.019 * 3.3, "19 uA/MHz"),
    ("Klassifikator klein (CNN ~2 MMAC/s, ~6 Mzyklen/s), nur bei Vorverdacht 10 %", 0.1 * 6 * 0.019 * 3.3, "Annahme"),
    ("Spannungsregler, Laderegler, RTC, Leckstrom (30 uA)", 0.030 * 3.6, "Annahme"),
]
AKTIV = [
    ("5x PDM-MEMS High-Performance (330 uA @1,8 V)", 5 * 0.330 * 1.8, "TDK Datenblatt/PR"),
    ("MCU Run 160 MHz, SRP-PHAT + Klassifikator (19 uA/MHz @3,3 V)", 160 * 0.019 * 3.3, "Datenblatt-Groessenordnung"),
    ("Regler/Leckstrom", 0.030 * 3.6, "Annahme"),
]
FUNK = {  # mittlere Leistung
    "LoRa: Heartbeat alle 15 min + 20 Alarme/Tag (je 100 ms @ 45 mA, 3,3 V)": (96 + 20) * 0.1 * 45 * 3.3 / 86400,
    "LTE-M/NB-IoT mit PSM: ~0,5 mW Mittel (Annahme)": 0.5,
}


def summe(lst):
    return sum(x[1] for x in lst)


def main():
    p_s, p_a = summe(SCHLAF), summe(AKTIV)
    lines = ["Schlafmodus (Detektion ohne Richtung):"]
    lines += [f"  {n}: {p:.3f} mW ({q})" for n, p, q in SCHLAF]
    lines.append(f"  SUMME: {p_s:.2f} mW")
    lines.append("Aktivmodus (Richtungsbestimmung, 5 Mikrofone):")
    lines += [f"  {n}: {p:.2f} mW ({q})" for n, p, q in AKTIV]
    lines.append(f"  SUMME: {p_a:.1f} mW")
    lines.append("Funk (Mittelwert):")
    lines += [f"  {n}: {p:.2f} mW" for n, p in FUNK.items()]
    p_f = list(FUNK.values())[0]
    lines.append("")
    lines.append("| Betriebsart | mittlere Leistung | Energie/Tag | 18650 (3 Ah, 10,8 Wh, 80 % nutzbar) |")
    lines.append("|---|---|---|---|")
    for name, h_aktiv in [("Schlaf + 1 h/Tag aktiv", 1), ("Schlaf + 4 h/Tag aktiv", 4), ("immer aktiv", 24)]:
        p = (p_s * (24 - h_aktiv) + p_a * h_aktiv) / 24 + p_f
        e = p * 24 / 1000
        lines.append(f"| {name} (+LoRa) | {p:.1f} mW | {e*1000:.0f} mWh | {10.8*0.8/e:.0f} Tage |")
    lines.append("")
    lines.append("Solar Deutschland, Dezember, ungünstig: ~0,3 Wh je Wp und Tag (Annahme, schräg montiert,")
    lines.append("bedeckt; Sommer ~3-4 Wh/Wp/Tag). Benötigte Modulleistung mit Faktor 2 Reserve:")
    for name, h_aktiv in [("Schlaf + 1 h/Tag aktiv", 1), ("immer aktiv", 24)]:
        p = (p_s * (24 - h_aktiv) + p_a * h_aktiv) / 24 + p_f
        lines.append(f"  {name}: {2 * p * 24 / 1000 / 0.3:.2f} Wp")
    txt = "\n".join(lines)
    print(txt)
    with open(os.path.join(OUT, "energie.md"), "w") as fh:
        fh.write(txt + "\n")


if __name__ == "__main__":
    main()
