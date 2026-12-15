"""Verdeckte Mikrofone (Schnee, Laub, Schmutz, Raureif): Folgen fuer die Richtungsbestimmung.

Teil A - Cramer-Rao-Schranke (wie geometrien_aufloesung.py) mit ausgefallenen Mikrofonen:
  schlechtester Einzelausfall, schlechtester Doppelausfall (alle Kombinationen), untere Reihe weg,
  eine Dachseite weg, obere Mikrofone weg. SNR -10 dB, Elevation 0-60 Grad.
Teil B - Monte Carlo (SRP-PHAT, Freifeld) mit verdeckten Mikrofonen, die (i) unerkannt mitgerechnet oder
  (ii) erkannt und ausgeschlossen werden. Verdeckungsmodell je Mikrofon fuer Signal und Umgebungsgeraeusch:
  T(f) = 10^(-a(f)/20) * exp(-j 2 pi f dt); Eigenrauschen bleibt.
    Schnee 5 cm:  a = 5 dB * (f / 1 kHz), max 40 dB; dt = d (1/c_Schnee - 1/c), c_Schnee ~ 150 m/s -> 0,19 ms
                  (Annahme; Literatur 0,05-3,5 dB/cm, steigt mit Frequenz und Dichte)
    nasses Blatt: a = 6 dB breitbandig, dt = 0,02 ms (Annahme: Massebelag vor der Oeffnung)
    verstopft:    a = 40 dB (Schlamm/Eis in der Oeffnung)"""
import os, sys
from itertools import combinations
import numpy as np
import akustik as ak
import gehaeuse_doa as gd
import geometrien_aufloesung as ga

OUT = gd.OUT


def gruppen(name, p):
    """Benannte Mikrofongruppen je Geometrie (Indizes)."""
    z = p[:, 2]; zmin, zmax = z.min(), z.max()
    unten = np.where(z < zmin + 1e-6)[0]
    oben = np.where(z > zmax - 1e-6)[0]
    seite = np.where(p[:, 0] > 1e-6)[0]  # Dachseite +x (Laub/Raureif auf der Wetterseite)
    return {"untere Reihe": unten, "obere Mikrofone (Giebel/Spitze)": oben, "eine Seite (+x)": seite}


def teil_a():
    G = ga.geometrien()
    wahl = ["P5 Scheibe 30 cm (bisher)", "Pyramide 35 Grad, 9 Mics",
            "Satteldach 37 Grad, 8 Mics (+ Traufmitten)", "Satteldach 37 Grad, 10 Mics (+ Ecken)"]
    AZ, EL = np.meshgrid(np.arange(0, 360, 10.0), np.arange(0, 61, 10.0), indexing="ij")
    az, el = AZ.ravel(), EL.ravel()
    f, snr = ga.spektren(-10)

    def kenn(p):
        if len(p) < 3:
            return np.inf, np.inf
        sa, se = ga.crb(p, az, el, f, snr)
        return np.median(sa), np.median(se)

    lines = ["CRB, SNR -10 dB, Classic, 1 s: Median sigma Azimut / sigma Elevation [Grad] ueber Elevation 0-60 Grad. "
             "inf = Richtung nicht mehr (in 3D) bestimmbar. Ausgefallene Mikrofone sind erkannt und ausgeschlossen.",
             "| Geometrie | intakt | schlechtester Einzelausfall | schlechtester Doppelausfall | untere Reihe weg | obere weg | eine Seite weg |",
             "|---|---|---|---|---|---|---|"]
    for name in wahl:
        p = G[name]; M = len(p)
        cell = lambda v: "nicht bestimmbar" if not np.isfinite(v[1]) else f"{v[0]:.2f} / {v[1]:.2f}"
        intakt = kenn(p)
        e1 = max((kenn(np.delete(p, [i], 0)) for i in range(M)), key=lambda v: v[1])
        e2 = max((kenn(np.delete(p, list(c), 0)) for c in combinations(range(M), 2)), key=lambda v: v[1])
        gr = gruppen(name, p)
        row = [cell(intakt), cell(e1), cell(e2)]
        for g in ["untere Reihe", "obere Mikrofone (Giebel/Spitze)", "eine Seite (+x)"]:
            keep = np.setdiff1d(np.arange(M), gr[g])
            row.append(cell(kenn(p[keep])) + f" ({len(gr[g])} weg)")
        lines.append(f"| {name} | " + " | ".join(row) + " |")
    txt = "\n".join(lines); print(txt)
    open(os.path.join(OUT, "verdeckung_crb.md"), "w").write(txt + "\n")


class Verdeckt:
    def __init__(self, basis, T):
        self.basis, self.T, self.pos = basis, T, basis.pos

    def __call__(self, f, U):
        return self.basis(f, U) * self.T[None]


def deckung(art, f):
    if art == "Schnee 5 cm":
        a, dt = np.minimum(5 * f / 1000, 40), 0.05 * (1 / 150 - 1 / ak.C)
    elif art == "nasses Blatt":
        a, dt = 6 + 0 * f, 2e-5
    elif art == "verstopft":
        a, dt = 40 + 0 * f, 0.0
    else:
        a, dt = 0 * f, 0.0
    return 10 ** (-a / 20) * np.exp(-2j * np.pi * f * dt)


