# Netzabdeckung im Dreiecksgitter

Erzeugt von `sim/abdeckung.py` (Monte-Carlo, 40 000 Punkte, Kreisreichweite).
Korrigiert `KOSTEN.md` Abschnitt 5: 800 Geräte je 100 km² ergeben tagsüber **nicht** überall 2-fache Abdeckung.

| Geräte je 100 km² | Raster m | Reichweite m | ≥ 1 | ≥ 2 | ≥ 3 |
|---|---|---|---|---|---|
| 800 | 380 | 160 (Stadtrand) | 67 % | 0 % | 0 % |
| 800 | 380 | 310 (ländlich, Tag) | 100 % | 83 % | 52 % |
| 800 | 380 | 645 (ländlich, Nacht) | 100 % | 100 % | 100 % |
| 1000 | 340 | 160 (Stadtrand) | 82 % | 0 % | 0 % |
| 1000 | 340 | 310 (ländlich, Tag) | 100 % | 96 % | 90 % |
| 1000 | 340 | 645 (ländlich, Nacht) | 100 % | 100 % | 100 % |
| 1200 | 310 | 160 (Stadtrand) | 95 % | 2 % | 0 % |
| 1200 | 310 | 310 (ländlich, Tag) | 100 % | 100 % | 100 % |
| 1200 | 310 | 645 (ländlich, Nacht) | 100 % | 100 % | 100 % |
