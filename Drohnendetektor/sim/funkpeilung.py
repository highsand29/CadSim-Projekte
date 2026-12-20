"""Funkpeilung der Drohnen-Funkverbindung (2,4 / 5,8 GHz): Reichweite, Peilgenauigkeit, Pilotenortung.

1. Funkbilanz: Empfangsleistung und SNR über die Entfernung
   - Drohne in 100 m Höhe -> Empfänger: Freiraum (Sichtverbindung).
   - Fernsteuerung in 1,5 m Höhe -> Empfänger: Zweistrahlmodell ab dem Knickpunkt 4 h1 h2 / lambda,
     plus 10 dB Bewuchs/Gelände (Annahme).
   EIRP nach CE-Angaben von DJI: 2,4 GHz 20 dBm, 5,8 GHz 14 dBm. Rauschen kTB, B = 20 MHz,
   Rauschzahl 5 dB, Antennengewinn Sektorantenne 6 dBi. Erkennungsschwelle SNR 6 dB
   (Energiedetektor über viele Bursts gemittelt; Annahme).
2. Peilgenauigkeit durch Amplitudenvergleich von N Sektorantennen (Gauß-Keule, Halbwertsbreite
   360/N * 1,1), Messrauschen aus SNR und Mehrwege-Welligkeit je Sektor (σ in dB).
3. Pilotenortung aus den Sektorpeilungen mehrerer Knoten (Raster 350 m), Fernsteuerung am Boden.
Ausgabe: ergebnisse/funkpeilung.md und .png.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
C = 3e8


def fspl(d, f):
    return 20 * np.log10(4 * np.pi * d * f / C)


def zweistrahl(d, f, h1, h2):
    lam = C / f
    db = 4 * h1 * h2 / lam
    return np.where(d < db, fspl(d, f), fspl(db, f) + 40 * np.log10(np.maximum(d, db) / db))


def rauschen(B=20e6, nf=5):
    return -174 + 10 * np.log10(B) + nf


BAENDER = {"2,4 GHz": (2.44e9, 20.0), "5,8 GHz": (5.79e9, 14.0)}
G_RX = 6.0
SCHWELLE = 6.0
BEWUCHS = 10.0


def reichweite(f, eirp, h_rx, quelle):
    d = np.logspace(1, 4.5, 2000)
    if quelle == "drohne":
        pl = fspl(np.hypot(d, 100 - h_rx), f)
    else:
        pl = zweistrahl(d, f, 1.5, h_rx) + BEWUCHS
    snr = eirp + G_RX - pl - rauschen()
    ok = d[snr >= SCHWELLE]
    return ok.max() if len(ok) else 0.0, d, snr


def peilfehler(n_sekt, snr_db, mp_db, n_mittel=50, n_mc=4000, seed=1):
    rng = np.random.default_rng(seed)
    bw = 360 / n_sekt * 1.1
    achsen = np.arange(n_sekt) * 360 / n_sekt
    th = rng.uniform(0, 360, n_mc)
    diff = (th[:, None] - achsen[None, :] + 180) % 360 - 180
    g = np.maximum(-12 * (diff / bw) ** 2, -20)      # dB, Gauß-Keule, Rückdämpfung 20 dB
    snr_lin = 10 ** ((snr_db + g) / 10)
    s_mess = 4.34 / np.sqrt(n_mittel) * (1 + 1 / np.maximum(snr_lin, 1e-3))
    p = g + rng.normal(0, 1, g.shape) * np.hypot(s_mess, mp_db)
    # Schätzung: klassischer Amplitudenvergleich. Stärkster Sektor und sein stärkerer Nachbar;
    # Richtung aus der Pegeldifferenz, gesucht nur auf dem Bogen zwischen beiden Achsen.
    est = np.empty(n_mc)
    sek = 360 / n_sekt
    for i in range(n_mc):
        k1 = int(np.argmax(p[i]))
        nb = [(k1 - 1) % n_sekt, (k1 + 1) % n_sekt]
        k2 = nb[int(np.argmax(p[i][nb]))]
        s = 1 if k2 == (k1 + 1) % n_sekt else -1
        bogen = achsen[k1] + s * np.linspace(0, sek, 200)
        d1 = (bogen - achsen[k1] + 180) % 360 - 180
        d2 = (bogen - achsen[k2] + 180) % 360 - 180
        model = np.maximum(-12 * (d1 / bw) ** 2, -20) - np.maximum(-12 * (d2 / bw) ** 2, -20)
        est[i] = bogen[np.argmin(np.abs(model - (p[i][k1] - p[i][k2])))] % 360
    e = (est - th + 180) % 360 - 180
    return np.sqrt(np.mean(e ** 2)), np.percentile(np.abs(e), 90)


def pilotenortung(sig_peil, r_max, a=350.0, n=2000, seed=3):
    rng = np.random.default_rng(seed)
    g = (np.arange(11) - 5) * a
    X, Y = np.meshgrid(g, g)
    K = np.c_[X.ravel(), Y.ravel()]
    nord = rng.normal(0, 1.5, len(K))
    fe, anz = [], []
    for _ in range(n):
        p = rng.uniform(-a, a, 2)
        d = p - K
        r = np.hypot(*d.T)
        s = r < r_max
        anz.append(s.sum())
        if s.sum() < 2:
            continue
        az = np.arctan2(d[s, 0], d[s, 1]) + np.radians(rng.normal(0, sig_peil, s.sum()) + nord[s])
        u = np.c_[np.sin(az), np.cos(az)]
        A = np.zeros((2, 2)); b = np.zeros(2)
        for k, ui, ri in zip(K[s], u, r[s]):
            P = np.eye(2) - np.outer(ui, ui)
            w = 1 / max(ri, 30) ** 2
            A += w * P; b += w * P @ k
        x = np.linalg.solve(A, b)
        fe.append(np.hypot(*(x - p)))
    anz = np.array(anz)
    return (anz >= 2).mean(), np.median(fe), np.percentile(fe, 90)


def main():
    os.makedirs(OUT, exist_ok=True)
    L = ["# Funkpeilung, Überschlag (`sim/funkpeilung.py`)", "",
         f"Rauschen {rauschen():.0f} dBm (20 MHz, NF 5 dB), Antenne {G_RX} dBi, Schwelle SNR {SCHWELLE} dB,",
         f"Fernsteuerung mit {BEWUCHS} dB Zuschlag für Bewuchs/Gelände.", "",
         "## 1. Erkennungsreichweite", "",
         "| Band (EIRP) | Drohne 100 m hoch → Knoten 0,5 m | Fernsteuerung 1,5 m → Knoten 0,5 m | Fernsteuerung → Mast 20 m |",
         "|---|---|---|---|"]
    kurven = {}
    for b, (f, e) in BAENDER.items():
        r1, d, s1 = reichweite(f, e, 0.5, "drohne")
        r2, _, s2 = reichweite(f, e, 0.5, "pilot")
        r3, _, s3 = reichweite(f, e, 20, "pilot")
        kurven[b] = (d, s1, s2, s3)
        L.append(f"| {b} ({e:.0f} dBm) | {r1/1000:.1f} km | {r2:.0f} m | {r3/1000:.1f} km |")
    L += ["", "## 2. Peilgenauigkeit Amplitudenvergleich (RMS / 90 %)", "",
          "| Sektoren | SNR | Mehrwege 1 dB | 2 dB | 4 dB |", "|---|---|---|---|---|"]
    for n in (4, 6, 8):
        for snr in (10, 25):
            cells = []
            for mp in (1, 2, 4):
                rms, p90 = peilfehler(n, snr, mp, n_mc=1500)
                cells.append(f"{rms:.0f}° / {p90:.0f}°")
            L.append(f"| {n} | {snr} dB | " + " | ".join(cells) + " |")
    L += ["", "## 3. Pilotenortung aus mehreren Knoten (Raster 350 m, Nordfehler 1,5°)", "",
          "| Peilfehler je Knoten | Reichweite Fernsteuerung | ≥ 2 Knoten | Fehler Median / 90 % |",
          "|---|---|---|---|"]
    for sp in (5, 10, 20):
        for rm in (200, 300, 600):
            p2, f50, f90 = pilotenortung(sp, rm)
            L.append(f"| {sp}° | {rm} m | {p2*100:.0f} % | {f50:.0f} / {f90:.0f} m |")
    open(os.path.join(OUT, "funkpeilung.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

    fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for a_, b in zip(ax, BAENDER):
        d, s1, s2, s3 = kurven[b]
        a_.semilogx(d, s1, label="Drohne 100 m hoch → Knoten")
        a_.semilogx(d, s2, label="Fernsteuerung → Knoten (0,5 m)")
        a_.semilogx(d, s3, label="Fernsteuerung → Mast (20 m)")
        a_.axhline(SCHWELLE, color="k", ls="--", lw=0.8)
        a_.set(title=b, xlabel="Entfernung [m]", ylim=(-20, 60))
        a_.grid(alpha=.3, which="both")
    ax[0].set_ylabel("SNR [dB]")
    ax[0].legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "funkpeilung.png"), dpi=120)


if __name__ == "__main__":
    main()
