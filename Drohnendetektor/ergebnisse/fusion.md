# Fusion am Server und LoRa-Funkzeit

Erzeugt von `sim/fusion.py`.

## 1. Triangulation aus Peilungen (Drohne in 50 m Höhe, Erfassungsradius 310 m)

| Knotenabstand | Nordfehler σ | Knoten mit Sicht (Mittel) | ≥ 2 Knoten | ≥ 3 Knoten | Lage 50 % / 90 % | Höhe 50 % / 90 % |
|---|---|---|---|---|---|---|
| 250 m | 0.5° | 4.7 | 100 % | 100 % | 1.5 / 3.4 m | 0.9 / 2.5 m |
| 250 m | 1.5° | 4.7 | 100 % | 100 % | 2.8 / 5.7 m | 1.0 / 2.9 m |
| 250 m | 3.0° | 4.7 | 100 % | 100 % | 5.1 / 10.5 m | 1.3 / 4.1 m |
| 350 m | 0.5° | 2.4 | 93 % | 38 % | 3.9 / 10.2 m | 2.0 / 5.7 m |
| 350 m | 1.5° | 2.4 | 93 % | 38 % | 6.1 / 13.2 m | 2.1 / 6.3 m |
| 350 m | 3.0° | 2.4 | 93 % | 38 % | 9.8 / 20.0 m | 2.6 / 7.5 m |
| 450 m | 0.5° | 1.5 | 46 % | 0 % | 7.7 / 20.7 m | 3.3 / 8.2 m |
| 450 m | 1.5° | 1.5 | 46 % | 0 % | 10.5 / 23.9 m | 3.5 / 8.2 m |
| 450 m | 3.0° | 1.5 | 46 % | 0 % | 17.3 / 33.3 m | 3.8 / 9.1 m |

## 2. Spur (350 m Raster, Nordfehler 1°, Meldungen alle 2 s, 15 m/s)

- Einzelfix Lage: Median 5.6 m, 90 % 13.0 m
- Kalman-Spur: Median 6.1 m, 90 % 10.9 m (nach Einschwingen)
- Mit 1,5 s Funk- und Rechenlatenz vorausgerechnet: Median 6.8 m

## 3. LoRa-Funkzeit je Nachricht (EU868, 125 kHz, CR 4/5, LoRaWAN-Rahmen +13 Byte)

| Nachricht | Nutzlast | SF7 | SF9 | SF10 | SF12 |
|---|---|---|---|---|---|
| Alarm/Peilung (1 Peilung) | 14 B | 67 ms | 226 ms | 412 ms | 1647 ms |
| Peilung, 3 Peilungen gebündelt | 34 B | 92 ms | 308 ms | 575 ms | 2302 ms |
| Lebenszeichen (Status) | 18 B | 72 ms | 247 ms | 453 ms | 1810 ms |
| Ereignis Remote ID (DJI/ASTM-Daten kurz) | 30 B | 87 ms | 288 ms | 535 ms | 2138 ms |

- Duty-Cycle 1 % (Teilband 868,0–868,6 MHz): 36 s Funkzeit je Stunde. Mit SF9 sind das 159 Peilungen je Stunde (alle 22.6 s), mit SF7 539 (alle 6.7 s).
- Lebenszeichen alle 15 min mit SF10: 1.81 s Funkzeit je Stunde (≈ 5 % des Budgets).
- Kanalbelegung bei einem Ereignis: 8 Knoten melden alle 2 s mit SF9 → 91 % Belegung eines Kanals, verteilt auf 8 Kanäle 11 %.

