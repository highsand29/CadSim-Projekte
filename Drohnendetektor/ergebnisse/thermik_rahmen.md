# Thermik der Elektronikwanne – Rahmen-Knoten

Erzeugt mit `fem/thermik/rechnen_rahmen.sh` (Halbmodell der hinterlüfteten Wanne, step_thermal, stationär).
Gleiches Modell und gleiche Randbedingungsannahmen wie THERMIK.md; neu: Schutzgitter (8 % weniger
Einstrahlung), kein Nordschild, Regenhaube vor dem oberen Spaltende. Akku auf 5 mm Schaumunterlage.
Alle 8 Läufe gültig (`valid: true`). Netzstudie: R3 mit h_max 12 mm statt Standard → Akku ±0,01 K.

## Sommer (35 °C Luft, 1000 W/m² auf der Modulebene, Laden 0,1 W)

| Lauf | Annahme Spalt | Modul max | Akku min/mittel/max | Platine max |
|---|---|---|---|---|
| R0 ohne Gitter | frei, h 4 W/m²K, 42 °C | 66,6 | 37,8 / 38,4 / 38,6 | 39,0 |
| R1 mit Gitter | wie R0 | 64,1 | 37,8 / 38,4 / 38,6 | 39,0 |
| R2 Gitter + Regenhaube | gebremst, h 3, 45 °C | 64,2 | 38,4 / 39,0 / 39,3 | 39,7 |
| R3 Gitter + Haube, Stau | h 2, 55 °C | 64,2 | 39,5 / 40,4 / 40,8 | 41,4 |
| Vergleich Klapp-Knoten mit Nordschild (Q1_lade) | | 69,0 | 42,5 / 42,9 / 43,1 | 43,4 |

## Winter (−5 °C)

| Lauf | Akku mittel | Platine max |
|---|---|---|
| RW_sonne (Sonne, Gitter) | −4,7 | −4,7 |
| RW_trueb | −4,7 | −4,7 |
| RW_trueb_heiz (1 W Heizung, Halbmodell 0,5 W) | +5,7 (2,7…7,4) | 6,4 |

## Bewertung

- Gitter: Modul 2,5 K kühler, Akku unverändert (Wanne ist vom Modul entkoppelt).
- Regenhaube: +0,6 K, bei starkem Luftstau +2 K. Akku bleibt mit 39–41 °C unter der Ladegrenze 45 °C und
  2–3 K kühler als der Klapp-Knoten mit Nordschild.
- Winter: identisch zum Klapp-Knoten ohne Schild; 1 W Heizung hebt den Akku um rund 10 K.
- Die Spalt-Wärmeübergänge (h, Lufttemperatur) sind Annahmen; die Lüftung mit Haube ist nicht strömungstechnisch
  gerechnet → im Sommer-Feldtest Wannentemperatur messen.
