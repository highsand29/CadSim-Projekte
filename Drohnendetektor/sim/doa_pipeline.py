"""Richtungsbestimmung im Knoten: GCC-PHAT / SRP-PHAT an den 6 Mikrofonen des Klapp-Knotens.

Simuliert die Kette, wie sie in der Firmware laufen soll:
  PDM -> PCM 16 kHz -> Rahmen 512 (50 % Überlappung, Hann) -> FFT je Mikrofon
  -> Kreuzspektren der 15 Paare, PHAT-gewichtet, über T_INT gemittelt
  -> je Paar IFFT mit 8-fach Nullauffüllung (GCC, Verzögerungsraster 7,8 µs)
  -> SRP-Gitter 2° (Azimut 0..360, Elevation -10..90) -> Feingitter 0,1° um das Maximum.

Signal: Fernfeld-Ebene Welle, Drohnenspektrum = Blattfolgeton-Kamm (150 Hz + Harmonische mit
+-8 % Streuung der Rotoren) plus breitbandiges Rauschen 0,3-5 kHz. Störung: unabhängiges Rauschen je
Mikrofon (Eigenrauschen + Wind), SNR angegeben im Band 0,3-5 kHz je Mikrofon.
Optional: Restfehler der Laufzeitkalibrierung je Kapsel (z. B. Nässe/Reif, nicht nachgemessen).

Ausgabe: ergebnisse/doa_pipeline.md und .png, Rechenlast-Abschätzung für Cortex-M33 / M55.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
C = 343.0
FS = 16000
NFFT = 512
HOP = 256
UP = 8                      # Nullauffüllung für GCC
F_LO, F_HI = 300.0, 5000.0  # Auswerteband

# Mikrofonpositionen Klapp-Knoten in m (x Ost, y Nord, z oben), aus KLAPPKNOTEN.md
MIC = np.array([[0.332, -0.003, 0.354], [-0.332, -0.003, 0.354],
                [0.261, -0.208, 0.127], [-0.261, -0.208, 0.127],
                [0.302, 0.256, 0.125], [-0.302, 0.256, 0.125]])
PAARE = [(i, j) for i in range(6) for j in range(i + 1, 6)]


def richtung(az, el):
    az, el = np.radians(az), np.radians(el)
    return np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], -1)  # az von Nord über Ost


def signal(az, el, snr_db, t_int, rng, kal_us=0.0, aktiv=None):
    """Mikrofonsignale (6, N) für eine Quelle in Richtung az/el."""
    n = int(t_int * FS) + NFFT
    n2 = 1 << int(np.ceil(np.log2(n)))
    f = np.fft.rfftfreq(n2, 1 / FS)
    # Quelle: Kamm + Breitband
    S = np.zeros_like(f, dtype=complex)
    band = (f > F_LO) & (f < F_HI)
    S[band] = (rng.standard_normal(band.sum()) + 1j * rng.standard_normal(band.sum())) / np.sqrt(f[band] / 1000)
    for rotor in range(4):
        f0 = 150 * (1 + 0.08 * rng.uniform(-1, 1))
        for h in range(1, 12):
            k = np.argmin(abs(f - h * f0))
            S[k] += 8 * np.exp(2j * np.pi * rng.uniform()) / h ** 0.5 * np.sqrt(n2 / 1000)
    S[f < 80] = 0
    u = richtung(az, el)
    tau = -(MIC @ u) / C                       # Ankunftszeit relativ zum Ursprung
    tau = tau + rng.normal(0, kal_us * 1e-6, 6)
    X = S[None, :] * np.exp(-2j * np.pi * f[None, :] * tau[:, None])
    x = np.fft.irfft(X, n2, axis=1)[:, :n]
    p_sig = np.mean(x[:, :] ** 2)
    # Rauschen im Band 0,3-5 kHz auf SNR einstellen (weiß, dann bandbegrenzt gemessen)
    w = rng.standard_normal((6, n))
    Wf = np.fft.rfft(w, axis=1)
    fb = np.fft.rfftfreq(n, 1 / FS)
    p_band_w = np.mean(np.abs(Wf[:, (fb > F_LO) & (fb < F_HI)]) ** 2) * ((fb > F_LO) & (fb < F_HI)).sum() * 2 / n ** 2
    w *= np.sqrt(p_sig / 10 ** (snr_db / 10) / p_band_w)
    x = x + w
    if aktiv is not None:
        x[~aktiv] = 0
    return x


def gcc(x, aktiv=None):
    """Gemittelte PHAT-Kreuzkorrelationen der Paare, Verzögerungsachse in s."""
    win = np.hanning(NFFT)
    nfr = (x.shape[1] - NFFT) // HOP + 1
    f = np.fft.rfftfreq(NFFT, 1 / FS)
    band = (f > F_LO) & (f < F_HI)
    G = np.zeros((len(PAARE), len(f)), complex)
    for r in range(nfr):
        Xf = np.fft.rfft(x[:, r * HOP:r * HOP + NFFT] * win, axis=1)
        for p, (i, j) in enumerate(PAARE):
            g = Xf[i] * np.conj(Xf[j])
            G[p] += g / (np.abs(g) + 1e-12)
    G[:, ~band] = 0
    R = np.fft.irfft(G, NFFT * UP, axis=1) / nfr
    R = np.fft.fftshift(R, axes=1)
    lags = (np.arange(NFFT * UP) - NFFT * UP // 2) / (FS * UP)
    if aktiv is not None:
        ok = np.array([aktiv[i] and aktiv[j] for i, j in PAARE])
        R[~ok] = 0
    return R, lags


def srp(R, lags, az, el):
    u = richtung(az, el)                        # (..., 3)
    d = np.array([MIC[j] - MIC[i] for i, j in PAARE])  # tau_i - tau_j = (r_j-r_i).u / c
    tau = (u @ d.T) / C                          # (..., P)
    idx = (tau - lags[0]) * FS * UP
    i0 = np.clip(np.floor(idx).astype(int), 0, len(lags) - 2)
    a = idx - i0
    P = np.arange(len(PAARE))
    return np.sum(R[P, i0] * (1 - a) + R[P, i0 + 1] * a, axis=-1)


AZ_G, EL_G = np.meshgrid(np.arange(0, 360, 2.0), np.arange(-10, 91, 2.0))


def schaetze(x, aktiv=None):
    R, lags = gcc(x, aktiv)
    s = srp(R, lags, AZ_G, EL_G)
    k = np.unravel_index(np.argmax(s), s.shape)
    a0, e0 = AZ_G[k], EL_G[k]
    af, ef = np.meshgrid(a0 + np.arange(-3, 3.01, 0.1), np.clip(e0 + np.arange(-3, 3.01, 0.1), -10, 90))
    s2 = srp(R, lags, af, ef)
    k = np.unravel_index(np.argmax(s2), s2.shape)
    return af[k] % 360, ef[k]


def winkelfehler(a, e, a0, e0):
    da = (a - a0 + 180) % 360 - 180
    return da * np.cos(np.radians(e0)), e - e0   # Azimutfehler als Bogen auf der Kugel


def studie(snrs, t_int, n_mc=40, kal_us=0.0, aktiv=None, seed=1):
    rng = np.random.default_rng(seed)
    res = []
    for snr in snrs:
        ea, ee, aus = [], [], 0
        for _ in range(n_mc):
            az, el = rng.uniform(0, 360), rng.uniform(5, 60)
            x = signal(az, el, snr, t_int, rng, kal_us, aktiv)
            a, e = schaetze(x, aktiv)
            da, de = winkelfehler(a, e, az, el)
            if np.hypot(da, de) > 10:
                aus += 1
            else:
                ea.append(da)
                ee.append(de)
        ea, ee = np.array(ea), np.array(ee)
        rms = lambda v: float(np.sqrt(np.mean(v ** 2))) if len(v) else np.nan
        res.append((snr, rms(ea), rms(ee), aus / n_mc))
    return res


def rechenlast():
    """Zyklen je Sekunde, grob aus CMSIS-DSP-Erfahrungswerten (Cortex-M33 mit FPU)."""
    fr = FS / HOP                                   # 62,5 Rahmen/s
    zyk_rfft512 = 12e3                              # arm_rfft_fast_f32, 512, M4/M33 (Größenordnung)
    pro_rahmen = 6 * zyk_rfft512 + len(PAARE) * 257 * 30   # FFT + Kreuzspektrum + PHAT (sqrt, div)
    schaetz_hz = 2.0
    zyk_ifft4096 = 120e3
    pro_schaetzung = (len(PAARE) * zyk_ifft4096 + AZ_G.size * len(PAARE) * 12
                      + 61 * 61 * len(PAARE) * 12)
    m33 = pro_rahmen * fr + pro_schaetzung * schaetz_hz
    return dict(rahmen=pro_rahmen * fr / 1e6, schaetz=pro_schaetzung * schaetz_hz / 1e6, m33=m33 / 1e6)


def main():
    os.makedirs(OUT, exist_ok=True)
    snrs = [-18, -15, -12, -9, -6, -3, 0, 6]
    faelle = {
        "6 Mikrofone, 0,5 s": dict(t_int=0.5),
        "6 Mikrofone, 1 s": dict(t_int=1.0),
        "6 Mik., 0,5 s, 5 µs Kalibrierrest": dict(t_int=0.5, kal_us=5.0),
        "4 Mik. (M3, M5 verdeckt), 0,5 s": dict(t_int=0.5, aktiv=np.array([1, 1, 0, 1, 0, 1], bool)),
    }
    erg = {k: studie(snrs, **v) for k, v in faelle.items()}
    L = ["# Richtungsbestimmung im Knoten (SRP-PHAT), Monte-Carlo", "",
         "Erzeugt von `sim/doa_pipeline.py`. 40 Durchläufe je Punkt, Quelle zufällig in Azimut 0–360°,",
         "Elevation 5–60°. SNR je Mikrofon im Band 0,3–5 kHz. Fehler als RMS ohne Ausreißer (> 10°);",
         "Azimutfehler als Bogenwinkel (× cos Elevation).", "",
         "| Fall | SNR dB | σ Azimut ° | σ Elevation ° | Ausreißer |", "|---|---|---|---|---|"]
    for k, r in erg.items():
        for snr, sa, se, a in r:
            L.append(f"| {k} | {snr:+d} | {sa:.2f} | {se:.2f} | {a*100:.0f} % |")
    rl = rechenlast()
    L += ["", "## Rechenlast (Abschätzung, Cortex-M33 mit FPU, CMSIS-DSP)", "",
          f"- FFT, Kreuzspektren, PHAT laufend (62,5 Rahmen/s): {rl['rahmen']:.1f} Mio. Zyklen/s",
          f"- GCC-IFFT und SRP-Gitter, 2 Schätzungen/s: {rl['schaetz']:.1f} Mio. Zyklen/s",
          f"- Summe: **{rl['m33']:.0f} Mio. Zyklen/s**, also etwa {rl['m33']/50*100:.0f} % eines M33 bei 50 MHz;",
          "  mit Helium (M55) etwa 3–5-mal weniger Zyklen.", ""]
    open(os.path.join(OUT, "doa_pipeline.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for k, r in erg.items():
        r = np.array(r)
        ax[0].semilogy(r[:, 0], np.hypot(r[:, 1], r[:, 2]), "o-", label=k)
        ax[1].plot(r[:, 0], r[:, 3] * 100, "o-", label=k)
    ax[0].set(xlabel="SNR je Mikrofon im Band 0,3–5 kHz [dB]", ylabel="Winkelfehler RMS (Az+El) [°]",
              title="Genauigkeit ohne Ausreißer")
    ax[1].set(xlabel="SNR [dB]", ylabel="Ausreißer > 10° [%]", title="Ausreißer")
    for a in ax:
        a.grid(alpha=.3)
    ax[1].legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "doa_pipeline.png"), dpi=120)


if __name__ == "__main__":
    main()
