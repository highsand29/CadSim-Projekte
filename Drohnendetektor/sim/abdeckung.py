"""Anteil der Flaeche, der von >= 1, 2, 3 Detektoren erfasst wird (Dreiecksgitter, Kreisreichweite). -> ergebnisse/abdeckung.md"""
import os
import numpy as np
L = ["# Netzabdeckung im Dreiecksgitter", "", "Erzeugt von `sim/abdeckung.py` (Monte-Carlo, 40 000 Punkte, Kreisreichweite).",
     "Korrigiert `KOSTEN.md` Abschnitt 5: 800 Geräte je 100 km² ergeben tagsüber **nicht** überall 2-fache Abdeckung.", "",
     "| Geräte je 100 km² | Raster m | Reichweite m | ≥ 1 | ≥ 2 | ≥ 3 |", "|---|---|---|---|---|---|"]
rng = np.random.default_rng(1)
for n in (800, 1000, 1200):
    a = (2 / np.sqrt(3) / (n / 100)) ** 0.5 * 1000
    P = np.array([(i * a + (j % 2) * a / 2, j * a * 3 ** 0.5 / 2) for i in range(-6, 7) for j in range(-6, 7)])
    q = rng.uniform(-a, a, (40000, 2))
    d = np.hypot(*(q[:, None] - P).transpose(2, 0, 1))
    for r, t in ((160, "Stadtrand"), (310, "ländlich, Tag"), (645, "ländlich, Nacht")):
        c = (d < r).sum(1)
        L.append(f"| {n} | {a:.0f} | {r} ({t}) | " + " | ".join(f"{100 * np.mean(c >= k):.0f} %" for k in (1, 2, 3)) + " |")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ergebnisse", "abdeckung.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
