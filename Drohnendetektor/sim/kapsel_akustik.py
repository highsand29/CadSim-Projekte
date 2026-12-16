"""Akustisches Ersatzschaltbild der drei Kapselkonzepte (cad/kapseln.py).

Kette von aussen nach innen in (Druck p, Volumenfluss U), ABCD-Matrizen:
  A: 7 Loecher D0,8 (Rohrmodell nach Stinson/Zwikker-Kosten + Muendungskorrektur) -> Vorkammer -> Membran -> Rueckraum
  B: Gitter || Seitenfenster -> Netzschaum (5 Scheiben, Darcy-Widerstand + Porenvolumen) -> Vorkammer -> Membran -> Rueckraum
  C: Sinterkuppel (Darcy-Widerstand, Porenvolumen) -> Vorkammer (Kuppel) -> Membran -> Rueckraum
  D: Rohrkapsel, Sinterstopfen D10 in der Rohrwand (wie C, kleinere Flaeche, Vorkammer im Stopfen)
Rueckraum: Kanal D1 in der Stirnwand, Loch in Dichtung und Platine, 1 mm3 Vorvolumen im MEMS (Annahme). Ausgang offen
(Mikrofon = reine Nachgiebigkeit) -> H = p_mic / p_aussen = 1 / A_gesamt.

Annahmen (nicht gemessen, im Bericht markiert):
  ePTFE-Membran frei D3: Flaechenmasse 12 g/m2, Widerstand 300 Pa s/m, Steifigkeit so gewaehlt, dass die trockene
  Einfuegedaempfung bei 1 kHz 1,0 dB betraegt (Datenblattbereich Gore GAW: < 1,5-2 dB).
  Netzschaum 20 ppi: Stroemungswiderstand 1,5 kPa s/m2, Porositaet 0,97.
  Sinter-PE: Kozeny-Carman, Porositaet 0,40, Korn = Pore / 0,4; Pore 30 um ("fein") bzw. 100 um ("grob").
  Wasser: Membran nass = Wasserfilm 0,1 mm; Eis = Oeffnungen weitgehend zu (siehe FAELLE).
Ausgabe: ergebnisse/kapsel_akustik.png, ergebnisse/kapsel_akustik.md
"""
import json, os
import numpy as np
from scipy.special import jv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "..", "ergebnisse")
KW = json.load(open(os.path.join(HIER, "..", "cad", "kapseln_kennwerte.json")))
RHO, C0, MU = 1.2, 343.0, 1.81e-5
NU = MU / RHO
F = np.logspace(np.log10(50), np.log10(12000), 600)
W = 2 * np.pi * F
B_APERTUR = 0.6          # m, Basislinie Firstkappen M1-M2 des Klapp-Knotens


def serie(Z):
    M = np.zeros((len(W), 2, 2), complex); M[:, 0, 0] = M[:, 1, 1] = 1; M[:, 0, 1] = Z; return M


def shunt(Y):
    M = np.zeros((len(W), 2, 2), complex); M[:, 0, 0] = M[:, 1, 1] = 1; M[:, 1, 0] = Y; return M


def nachgiebig(V):
    return shunt(1j * W * V / (RHO * C0 ** 2))


def rohr_Z(r, L, n=1):
    """Serienimpedanz von n parallelen Rohren (mit Muendungskorrektur)."""
    return rohr(r, L, n)[1][:, 0, 1]


def rohr(r, L, n=1, muendung=True):
    """n parallele Rohre Radius r, Laenge L (viskose Verluste exakt fuer Kreisrohr), Volumen als Nachgiebigkeit."""
    ka = r * np.sqrt(-1j * W / NU)
    rho_eff = RHO / (1 - 2 * jv(1, ka) / (ka * jv(0, ka)))
    A = np.pi * r ** 2
    Z = 1j * W * rho_eff * L / A
    if muendung:
        Z = Z + 1j * W * RHO * (2 * 0.85 * r) / A
    Y = 1j * W * n * A * L / (RHO * C0 ** 2)
    return [shunt(Y / 2), serie(Z / n), shunt(Y / 2)]


def poroes(sigma, d, A, phi, n=5, alpha=1.2):
    """Poroese Schicht (Darcy + Traegheit), n Scheiben."""
    Z = (sigma * d + 1j * W * RHO * alpha * d / phi) / A
    Y = 1j * W * phi * A * d / (RHO * C0 ** 2)
    out = []
    for _ in range(n):
        out += [shunt(Y / (2 * n)), serie(Z / n), shunt(Y / (2 * n))]
    return out