def teil_b(n=60):
    G = ga.geometrien()
    p = G["Satteldach 37 Grad, 10 Mics (+ Ecken)"]
    M = len(p)
    ecken = gruppen("", p)["untere Reihe"]
    f = np.fft.rfftfreq(gd.NFFT, 1 / gd.FS)
    fband = f[(f >= gd.BAND[0]) & (f <= gd.BAND[1])]
    az0, el0 = gd.gitter(3.0)
    basis = gd.Modell(p)
    faelle = [("intakt", [], "", False)]
    for art in ["nasses Blatt", "Schnee 5 cm", "verstopft"]:
        faelle += [(f"1 Ecke {art}, unerkannt", ecken[:1], art, False),
                   (f"1 Ecke {art}, ausgeschlossen", ecken[:1], art, True)]
    faelle += [("4 Ecken Schnee 5 cm, unerkannt", ecken, "Schnee 5 cm", False),
               ("4 Ecken Schnee 5 cm, ausgeschlossen", ecken, "Schnee 5 cm", True)]
    lines = [f"Satteldach 10 Mics, Monte Carlo SRP-PHAT, Classic, 1 s, n = {n}, Elevation 0-60 Grad. "
             "Gesamtfehler Median / 90 % [Grad], Elevationsfehler Median, mittlere Elevations-Abweichung (Bias), Ausreisser > 10 Grad",
             "| Fall | SNR | Gesamt | Elevation | Bias Elevation | Ausreisser |", "|---|---|---|---|---|---|"]
    for snr in (-15, -10):
        for name, idx, art, aus in faelle:
            T = np.ones((len(fband), M), complex)
            for i in idx:
                T[:, i] = deckung(art, fband)
            quelle = Verdeckt(basis, T)
            keep = np.setdiff1d(np.arange(M), idx) if aus else np.arange(M)
            modell = gd.Modell(p[keep])
            rng = np.random.default_rng(3000 + snr)
            tot, ee, bias = [], [], []
            for _ in range(n):
                az, el = rng.uniform(0, 360), rng.uniform(0, 60)
                u = ak.richtung(az, el)
                X = gd.simuliere(rng, quelle, u, snr, fband, "Classic_2850g")[:, keep]
                R, Rr, nf = gd.kovarianzen(X)
                fg = fband[:nf].reshape(-1, gd.GRP).mean(1)
                v = gd.schaetzer(R, Rr, fg, modell, "phat", az0, el0, 3.0)
                tot.append(np.degrees(np.arccos(np.clip(u @ v, -1, 1))))
                de = np.degrees(np.arcsin(np.clip(v[2], -1, 1))) - el
                ee.append(abs(de)); bias.append(de)
            tot, ee, bias = map(np.array, (tot, ee, bias))
            lines.append(f"| {name} | {snr} dB | {np.median(tot):.2f} / {np.percentile(tot,90):.1f} | {np.median(ee):.2f} | "
                         f"{np.mean(bias):+.2f} | {np.mean(tot>10)*100:.0f} % |")
            print(lines[-1], flush=True)
    open(os.path.join(OUT, "verdeckung_mc.md"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    teil_a()
    if len(sys.argv) > 1:
        teil_b(int(sys.argv[1]))


def teil_c(LA_self=26.0):
    """Selbsterkennung ohne Hilfsmittel: Wie stark sinkt der gemessene Grundgeraeuschpegel eines verdeckten
    Mikrofons, wenn Eigenrauschen (T5838: 94 - 68 dB = 26 dB(A)) den Abfall begrenzt? Je Umgebung und Band."""
    baender = [(250, 500), (1000, 2000), (2000, 4000)]
    lines = ["Abstand Umgebungsgeraeusch zu Eigenrauschen je Band [dB] und messbarer Pegelabfall [dB] eines "
             "mit Schnee 5 cm verdeckten Mikrofons (a = 5 dB*f/1kHz) bzw. eines verstopften (40 dB)",
             "| Umgebung | " + " | ".join(f"{a}-{b} Hz: Abstand / Schnee / verstopft" for a, b in baender) + " |",
             "|---" * (len(baender) + 1) + "|"]
    for env, LA in ak.HINTERGRUND.items():
        row = []
        for a, b in baender:
            ff = np.linspace(a, b, 200)
            bg = np.sum(10 ** (ak.psd_hintergrund(ff, LA) / 10)); sn = np.sum(10 ** (ak.psd_eigenrauschen(ff, LA_self) / 10))
            cell = [10 * np.log10(bg / sn)]
            for att in (np.minimum(5 * ff / 1000, 40), 40 + 0 * ff):
                bgv = np.sum(10 ** ((ak.psd_hintergrund(ff, LA) - att) / 10))
                cell.append(10 * np.log10((bg + sn) / (bgv + sn)))
            row.append(" / ".join(f"{x:.0f}" for x in cell))
        lines.append(f"| {env} ({LA:.0f} dB(A)) | " + " | ".join(row) + " |")
    txt = "\n".join(lines); print(txt)
    open(os.path.join(OUT, "verdeckung_erkennung.md"), "w").write(txt + "\n")
