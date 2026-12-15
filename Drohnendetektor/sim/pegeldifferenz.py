"""Amplitudenunterschiede zwischen Mikrofonen: Fernfeld vs. Abschattung durch ein Gehaeuse.

Gehaeuse als schallharte Kugel (Radius a), Mikrofone auf der Oberflaeche. Analytische Loesung
(Rayleigh): p(theta) = i/(ka)^2 * sum (2n+1) i^n P_n(cos theta) / h_n'(ka); theta = 0 zur Quelle.
"""
import os

import numpy as np
from scipy.special import eval_legendre, spherical_jn, spherical_yn
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
C = 343.0


def p_kugel(f, a, theta, nmax=None):
    ka = 2 * np.pi * f / C * a
    nmax = nmax or int(ka + 10)
    p = 0j
    for n in range(nmax + 1):
        dh = spherical_jn(n, ka, derivative=True) + 1j * spherical_yn(n, ka, derivative=True)
        p = p + (2 * n + 1) * 1j**n * eval_legendre(n, -np.cos(theta)) / dh  # Welle e^{ikz} kommt aus -z
    return 1j / ka**2 * p


def main():
    f = np.geomspace(100, 8000, 200)
    th = np.radians(np.linspace(0, 180, 181))
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    lines = []
    for a in [0.03, 0.05, 0.10, 0.15]:
        vorn = 20 * np.log10(np.abs([p_kugel(fi, a, 0.0) for fi in f]))
        hinten = 20 * np.log10(np.abs([p_kugel(fi, a, np.pi) for fi in f]))
        seite = 20 * np.log10(np.abs([p_kugel(fi, a, np.pi / 2) for fi in f]))
        # 'hinten' hat bei hoeheren Frequenzen einen hellen Fleck; Minimum ueber 120-180 Grad nehmen
        schatten = np.array([np.min(20 * np.log10(np.abs(p_kugel(fi, a, th[th > np.radians(110)]))))
                             for fi in f])
        ax[0].semilogx(f, vorn - schatten, label=f"Kugel d = {int(2*a*100)} cm")
        for fx in [200, 500, 1000, 2000, 4000]:
            i = np.argmin(abs(f - fx))
            lines.append(f"d={int(2*a*100)} cm, {fx} Hz: vorn-seite {vorn[i]-seite[i]:+.1f} dB, "
                         f"vorn-schatten {vorn[i]-schatten[i]:+.1f} dB")
    ax[0].set(xlabel="Frequenz [Hz]", ylabel="Pegel Vorderseite - Schattenseite [dB]",
              title="Abschattung durch schallhartes Kugelgehaeuse")
    ax[0].grid(True, which="both", alpha=.3)
    ax[0].legend()
    for fx in [250, 1000, 2000, 4000]:
        ax[1].plot(np.degrees(th), 20 * np.log10(np.abs(p_kugel(fx, 0.05, th))), label=f"{fx} Hz")
    ax[1].set(xlabel="Winkel Mikrofon zur Quellrichtung [Grad]", ylabel="Pegel rel. Freifeld [dB]",
              title="Kugel d = 10 cm")
    ax[1].grid(True, alpha=.3)
    ax[1].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "pegeldifferenz.png"), dpi=130)
    # Fernfeld: reine Entfernungsdifferenz
    for r in [10, 50, 200]:
        lines.append(f"Fernfeld r={r} m, Wegdifferenz 0.2 m: {20*np.log10((r+0.2)/r):.3f} dB")
    txt = "\n".join(lines)
    print(txt)
    with open(os.path.join(OUT, "pegeldifferenz.md"), "w") as fh:
        fh.write(txt + "\n")


if __name__ == "__main__":
    main()
