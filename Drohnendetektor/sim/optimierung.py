"""Designoptimierung: (A) Trichter/Parabolspiegel vs. Array, (C) Apertur vs. Arraygewinn und Reichweite.

Alle Rechnungen mit den Empa-Spektren (akustik.EMPA), Hintergrund 'laendlich_tag' (40 dB(A)) und
'stadtrand' (48 dB(A)), Drohne in 50 m Hoehe, Freifeld.

Trichter/Spiegel-Modell (Apertur-Faustformel, Reziprozitaet):
  Gewinn G(f) = max(1, eta * (pi D / lambda)^2), eta = 0,5; Halbwertsbreite ~ 58 Grad * lambda / D.
  Ein verlustfreier Empfaenger sammelt aus einem diffusen Feld im Mittel die Leistung wie ein
  Kugelmikrofon -> SNR-Gewinn = G gegen diffusen Laerm UND gegen Mikrofon-Eigenrauschen, aber nur
  fuer Quellen innerhalb der Keule.
Array: Delay-and-Sum (SRP) mit N Mikrofonen, SNR-Gewinn aus reichweite.arraygewinn (diffuser Laerm
  mit Kohaerenz sinc(kd) + unkorreliertes Eigenrauschen), gilt gleichzeitig fuer alle Richtungen.
Reichweite: groesste horizontale Entfernung, bei der das Breitband-SNR 160-6300 Hz NACH Gewinn
  >= -5 dB ist (relativer Vergleich; Schwelle wie Kriterium B/C in reichweite_empa.py).
  BPF-Linie (tieffrequent): Kriterium A aus reichweite_empa.py mit Gewinn im BPF-Band.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import akustik as ak
from reichweite import arraygewinn
from reichweite_empa import rauschen_terz, BW, DF, M, D_SCHWELLE

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
F = ak.TERZ_F
LA_HP = 26.0


def trichtergewinn(f, D, eta=0.5):
    x = np.pi * D * f / ak.C
    return np.maximum(1.0, eta * x**2)


def halbwertsbreite(f, D):
    return np.minimum(180.0, 58.0 * ak.C / f / D)


def gewinn_array(pos, LA_bg):
    nb = 10 ** (ak.psd_hintergrund(F, LA_bg) / 10)
    ns = 10 ** (ak.psd_eigenrauschen(F, LA_HP) / 10)
    return np.array([arraygewinn(pos, f, n_dir=100, anteil_diffus_lin=b / (b + s)) for f, b, s in zip(F, nb, ns)])


def reichweite(name, LA_bg, G, h=50.0, schwelle=-5.0):
    xx = np.geomspace(1, 5000, 400)
    N = rauschen_terz(LA_bg, LA_HP)
    c = (F >= 160) & (F <= 6300)
    bpf = ak.EMPA[name]["bpf"]
    i = np.argmin(np.abs(np.log(F / bpf)))
    nbins = max(1.0, 0.05 * bpf / DF)
    okB, okA = [], []
    for x in xx:
        r, th = np.hypot(x, h), np.degrees(np.arctan2(h, x))
        S = 10 ** (ak.terz_lp(name, r, th) / 10)
        okB.append(10 * np.log10(np.sum(S[c] * G[c]) / np.sum(N[c])) >= schwelle)
        n0 = N[i] / BW[i] * DF
        okA.append(np.sqrt(M) * S[i] * G[i] / n0 / np.sqrt(nbins) >= D_SCHWELLE)
    last = lambda ok: xx[np.where(ok)[0].max()] if np.any(ok) else 0.0
    return last(np.array(okB)), last(np.array(okA))


def main():
    lines = []
    # ---- A: Trichter / Spiegel
    lines.append("A) Trichter/Parabolspiegel: Gewinn [dB] / Halbwertsbreite [Grad]")
    fz = [125, 250, 500, 1000, 2000, 4000]
    lines.append("| Durchmesser | " + " | ".join(f"{f} Hz" for f in fz) + " |")
    lines.append("|---|" + "---|" * len(fz))
    for D in [0.1, 0.2, 0.3, 0.5, 1.0]:
        lines.append(f"| {D*100:.0f} cm | " + " | ".join(
            f"{10*np.log10(trichtergewinn(f, D)):.0f} / {halbwertsbreite(f, D):.0f}" for f in fz) + " |")
    lines.append("\nAnzahl Trichter fuer die obere Halbkugel (2 pi sr) ~ G/2 (bei gegebener Frequenz):")
    for D in [0.2, 0.3, 0.5]:
        lines.append(f"  D {D*100:.0f} cm: " + ", ".join(
            f"{f} Hz: {max(1, trichtergewinn(f, D)/2):.0f}" for f in [1000, 2000, 4000]))

    # ---- Vergleich der Konfigurationen
    konf = {
        "1 Kugelmikrofon (Referenz)": lambda LA: np.ones_like(F),
        "Trichter D 30 cm, Drohne in der Keule": lambda LA: trichtergewinn(F, 0.30),
        "Parabolspiegel D 50 cm, Drohne in der Keule": lambda LA: trichtergewinn(F, 0.50),
        "Array P5, 30 cm (5 Mics)": lambda LA: gewinn_array(ak.geometrie("P5", 0.30), LA),
        "Array P5, 1 m (5 Mics)": lambda LA: gewinn_array(ak.geometrie("P5", 1.0), LA),
        "Array P5, 2 m (5 Mics)": lambda LA: gewinn_array(ak.geometrie("P5", 2.0), LA),
        "Array N9: P5 30 cm + 4 aussen, 1,5 m (9 Mics)": lambda LA: gewinn_array(ak.geometrie("N9", 1.5), LA),
        "Array H6+1, 30 cm, 13 Mics (Ring 12 + Mitte oben)": None,
    }
    # 13er-Array: Ring 12 Mics Durchmesser 30 cm + 1 oben
    a = np.arange(12) * np.pi / 6
    p13 = np.vstack([np.c_[0.15 * np.cos(a), 0.15 * np.sin(a), np.zeros(12)], [0, 0, 0.11]])
    konf["Array H6+1, 30 cm, 13 Mics (Ring 12 + Mitte oben)"] = lambda LA: gewinn_array(p13, LA)

    for bn in ["laendlich_tag", "stadtrand"]:
        LA = ak.HINTERGRUND[bn]
        lines.append(f"\nC) Reichweiten [m], {bn} ({LA:.0f} dB(A)), Drohne 50 m hoch. "
                     "Breitband: SNR nach Gewinn >= -5 dB; BPF-Linie: Kriterium A")
        lines.append("| Konfiguration | Gewinn 250 Hz | Gewinn 2 kHz | SSE breitband | SSE BPF | Classic breitband | Classic BPF (180 Hz) | XL breitband | XL BPF (127 Hz) |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for kn, gf in konf.items():
            G = gf(LA)
            g250 = 10 * np.log10(np.interp(250, F, G))
            g2k = 10 * np.log10(np.interp(2000, F, G))
            row = []
            for dn in ["SSE_763g", "Classic_2850g", "XL_3350g"]:
                rb, ra = reichweite(dn, LA, G)
                row += [f"{rb:.0f}", f"{ra:.0f}"]
            lines.append(f"| {kn} | {g250:.1f} dB | {g2k:.1f} dB | " + " | ".join(row) + " |")
            if bn == "laendlich_tag":
                plt.figure(1)
                plt.semilogx(F, 10 * np.log10(G), "o-", ms=3, label=kn)
    plt.figure(1, figsize=(9, 5))
    plt.xlabel("Frequenz [Hz]")
    plt.ylabel("SNR-Gewinn gegenueber 1 Kugelmikrofon [dB]")
    plt.title("Gewinn: Trichter/Spiegel (nur in der Keule) vs. Arrays (alle Richtungen), 40 dB(A)")
    plt.grid(True, which="both", alpha=.3)
    plt.legend(fontsize=7)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "optimierung_gewinn.png"), dpi=130)

    # Windbedingte Richtungsverfaelschung
    lines.append("\nRichtungsfehler durch Wind quer zur Schallausbreitung ~ v/c: " + ", ".join(
        f"{v} m/s: {np.degrees(v/ak.C):.1f} Grad" for v in [2, 5, 10]))
    lines.append("Fraunhofer-Abstand 2 D^2 / lambda bei 2 kHz (darunter ist die Wellenfront gekruemmt): " + ", ".join(
        f"D {D} m: {2*D**2/(ak.C/2000):.0f} m" for D in [0.3, 1.0, 2.0]))
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join(OUT, "optimierung.md"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
