"""Energiebilanz Solar + Akku mit stuendlichen PVGIS-Daten (SARAH3/ERA5, 2015-2020), Hamburg und Muenchen.

Modell je Stunde: Ertrag = Wp * G(i)/1000 * PR, PR = 0,75 (MPPT, Temperatur, Schwachlicht, Verschmutzung,
Ladewirkungsgrad). Optional Ladesperre bei T2m < 0 degC (LiFePO4/Li-Ion nicht unter 0 degC laden;
Gehaeusetemperatur = Lufttemperatur, konservativ). Akku nutzbar 80 % der Nennenergie. Start voll.
Schnee auf dem Modul ist NICHT in den Daten (horizontales Modul besonders betroffen).
Ausgabe: noetige Modulleistung fuer 0 Ausfallstunden in 6 Jahren, je Verbrauch, Ausrichtung, Akku."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = os.path.join(os.path.dirname(__file__), "..", "daten", "pvgis")
OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
PR = 0.75

def lies_pvgis(name):
    """PVGIS-Zeitreihe laden; im Repo gzip-komprimiert (name.json.gz), unkomprimiert geht auch."""
    import gzip
    p = os.path.join(D, name)
    fh = gzip.open(p + ".gz", "rt") if os.path.exists(p + ".gz") else open(p)
    with fh:
        return json.load(fh)["outputs"]["hourly"]


def lade(ort, winkel):
    h = lies_pvgis(f"ts_{ort}_{winkel}.json")
    G = np.array([x["G(i)"] for x in h]); T = np.array([x["T2m"] for x in h])
    mon = np.array([int(x["time"][4:6]) for x in h])
    return G, T, mon

def simuliere(G, T, Wp, P_mW, C_Wh, frostsperre):
    ein = Wp * G / 1000 * PR
    if frostsperre:
        ein = np.where(T < 0, 0.0, ein)
    aus = P_mW / 1000.0
    cap = 0.8 * C_Wh
    soc, tief, ausfall = cap, cap, 0
    for e in ein:
        soc = min(cap, soc + e - aus)
        if soc < 0:
            ausfall += 1; soc = 0.0
        tief = min(tief, soc)
    return ausfall, tief

def min_wp(G, T, P, C, fs):
    lo, hi = 0.0, 200.0
    if simuliere(G, T, hi, P, C, fs)[0] > 0:
        return np.inf
    for _ in range(25):
        m = 0.5 * (lo + hi)
        if simuliere(G, T, m, P, C, fs)[0] == 0: hi = m
        else: lo = m
    return hi

def main():
    lines = ["Ertrag je Wp [Wh/Wp/Tag] (PR 0,75): Dezember-Mittel / schlechteste 7 Tage / schlechteste 14 Tage (2015-2020)",
             "| Ort | horizontal (0 Grad) | 60 Grad Sued | 90 Grad Sued (senkrecht) |", "|---|---|---|---|"]
    daten = {}
    for ort in ["hamburg", "muenchen"]:
        row = []
        for w in [0, 60, 90]:
            G, T, mon = lade(ort, w); daten[(ort, w)] = (G, T)
            tag = (G[: len(G) // 24 * 24].reshape(-1, 24).sum(1)) / 1000 * PR
            dez = tag[(mon[::24][: len(tag)] == 12)].mean()
            w7 = np.convolve(tag, np.ones(7) / 7, "valid").min()
            w14 = np.convolve(tag, np.ones(14) / 14, "valid").min()
            row.append(f"{dez:.2f} / {w7:.2f} / {w14:.2f}")
        lines.append(f"| {ort} | " + " | ".join(row) + " |")
    G, T = daten[("hamburg", 0)]
    lines.append(f"\nStunden mit T2m < 0 degC: Hamburg {np.mean(daten[('hamburg',0)][1] < 0)*100:.1f} %, "
                 f"Muenchen {np.mean(daten[('muenchen',0)][1] < 0)*100:.1f} %")

    verbrauch = {"Schlafmodus-Design (P5, 2-Mic-Wecker, 1 h/Tag aktiv)": 1.7,
                 "Produkt P5 dauerhaft + Remote-ID zyklisch": 23.0,
                 "Pro N9 + FPGA + Peil-CPU + Remote-ID": 35.0}
    lines.append("\nNoetige Modulleistung [Wp] fuer 0 Ausfallstunden 2015-2020 (Akku nutzbar 80 %). "
                 "Spalten: Akku 10 Wh / 20 Wh / 40 Wh; ohne | mit Frost-Ladesperre")
    lines.append("| Verbrauch | Ort | Ausrichtung | Akku 10 Wh | Akku 20 Wh | Akku 40 Wh |")
    lines.append("|---|---|---|---|---|---|")
    res = {}
    for vn, P in verbrauch.items():
        for ort in ["hamburg", "muenchen"]:
            for w in [0, 60, 90]:
                G, T = daten[(ort, w)]
                cells = []
                for C in [10, 20, 40]:
                    a = min_wp(G, T, P, C, False); b = min_wp(G, T, P, C, True)
                    res[(vn, ort, w, C)] = (a, b)
                    cells.append(f"{a:.2f} \\| {b:.2f}" if np.isfinite(b) else f"{a:.2f} \\| > 200")
                lines.append(f"| {vn} ({P} mW) | {ort} | {w} Grad | " + " | ".join(cells) + " |")
    # Flaechen: Scheibe 32 cm
    A = np.pi * 0.16**2 - np.pi * 0.03**2
    lines.append(f"\nScheibe 32 cm: Flaeche {A*1e4:.0f} cm^2, mit 70 % Zellbelegung und 21 % Zellwirkungsgrad "
                 f"{A*0.7*210:.1f} Wp")
    txt = "\n".join(lines); print(txt)
    open(os.path.join(OUT, "energiebilanz.md"), "w").write(txt + "\n")

    # Diagramm: noetige Wp ueber Verbrauch, Hamburg, Akku 20 Wh, mit Frostsperre
    Ps = [2, 5, 10, 15, 20, 25, 30, 40, 50]
    plt.figure(figsize=(8, 5))
    for ort, ls in [("hamburg", "-"), ("muenchen", "--")]:
        for w, c in [(0, "C0"), (60, "C1"), (90, "C2")]:
            G, T = daten[(ort, w)]
            plt.plot(Ps, [min_wp(G, T, P, 20, True) for P in Ps], ls, color=c, marker="o", ms=3,
                     label=f"{ort}, {w} Grad")
    plt.axhline(A * 0.7 * 210, color="k", lw=1)
    plt.text(2, A * 0.7 * 210 + 0.5, "Scheibe 32 cm, voll belegt", fontsize=8)
    plt.xlabel("mittlere Leistungsaufnahme [mW]"); plt.ylabel("noetige Modulleistung [Wp]")
    plt.title("0 Ausfaelle 2015-2020, Akku 20 Wh, Frost-Ladesperre, ohne Schnee")
    plt.grid(alpha=.3); plt.legend(fontsize=8); plt.ylim(0, 40); plt.tight_layout()
    plt.savefig(os.path.join(OUT, "energiebilanz.png"), dpi=130)

if __name__ == "__main__":
    main()


def min_akku(G, T, Wp, P, fs):
    lo, hi = 0.1, 2000.0
    if simuliere(G, T, Wp, P, hi, fs)[0] > 0:
        return np.inf
    for _ in range(30):
        m = 0.5 * (lo + hi)
        if simuliere(G, T, Wp, P, m, fs)[0] == 0: hi = m
        else: lo = m
    return hi


def frost_und_akku():
    lines = ["\nLaengste zusammenhaengende Frostperiode (T2m < 0 degC), 2015-2020:"]
    for ort in ["hamburg", "muenchen"]:
        G, T, mon = lade(ort, 0)
        runs, n = [], 0
        for t in T:
            n = n + 1 if t < 0 else 0
            runs.append(n)
        lines.append(f"  {ort}: {max(runs)/24:.1f} Tage am Stueck")
    lines.append("\nNoetiger Akku [Wh Nennenergie] fuer 0 Ausfaelle mit der 32-cm-Scheibe horizontal (11,4 Wp), "
                 "voll bzw. zu 30 % wirksam (Schmutz, Teilschatten, Teilschnee); ohne | mit Frost-Ladesperre")
    lines.append("| Verbrauch | Ort | 11,4 Wp | 3,4 Wp (30 %) |")
    lines.append("|---|---|---|---|")
    for P in [23.0, 35.0, 60.0]:
        for ort in ["hamburg", "muenchen"]:
            G, T, _ = lade(ort, 0)
            c = []
            for Wp in [11.4, 3.4]:
                a, b = min_akku(G, T, Wp, P, False), min_akku(G, T, Wp, P, True)
                c.append(f"{a:.1f} \\| {b:.1f}")
            lines.append(f"| {P:.0f} mW | {ort} | " + " | ".join(c) + " |")
    txt = "\n".join(lines); print(txt)
    open(os.path.join(OUT, "energiebilanz.md"), "a").write(txt + "\n")


if __name__ == "__main__":
    frost_und_akku()
