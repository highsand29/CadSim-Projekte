# Funkpeilung, Überschlag (`sim/funkpeilung.py`)

Rauschen -96 dBm (20 MHz, NF 5 dB), Antenne 6.0 dBi, Schwelle SNR 6.0 dB,
Fernsteuerung mit 10.0 dB Zuschlag für Bewuchs/Gelände.

## 1. Erkennungsreichweite

| Band (EIRP) | Drohne 100 m hoch → Knoten 0,5 m | Fernsteuerung 1,5 m → Knoten 0,5 m | Fernsteuerung → Mast 20 m |
|---|---|---|---|
| 2,4 GHz (20 dBm) | 6.2 km | 218 m | 1.4 km |
| 5,8 GHz (14 dBm) | 1.3 km | 154 m | 0.4 km |

## 2. Peilgenauigkeit Amplitudenvergleich (RMS / 90 %)

| Sektoren | SNR | Mehrwege 1 dB | 2 dB | 4 dB |
|---|---|---|---|---|
| 4 | 10 dB | 11° / 13° | 16° / 22° | 29° / 42° |
| 4 | 25 dB | 7° / 11° | 12° / 20° | 23° / 38° |
| 6 | 10 dB | 14° / 9° | 17° / 15° | 28° / 30° |
| 6 | 25 dB | 5° / 8° | 8° / 14° | 15° / 26° |
| 8 | 10 dB | 16° / 7° | 20° / 12° | 30° / 23° |
| 8 | 25 dB | 4° / 6° | 6° / 10° | 12° / 19° |

## 3. Pilotenortung aus mehreren Knoten (Raster 350 m, Nordfehler 1,5°)

| Peilfehler je Knoten | Reichweite Fernsteuerung | ≥ 2 Knoten | Fehler Median / 90 % |
|---|---|---|---|
| 5° | 200 m | 11 % | 41 / 239 m |
| 5° | 300 m | 91 % | 28 / 125 m |
| 5° | 600 m | 100 % | 15 / 30 m |
| 10° | 200 m | 11 % | 76 / 407 m |
| 10° | 300 m | 91 % | 54 / 237 m |
| 10° | 600 m | 100 % | 30 / 58 m |
| 20° | 200 m | 11 % | 134 / 649 m |
| 20° | 300 m | 91 % | 106 / 448 m |
| 20° | 600 m | 100 % | 55 / 109 m |
