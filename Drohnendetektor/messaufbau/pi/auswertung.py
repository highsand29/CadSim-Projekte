"""WAV-Aufnahme auswerten: Spektrogramm und Richtung über der Zeit, mehrere Peilverfahren im Vergleich, als PNG.

  python auswertung.py demo.wav [--wahr demo_wahr.csv] [--verfahren SRP-PHAT,NormMUSIC,MUSIC] [--fenster 0.5]
SRP-PHAT ist das eigene Verfahren aus ddmess.py (wie im Detektor geplant); alles andere kommt aus pyroomacoustics."""
import argparse
import json
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import ddmess as dd


class Pra:
    def __init__(self, name, mic):
        import pyroomacoustics as pra
        self.stft, self.name = pra.transform.stft.analysis, name
        self.d = pra.doa.algorithms[name](mic.T, dd.FS, dd.NFFT, c=dd.C, num_src=1, dim=3, n_grid=6000)

    def peilen(self, x):
        X = self.stft(x, dd.NFFT, dd.HOP, win=np.hanning(dd.NFFT)).transpose(2, 1, 0)
        self.d.locate_sources(X, freq_range=[dd.F_LO, dd.F_HI])
        return (90 - np.degrees(self.d.azimuth_recon[0])) % 360, 90 - np.degrees(self.d.colatitude_recon[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wav")
    ap.add_argument("--wahr", help="CSV mit zeit_s, azimut_grad, elevation_grad (z. B. aus dem Flugprotokoll)")
    ap.add_argument("--verfahren", default="SRP-PHAT,NormMUSIC,MUSIC")
    ap.add_argument("--fenster", type=float, default=0.5, help="Mittelungszeit in s")
    ap.add_argument("--konfig", default=os.path.join(dd.HIER, "mikrofone.json"))
    a = ap.parse_args()
    cfg = json.load(open(a.konfig))
    w = dd.Wav(a.wav)
    x = w.lesen(w.w.getnframes()) / 2 ** 23
    x -= x.mean(0)
    mic = np.array(cfg["positionen_mm"]) / 1000
    if any(cfg["versatz_us"]):                                             # Laufzeitfehler aus 'ddmess.py abgleich'
        f = np.fft.rfftfreq(len(x), 1 / dd.FS)[:, None]
        x = np.fft.irfft(np.fft.rfft(x, axis=0) * np.exp(2j * np.pi * f * np.array(cfg["versatz_us"]) * 1e-6), len(x), axis=0)
    n = int(a.fenster * dd.FS)
    start = np.arange(0, len(x) - n + 1, n)
    zeit = (start + n / 2) / dd.FS
    wahr = np.genfromtxt(a.wahr, delimiter=",", names=True) if a.wahr else None

    fig, ax = plt.subplots(3, 1, figsize=(11, 9), sharex=True, constrained_layout=True)
    P, f, t, _ = ax[0].specgram(x[:, 0], 4096, dd.FS, noverlap=2048, cmap="Blues")
    ax[0].images[0].set_clim(np.percentile(10 * np.log10(P[f < 5000] + 1e-20), [40, 99.7]))
    ax[0].set(ylim=(0, 4000), ylabel="Frequenz [Hz]", title=f"{os.path.basename(a.wav)}: Mikrofon 1")
    if wahr is not None:
        for k, s in ((1, "azimut_grad"), (2, "elevation_grad")):
            ax[k].plot(wahr["zeit_s"], wahr[s], ".", color="#999", ms=3, label="wahr")
    for (name, m), farbe in zip(zip(a.verfahren.split(","), "o^sDvP"), ["#257de0", "#f47230", "#00b894", "#8e44ad", "#c0392b", "#555"]):
        p = dd.Peiler(dict(cfg, versatz_us=[0] * dd.KAN)) if name == "SRP-PHAT" else Pra(name, mic)
        t0 = time.time()
        e = np.array([p.peilen(x[i:i + n])[:2] for i in start])
        ms = (time.time() - t0) / len(start) * 1000
        zeile = f"{name:10s} {ms:6.0f} ms je Schätzung"
        if wahr is not None:
            ref = np.stack([np.interp(zeit, wahr["zeit_s"], dd.richtung(wahr["azimut_grad"], wahr["elevation_grad"])[:, i]) for i in range(3)], -1)
            ref /= np.linalg.norm(ref, axis=1)[:, None]
            fe = np.degrees(np.arccos(np.clip(np.sum(ref * dd.richtung(e[:, 0], e[:, 1]), 1), -1, 1)))
            zeile += f", Fehler Median {np.median(fe):4.1f}°, 90 % {np.percentile(fe, 90):5.1f}°, Ausreißer > 10°: {100 * np.mean(fe > 10):.0f} %"
        print(zeile)
        for k in (0, 1):
            ax[k + 1].plot(zeit, e[:, k], m, color=farbe, ms=4.5, mfc="none", label=name)
    ax[1].set(ylabel="Azimut [°] (0 = Nord, 90 = Ost)", ylim=(0, 360), yticks=range(0, 361, 90))
    ax[2].set(ylabel="Elevation [°]", ylim=(-12, 92), xlabel="Zeit [s]")
    for q in ax[1:]:
        q.grid(alpha=0.3)
    ax[0].set_xlim(0, len(x) / dd.FS)
    ax[1].legend(ncol=5, fontsize=8)
    aus = os.path.splitext(a.wav)[0] + "_auswertung.png"
    fig.savefig(aus, dpi=130)
    print(aus)


if __name__ == "__main__":
    main()
