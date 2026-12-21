"""Detektor im Wald: Reichweite (Empa-Quellen, Kriterien wie reichweite_empa.py) mit Laubdaempfung und
Waldhintergrund, dazu Solarertrag unter dem Kronendach.
Annahmen (alle grob, am Standort messen):
- Laubdaempfung nach ISO 9613-2 Anhang A (Tabelle A.1, Oktaven auf Terzen interpoliert): Weg durch das Laub
  10-20 m pauschal, 20-200 m je Meter. Weg = Kronendicke / sin(Elevation), hoechstens 200 m. Kronendicke 12 m
  (Mischwald belaubt). Unbelaubt: keine Laubdaempfung (Staemme streuen trotzdem, nicht gerechnet).
- Hintergrund Wald: windstill nachts 28 dB(A) (Gestalt wie offen), Blattrauschen bei leichtem Wind 42 dB(A) und
  bei starkem Wind 52 dB(A) mit flachem Spektrum (0 dB/Oktave statt -4,5: mehr Hochton).
- Drohne SSE_763g (Empa) 50 m ueber Grund, Kronendach 25 m hoch.
Ausgabe: ergebnisse/wald.md. Aufruf: python wald.py"""
import os
import numpy as np
import akustik as ak
import reichweite_empa as re_

OKT = np.array([63, 125, 250, 500, 1000, 2000, 4000, 8000.0])
A_10_20 = np.array([0, 0, 1, 1, 1, 1, 2, 3.0])                       # dB pauschal
A_PRO_M = np.array([0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.09, 0.12])  # dB/m
T_KRONE = 12.0
H = 50.0


def laub(f, d):
    f = np.asarray(f, float)
    if d < 10:
        return np.zeros_like(f)
    tab = A_10_20 if d <= 20 else A_PRO_M * min(d, 200.0)
    return np.interp(np.log(f), np.log(OKT), tab)


_terz_lp = ak.terz_lp


def szenario(belaubt, LA_bg, steigung):
    def terz(name, r, theta_deg, korr_dB=0.0):
        L = _terz_lp(name, r, theta_deg, korr_dB)
        if belaubt:
            d = T_KRONE / max(np.sin(np.radians(theta_deg)), 1e-3)
            L = L - laub(ak.TERZ_F, d)
        return L

    def rausch(LA, LA_self=re_.LA_SELF):
        nb = 10 ** (ak.psd_hintergrund(ak.TERZ_F, LA, steigung_dB_okt=steigung) / 10) * re_.BW
        ns = 10 ** (ak.psd_eigenrauschen(ak.TERZ_F, LA_self) / 10) * re_.BW
        return nb + ns
    ak.terz_lp, re_.rauschen_terz = terz, rausch
    r = re_.reichweiten("SSE_763g", H, LA_bg)
    ak.terz_lp = _terz_lp
    return r


FAELLE = [
    ("offen, ländlich nachts (30 dB(A))", False, 30, 4.5),
    ("offen, ländlich Tag (40 dB(A))", False, 40, 4.5),
    ("Wald belaubt, windstill nachts (28 dB(A))", True, 28, 4.5),
    ("Wald unbelaubt, windstill nachts (28 dB(A))", False, 28, 4.5),
    ("Wald belaubt, leichter Wind (Blattrauschen 42 dB(A))", True, 42, 0.0),
    ("Wald belaubt, starker Wind (Blattrauschen 52 dB(A))", True, 52, 0.0),
]
L = ["# Detektor im Wald (sim/wald.py)", "",
     "Horizontale Reichweite [m] für SSE (0,76 kg, Empa), 50 m über Grund, Kriterien wie `reichweite_empa.md` "
     "(A Blattfolgeton, B Breitband 0,8–5 kHz, C Richtung). Laubdämpfung ISO 9613-2 Anhang A, Kronendicke 12 m.", "",
     "| Fall | A: Blattfolgeton | B: Breitband 0 dB | C: Richtung ~1,5° | C: Richtung ~2,5° |", "|---|---|---|---|---|"]
for n, bel, LA, st in FAELLE:
    r = szenario(bel, LA, st)
    L.append(f"| {n} | {r['A']:.0f} | {r['B']:.0f} | {r['C10']:.0f} | {r['C15']:.0f} |")
L += ["", "Laubdämpfung je Weglänge [dB] (63 Hz … 8 kHz, Oktaven):", ""]
for el in (60, 30, 15):
    d = min(T_KRONE / np.sin(np.radians(el)), 200)
    L.append(f"- Elevation {el}° (Weg {d:.0f} m): " + ", ".join(f"{v:.1f}" for v in laub(OKT, d)))

# Solar unter dem Kronendach: Anteil des Freilandlichts (Annahmen aus Waldoekologie-Literatur, grob)
E_DEZ, E_JUN = 0.81, 4.5   # Wh/Wp/Tag Hamburg 60 Grad Sued: Dez (ENERGIEBILANZ.md), Juni (Annahme)
BEDARF = 0.36             # Wh/Tag bei 15 mW
L += ["", "## Solar unter dem Kronendach (10 Wp, Hamburg, 60° Süd; Bedarf 0,36 Wh/Tag bei 15 mW)", "",
      "| Standort | Licht Sommer | Licht Winter | Ertrag Juni [Wh/Tag] | Ertrag Dezember [Wh/Tag] | Dezember / Bedarf |",
      "|---|---|---|---|---|---|"]
for n, s, w in [("offen", 1.0, 1.0), ("Laubwald, Lücke/Rand", 0.3, 0.6), ("Laubwald geschlossen", 0.05, 0.4),
                ("Nadelwald geschlossen", 0.08, 0.06), ("Fichte/Douglasie dicht", 0.03, 0.03)]:
    ej, ed = 10 * E_JUN * s, 10 * E_DEZ * w
    L.append(f"| {n} | {100*s:.0f} % | {100*w:.0f} % | {ej:.1f} | {ed:.2f} | {ed/BEDARF:.1f} |")
txt = "\n".join(L) + "\n"
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ergebnisse", "wald.md"), "w").write(txt)
print(txt)
