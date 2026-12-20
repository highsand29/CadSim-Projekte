# Richtungsbestimmung im Knoten (SRP-PHAT), Monte-Carlo

Erzeugt von `sim/doa_pipeline.py`. 40 Durchläufe je Punkt, Quelle zufällig in Azimut 0–360°,
Elevation 5–60°. SNR je Mikrofon im Band 0,3–5 kHz. Fehler als RMS ohne Ausreißer (> 10°);
Azimutfehler als Bogenwinkel (× cos Elevation).

| Fall | SNR dB | σ Azimut ° | σ Elevation ° | Ausreißer |
|---|---|---|---|---|
| 6 Mikrofone, 0,5 s | -18 | 2.94 | 4.95 | 65 % |
| 6 Mikrofone, 0,5 s | -15 | 2.71 | 4.14 | 5 % |
| 6 Mikrofone, 0,5 s | -12 | 1.39 | 2.25 | 2 % |
| 6 Mikrofone, 0,5 s | -9 | 0.69 | 1.14 | 0 % |
| 6 Mikrofone, 0,5 s | -6 | 0.35 | 0.54 | 0 % |
| 6 Mikrofone, 0,5 s | -3 | 0.18 | 0.30 | 0 % |
| 6 Mikrofone, 0,5 s | +0 | 0.11 | 0.15 | 0 % |
| 6 Mikrofone, 0,5 s | +6 | 0.05 | 0.09 | 0 % |
| 6 Mikrofone, 1 s | -18 | 2.67 | 4.68 | 32 % |
| 6 Mikrofone, 1 s | -15 | 2.31 | 2.84 | 2 % |
| 6 Mikrofone, 1 s | -12 | 0.91 | 1.43 | 0 % |
| 6 Mikrofone, 1 s | -9 | 0.39 | 0.79 | 0 % |
| 6 Mikrofone, 1 s | -6 | 0.24 | 0.38 | 0 % |
| 6 Mikrofone, 1 s | -3 | 0.13 | 0.22 | 0 % |
| 6 Mikrofone, 1 s | +0 | 0.09 | 0.14 | 0 % |
| 6 Mikrofone, 1 s | +6 | 0.05 | 0.06 | 0 % |
| 6 Mik., 0,5 s, 5 µs Kalibrierrest | -18 | 2.95 | 4.95 | 65 % |
| 6 Mik., 0,5 s, 5 µs Kalibrierrest | -15 | 2.64 | 4.14 | 5 % |
| 6 Mik., 0,5 s, 5 µs Kalibrierrest | -12 | 1.58 | 2.37 | 2 % |
| 6 Mik., 0,5 s, 5 µs Kalibrierrest | -9 | 0.74 | 1.12 | 0 % |
| 6 Mik., 0,5 s, 5 µs Kalibrierrest | -6 | 0.36 | 0.58 | 0 % |
| 6 Mik., 0,5 s, 5 µs Kalibrierrest | -3 | 0.22 | 0.38 | 0 % |
| 6 Mik., 0,5 s, 5 µs Kalibrierrest | +0 | 0.20 | 0.40 | 0 % |
| 6 Mik., 0,5 s, 5 µs Kalibrierrest | +6 | 0.16 | 0.29 | 0 % |
| 4 Mik. (M3, M5 verdeckt), 0,5 s | -18 | 3.57 | 4.82 | 85 % |
| 4 Mik. (M3, M5 verdeckt), 0,5 s | -15 | 2.98 | 3.55 | 35 % |
| 4 Mik. (M3, M5 verdeckt), 0,5 s | -12 | 2.21 | 3.13 | 12 % |
| 4 Mik. (M3, M5 verdeckt), 0,5 s | -9 | 1.23 | 1.90 | 0 % |
| 4 Mik. (M3, M5 verdeckt), 0,5 s | -6 | 0.49 | 0.92 | 0 % |
| 4 Mik. (M3, M5 verdeckt), 0,5 s | -3 | 0.30 | 0.46 | 0 % |
| 4 Mik. (M3, M5 verdeckt), 0,5 s | +0 | 0.18 | 0.25 | 0 % |
| 4 Mik. (M3, M5 verdeckt), 0,5 s | +6 | 0.07 | 0.11 | 0 % |

## Rechenlast (Abschätzung, Cortex-M33 mit FPU, CMSIS-DSP)

- FFT, Kreuzspektren, PHAT laufend (62,5 Rahmen/s): 11.7 Mio. Zyklen/s
- GCC-IFFT und SRP-Gitter, 2 Schätzungen/s: 8.2 Mio. Zyklen/s
- Summe: **20 Mio. Zyklen/s**, also etwa 40 % eines M33 bei 50 MHz;
  mit Helium (M55) etwa 3–5-mal weniger Zyklen.

