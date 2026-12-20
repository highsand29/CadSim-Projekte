# PDM-Leitungen, Ergebnis ngspice

| Takt MHz | Kabel A/B m | R Takt Ω | R Daten Ω | R_mic Ω | t_dd ns | Takt-Ankunft ns | Doppelflanke | Takt max/min V | Daten max/min V | Reserve ns | Bitfehler | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.536 | 0.3/0.3 | 33 | 0 | 100 | 100 | 2.8 | nein | 1.97 / -0.16 | 1.95 / -0.19 | 201 | 0 | Schaltplan Rev B |
| 1.536 | 0.8/0.8 | 33 | 0 | 100 | 100 | 5.3 | nein | 2.00 / -0.18 | 2.09 / -0.24 | 185 | 0 | Schaltplan Rev B |
| 1.536 | 0.3/0.8 | 33 | 0 | 100 | 100 | 5.3 | nein | 2.01 / -0.20 | 1.99 / -0.26 | 191 | 0 | Schaltplan Rev B |
| 3.072 | 0.3/0.3 | 33 | 0 | 100 | 100 | 2.8 | nein | 2.07 / -0.28 | 2.01 / -0.15 | 38 | 0 | Schaltplan Rev B |
| 3.072 | 0.8/0.8 | 33 | 0 | 100 | 100 | 5.3 | nein | 1.93 / -0.16 | 2.05 / -0.30 | 23 | 0 | Schaltplan Rev B |
| 3.072 | 0.3/0.8 | 33 | 0 | 100 | 100 | 5.3 | nein | 2.01 / -0.21 | 2.04 / -0.34 | 28 | 0 | Schaltplan Rev B |
| 3.072 | 0.8/0.8 | 33 | 0 | 50 | 100 | 5.3 | nein | 1.99 / -0.25 | 2.16 / -0.27 | 33 | 0 | Treiber variiert |
| 3.072 | 0.8/0.8 | 33 | 0 | 200 | 100 | 5.3 | nein | 1.88 / -0.08 | 2.05 / -0.23 | -3 | 0 | Treiber variiert |
| 3.072 | 0.8/0.8 | 33 | 0 | 100 | 40 | 5.3 | nein | 1.91 / -0.17 | 2.04 / -0.24 | 82 | 0 | schnelles Mikrofon |
| 3.072 | 0.8/0.8 | 0 | 0 | 100 | 100 | 4.7 | nein | 2.04 / -0.22 | 2.02 / -0.24 | 23 | 0 | Variante Takt |
| 3.072 | 0.8/0.8 | 47 | 0 | 100 | 100 | 5.8 | nein | 1.93 / -0.17 | 2.09 / -0.23 | 23 | 0 | Variante Takt |
| 3.072 | 0.8/0.8 | 68 | 0 | 100 | 100 | 13.1 | nein | 1.94 / -0.17 | 2.01 / -0.28 | 15 | 0 | Variante Takt |
| 3.072 | 0.8/0.8 | 33 | 33 | 100 | 100 | 5.3 | nein | 1.91 / -0.13 | 2.05 / -0.26 | 15 | 0 | Variante Daten an Kapsel |
| 3.072 | 0.8/0.8 | 33 | 68 | 100 | 100 | 5.3 | nein | 1.89 / -0.11 | 2.06 / -0.24 | 6 | 0 | Variante Daten an Kapsel |
| 3.072 | 1.5/1.5 | 33 | 0 | 100 | 100 | 8.8 | nein | 1.95 / -0.18 | 2.07 / -0.22 | 2 | 0 | Kabel 1,5 m (Grenze) |
| 3.072 | 1.5/1.5 | 33 | 0 | 100 | 100 | 8.9 | nein | 2.04 / -0.26 | 2.20 / -0.43 | -163 | 3 | 1,5 m, starke Kopplung |
| 3.072 | 0.8/0.8 | 33 | 0 | 100 | 100 | 5.4 | nein | 1.99 / -0.24 | 2.24 / -0.46 | 16 | 0 | starke Kopplung CLK-DATA |

Annahmen: R_mcu=25, tr_mcu=2e-09, C_mcu=5e-12, C_esd=5e-13, C_micclk=5e-12, R_mic=100, tr_mic=3e-09, t_hz=1e-08, t_su=1e-08, v_kabel=1.98e+08, C_s=9e-11, C_m=1.5e-11, R_ader=0.15, bahn_TD=3e-10
