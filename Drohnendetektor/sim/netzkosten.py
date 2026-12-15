"""Netzkosten pro Flaeche und Geometrie des Klapp-Knotens (A-Rahmen).

Teil A - Reichweite je Knoten (Detektion, Drohne schwebt in 50 m Hoehe, Empa-Spektren, reichweite_empa):
  Kriterium Breitband 0,8-5 kHz >= -5 dB je Mikrofon (B5), verbessert um den Arraygewinn 10 log10(N)
  bei kohaerenter Verarbeitung von N Mikrofonen (diffuses Feld bei 50 cm Abstand und > 800 Hz kaum korreliert).
  N = 2: Wecker mit 2 Mikrofonen; N = 6 / 8: ganzes Array dauerhaft aktiv.
Teil B - Knoten pro Flaeche fuer k-fache Abdeckung im Dreiecksgitter: Flaeche je Knoten ~ 2,6 R^2 / k
  (k = 1: gerade lueckenlos; k = 2: ueberall >= 2 Knoten -> Kreuzpeilung; k = 3: Ausfall eines Knotens verkraftbar).
  Kosten = Knoten x (Geraetepreis + Installation).
Teil C - Cramer-Rao-Winkelaufloesung des A-Rahmens (Platte 50 x 50 cm, 2 Stuetzen 50 cm, 90 Grad am Giebel)
  im Vergleich zum Satteldach. Freifeld, Bodenreflexion NICHT enthalten."""
import os
import numpy as np
import akustik as ak
import reichweite_empa as re_
import geometrien_aufloesung as ga

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")


def teil_a():
    res = {}
    lines = ["Horizontale Detektionsreichweite [m] je Knoten (Drohne 50 m hoch, Schwebeflug, Breitband-Kriterium "
             "-5 dB je Mikrofon + Arraygewinn)",
             "| Drohne | Umgebung | 1 Mic | Wecker 2 Mics | Array 6 Mics | Array 8 Mics |", "|---|---|---|---|---|---|"]
    for name in ["SSE_763g", "Classic_2850g"]:
        for env in ["laendlich_nacht", "laendlich_tag", "stadtrand"]:
            row = []
            for N in (1, 2, 6, 8):
                r = re_.reichweiten(name, 50.0, ak.HINTERGRUND[env], korr_dB=10 * np.log10(N))["B5"]
                res[(name, env, N)] = r; row.append(f"{r:.0f}")
            lines.append(f"| {name} | {env} | " + " | ".join(row) + " |")
    txt = "\n".join(lines); print(txt)
    return res, txt


def teil_b(res):
    lines = ["\nKnoten und Kosten je 100 km^2, auslegende Drohne SSE (0,76 kg), laendlich tagsueber, "
             "Installation 40 EUR je Knoten. k = Abdeckungsfaktor.",
             "| Knoten-Variante | Reichweite [m] | Preis [EUR] | k = 2: Knoten | k = 2: Kosten [kEUR] | k = 3: Knoten | k = 3: Kosten [kEUR] |",
             "|---|---|---|---|---|---|---|"]
    var = [("Wecker 2 Mics, Array nur bei Verdacht", 2, 150), ("Array 6 Mics dauerhaft", 6, 200),
           ("Array 8 Mics dauerhaft", 8, 210), ("Array 8 Mics, teurer Knoten", 8, 300)]
    for lab, N, preis in var:
        R = res[("SSE_763g", "laendlich_tag", N)] / 1000
        row = [lab, f"{R*1000:.0f}", f"{preis}"]
        for k in (2, 3):
            n = 100 * k / (2.6 * R ** 2)
            row += [f"{n:.0f}", f"{n*(preis+40)/1000:.0f}"]
        lines.append("| " + " | ".join(row) + " |")
    txt = "\n".join(lines); print(txt)
    return txt


def a_rahmen(variante):
    """Koordinaten [m]: Firstkante (Scharnier) entlang x in z = h, Platte nach -y, Stuetzen nach +y."""
    L = 0.50; h = L / np.sqrt(2); b = L / np.sqrt(2); x = L / 2
    if variante == "Ecken und Fuesse (6)":
        p = [[sx, 0, h] for sx in (x, -x)] + [[sx, -b, 0] for sx in (x, -x)] + [[sx, b, 0] for sx in (x, -x)]
    elif variante == "robust: 1/3 Hoehe statt Boden (6)":
        p = [[sx, 0, h] for sx in (x, -x)] + [[sx, -2 * b / 3, h / 3] for sx in (x, -x)] + [[sx, 2 * b / 3, h / 3] for sx in (x, -x)]
    elif variante == "robust + Firstmitte + Plattenmitte (8)":
        p = [[sx, 0, h] for sx in (x, -x)] + [[sx, -2 * b / 3, h / 3] for sx in (x, -x)] + [[sx, 2 * b / 3, h / 3] for sx in (x, -x)]
        p += [[0, 0, h], [0, -b / 2, h / 2]]
    p = np.array(p, float)
    return p - p.mean(0)


def teil_c():
    G = {"Satteldach 28 cm, 10 Mics": ga.geometrien()["Satteldach 37 Grad, 10 Mics (+ Ecken)"],
         "P5 Scheibe 30 cm (bisher)": ga.geometrien()["P5 Scheibe 30 cm (bisher)"]}
    for v in ["Ecken und Fuesse (6)", "robust: 1/3 Hoehe statt Boden (6)", "robust + Firstmitte + Plattenmitte (8)"]:
        G["A-Rahmen 50 cm, " + v] = a_rahmen(v)
    AZ, EL = np.meshgrid(np.arange(0, 360, 5.0), np.arange(0, 61, 5.0), indexing="ij")
    lines = ["\nCRB, SNR -10 dB je Mic, Classic, 1 s, Freifeld: Median / schlechteste Richtung [Grad], Elevation 0-60 Grad",
             "| Geometrie | Apertur [cm] | Hoehe [cm] | sigma Azimut | sigma Elevation | sigma El. am Horizont | schlechtester Einzelausfall (sigma El.) |",
             "|---|---|---|---|---|---|---|"]
    f, snr = ga.spektren(-10)
    for name, p in G.items():
        sa, se = ga.crb(p, AZ.ravel(), EL.ravel(), f, snr)
        lo = EL.ravel() <= 10
        ap = max(np.linalg.norm(a - b) for a in p for b in p)
        worst = max(np.median(ga.crb(np.delete(p, [i], 0), AZ.ravel(), EL.ravel(), f, snr)[1]) for i in range(len(p)))
        lines.append(f"| {name} | {ap*100:.0f} | {np.ptp(p[:,2])*100:.0f} | {np.median(sa):.2f} / {sa.max():.2f} | "
                     f"{np.median(se):.2f} / {se.max():.2f} | {np.median(se[lo]):.2f} | {worst:.2f} |")
    txt = "\n".join(lines); print(txt)
    return txt


if __name__ == "__main__":
    res, a = teil_a()
    b = teil_b(res)
    c = teil_c()
    open(os.path.join(OUT, "netzkosten.md"), "w").write(a + "\n" + b + "\n" + c + "\n")
