"""Monte-Carlo-Simulation der Richtungsbestimmung (SRP-PHAT) fuer verschiedene Mikrofonanordnungen.

Signal: Drohne mit 4 Rotoren (BPF ~200 Hz +-1 % je Rotor), Harmonische bis 8 kHz (-2.5 dB/Harmonische)
plus breitbandiger Anteil (-10 dB). Ebene Welle (Fernfeld), Freifeld (Gehaeuse nicht modelliert).
Rauschen je Mikrofon: 50 % diffuses Umgebungsfeld (64 ebene Wellen, rosa) + 50 % unkorreliert
(Eigenrauschen, Wind). SNR je Mikrofon im Band 150..6000 Hz.
Schaetzer: GCC-PHAT je Mikrofonpaar (8x interpoliert), Summe ueber Paare auf 1-Grad-Raster der
oberen Halbkugel (el = 0..90 Grad, Montage am Boden/Mast).
"""
import os
import sys
from itertools import combinations

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import akustik as ak

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
BAND = (150.0, 6000.0)
UPS = 8


def drohnensignal(rng, nfft, fs, f0=200.0):
    f = np.fft.rfftfreq(nfft, 1 / fs)
    X = np.zeros(len(f), complex)
    t = np.arange(nfft) / fs
    for _ in range(4):
        f0r = f0 * (1 + 0.01 * rng.normal())
        for k in range(1, int(8000 // f0r) + 1):
            a = 10 ** (-2.5 * (k - 1) / 20)
            # leichte Drehzahlschwankung -> Linienverbreiterung
            ph = 2 * np.pi * k * f0r * t + k * 0.5 * np.sin(2 * np.pi * 3 * t + rng.uniform(0, 6.3))
            X += a * np.fft.rfft(np.cos(ph + rng.uniform(0, 2 * np.pi)))
    tonal = np.sum(np.abs(X) ** 2)
    B = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f)))
    B[f > 8000] = 0  # Breitbandanteil wie die Toene bis 8 kHz (unabhaengig von fs)
    B *= np.sqrt(0.1 * tonal / np.sum(np.abs(B) ** 2))
    return f, X + B


def mikrofonsignale(rng, pos, u, snr_db, fs, nfft):
    f, S = drohnensignal(rng, nfft, fs)
    tau = -(pos @ u) / ak.C  # Mikrofone in Quellrichtung hoeren frueher
    Xs = S[None, :] * np.exp(-2j * np.pi * f[None, :] * tau[:, None])
    # diffuses Feld
    nd = rng.normal(size=(64, 3))
    nd /= np.linalg.norm(nd, axis=1, keepdims=True)
    pink = 1 / np.sqrt(np.maximum(f, 50.0))
    Nd = np.zeros_like(Xs)
    for v in nd:
        src = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * pink
        Nd += src[None, :] * np.exp(2j * np.pi * f[None, :] * (pos @ v)[:, None] / ak.C)
    Nu = (rng.normal(size=Xs.shape) + 1j * rng.normal(size=Xs.shape)) * pink[None, :]
    band = (f >= BAND[0]) & (f <= BAND[1])
    pw = lambda Z: np.mean(np.sum(np.abs(Z[:, band]) ** 2, axis=1))
    Nd *= np.sqrt(0.5 / pw(Nd))
    Nu *= np.sqrt(0.5 / pw(Nu))
    Xs *= np.sqrt(10 ** (snr_db / 10) / pw(Xs))
    return f, Xs + Nd + Nu


class SRP:
    def __init__(self, pos, fs, nfft, step=1.0):
        self.pos, self.fs, self.nfft = pos, fs, nfft
        self.pairs = list(combinations(range(len(pos)), 2))
        az = np.arange(0, 360, step)
        el = np.arange(0, 90 + step / 2, step)
        A, E = np.meshgrid(az, el, indexing="ij")
        self.az, self.el = A.ravel(), E.ravel()
        U = ak.richtung(self.az, self.el)
        self.U = U
        nfu = nfft * UPS
        lag = np.zeros((len(self.pairs), len(U)))
        for p, (i, j) in enumerate(self.pairs):
            # tau_i - tau_j in Samples (hochgetastet)
            lag[p] = (-(U @ pos[i]) + (U @ pos[j])) / ak.C * fs * UPS
        self.lag = lag
        self.nfu = nfu

    def schaetze(self, f, X):
        band = (f >= BAND[0]) & (f <= BAND[1])
        P = np.zeros(len(self.U))
        for p, (i, j) in enumerate(self.pairs):
            G = X[i] * np.conj(X[j])
            G = np.where(band, G / (np.abs(G) + 1e-12), 0)
            r = np.fft.irfft(G, n=self.nfu)  # r[l]: Korrelation bei Verzoegerung tau_i - tau_j = l
            l = self.lag[p]
            l0 = np.floor(l).astype(int)
            fr = l - l0
            P += (1 - fr) * r[l0 % self.nfu] + fr * r[(l0 + 1) % self.nfu]
        k = np.argmax(P)
        return self.U[k]


def winkelfehler(u, v):
    return np.degrees(np.arccos(np.clip(np.sum(u * v, axis=-1), -1, 1)))