def membran(m_s, r_s, s_s, r=1.5e-3):
    A = np.pi * r ** 2
    return [serie((r_s + 1j * W * m_s + s_s / (1j * W)) / A)]


def rueckraum():
    rr = KW["rueckraum"]
    k = []
    for key in ("kanal", "dichtung", "platine"):
        r, L = rr[key]
        k += rohr(r * 1e-3, L * 1e-3, muendung=False)
    k.append(nachgiebig(rr["V_mems_mm3"] * 1e-9))
    return k


def H_kette(kette):
    M = np.broadcast_to(np.eye(2, dtype=complex), (len(W), 2, 2)).copy()
    for E in kette:
        M = M @ E
    return 1 / M[:, 0, 0]


MEM = dict(m_s=0.012, r_s=300.0, s_s=None)


def kalibriere_membran():
    """Membransteifigkeit so, dass trockene Einfuegedaempfung (nur Membran + Rueckraum) bei 1 kHz = 1,0 dB."""
    i = np.argmin(abs(F - 1000))
    lo, hi = 1e3, 1e10
    for _ in range(80):
        s = np.sqrt(lo * hi)
        il = -20 * np.log10(abs(H_kette(membran(MEM["m_s"], MEM["r_s"], s) + rueckraum())[i]))
        lo, hi = (lo, s) if il > 1.0 else (s, hi)
    MEM["s_s"] = s


def sinter_sigma(pore_um, phi=0.40):
    d = pore_um * 1e-6 / 0.4
    k = d ** 2 * phi ** 3 / (180 * (1 - phi) ** 2)
    return MU / k


def kette(konzept, fall, streu=1.0):
    """fall: trocken | nass | eis.  streu: Faktor auf Stroemungswiderstand (Fertigungsstreuung)."""
    m_s = MEM["m_s"] + (0.1 if fall == "nass" else 0.0)
    r_s = MEM["r_s"] * (2 if fall == "nass" else 1)
    k = []
    if konzept == "A":
        a = KW["kapsel_A"]; l = a["loecher"]
        n = {"trocken": 7, "nass": 3, "eis": 1}[fall]           # Loecher mit Wassertropfen / Eis zu
        k += rohr(l["r_mm"] * 1e-3, l["l_mm"] * 1e-3, n=n)
        k.append(nachgiebig(a["V_vorkammer_mm3"] * 1e-9))
    elif konzept == "B":
        b = KW["kapsel_B"]
        Zg = rohr_Z(1.25e-3, 1.5e-3, n=19)                      # Bodengitter
        Zf = rohr_Z(np.sqrt(5.0 * 5.5 / np.pi) * 1e-3, 2.0e-3, n=6)  # 6 Seitenfenster 5 x 5,5 mm (Ersatzradius)
        k.append(serie(1 / (1 / Zg + 1 / Zf)))
        sig = 1500.0 * streu * {"trocken": 1, "nass": 30, "eis": 1000}[fall]
        phi = {"trocken": 0.97, "nass": 0.6, "eis": 0.1}[fall]
        A = np.pi * (b["schaum_r_mm"] * 1e-3) ** 2
        k += poroes(sig, b["schaum_dicke_mm"] * 1e-3, A, phi)
        k.append(nachgiebig(b["V_vorkammer_mm3"] * 1e-9))
    else:
        c = KW["kapsel_D" if konzept.startswith("D") else "kapsel_C"]
        pore = {"C_fein": 30, "C_grob": 100, "D_grob": 100, "D_sehrgrob": 150}[konzept]
        sig = sinter_sigma(pore) * streu
        A = c["A_sinter_mm2"] * 1e-6 * {"trocken": 1.0, "nass": 0.5, "eis": 0.1}[fall]
        k += poroes(sig * (1.5 if fall == "nass" else 1), c["sinter_dicke_mm"] * 1e-3, A, 0.40, n=2)
        k.append(nachgiebig(c["V_vorkammer_mm3"] * 1e-9))
    return k + membran(m_s, r_s, MEM["s_s"]) + rueckraum()


def gruppenlaufzeit(H):
    ph = np.unwrap(np.angle(H))
    return -np.gradient(ph, W)


