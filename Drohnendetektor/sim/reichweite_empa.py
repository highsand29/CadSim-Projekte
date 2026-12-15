"""Reichweiten mit gemessenen Quellspektren (Empa, Wunderli et al. 2023) statt angenommener Harmonischer.

Drohne schwebt in Hoehe h, Detektor am Boden (Mikrofone ~1,5 m, Bodenreflexion vernachlaessigt).
Elevation theta = atan(h / x) bestimmt die Richtwirkung: in grosser Entfernung (flacher Winkel) strahlt
ein Multicopter oberhalb ~500 Hz bis ca. 5 dB schwaecher ab als unter 60 Grad (Referenz der Spektren).

Kriterien (je Mikrofon, 1 s Mittelung):
  A) Blattfolgeton: Linie im BPF-Terzband (Annahme: Terzpegel = Linienpegel), Linienbreite 5 % der
     Frequenz (Rotoren laufen mit unterschiedlicher, schwankender Drehzahl; Empa: bis 15 % Streuung),
     Energiedetektor wie reichweite.py: d = sqrt(M) * snr / sqrt(n_bins) >= 6,5.
  B) Breitband-Ueberschuss 0,8-5 kHz, SNR >= 0 dB (sicher) bzw. >= -5 dB (guter Klassifikator).
     Statistisch reichten ca. -10 dB (B*T = 4200), begrenzend ist aber die Schwankung des
     Hintergrunds -> Schwellen sind Annahmen.
  C) Richtung: Breitband-SNR je Mikrofon 150-6000 Hz >= -10 dB (256 ms, Median ca. 1,5 Grad) bzw.
     >= -15 dB (1 s Mittelung, ca. 2,5 Grad), Schwellen aus doa_empa.py (Empa-Spektrum).
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import akustik as ak

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
DF, M, D_SCHWELLE = 4.0, 4, 6.5
LA_SELF = 29.0  # Low-Power-Mikrofon (Schlafmodus), dB(A)
BW = ak.TERZ_F * (2 ** (1 / 6) - 2 ** (-1 / 6))  # Terzbandbreiten


def rauschen_terz(LA_bg, LA_self=LA_SELF):
    nb = 10 ** (ak.psd_hintergrund(ak.TERZ_F, LA_bg) / 10) * BW
    ns = 10 ** (ak.psd_eigenrauschen(ak.TERZ_F, LA_self) / 10) * BW
    return nb + ns  # Leistung je Terzband (linear, re p0^2)


def kriterien(name, x, h, LA_bg, linienbreite=0.05, korr_dB=0.0):
    r = np.hypot(x, h)
    th = np.degrees(np.arctan2(h, x))
    S = 10 ** (ak.terz_lp(name, r, th, korr_dB) / 10)
    N = rauschen_terz(LA_bg)
    # A) BPF-Linie
    bpf = ak.EMPA[name]["bpf"]
    i = np.argmin(np.abs(np.log(ak.TERZ_F / bpf)))
    n0 = N[i] / BW[i] * DF  # Rauschleistung je 4-Hz-Bin
    nbins = max(1.0, linienbreite * bpf / DF)
    dA = np.sqrt(M) * (S[i] / n0) / np.sqrt(nbins)
    # B) Breitband 0,8-5 kHz
    b = (ak.TERZ_F >= 800) & (ak.TERZ_F <= 5000)
    snrB = 10 * np.log10(S[b].sum() / N[b].sum())
    # C) DOA-Band 150-6000 Hz
    c = (ak.TERZ_F >= 160) & (ak.TERZ_F <= 6300)
    snrC = 10 * np.log10(S[c].sum() / rauschen_terz(LA_bg, 26.0)[c].sum())
    return dA, snrB, snrC


def reichweiten(name, h, LA_bg, **kw):
    xx = np.geomspace(1, 5000, 500)
    k = np.array([kriterien(name, x, h, LA_bg, **kw) for x in xx])
    last = lambda ok: xx[np.where(ok)[0].max()] if np.any(ok) else 0.0
    return dict(A=last(k[:, 0] >= D_SCHWELLE), B=last(k[:, 1] >= 0), B5=last(k[:, 1] >= -5),
                C10=last(k[:, 2] >= -10), C15=last(k[:, 2] >= -15))


def main():
    h = 50.0
    lines = [f"Horizontale Reichweite [m], Drohne schwebt in {h:.0f} m Hoehe, Messwerte Empa 2023 (Schwebeflug),",
             "1 Mikrofon, 1 s. A = Blattfolgeton-Linie (5 % breit), B = Breitband 0,8-5 kHz >= Hintergrund,",
             "C = Richtung (Breitband-SNR je Mic >= -10 dB bzw. >= -15 dB). 0 = schon senkrecht darunter zu leise.", "",
             "| Drohne | Hintergrund | A: BPF-Linie | B: Breitband 0 dB | B: Breitband -5 dB | C: Richtung ~1,5 Grad | C: Richtung ~2,5 Grad (1 s) |",
             "|---|---|---|---|---|---|---|"]
    res = {}
    for n in ak.EMPA:
        for bn, LA in ak.HINTERGRUND.items():
            r = reichweiten(n, h, LA)
            res[(n, bn)] = r
            lines.append(f"| {n} | {bn} ({LA:.0f} dB(A)) | {r['A']:.0f} | {r['B']:.0f} | {r['B5']:.0f} | {r['C10']:.0f} | {r['C15']:.0f} |")
    # Empfindlichkeiten fuer SSE, Stadtrand
    lines.append("\nEmpfindlichkeit SSE_763g, stadtrand:")
    for lab, kw, hh in [("Basis (h 50 m, Linie 5 %)", {}, 50), ("Linie 2 %", dict(linienbreite=0.02), 50),
                        ("Linie 15 %", dict(linienbreite=0.15), 50), ("Hoehe 20 m", {}, 20), ("Hoehe 120 m", {}, 120),
                        ("Vorwaertsflug +3 dB (C(proc) SSE)", dict(korr_dB=3.0), 50),
                        ("Quelle -5 dB (leisere Drohne / Ablesefehler)", dict(korr_dB=-5.0), 50)]:
        r = reichweiten("SSE_763g", hh, ak.HINTERGRUND["stadtrand"], **kw)
        lines.append(f"  {lab}: A {r['A']:.0f} m, B(0) {r['B']:.0f} m, B(-5) {r['B5']:.0f} m, "
                     f"C(-10) {r['C10']:.0f} m, C(-15) {r['C15']:.0f} m")

    # Diagramm: Terzspektren am Empfaenger vs. Hintergrund
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    for n in ak.EMPA:
        ax[0].semilogx(ak.TERZ_F, ak.EMPA[n]["Lw"], "o-", ms=3, label=f"{n} (BPF {ak.EMPA[n]['bpf']:.0f} Hz)")
    ax[0].set(xlabel="Terzband [Hz]", ylabel="Schallleistung Lw [dB]", title="Empa-Messung, zeta = 60 Grad, Schwebeflug")
    ax[0].grid(True, which="both", alpha=.3)
    ax[0].legend(fontsize=8)
    x = 300.0
    rr = np.hypot(x, h)
    th = np.degrees(np.arctan2(h, x))
    ax[1].semilogx(ak.TERZ_F, ak.terz_lp("SSE_763g", rr, th), "o-", ms=3, label=f"SSE in {x:.0f} m, {h:.0f} m hoch")
    for bn in ["laendlich_tag", "stadtrand"]:
        ax[1].semilogx(ak.TERZ_F, 10 * np.log10(rauschen_terz(ak.HINTERGRUND[bn])), "--", label=f"Hintergrund {bn}")
    ax[1].set(xlabel="Terzband [Hz]", ylabel="Terzpegel Lp [dB]", title="Signal vs. Hintergrund am Mikrofon")
    ax[1].grid(True, which="both", alpha=.3)
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "reichweite_empa.png"), dpi=130)

    txt = "\n".join(lines)
    print(txt)
    with open(os.path.join(OUT, "reichweite_empa.md"), "w") as fh:
        fh.write(txt + "\n")


if __name__ == "__main__":
    main()
