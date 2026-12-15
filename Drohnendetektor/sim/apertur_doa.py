"""Richtungsfehler vs. Apertur und Mikrofonzahl bei kleinem SNR, Empa-Signal (SSE breitbandig bzw.
Classic mit tiefem BPF), 1 s Mittelung (4 x 256 ms), SRP-PHAT 150-6000 Hz, Fernfeld, Freifeld."""
import os, sys
import numpy as np
import akustik as ak
import doa, doa_empa, doa_lang  # doa_empa ersetzt das Signalmodell

def ring13(ap):
    a = np.arange(12) * np.pi / 6
    p = np.vstack([np.c_[ap / 2 * np.cos(a), ap / 2 * np.sin(a), np.zeros(12)], [0, 0, 0.11 * ap / 0.3]])
    return p - p.mean(0)

def lauf(pos, snr, n, seed, name):
    rng = np.random.default_rng(seed)
    srp = doa.SRP(pos, 16000, 4096)
    doa.drohnensignal = lambda rng, nfft, fs: doa_empa.drohnensignal_empa(rng, nfft, fs, name)
    err = []
    for _ in range(n):
        u = ak.richtung(rng.uniform(0, 360), rng.uniform(5, 60))
        frames = [doa.mikrofonsignale(rng, pos, u, snr, 16000, 4096)[1] for _ in range(4)]
        f = np.fft.rfftfreq(4096, 1 / 16000)
        err.append(doa.winkelfehler(u, doa_lang.schaetze_gemittelt(srp, f, frames, 0)))
    e = np.array(err)
    return np.median(e), np.percentile(e, 90), np.mean(e > 10) * 100

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    konf = {"P5 30 cm (5)": ak.geometrie("P5", 0.3), "P5 1 m (5)": ak.geometrie("P5", 1.0),
            "P5 2 m (5)": ak.geometrie("P5", 2.0), "N9 30 cm + 1,5 m (9)": ak.geometrie("N9", 1.5),
            "Ring12+1 30 cm (13)": ring13(0.3)}
    lines = [f"Median / 90-%-Quantil [Grad] / Anteil Ausreisser > 10 Grad [%], 1 s, n = {n}"]
    for name in ["SSE_763g", "Classic_2850g"]:
        lines += ["", f"Signal {name}:", "| Array | -15 dB | -20 dB | -25 dB |", "|---|---|---|---|"]
        for k, pos in konf.items():
            row = [lauf(pos, s, n, 100 + s, name) for s in (-15, -20, -25)]
            lines.append(f"| {k} | " + " | ".join("%.1f / %.1f / %.0f %%" % r for r in row) + " |")
            print(lines[-1], flush=True)
    txt = "\n".join(lines); print(txt)
    open(os.path.join(doa.OUT, "apertur_doa.md"), "w").write(txt + "\n")
