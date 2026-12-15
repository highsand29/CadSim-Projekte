"""DOA-Check mit Empa-Spektrum (SSE, breitbandig ab 500 Hz + BPF-Linie 403 Hz) statt Harmonischen-Modell.
Gleiche Schaetzer wie doa.py / doa_lang.py, P5 20 cm, fs 16 kHz."""
import os, sys
import numpy as np
import akustik as ak
import doa, doa_lang

def drohnensignal_empa(rng, nfft, fs, name="SSE_763g"):
    f = np.fft.rfftfreq(nfft, 1 / fs)
    Lw = np.array(ak.EMPA[name]["Lw"], float)
    bpf = ak.EMPA[name]["bpf"]
    i = np.argmin(np.abs(np.log(ak.TERZ_F / bpf)))
    Lbb = Lw.copy()
    Lbb[i] = 0.5 * (Lw[i - 1] + Lw[i + 1])  # Breitbandanteil im BPF-Band interpoliert
    bw = ak.TERZ_F * (2 ** (1 / 6) - 2 ** (-1 / 6))
    psd = np.interp(np.log(np.maximum(f, 1)), np.log(ak.TERZ_F), 10 ** (Lbb / 10) / bw)
    X = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * np.sqrt(psd)
    df = f[1] - f[0]
    X *= np.sqrt(np.sum(psd) * df / np.sum(np.abs(X) ** 2))
    # BPF-Linie: Leistung = Terzband minus Breitband, 6 Rotoren mit +-2 % Drehzahl
    Pt = max(10 ** (Lw[i] / 10) - 10 ** (Lbb[i] / 10), 0)
    t = np.arange(nfft) / fs
    tone = np.zeros(nfft)
    for _ in range(6):
        tone += np.cos(2 * np.pi * bpf * (1 + 0.02 * rng.normal()) * t + rng.uniform(0, 6.3))
    T = np.fft.rfft(tone)
    T *= np.sqrt(Pt / (np.sum(np.abs(T) ** 2) / np.sum(np.abs(X) ** 2) * np.sum(psd) * df))
    return f, X + T

doa.drohnensignal = drohnensignal_empa

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    lines = [f"Empa-Spektrum SSE, P5 20 cm: Median / 90-%-Quantil Winkelfehler [Grad], n = {n}",
             "| SNR je Mic | 1 Fenster 256 ms | 4 Fenster (1 s) |", "|---|---|---|"]
    for snr in [-15, -10, -5, 0]:
        row = []
        for nf in (1, 4):
            e = doa_lang.lauf("P5", 0.2, snr, n, nf, 0, seed=snr + 200)
            row.append("%.1f / %.1f" % (np.median(e), np.percentile(e, 90)))
        lines.append(f"| {snr} dB | " + " | ".join(row) + " |")
    txt = "\n".join(lines); print(txt)
    open(os.path.join(doa.OUT, "doa_empa.md"), "w").write(txt + "\n")
