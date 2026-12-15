"""Mikrofonplaetze am Klapp-Knoten (A-Rahmen: Platte 50 x 50 cm und Stuetzbuegel 50 cm, 90 Grad am First).

Koordinaten [m], Boden z = 0, First (Scharnierachse) entlang x in z = H, Platte nach -y (Sueden), Buegel nach +y.
Kandidaten: G1/G2 Firstenden (Kappen auf der Scharnierachse), P1/P2 Plattenseitenkanten, B1/B2 Buegelrohre,
PM Plattenmitte (Unterseite), FM Firstmitte. f = Anteil der Laenge vom First zum Boden (0 = First, 1 = Boden).

Teil A - Cramer-Rao-Schranke (Freifeld) fuer Mikrofonanzahl 4-8, Hoehen der unteren Mikrofone, Ausfaelle.
Teil B - Monte Carlo SRP-PHAT mit Bodenreflexion (Spiegelquelle, ebene Welle):
  H_i = exp(jk u.r_i) + R(f, Einfallswinkel) exp(jk u'.r_i), u' = gespiegelte Richtung.
  R: hart (Asphalt/Beton, 0,95) oder Wiese (Delany-Bazley, sigma = 200 kPa s/m^2, lokal reagierend).
  Schaetzer (i) Freifeldmodell (Boden ignoriert), (ii) Modell mit Bodenreflexion (R als bekannt angenommen)."""
import os, sys
from itertools import combinations
import numpy as np
import akustik as ak
import gehaeuse_doa as gd
import geometrien_aufloesung as ga

OUT = gd.OUT
L = 0.50
S = np.sqrt(0.5)
H = L * S + 0.006 * S          # Firsthoehe: Plattenunterkante liegt auf dem Boden (Plattendicke 6 mm)
XP, XB, XG = 0.261, 0.301, 0.312  # Mikrofon-x wie im CAD-Modell (cad/klappknoten.py)


def punkte(f_p=2 / 3, f_b=2 / 3):
    return {
        "G1": [XG, 0, H], "G2": [-XG, 0, H],
        "P1": [XP, -f_p * L * S, H - f_p * L * S], "P2": [-XP, -f_p * L * S, H - f_p * L * S],
        "B1": [XB, f_b * L * S, H - f_b * L * S], "B2": [-XB, f_b * L * S, H - f_b * L * S],
        "PM": [0, -0.5 * L * S, H - 0.5 * L * S - 0.05], "FM": [0, 0, H + 0.02],
    }


SAETZE = {
    "4 diagonal (G1 G2 P1 B2)": ["G1", "G2", "P1", "B2"],
    "4 ohne First (P1 P2 B1 B2)": ["P1", "P2", "B1", "B2"],
    "5 (G1 G2 P1 P2 B1)": ["G1", "G2", "P1", "P2", "B1"],
    "6 (G, P, B je 2)": ["G1", "G2", "P1", "P2", "B1", "B2"],
    "7 (+ Plattenmitte)": ["G1", "G2", "P1", "P2", "B1", "B2", "PM"],
    "8 (+ Plattenmitte + Firstmitte)": ["G1", "G2", "P1", "P2", "B1", "B2", "PM", "FM"],
}


def pos(namen, **kw):
    p = punkte(**kw)
    return np.array([p[n] for n in namen], float)


def kenn(p, AZ, EL, f, snr):
    if len(p) < 4:
        return np.inf, np.inf
    sa, se = ga.crb(p, AZ, EL, f, snr)
    lo = EL <= 10
    return np.median(sa), np.median(se), np.median(se[lo])


def teil_a():
    A, E = np.meshgrid(np.arange(0, 360, 5.0), np.arange(0, 61, 5.0), indexing="ij")
    AZ, EL = A.ravel(), E.ravel()
    f, snr = ga.spektren(-10)
    fmt = lambda v: "keine 3D-Peilung" if not np.isfinite(v[1]) else f"{v[0]:.2f} / {v[1]:.2f}"
    lines = ["A1: Anzahl und Anordnung (untere Mikrofone auf 2/3 der Laenge, ca. 12 cm ueber Boden). CRB, SNR -10 dB, "
             "Median sigma Azimut / sigma Elevation [Grad], Elevation 0-60 Grad",
             "| Satz | intakt | sigma El. am Horizont | schlechtester Einzelausfall | schlechtester Doppelausfall |",
             "|---|---|---|---|---|"]
    for name, nn in SAETZE.items():
        p = pos(nn); M = len(p)
        k = kenn(p, AZ, EL, f, snr)
        e1 = max((kenn(np.delete(p, [i], 0), AZ, EL, f, snr) for i in range(M)), key=lambda v: v[1])
        e2 = max((kenn(np.delete(p, list(c), 0), AZ, EL, f, snr) for c in combinations(range(M), 2)), key=lambda v: v[1])
        lines.append(f"| {name} | {fmt(k)} | {k[2]:.2f} | {fmt(e1)} | {fmt(e2)} |")
    lines += ["", "A2: 6 Mikrofone, Hoehe der Platten- und Buegelmikrofone (f = Anteil der Laenge vom First)",
              "| f | Hoehe ueber Boden [cm] | sigma Azimut | sigma Elevation | sigma El. am Horizont |", "|---|---|---|---|---|"]
    for fr in (0.33, 0.5, 0.67, 0.8, 0.95):
        p = pos(SAETZE["6 (G, P, B je 2)"], f_p=fr, f_b=fr)
        k = kenn(p, AZ, EL, f, snr)
        lines.append(f"| {fr:.2f} | {p[2, 2]*100:.0f} | {k[0]:.2f} | {k[1]:.2f} | {k[2]:.2f} |")
    txt = "\n".join(lines); print(txt)
    return txt


