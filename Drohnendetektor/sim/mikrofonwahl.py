"""Mikrofonwahl: Was bringt geringeres Eigenrauschen, was kostet Streuung der Tiefenabsenkung?

Teil A - Detektionsreichweite (Kriterium B5 aus reichweite_empa, Array 6 Mikrofone dauerhaft aktiv wie in
  netzkosten.py) in Abhaengigkeit vom Mikrofon-Eigenrauschen LA_self = 94 dB - SNR.
  Umgebungen: sehr ruhig 25 dB(A) (windstille Nacht abseits von Strassen, Annahme), laendlich Nacht 30, Tag 40.
Teil B - Phasenlaufzeit der Tiefenabsenkung (Hochpass 1. Ordnung, Eckfrequenz fc) und deren Unterschied zwischen
  zwei Exemplaren mit fc*(1-s) und fc*(1+s), s = 10 % (Annahme; Datenblaetter nennen keine Streuung).
  Peilfehler bei 0,6 m Basis ohne Kalibrierung.
Ausgabe: ergebnisse/mikrofonwahl.md"""
import os
import numpy as np
import akustik as ak
import reichweite_empa as re_

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
MICS = [("billig, z. B. MSM261 Low-Power", 62.0), ("MSM261 / IM66D130", 64.5), ("TDK T5838", 68.0),
        ("Infineon IM72D128VV01", 71.5), ("Infineon IM73D122", 73.0), ("sensiBel SBM100B (optisch)", 80.0)]
UMG = [("sehr ruhig 25", 25.0), ("laendlich Nacht 30", ak.HINTERGRUND["laendlich_nacht"]),
       ("laendlich Tag 40", ak.HINTERGRUND["laendlich_tag"])]


def teil_a():
    L = ["## A) Detektionsreichweite [m], Array 6 Mikrofone, Drohne 50 m hoch, Schwebeflug",
         "| Mikrofon | SNR [dB(A)] | Eigenrauschen [dB(A)] | " + " | ".join(f"{d}: {u}" for d in ("SSE 0,76 kg", "Classic 2,85 kg") for u, _ in UMG) + " |",
         "|" + "---|" * (3 + 2 * len(UMG))]
    for name, snr in MICS:
        re_.rauschen_terz.__defaults__ = (94.0 - snr,)
        row = []
        for dr in ("SSE_763g", "Classic_2850g"):
            for _, la in UMG:
                row.append(f"{re_.reichweiten(dr, 50.0, la, korr_dB=10 * np.log10(6))['B5']:.0f}")
        L.append(f"| {name} | {snr:.1f} | {94 - snr:.1f} | " + " | ".join(row) + " |")
    re_.rauschen_terz.__defaults__ = (re_.LA_SELF,)
    return L


def teil_b():
    L = ["", "## B) Streuung der Tiefenabsenkung: Laufzeitunterschied zweier Exemplare (fc +-10 %) und Peilfehler bei 0,6 m",
         "| fc [Hz] | f [Hz] | Phasenlaufzeit [us] | Unterschied [us] | Peilfehler [deg] |", "|---|---|---|---|---|"]
    for fc in (11.0, 20.0, 28.0):
        for f in (100.0, 150.0, 300.0, 1000.0):
            tau = lambda c: np.arctan(c / f) / (2 * np.pi * f)
            d = tau(1.1 * fc) - tau(0.9 * fc)
            L.append(f"| {fc:.0f} | {f:.0f} | {tau(fc) * 1e6:.0f} | {d * 1e6:.1f} | {np.degrees(d * 343 / 0.6):.2f} |")
    return L


if __name__ == "__main__":
    txt = "\n".join(["# Mikrofonwahl (sim/mikrofonwahl.py)", ""] + teil_a() + teil_b())
    open(os.path.join(OUT, "mikrofonwahl.md"), "w").write(txt + "\n")
    print(txt)
