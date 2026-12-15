"""Variante: SRP-PHAT mit Mittelung der Kreuzspektren ueber mehrere Fenster (1 s) und Maske auf
spektrale Spitzen (Harmonische) - fuer Richtungsbestimmung nahe der Detektionsgrenze."""
import sys, os
import numpy as np
import akustik as ak
import doa

def schaetze_gemittelt(srp, f, frames, maske_faktor=4.0):
    band = (f >= doa.BAND[0]) & (f <= doa.BAND[1])
    auto = np.mean([np.mean(np.abs(X) ** 2, axis=0) for X in frames], axis=0)
    # Rauschboden per gleitendem Median, Maske = Bins deutlich darueber
    from scipy.ndimage import median_filter
    floor = median_filter(auto, size=101)
    mask = band & (auto > maske_faktor * floor) if maske_faktor else band
    if mask.sum() < 10:
        mask = band
    P = np.zeros(len(srp.U))
    for p, (i, j) in enumerate(srp.pairs):
        G = np.mean([X[i] * np.conj(X[j]) for X in frames], axis=0)
        G = np.where(mask, G / (np.abs(G) + 1e-12), 0)
        r = np.fft.irfft(G, n=srp.nfu)
        l = srp.lag[p]; l0 = np.floor(l).astype(int); fr = l - l0
        P += (1 - fr) * r[l0 % srp.nfu] + fr * r[(l0 + 1) % srp.nfu]
    return srp.U[np.argmax(P)]

def lauf(geo, ap, snr, n, nframes, maske, fs=16000, nfft=4096, seed=0):
    rng = np.random.default_rng(seed)
    pos = ak.geometrie(geo, ap); srp = doa.SRP(pos, fs, nfft)
    err = []
    for _ in range(n):
        u = ak.richtung(rng.uniform(0, 360), rng.uniform(5, 60))
        frames = []
        for _ in range(nframes):
            f, X = doa.mikrofonsignale(rng, pos, u, snr, fs, nfft)
            frames.append(X)
        err.append(doa.winkelfehler(u, schaetze_gemittelt(srp, f, frames, maske)))
    return np.array(err)

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    lines = [f"P5, 20 cm: Median / 90-%-Quantil Winkelfehler [Grad], n = {n}",
             "| SNR je Mikrofon | 1 Fenster, Vollband | 4 Fenster (1 s), Vollband | 4 Fenster (1 s), Maske Harmonische |",
             "|---|---|---|---|"]
    for snr in [-15, -10, -5]:
        row = []
        for nf, m in [(1, 0), (4, 0), (4, 4.0)]:
            e = lauf("P5", 0.2, snr, n, nf, m, seed=snr + 100)
            row.append("%.1f / %.1f" % (np.median(e), np.percentile(e, 90)))
        lines.append(f"| {snr} dB | " + " | ".join(row) + " |")
    txt = "\n".join(lines); print(txt)
    open(os.path.join(doa.OUT, "doa_lang.md"), "w").write(txt + "\n")