# ------------------------------------------------------------------ Bodenreflexion
def r_boden(f, sin_g, art):
    if art == "hart":
        return 0.95 + 0 * f * sin_g
    X = 1.2 * f / 200e3
    Z = 1 + 0.0571 * X ** -0.754 - 1j * 0.087 * X ** -0.732  # Konvention e^{+j w t}
    return (Z * sin_g - 1) / (Z * sin_g + 1)


class Boden:
    def __init__(self, pos, art):
        self.pos, self.art = pos, art

    def __call__(self, f, U):
        d = np.exp(2j * np.pi * f[None, :, None] * (U @ self.pos.T)[:, None, :] / ak.C)
        if self.art is None:
            return d
        Ur = U * np.array([1, 1, -1])
        r = np.exp(2j * np.pi * f[None, :, None] * (Ur @ self.pos.T)[:, None, :] / ak.C)
        R = r_boden(f[None, :], np.abs(U[:, 2:3]), self.art)[:, :, None]
        return d + R * r


def teil_b(n=60):
    p = pos(SAETZE["6 (G, P, B je 2)"])
    fq = np.fft.rfftfreq(gd.NFFT, 1 / gd.FS)
    fband = fq[(fq >= gd.BAND[0]) & (fq <= gd.BAND[1])]
    az0, el0 = gd.gitter(3.0)
    faelle = [("Freifeld (Referenz)", None, None), ("Wiese, Schaetzer ohne Boden", "wiese", None),
              ("Wiese, Schaetzer mit Bodenmodell", "wiese", "wiese"), ("hart, Schaetzer ohne Boden", "hart", None),
              ("hart, Schaetzer mit Bodenmodell", "hart", "hart")]
    lines = [f"B: Bodenreflexion, 6 Mikrofone (G, P, B), SNR -10 dB je Mikrofon (bezogen auf Direktschall), Classic, 1 s, n = {n}. "
             "Elevation 3-60 Grad. Median / 90 % [Grad]; Bias = mittlere Elevations-Abweichung",
             "| Fall | Gesamt | Azimut | Elevation | Elevation bei El < 15 | Bias El < 15 | Bias El >= 15 | Ausreisser > 10 Grad |",
             "|---|---|---|---|---|---|---|---|"]
    for name, art, modart in faelle:
        quelle = Boden(p, art); modell = Boden(p, modart)
        rng = np.random.default_rng(4000)
        tot, ea, ee, b, els = [], [], [], [], []
        for _ in range(n):
            az, el = rng.uniform(0, 360), rng.uniform(3, 60)
            u = ak.richtung(az, el)
            X = gd.simuliere(rng, quelle, u, -10, fband, "Classic_2850g")
            R, Rr, nf = gd.kovarianzen(X)
            fg = fband[:nf].reshape(-1, gd.GRP).mean(1)
            v = gd.schaetzer(R, Rr, fg, modell, "phat", az0, el0, 3.0)
            tot.append(np.degrees(np.arccos(np.clip(u @ v, -1, 1))))
            azv = np.degrees(np.arctan2(v[1], v[0])); ea.append(abs((azv - az + 180) % 360 - 180))
            de = np.degrees(np.arcsin(np.clip(v[2], -1, 1))) - el; ee.append(abs(de)); b.append(de); els.append(el)
        tot, ea, ee, b, els = map(np.array, (tot, ea, ee, b, els))
        lo = els < 15
        lines.append(f"| {name} | {np.median(tot):.2f} / {np.percentile(tot,90):.1f} | {np.median(ea):.2f} | {np.median(ee):.2f} | "
                     f"{np.median(ee[lo]):.2f} | {np.mean(b[lo]):+.2f} | {np.mean(b[~lo]):+.2f} | {np.mean(tot>10)*100:.0f} % |")
        print(lines[-1], flush=True)
    return "\n".join(lines)


if __name__ == "__main__":
    a = teil_a()
    open(os.path.join(OUT, "mikrofone_klapp.md"), "w").write(a + "\n")
    if len(sys.argv) > 1:
        b = teil_b(int(sys.argv[1]))
        open(os.path.join(OUT, "mikrofone_klapp.md"), "a").write("\n" + b + "\n")
