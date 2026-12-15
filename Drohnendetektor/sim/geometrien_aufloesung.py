"""Winkelaufloesung (Azimut und Elevation) verschiedener Mikrofon-Geometrien.

Teil A - Cramer-Rao-Schranke (CRB, untere Grenze der Standardabweichung eines erwartungstreuen Schaetzers)
fuer Fernfeld-Laufzeitpeilung, stochastisches Signal, raeumlich weisses Rauschen (Stoica/Nehorai):
  J(f) = 2 N gamma(f) w^2 D^T (I - 11^T/M) D,  gamma = snr_f^2 M / (1 + M snr_f),
  D_i = d tau_i / d(az, el), tau_i = -p_i . u / c. Summe ueber alle FFT-Bins im Band 150-6000 Hz,
  N = 4 Fenster a 4096 Punkte (1 s bei 16 kHz). Signalspektrum: Empa "Classic" 2,85 kg (Mittel ueber
  Realisierungen), Rauschen rosa. snr = Bandleistung Signal / Bandleistung Rauschen je Mikrofon.
  Ergebnis: sigma_az (Azimutwinkel), sigma_el, und Bogenfehler sigma_az*cos(el).
  Die CRB gilt nur oberhalb der Schwelle, ab der die Peilung zusammenbricht -> Teil B.
Teil B - Monte-Carlo-Kontrolle mit SRP-PHAT (Freifeld, diffuses Stoerfeld + Eigenrauschen) wie gehaeuse_doa.py.

Gehaeuse-Beugung ist hier NICHT enthalten (Freifeld); laut gehaeuse_doa.py veraendert sie die Genauigkeit
einer 3D-Anordnung mit Kalibriertabelle kaum."""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import akustik as ak
import doa_empa
import gehaeuse_doa as gd

OUT = gd.OUT
C = ak.C


def satteldach(B=0.28, w=37.0, ecken=False, traufe=False, first=False):
    """Satteldach auf quadratischer Grundflaeche B x B, First entlang y, Dachneigung w.
    2 Giebelspitzen, 4 Ortgang-Mitten (schraege Kanten); optional 4 untere Ecken, 2 Traufmitten, Firstmitte."""
    b = B / 2; h = b * np.tan(np.radians(w))
    p = [[0, b, h], [0, -b, h]]
    p += [[sx * b / 2, sy * b, h / 2] for sx in (1, -1) for sy in (1, -1)]
    if ecken:
        p += [[sx * b, sy * b, 0] for sx in (1, -1) for sy in (1, -1)]
    if traufe:
        p += [[b, 0, 0], [-b, 0, 0]]
    if first:
        p += [[0, 0, h]]
    p = np.array(p, float)
    return p - p.mean(0)


def pyramide9(B=0.28, w=35.0):
    b = B / 2; h = b * np.tan(np.radians(w))
    p = [[0, 0, h]]
    p += [[sx * b / 2, sy * b / 2, h / 2] for sx in (1, -1) for sy in (1, -1)]  # Gratmitten
    p += [[sx * b, sy * b, 0] for sx in (1, -1) for sy in (1, -1)]  # Ecken
    p = np.array(p, float)
    return p - p.mean(0)


def geometrien():
    return {
        "P5 Scheibe 30 cm (bisher)": ak.geometrie("P5", 0.30),
        "Q4 flach 30 cm": ak.geometrie("Q4", 0.30),
        "Pyramide 35 Grad, 9 Mics": pyramide9(),
        "Satteldach 37 Grad, 6 Mics (Giebel + Ortgang)": satteldach(),
        "Satteldach 37 Grad, 8 Mics (+ Traufmitten)": satteldach(traufe=True),
        "Satteldach 37 Grad, 10 Mics (+ Ecken)": satteldach(ecken=True),
        "Satteldach 37 Grad, 11 Mics (+ Ecken + Firstmitte)": satteldach(ecken=True, first=True),
        "N9 1 m (Pro, Aussenmikrofone)": ak.geometrie("N9", 1.0),
    }


