# Detektor im Wald (sim/wald.py)

Horizontale Reichweite [m] für SSE (0,76 kg, Empa), 50 m über Grund, Kriterien wie `reichweite_empa.md` (A Blattfolgeton, B Breitband 0,8–5 kHz, C Richtung). Laubdämpfung ISO 9613-2 Anhang A, Kronendicke 12 m.

| Fall | A: Blattfolgeton | B: Breitband 0 dB | C: Richtung ~1,5° | C: Richtung ~2,5° |
|---|---|---|---|---|
| offen, ländlich nachts (30 dB(A)) | 791 | 216 | 553 | 862 |
| offen, ländlich Tag (40 dB(A)) | 299 | 104 | 232 | 367 |
| Wald belaubt, windstill nachts (28 dB(A)) | 534 | 179 | 400 | 544 |
| Wald unbelaubt, windstill nachts (28 dB(A)) | 939 | 236 | 645 | 988 |
| Wald belaubt, leichter Wind (Blattrauschen 42 dB(A)) | 458 | 78 | 205 | 299 |
| Wald belaubt, starker Wind (Blattrauschen 52 dB(A)) | 220 | 0 | 91 | 141 |

Laubdämpfung je Weglänge [dB] (63 Hz … 8 kHz, Oktaven):

- Elevation 60° (Weg 14 m): 0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 2.0, 3.0
- Elevation 30° (Weg 24 m): 0.5, 0.7, 1.0, 1.2, 1.4, 1.9, 2.2, 2.9
- Elevation 15° (Weg 46 m): 0.9, 1.4, 1.9, 2.3, 2.8, 3.7, 4.2, 5.6

## Solar unter dem Kronendach (10 Wp, Hamburg, 60° Süd; Bedarf 0,36 Wh/Tag bei 15 mW)

| Standort | Licht Sommer | Licht Winter | Ertrag Juni [Wh/Tag] | Ertrag Dezember [Wh/Tag] | Dezember / Bedarf |
|---|---|---|---|---|---|
| offen | 100 % | 100 % | 45.0 | 8.10 | 22.5 |
| Laubwald, Lücke/Rand | 30 % | 60 % | 13.5 | 4.86 | 13.5 |
| Laubwald geschlossen | 5 % | 40 % | 2.2 | 3.24 | 9.0 |
| Nadelwald geschlossen | 8 % | 6 % | 3.6 | 0.49 | 1.4 |
| Fichte/Douglasie dicht | 3 % | 3 % | 1.3 | 0.24 | 0.7 |