def lauf(geo, ap, snr, n, fs=16000, nfft=4096, seed=0, el_bereich=(5, 60)):
    rng = np.random.default_rng(seed)
    pos = ak.geometrie(geo, ap)
    srp = SRP(pos, fs, nfft)
    err, eel, els = [], [], []
    for _ in range(n):
        az, el = rng.uniform(0, 360), rng.uniform(*el_bereich)
        u = ak.richtung(az, el)
        f, X = mikrofonsignale(rng, pos, u, snr, fs, nfft)
        v = srp.schaetze(f, X)
        err.append(winkelfehler(u, v))
        eel.append(abs(np.degrees(np.arcsin(v[2])) - el))
        els.append(el)
    return np.array(err), np.array(eel), np.array(els)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    geos = ["Q4", "T4", "P5", "O6", "H6"]
    snrs = [-10, -5, 0, 5, 10]
    aps = [0.05, 0.10, 0.20, 0.30, 0.50]
    res = {}
    lines = []
    # 1) Fehler vs. SNR bei 20 cm Apertur (fs = 16 kHz, 256 ms Fenster)
    for g in geos:
        for s in snrs:
            e, ee, _ = lauf(g, 0.20, s, n, seed=hash((g, s)) % 2**31)
            res[("snr", g, s)] = (np.median(e), np.percentile(e, 90), np.median(ee))
    # 2) Fehler vs. Apertur bei 0 dB
    for g in ["Q4", "T4", "P5", "O6"]:
        for a in aps:
            e, ee, _ = lauf(g, a, 0, n, seed=hash((g, a)) % 2**31)
            res[("ap", g, a)] = (np.median(e), np.percentile(e, 90), np.median(ee))
    # 3) Abtastrate 16 vs 48 kHz (P5, 20 cm, 0 dB), gleiche Fensterdauer
    for fs, nfft in [(16000, 4096), (48000, 12288)]:
        e, ee, _ = lauf("P5", 0.20, 0, n, fs=fs, nfft=nfft, seed=7)
        res[("fs", fs)] = (np.median(e), np.percentile(e, 90), np.median(ee))
    # 4) Elevationsfehler ueber Elevation: Q4 (eben) vs P5 (3D), 5 dB
    elk = {}
    for g in ["Q4", "P5"]:
        e, ee, els = lauf(g, 0.20, 5, 4 * n, seed=11, el_bereich=(2, 80))
        elk[g] = (els, ee)

    fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
    for g in geos:
        ax[0].plot(snrs, [res[("snr", g, s)][0] for s in snrs], "o-", label=f"{g} (N={len(ak.geometrie(g, .2))})")
    ax[0].set(xlabel="SNR je Mikrofon [dB] (150-6000 Hz)", ylabel="Median Winkelfehler [Grad]",
              title="Apertur 20 cm, fs 16 kHz, Fenster 256 ms", yscale="log")
    ax[0].grid(True, which="both", alpha=.3)
    ax[0].legend()
    for g in ["Q4", "T4", "P5", "O6"]:
        ax[1].plot([a * 100 for a in aps], [res[("ap", g, a)][0] for a in aps], "o-", label=g)
    ax[1].set(xlabel="Apertur (groesster Mikrofonabstand) [cm]", ylabel="Median Winkelfehler [Grad]",
              title="SNR 0 dB je Mikrofon", yscale="log")
    ax[1].grid(True, which="both", alpha=.3)
    ax[1].legend()
    bins = np.arange(0, 85, 10)
    for g in ["Q4", "P5"]:
        els, ee = elk[g]
        idx = np.digitize(els, bins)
        med = [np.median(ee[idx == i]) if np.any(idx == i) else np.nan for i in range(1, len(bins))]
        ax[2].plot(bins[:-1] + 5, med, "o-", label=f"{g} ({'eben' if g == 'Q4' else '3D'})")
    ax[2].set(xlabel="Elevation der Drohne [Grad]", ylabel="Median Elevationsfehler [Grad]",
              title="Eben vs. 3D, 20 cm, SNR 5 dB")
    ax[2].grid(True, alpha=.3)
    ax[2].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "doa.png"), dpi=130)

    lines.append(f"Median / 90-%-Quantil Winkelfehler [Grad]; n = {n} je Punkt")
    lines.append("\nA) Apertur 20 cm, SNR je Mikrofon:")
    lines.append("| Geometrie | " + " | ".join(f"{s} dB" for s in snrs) + " |")
    lines.append("|---|" + "---|" * len(snrs))
    for g in geos:
        lines.append(f"| {g} | " + " | ".join("%.1f / %.1f" % res[("snr", g, s)][:2] for s in snrs) + " |")
    lines.append("\nB) SNR 0 dB, Apertur:")
    lines.append("| Geometrie | " + " | ".join(f"{int(a*100)} cm" for a in aps) + " |")
    lines.append("|---|" + "---|" * len(aps))
    for g in ["Q4", "T4", "P5", "O6"]:
        lines.append(f"| {g} | " + " | ".join("%.1f / %.1f" % res[("ap", g, a)][:2] for a in aps) + " |")
    lines.append("\nC) P5, 20 cm, 0 dB: " + ", ".join(
        "fs %d kHz: %.1f / %.1f" % (fs // 1000, *res[("fs", fs)][:2]) for fs in (16000, 48000)))
    lines.append("\nD) Elevationsfehler (Median) bei el < 20 Grad: " + ", ".join(
        "%s: %.1f" % (g, np.median(elk[g][1][elk[g][0] < 20])) for g in elk))
    txt = "\n".join(lines)
    print(txt)
    with open(os.path.join(OUT, "doa.md"), "w") as fh:
        fh.write(txt + "\n")


if __name__ == "__main__":
    main()
