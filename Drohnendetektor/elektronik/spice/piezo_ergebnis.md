# Piezo-Treiber, Ergebnis ngspice

| Serienwiderstand gesamt Ω | Zuleitung nH | Spitzenstrom A | Nachschwingen MHz | Störung VBAT_PIEZO Vss | Schall (Grundwelle Bewegungsstrom) | Verlust im R mW | Mittelstrom aus VBAT mA |
|---|---|---|---|---|---|---|---|
| 0 | 100 | 1.47 | 4.7 | 0.107 | +0.00 dB | 0.00 | 2.49 |
| 10 | 100 | 0.45 | – | 0.052 | -0.06 dB | 1.53 | 2.48 |
| 22 | 100 | 0.25 | – | 0.033 | -0.13 dB | 1.72 | 2.46 |
| 47 | 100 | 0.13 | – | 0.017 | -0.27 dB | 1.89 | 2.43 |
| 100 | 100 | 0.06 | – | 0.009 | -0.58 dB | 2.13 | 2.36 |
| 220 | 100 | 0.03 | – | 0.004 | -1.24 dB | 2.48 | 2.22 |
| 0 | 30 | 1.71 | 7.8 | 0.080 | -0.00 dB | 0.00 | 2.49 |
| 10 | 30 | 0.45 | – | 0.050 | -0.06 dB | 1.49 | 2.48 |
| 22 | 30 | 0.24 | – | 0.032 | -0.13 dB | 1.71 | 2.46 |
| 47 | 30 | 0.13 | – | 0.017 | -0.27 dB | 1.89 | 2.43 |
| 100 | 30 | 0.06 | – | 0.009 | -0.58 dB | 2.12 | 2.36 |
| 220 | 30 | 0.03 | – | 0.004 | -1.24 dB | 2.48 | 2.22 |

BVD-Modell: C0=10 nF, Rm=1326 Ω, Lm=1.58 H, Cm=1.00 nF, f0=4000 Hz, Q=30. Schall relativ zum Fall ohne Widerstand, 100 nH Zuleitung.
Annahmen: VBAT=3.3, R_quelle=0.1, L_quelle=2e-08, C_vm=1e-06, ESR_vm=0.01, ESL_vm=5e-10, Ron=0.15, t_tot=1e-07, L_zul=1e-07, C0=1e-08, k2=0.1, Q=30