KONZEPTE = [("A", "A Lochkappe"), ("B", "B Schaum"), ("C_fein", "C Sinter 30 um"), ("C_grob", "C Sinter 100 um"),
            ("D_grob", "D Rohr, Sinter 100 um"), ("D_sehrgrob", "D Rohr, Sinter 150 um")]
FAELLE = [("trocken", "-"), ("nass", "--"), ("eis", ":")]


def main():
    kalibriere_membran()
    print(f"Membransteifigkeit {MEM['s_s']:.3g} Pa/m, Resonanz Membran+Rueckraum siehe Kurve")
    fig, ax = plt.subplots(2, len(KONZEPTE), figsize=(4.2 * len(KONZEPTE), 7.5), sharex=True)
    zeilen = []
    fi = {f: np.argmin(abs(F - f)) for f in (300, 1000, 3000, 6000)}
    for j, (k, name) in enumerate(KONZEPTE):
        tau0 = None
        for fall, ls in FAELLE:
            H = H_kette(kette(k, fall)); tau = gruppenlaufzeit(H)
            ax[0, j].semilogx(F, 20 * np.log10(abs(H)), ls, label=fall)
            ax[1, j].semilogx(F, tau * 1e6, ls, label=fall)
            # Laufzeitbezug: Phasenlaufzeit bei 300 Hz und 2 kHz (fuer TDOA massgeblich, Phase/omega)
            tp = {f: -np.angle(H[np.argmin(abs(F - f))]) / (2 * np.pi * f) for f in (300, 2000)}
            if fall == "trocken":
                tau0 = tp
                # Fertigungsstreuung: Widerstand x1,3 (nur B, C relevant) und Membransteifigkeit x1,2
                s0 = MEM["s_s"]; MEM["s_s"] = s0 * 1.2
                Hs = H_kette(kette(k, fall, streu=1.3)); MEM["s_s"] = s0
                ts = {f: -np.angle(Hs[np.argmin(abs(F - f))]) / (2 * np.pi * f) for f in (300, 2000)}
                streu_us = max(abs(ts[f] - tp[f]) for f in tp) * 1e6
            dt = max(abs(tp[f] - tau0[f]) for f in tp) * 1e6
            zeilen.append((name, fall, *[20 * np.log10(abs(H[fi[f]])) for f in fi],
                           tp[300] * 1e6, tp[2000] * 1e6, dt, np.degrees(dt * 1e-6 * C0 / B_APERTUR),
                           streu_us if fall == "trocken" else np.nan))
        ax[0, j].set_title(name); ax[0, j].set_ylim(-30, 6); ax[1, j].set_ylim(-5, 60)
        ax[1, j].set_xlabel("Frequenz [Hz]"); ax[0, j].grid(True, which="both", alpha=0.3); ax[1, j].grid(True, which="both", alpha=0.3)
        ax[0, j].axvspan(80, 6000, color="g", alpha=0.05)
    ax[0, 0].set_ylabel("Pegel am Mikrofon [dB]"); ax[1, 0].set_ylabel("Gruppenlaufzeit [us]")
    ax[0, 0].legend()
    fig.suptitle("Kapsel-Ersatzschaltbild: Frequenzgang und Laufzeit, trocken / nass / vereist (gruen: Nutzband)")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "kapsel_akustik.png"), dpi=120)

    md = ["| Konzept | Zustand | 300 Hz [dB] | 1 kHz [dB] | 3 kHz [dB] | 6 kHz [dB] | Laufzeit 300 Hz [us] | Laufzeit 2 kHz [us] "
          "| Aenderung ggue. trocken [us] | Peilfehler bei 0,6 m Basis [deg] | Fertigungsstreuung [us] |",
          "|" + "---|" * 11]
    for z in zeilen:
        md.append("| " + " | ".join([z[0], z[1]] + [f"{v:.1f}" for v in z[2:6]] + [f"{z[6]:.1f}", f"{z[7]:.1f}",
                  f"{z[8]:.1f}", f"{z[9]:.2f}", "" if np.isnan(z[10]) else f"{z[10]:.1f}"]) + " |")
    txt = "\n".join(md)
    open(os.path.join(OUT, "kapsel_akustik.md"), "w").write(
        "# Kapsel-Ersatzschaltbild (sim/kapsel_akustik.py)\n\n" + txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