def spektren(snr_db, n_real=30, drohne="Classic_2850g"):
    rng = np.random.default_rng(5)
    f = np.fft.rfftfreq(gd.NFFT, 1 / gd.FS)
    S = np.mean([np.abs(doa_empa.drohnensignal_empa(rng, gd.NFFT, gd.FS, drohne)[1]) ** 2 for _ in range(n_real)], 0)
    band = (f >= gd.BAND[0]) & (f <= gd.BAND[1])
    f, S = f[band], S[band]
    Nn = 1 / np.maximum(f, 50.0)
    snr = S / Nn * (10 ** (snr_db / 10) * Nn.sum() / S.sum())
    return f, snr


def crb(pos, az, el, f, snr, nfr=gd.NFR):
    """sigma_az, sigma_el [Grad] fuer Richtungen (Arrays)."""
    M = len(pos)
    a, e = np.radians(az), np.radians(el)
    du_a = np.stack([-np.cos(e) * np.sin(a), np.cos(e) * np.cos(a), 0 * a], -1)
    du_e = np.stack([-np.sin(e) * np.cos(a), -np.sin(e) * np.sin(a), np.cos(e)], -1)
    Ccen = np.eye(M) - 1 / M
    Da = -(du_a @ pos.T) / C; De = -(du_e @ pos.T) / C  # (D, M)
    w = (2 * np.pi * f) ** 2 * snr ** 2 * M / (1 + M * snr)
    g = 2 * nfr * w.sum()
    Jaa = g * np.einsum("di,ij,dj->d", Da, Ccen, Da)
    Jee = g * np.einsum("di,ij,dj->d", De, Ccen, De)
    Jae = g * np.einsum("di,ij,dj->d", Da, Ccen, De)
    det = Jaa * Jee - Jae ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        sing = det <= 1e-9 * Jaa * Jee + 1e-300  # Elevation nicht bestimmbar (flaches Array am Horizont)
        sa = np.where(sing, 1 / np.sqrt(Jaa), np.sqrt(Jee / det)); se = np.where(sing, np.inf, np.sqrt(Jaa / det))
    return np.degrees(sa), np.degrees(se)


def teil_a():
    G = geometrien()
    AZ, EL = np.meshgrid(np.arange(0, 360, 5.0), np.arange(0, 61, 5.0), indexing="ij")
    lines = ["CRB, Drohne Classic, 1 s, SNR je Mikrofon -10 dB (fuer andere SNR skalieren: siehe Text). "
             "Werte in Grad: Median ueber Azimut 0-360 / schlechteste Richtung, Elevation 0-60 Grad.",
             "| Geometrie | Mics | Apertur [cm] | Hoehe [cm] | sigma_az | sigma_az bei El 0-10 | sigma_el | sigma_el bei El 0-10 | Anisotropie az (max/min bei El 10) |",
             "|---|---|---|---|---|---|---|---|---|"]
    f, snr = spektren(-10)
    res = {}
    for name, p in G.items():
        sa, se = crb(p, AZ.ravel(), EL.ravel(), f, snr)
        sa = sa.reshape(AZ.shape); se = se.reshape(AZ.shape)
        res[name] = (sa, se)
        lo = EL <= 10
        ap = max(np.linalg.norm(p[i] - p[j]) for i in range(len(p)) for j in range(len(p)))
        ani = sa[:, 2].max() / sa[:, 2].min()
        lines.append(f"| {name} | {len(p)} | {ap*100:.0f} | {np.ptp(p[:,2])*100:.1f} | "
                     f"{np.median(sa):.2f} / {sa.max():.2f} | {np.median(sa[lo]):.2f} | "
                     f"{np.median(se):.2f} / {se.max():.2f} | {np.median(se[lo]):.2f} / {se[lo].max():.2f} | {ani:.2f} |")
    # SNR-Skalierung
    lines.append("\nSkalierung mit dem SNR (Median sigma_el, Satteldach 10 Mics / P5): " + ", ".join(
        f"{s} dB: {np.median(crb(G['Satteldach 37 Grad, 10 Mics (+ Ecken)'], AZ.ravel(), EL.ravel(), *spektren(s))[1]):.2f} / "
        f"{np.median(crb(G['P5 Scheibe 30 cm (bisher)'], AZ.ravel(), EL.ravel(), *spektren(s))[1]):.2f}"
        for s in (-20, -15, -10, -5)))
    txt = "\n".join(lines); print(txt)
    open(os.path.join(OUT, "geometrien_crb.md"), "w").write(txt + "\n")

    # Bild: sigma_az und sigma_el ueber Azimut bei El 10 und 40 Grad
    zeig = ["P5 Scheibe 30 cm (bisher)", "Pyramide 35 Grad, 9 Mics", "Satteldach 37 Grad, 6 Mics (Giebel + Ortgang)",
            "Satteldach 37 Grad, 10 Mics (+ Ecken)"]
    fig, ax = plt.subplots(2, 2, figsize=(11, 7), sharex=True)
    azv = AZ[:, 0]
    for k, (ie, elv) in enumerate([(2, 10), (8, 40)]):
        for name in zeig:
            sa, se = res[name]
            ax[0, k].plot(azv, sa[:, ie], label=name); ax[1, k].plot(azv, se[:, ie], label=name)
        ax[0, k].set_title(f"Elevation {elv} Grad"); ax[0, k].set_ylabel("sigma Azimut [Grad]")
        ax[1, k].set_ylabel("sigma Elevation [Grad]"); ax[1, k].set_xlabel("Azimut [Grad] (0 = quer zum First, 90 = Firstrichtung)")
        for a in ax[:, k]: a.grid(alpha=.3); a.set_ylim(bottom=0)
    ax[0, 0].legend(fontsize=7)
    fig.suptitle("CRB Winkelaufloesung, Drohne Classic, 1 s, SNR -10 dB je Mikrofon, Freifeld")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "geometrien_crb.png"), dpi=130)
    return G


