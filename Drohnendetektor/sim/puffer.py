"""Groesseres Solarmodul und groesserer Akku fuer Winter- und Waldstandorte (Rahmen-Knoten).
Zellen LiFePO4 26650 (ca. 3,3 Ah, 10,5 Wh): passen liegend in die 45 mm hohe Wanne (32700 nicht).
Stuendliche Bilanz mit PVGIS-Daten 2015-2020 (wie energiebilanz.py): Ertrag = Wp * G(i)/1000 * PR (0,75) * Lichtanteil.
Plattenneigung 45 Grad -> PVGIS 50 Grad (naechste vorhandene Reihe), Sued (Aspekt 0) bzw. Nord (Aspekt 180).
Wald: Lichtanteil unter dem Kronendach je Halbjahr (Mai-Okt / Nov-Apr), grobe Literaturwerte (WALD.md).
Laden unter +2 degC nur mit Heizung: Heizleistung = (2 - T) / 10 K/W * (C/14 Wh)^(2/3) W (THERMIK: 1 W -> +10 K
bei 14 Wh; Oberflaeche skaliert), nur aus dem Solarstrom derselben Stunde. Gehaeusetemperatur = Lufttemperatur.
Akku nutzbar 80 %. Verbrauch 15 mW (Wache mit Funkkopf) bzw. 23 mW (Auslegung). Start voll (1. Januar 2015).
Ausgabe: ergebnisse/puffer.md. Aufruf: python puffer.py"""
import os
import numpy as np
from energiebilanz import lies_pvgis, PR

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ergebnisse")


def lade(ort, aspekt):
    h = lies_pvgis(f"ts_{ort}_50_{aspekt}.json")
    G = np.array([x["G(i)"] for x in h]); T = np.array([x["T2m"] for x in h])
    mon = np.array([int(x["time"][4:6]) for x in h])
    return G, T, mon


def sim(G_s, G_n, T, mon, Wp_s, Wp_n, C, P_mW, licht):
    som = (mon >= 5) & (mon <= 10)
    f = np.where(som, licht[0], licht[1])
    ein = (Wp_s * G_s + Wp_n * G_n) / 1000 * PR * f
    heiz = np.clip((2.0 - T) / 10.0, 0, None) * (C / 14.0) ** (2 / 3)
    ein = np.where(T < 2.0, np.clip(ein - heiz, 0, None), ein)     # Heizen vor dem Laden
    cap, aus = 0.8 * C, P_mW / 1000
    soc, aus_h, tief = cap, 0, cap
    for e in ein:
        soc = min(cap, soc + e - aus)
        if soc < 0:
            aus_h += 1; soc = 0.0
        tief = min(tief, soc)
    return aus_h, tief / cap


ORTE = {"Hamburg": "hamburg", "München": "muenchen"}
STANDORTE = [("Freiland", (1.0, 1.0)), ("Laubwald geschlossen", (0.05, 0.40)),
             ("Nadelwald geschlossen", (0.08, 0.06)), ("Fichte/Douglasie dicht", (0.03, 0.03))]
KONF = [("Basis: 10 Wp, 3 × 18650 (14 Wh)", 10, 0, 14),
        ("Platte voll: 32 Wp, 14 Wh", 32, 0, 14),
        ("10 Wp, 6 × 26650 (63 Wh)", 10, 0, 63),
        ("Standard: 32 Wp, 3 × 26650 (32 Wh)", 32, 0, 32),
        ("Wald: 32 Wp, 6 × 26650 (63 Wh)", 32, 0, 63),
        ("Süd + Nord: 2 × 32 Wp, 6 × 26650 (63 Wh)", 32, 32, 63)]
STANDORTE.append(("Reserve: 1,5 % Licht", (0.015, 0.015)))
L = ["# Größeres Solarmodul und größerer Akku (sim/puffer.py)", "",
     "Ausfallstunden in 6 Jahren (2015–2020) / tiefster Ladestand. Annahmen im Kopf von `sim/puffer.py`; "
     "Schnee auf dem Modul ist nicht enthalten.", ""]
for P in (15, 23):
    for ort, key in ORTE.items():
        Gs, T, mon = lade(key, 0)
        Gn, _, _ = lade(key, 180)
        L += [f"## {ort}, {P} mW", "", "| Konfiguration | " + " | ".join(s for s, _ in STANDORTE) + " |",
              "|---|" + "---|" * len(STANDORTE)]
        for kn, ws, wn, C in KONF:
            z = []
            for sn, licht in STANDORTE:
                a, t = sim(Gs, Gn, T, mon, ws, wn, C, P, licht)
                z.append(f"{'**0 h**' if a == 0 else f'{a} h'} / {100*t:.0f} %")
            L.append(f"| {kn} | " + " | ".join(z) + " |")
        L.append("")
txt = "\n".join(L)
open(os.path.join(OUT, "puffer.md"), "w").write(txt + "\n")
print(txt)
