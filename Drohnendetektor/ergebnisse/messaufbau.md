# Messaufbau Stufe 0: Mikrofonzahl und Mikrofontyp

Erzeugt von `sim/messaufbau_vergleich.py`. Rahmengeometrie, 1 s Mittelung, 10 µs Restfehler je Mikrofon (ca. 3 mm),
unkorreliertes Rauschen, 40 Zufallsrichtungen je Punkt (Elevation 5–60°). RMS ohne Ausreißer (> 10°).

| Mikrofone | SNR dB | Azimut ° | Elevation ° | Ausreißer |
|---|---|---|---|---|
| 6 Mikrofone | -15 | 2.13 | 3.69 | 2 % |
| 6 Mikrofone | -12 | 1.05 | 1.71 | 0 % |
| 6 Mikrofone | -9 | 0.65 | 0.93 | 0 % |
| 6 Mikrofone | -6 | 0.49 | 0.65 | 0 % |
| 6 Mikrofone | +0 | 0.41 | 0.50 | 0 % |
| 4: M1, M2 oben, M4, M5 unten (Tetraeder) | -15 | 3.45 | 3.13 | 15 % |
| 4: M1, M2 oben, M4, M5 unten (Tetraeder) | -12 | 2.64 | 2.40 | 5 % |
| 4: M1, M2 oben, M4, M5 unten (Tetraeder) | -9 | 1.56 | 1.04 | 0 % |
| 4: M1, M2 oben, M4, M5 unten (Tetraeder) | -6 | 0.98 | 0.70 | 0 % |
| 4: M1, M2 oben, M4, M5 unten (Tetraeder) | +0 | 0.70 | 0.60 | 0 % |
| 4: M3 bis M6, alle unten (eben) | -15 | 2.84 | 4.49 | 20 % |
| 4: M3 bis M6, alle unten (eben) | -12 | 1.44 | 2.74 | 8 % |
| 4: M3 bis M6, alle unten (eben) | -9 | 0.71 | 1.79 | 2 % |
| 4: M3 bis M6, alle unten (eben) | -6 | 0.50 | 1.25 | 0 % |
| 4: M3 bis M6, alle unten (eben) | +0 | 0.39 | 0.96 | 0 % |

Detektionsreichweite wie `mikrofonwahl.md` (Drohne 0,76 kg, 50 m hoch, Empa-Quellmodell, m, gerechnet):

| Mikrofon | Anzahl | Nacht, 30 dB(A) | Tag, 40 dB(A) |
|---|---|---|---|
| INMP441 (61 dB) | 4 | 443 | 261 |
| INMP441 (61 dB) | 6 | 508 | 299 |
| ICS-43434 (65 dB) | 4 | 517 | 265 |
| ICS-43434 (65 dB) | 6 | 582 | 310 |
| IM72D128 (71,5 dB) | 4 | 572 | 270 |
| IM72D128 (71,5 dB) | 6 | 645 | 310 |