def teil_b(n=60):
    G = geometrien()
    wahl = ["P5 Scheibe 30 cm (bisher)", "Pyramide 35 Grad, 9 Mics", "Satteldach 37 Grad, 6 Mics (Giebel + Ortgang)",
            "Satteldach 37 Grad, 10 Mics (+ Ecken)"]
    f = np.fft.rfftfreq(gd.NFFT, 1 / gd.FS)
    fband = f[(f >= gd.BAND[0]) & (f <= gd.BAND[1])]
    az0, el0 = gd.gitter(3.0)
    lines = ["Monte Carlo SRP-PHAT, Freifeld, Classic, 1 s, Elevation 0-60 Grad, n = %d. "
             "Median / 90 %% |Fehler| in Grad, Ausreisser = Gesamtfehler > 10 Grad" % n,
             "| Geometrie | SNR | Azimut | Elevation | Elevation bei El < 15 | Ausreisser [%] |", "|---|---|---|---|---|---|"]
    for snr in (-18, -15, -10):
        for name in wahl:
            m = gd.Modell(G[name])
            rng = np.random.default_rng(2000 + snr)
            ea, ee, els, tot = [], [], [], []
            for _ in range(n):
                az, el = rng.uniform(0, 360), rng.uniform(0, 60)
                u = ak.richtung(az, el)
                X = gd.simuliere(rng, m, u, snr, fband, "Classic_2850g")
                R, Rr, nf = gd.kovarianzen(X)
                fg = fband[:nf].reshape(-1, gd.GRP).mean(1)
                v = gd.schaetzer(R, Rr, fg, m, "phat", az0, el0, 3.0)
                azv = np.degrees(np.arctan2(v[1], v[0])); elv = np.degrees(np.arcsin(np.clip(v[2], -1, 1)))
                ea.append(abs((azv - az + 180) % 360 - 180)); ee.append(abs(elv - el)); els.append(el)
                tot.append(np.degrees(np.arccos(np.clip(u @ v, -1, 1))))
            ea, ee, els, tot = map(np.array, (ea, ee, els, tot))
            lines.append(f"| {name} | {snr} dB | {np.median(ea):.2f} / {np.percentile(ea,90):.1f} | "
                         f"{np.median(ee):.2f} / {np.percentile(ee,90):.1f} | {np.median(ee[els<15]):.2f} | {np.mean(tot>10)*100:.0f} |")
            print(lines[-1], flush=True)
    txt = "\n".join(lines)
    open(os.path.join(OUT, "geometrien_mc.md"), "w").write(txt + "\n")


if __name__ == "__main__":
    teil_a()
    if len(sys.argv) > 1:
        teil_b(int(sys.argv[1]))
