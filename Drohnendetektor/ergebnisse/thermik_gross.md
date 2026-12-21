# Thermik der Elektronikwanne – Rahmen-Knoten mit voller Platte und großer Wanne

Erzeugt mit `fem/thermik/rechnen_gross.sh` (Geometrie `geometrie.py gross [6]`): Modul 470 × 440 mm (Platte voll),
flache Wanne 340 × 220 × 45 mm hinterlüftet (20 mm Spalt), Platine 220 × 90 mm, Akku LiFePO4 26650 liegend neben der
Platine auf 5 mm Schaum (G3: 3 Zellen, G6: 6 Zellen). Schutzgitter 8 %, Regenhaube wie `thermik_rahmen.md`. Halbmodell,
stationär, alle 9 Läufe gültig (`valid: true`). Netzstudie G6 Stau mit h_max 12 mm: Akku ±0,02 K.

| Lauf | Annahme | Modul max | Akku min / mittel / max | Platine max |
|---|---|---|---|---|
| G3 Sommer | Spalt gebremst (h 3, 45 °C) | 64,2 | 38,0 / 39,0 / 39,8 | 40,0 |
| G3 Sommer, Stau | h 2, 55 °C | 64,3 | 39,1 / 40,5 / 41,5 | 41,8 |
| G6 Sommer | wie G3 | 64,2 | 38,0 / 39,0 / 39,7 | 40,0 |
| G6 Sommer, Stau | wie G3 | 64,3 | 39,1 / 40,5 / 41,5 | 41,8 |
| Vergleich bisher (10 Wp, 240 × 200, 3 × 18650), Stau | | 64,2 | 39,5 / 40,4 / 40,8 | 41,4 |
| G3 Winter trüb (−5 °C) | ohne Heizung | −2,7 | −5,0 | −4,4 |
| G3 Winter trüb, 1 W Heizung | | −2,7 | 1,2 / 3,8 / 5,1 | −1,3 |
| G6 Winter trüb (−5 °C) | ohne Heizung | −2,7 | −5,0 | −4,4 |
| G6 Winter trüb, 2 W Heizung | | −2,7 | 2,0 / 5,8 / 7,6 | −0,1 |

Bewertung:
- Sommer: Das große Modul und die große Wanne ändern die Akkutemperatur nicht (39–41,5 °C, Ladegrenze 45 °C).
  Die Hinterlüftung entkoppelt die Wanne vom Modul; die Zellen liegen am Wannenboden.
- Winter: Heizleistung je Zelle etwa gleich: 3 Zellen 1 W (+8,8 K), 6 Zellen 2 W (+10,7 K). Die Annahme in
  `sim/puffer.py` (1,9 W für +7 K bei 63 Wh) liegt auf der sicheren Seite.
- Die Platine liegt jetzt nicht mehr über dem Akku und bekommt keine Heizwärme ab; für die Elektronik ist das unkritisch.
