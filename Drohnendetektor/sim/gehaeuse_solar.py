"""Solarertrag gewoelbter/pyramidenfoermiger Gehaeuse im Vergleich zur waagrechten Scheibe.

Daten: PVGIS stuendlich 2015-2020 (Hamburg, Muenchen), Neigung 35/50 Grad, Ausrichtung Sued/Ost/West/Nord
(Datei ts_{ort}_{neigung}_{aspect}.json, aspect 0 = Sued, 90 = West, -90 = Ost, 180 = Nord).
Grundflaeche gleich (Durchmesser 32 cm -> 11,4 Wp bei waagrechter Vollbelegung, ~142 Wp/m^2).
Pyramide (4 Seiten): jede Seite hat projiziert 1/4 der Grundflaeche, Zellflaeche = Grundflaeche/4/cos(Neigung).
Kegel: naeherungsweise Mittel ueber die 4 Himmelsrichtungen (gleiche Formel). Keine Eigenverschattung
(konvexer Koerper). Seiten parallel mit Dioden oder je ein MPPT: Ertraege addieren sich (ideal).
Kennzahlen: Jahresertrag, Dezember, schlechteste 14 Tage; hoechster Dauerverbrauch ohne Ausfall
(Akku 20 Wh, Frost-Ladesperre) - aus energiebilanz.simuliere."""
import os
import numpy as np
import energiebilanz as eb

OUT = eb.OUT
WP_M2 = 11.4 / (np.pi * 0.16 ** 2)
A_FP = np.pi * 0.16 ** 2
ASP = {"S": 0, "W": 90, "O": -90, "N": 180}


def lade_neigung(ort, w, asp):
    import json
    h = eb.lies_pvgis(f"ts_{ort}_{w}_{asp}.json")
    return np.array([x["G(i)"] for x in h])


def formen(ort):
    G0, T, mon = eb.lade(ort, 0)
    out = {"Scheibe waagrecht": (A_FP * G0, A_FP)}
    for w in (35, 50):
        g = {k: lade_neigung(ort, w, a) for k, a in ASP.items()}
        af = A_FP / 4 / np.cos(np.radians(w))
        out[f"Pyramide/Kegel {w} Grad, alle 4 Seiten"] = (af * sum(g.values()), 4 * af)
        out[f"Pyramide {w} Grad, Nordseite ohne Zellen"] = (af * (g["S"] + g["O"] + g["W"]), 3 * af)
        ah = A_FP / 2 / np.cos(np.radians(w))
        out[f"Satteldach {w} Grad, First Ost-West (Flaechen Sued+Nord)"] = (ah * (g["S"] + g["N"]), 2 * ah)
        out[f"Satteldach {w} Grad, First Nord-Sued (Flaechen Ost+West)"] = (ah * (g["O"] + g["W"]), 2 * ah)
        out[f"Pultdach {w} Grad nach Sued (Referenz, muss ausgerichtet werden)"] = (A_FP / np.cos(np.radians(w)) * g["S"], A_FP / np.cos(np.radians(w)))
    return out, T, mon


def max_verbrauch(G_eq, T, C_Wh=20.0, frost=True):
    """G_eq: Einstrahlung * Zellflaeche [W]; Wp = Flaeche*WP_M2 -> Ertrag = G_eq*WP_M2/1000*PR."""
    lo, hi = 0.0, 500.0
    for _ in range(22):
        m = 0.5 * (lo + hi)
        if eb.simuliere(G_eq, T, WP_M2, m, C_Wh, frost)[0] == 0: lo = m
        else: hi = m
    return lo


def main():
    lines = ["Gleiche Grundflaeche (D 32 cm). Ertrag in Wh/Tag (PR 0,75): Jahresmittel / Dezember / schlechteste 14 Tage. "
             "Wp = installierte Zellleistung. P_max = hoechster Dauerverbrauch ohne Ausfall 2015-2020 "
             "(Akku 20 Wh, Frost-Ladesperre).",
             "| Ort | Form | Zellen [Wp] | Jahr | Dezember | schlechteste 14 Tage | P_max mit Frostsperre [mW] | P_max ohne Frostsperre (Akku beheizt/LTO) [mW] |",
             "|---|---|---|---|---|---|---|---|"]
    for ort in ("hamburg", "muenchen"):
        F, T, mon = formen(ort)
        for name, (Geq, A) in F.items():
            e = Geq * WP_M2 / 1000 * eb.PR  # W je Stunde = Wh
            tag = e[: len(e) // 24 * 24].reshape(-1, 24).sum(1)
            dez = tag[mon[::24][: len(tag)] == 12].mean()
            w14 = np.convolve(tag, np.ones(14) / 14, "valid").min()
            pm = max_verbrauch(Geq, T); pf = max_verbrauch(Geq, T, frost=False)
            lines.append(f"| {ort} | {name} | {A*WP_M2:.1f} | {tag.mean():.1f} | {dez:.2f} | {w14:.2f} | {pm:.0f} | {pf:.0f} |")
            print(lines[-1], flush=True)
    txt = "\n".join(lines)
    open(os.path.join(OUT, "gehaeuse_solar.md"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
