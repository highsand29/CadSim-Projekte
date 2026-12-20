# Schlagregen auf die Wanneneinheit, Rahmen-Knoten (sim/schlagregen_rahmen.py)

Projizierte beregnete Fläche der Wanneneinheit (Wanne, Dichtung, Deckel, Folie, Dome, Druckausgleich); in Klammern bezogen auf 'ohne Regenhaube' bei gleicher Richtung; 'Spalt' = davon im Lüftungsspalt (Deckel, Reflexfolie, Dome, Dichtung) in cm²; der Rest trifft die dichte Außenseite der Wanne. Winkel = Neigung des Regens gegen die Senkrechte (30° ca. 3 m/s, 45° ca. 5 m/s, 60° ca. 8 m/s Wind).

| Variante | N 30° | N 45° | N 60° | NW 45° | NW 60° | W 45° | W 60° | O 60° |
|---|---|---|---|---|---|---|---|---|
| ohne Regenhaube | 40 cm² (100 %), Spalt 5 | 83 cm² (100 %), Spalt 5 | 240 cm² (100 %), Spalt 16 | 75 cm² (100 %), Spalt 6 | 169 cm² (100 %), Spalt 7 | 0 cm², Spalt 0 | 15 cm² (100 %), Spalt 0 | 15 cm² (100 %), Spalt 0 |
| Regenhaube (Modell) | 6 cm² (15 %), Spalt 0 | 59 cm² (71 %), Spalt 0 | 183 cm² (76 %), Spalt 0 | 50 cm² (67 %), Spalt 0 | 135 cm² (80 %), Spalt 7 | 0 cm², Spalt 0 | 15 cm² (100 %), Spalt 0 | 15 cm² (100 %), Spalt 0 |
| Haube 30 mm tiefer | 0 cm² (0 %), Spalt 0 | 0 cm² (0 %), Spalt 0 | 113 cm² (47 %), Spalt 0 | 21 cm² (29 %), Spalt 0 | 77 cm² (46 %), Spalt 7 | 0 cm², Spalt 0 | 15 cm² (98 %), Spalt 0 | 15 cm² (98 %), Spalt 0 |
