# Mikrofonwahl (sim/mikrofonwahl.py)

## A) Detektionsreichweite [m], Array 6 Mikrofone, Drohne 50 m hoch, Schwebeflug
| Mikrofon | SNR [dB(A)] | Eigenrauschen [dB(A)] | SSE 0,76 kg: sehr ruhig 25 | SSE 0,76 kg: laendlich Nacht 30 | SSE 0,76 kg: laendlich Tag 40 | Classic 2,85 kg: sehr ruhig 25 | Classic 2,85 kg: laendlich Nacht 30 | Classic 2,85 kg: laendlich Tag 40 |
|---|---|---|---|---|---|---|---|---|
| billig, z. B. MSM261 Low-Power | 62.0 | 32.0 | 602 | 534 | 304 | 765 | 679 | 400 |
| MSM261 / IM66D130 | 64.5 | 29.5 | 690 | 572 | 304 | 862 | 727 | 407 |
| TDK T5838 | 68.0 | 26.0 | 791 | 623 | 310 | 971 | 778 | 414 |
| Infineon IM72D128VV01 | 71.5 | 22.5 | 862 | 645 | 310 | 1058 | 805 | 414 |
| Infineon IM73D122 | 73.0 | 21.0 | 877 | 656 | 315 | 1076 | 819 | 414 |
| sensiBel SBM100B (optisch) | 80.0 | 14.0 | 923 | 667 | 315 | 1133 | 833 | 414 |

## B) Streuung der Tiefenabsenkung: Laufzeitunterschied zweier Exemplare (fc +-10 %) und Peilfehler bei 0,6 m
| fc [Hz] | f [Hz] | Phasenlaufzeit [us] | Unterschied [us] | Peilfehler [deg] |
|---|---|---|---|---|
| 11 | 100 | 174 | 34.6 | 1.13 |
| 11 | 150 | 78 | 15.5 | 0.51 |
| 11 | 300 | 19 | 3.9 | 0.13 |
| 11 | 1000 | 2 | 0.4 | 0.01 |
| 20 | 100 | 314 | 61.2 | 2.00 |
| 20 | 150 | 141 | 27.8 | 0.91 |
| 20 | 300 | 35 | 7.0 | 0.23 |
| 20 | 1000 | 3 | 0.6 | 0.02 |
| 28 | 100 | 435 | 82.6 | 2.71 |
| 28 | 150 | 196 | 38.3 | 1.25 |
| 28 | 300 | 49 | 9.8 | 0.32 |
| 28 | 1000 | 4 | 0.9 | 0.03 |
