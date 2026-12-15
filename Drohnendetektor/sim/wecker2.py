"""Wecker mit 2 Mikrofonen: Detektion einer gerichteten Quelle ueber den GCC-PHAT-Spitzenwert.
Statistik: Maximum der ueber 1 s (4 x 256 ms) gemittelten, PHAT-gewichteten Kreuzkorrelation im
physikalisch moeglichen Verzoegerungsbereich (|tau| <= d/c), Band 800-6000 Hz (unterdrueckt die
Kohaerenz des diffusen Feldes bei tiefen Frequenzen). Rauschen wie doa.py (50 % diffus, 50 % unkorreliert).
Signal: Empa-Spektrum SSE (doa_empa.py). Schwelle aus reinen Rauschlaeufen fuer Pfa = 1 %.
Pfa je Sekunde 1 % ist fuer Dauerbetrieb zu hoch; zusaetzlich verlangt der Wecker, dass die Spitze
mehrere Sekunden an derselben Verzoegerung bleibt (Fehlalarmrate dadurch stark reduziert, hier nicht
modelliert)."""
import os, sys
import numpy as np
import akustik as ak
import doa, doa_empa  # noqa: F401  (setzt Empa-Signal)

FS, NFFT, UPS = 16000, 4096, 8
BAND = (800.0, 6000.0)

def statistik(rng, pos, snr, u):
    G = 0
    for _ in range(4):
        f, X = doa.mikrofonsignale(rng, pos, u, snr, FS, NFFT)
        G = G + X[0] * np.conj(X[1])
    band = (f >= BAND[0]) & (f <= BAND[1])
    G = np.where(band, G / (np.abs(G) + 1e-12), 0)
    r = np.fft.irfft(G, n=NFFT * UPS)
    lmax = int(np.ceil(np.linalg.norm(pos[0] - pos[1]) / ak.C * FS * UPS))
    return np.max(np.r_[r[:lmax + 1], r[-lmax:]])

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = np.random.default_rng(5)
    pos = np.array([[0.1, 0, 0], [-0.1, 0, 0]])
    rnd_u = lambda: ak.richtung(rng.uniform(0, 360), rng.uniform(5, 60))
    s0 = np.array([statistik(rng, pos, -300, rnd_u()) for _ in range(2 * n)])
    thr = np.percentile(s0, 99)
    lines = [f"2 Mikrofone 20 cm, Band 800-6000 Hz, 1 s, Pfa 1 % je Entscheidung (n = {n})",
             "| Breitband-SNR je Mic (150-6000 Hz) | Pd |", "|---|---|"]
    for snr in [-25, -20, -17, -15, -12, -10]:
        s1 = np.array([statistik(rng, pos, snr, rnd_u()) for _ in range(n)])
        lines.append(f"| {snr} dB | {np.mean(s1 > thr)*100:.0f} % |")
    txt = "\n".join(lines); print(txt)
    open(os.path.join(doa.OUT, "wecker2.md"), "w").write(txt + "\n")
