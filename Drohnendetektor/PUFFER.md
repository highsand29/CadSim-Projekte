# Größeres Solarmodul und größerer Akku (Winter, Wald)

Stand 2026-12-21. Rechnung: `sim/puffer.py` → `ergebnisse/puffer.md` (stündliche Bilanz mit PVGIS-Daten 2015–2020,
Hamburg und München, Plattenneigung 45° Süd, Lichtanteile unter dem Kronendach aus `WALD.md`, Heizen vor dem Laden
unter +2 °C aus dem Solarstrom, Akku nutzbar 80 %). Schnee auf dem Modul und Verschmutzung sind nicht enthalten.
Kosten sind Schätzungen ohne Angebote.

Änderung gegenüber dem ersten Stand dieses Dokuments: LiFePO4-Zellen **26650** statt 32700. Die 32700-Zellen (Ø 32 mm)
passen nicht in die 45 mm hohe Wanne unter die Deckeldämmung; 26650 (Ø 26 mm, ca. 3,3 Ah, 10,6 Wh je Zelle) liegen
neben der Platine. Standard 3 Zellen (32 Wh), Wald-Variante 6 Zellen (63 Wh).

## Ergebnis

Ausfallstunden in 6 Jahren / tiefster Ladestand, Verbrauch 23 mW (Auslegungswert; Wache mit Funkkopf 12–15 mW),
Bereich = Hamburg … München:

| Konfiguration | Freiland | Laubwald | Nadelwald (6–8 % Licht) | Fichte dicht (3 %) | 1,5 % Licht (Reserve) |
|---|---|---|---|---|---|
| Basis (bisher): 10 Wp, 3 × 18650 (14 Wh) | 0 h / 83–90 % | 0 h / 71–72 % | **233–954 h** | **2700–7700 h** | ausgefallen |
| Platte voll 32 Wp, 14 Wh | 0 h | 0 h | 0 h / 37–67 % | 0–38 h | ausgefallen |
| 10 Wp, 6 × 26650 (63 Wh) | 0 h | 0 h | 0 h / 53–65 % | 0–8 h | ausgefallen |
| **Standard: 32 Wp, 3 × 26650 (32 Wh)** | 0 h / 96 % | 0 h / 92–96 % | 0 h / 64–84 % | 0 h / 48–64 % | 0–323 h |
| **Wald: 32 Wp, 6 × 26650 (63 Wh)** | 0 h / 98 % | 0 h / 95–96 % | 0 h / 76–89 % | 0 h / 74–79 % | **0 h / 38–54 %** |
| Süd + Nord 2 × 32 Wp, 63 Wh | 0 h | 0 h | 0 h / 79–91 % | 0 h / 75–85 % | 0 h / 54–65 % |

- **Das Modul bringt mehr als der Akku.** Im Wald fehlt Licht über Monate, nicht über Tage. Ein größerer Akku allein
  überbrückt das nur, solange der Lichtanteil nicht zu klein ist.
- **Platte voll belegen** (ca. 32 Wp statt 10 Wp auf derselben Platte): dreifache Leistung bei gleicher Windlast.
- **Standard** (3 Zellen) reicht bis in den dichten Fichtenwald. Erst in der Reserve-Annahme (1,5 % Licht) fällt er in
  Hamburg zeitweise aus. Die **Wald-Variante** (6 Zellen) hält auch dort durch. Ohne Sonne überbrückt sie etwa 90 Tage
  bei 23 mW (ca. 140 Tage bei 15 mW). Unter 100 Wh je Akku gelten die einfacheren Transportregeln.
- **Zweites Modul auf der Nordseite lohnt nicht:** wenige Prozent mehr, aber doppelte Windlast und Modulkosten.

## Thermik mit großem Modul und großer Wanne

FEM, `fem/thermik/rechnen_gross.sh` → `ergebnisse/thermik_gross.md`, Bild `ergebnisse/thermik_rahmen.png`;
9 Läufe, alle gültig; Netzstudie ±0,02 K.

| Fall | Akku (Mittel, min … max) |
|---|---|
| Sommer, 35 °C, 1000 W/m² | 39,0 °C (38,0 … 39,8), 3 und 6 Zellen gleich |
| Sommer, Lüftung gestaut | 40,5 °C (39,1 … 41,5); bisheriger Entwurf 40,4 °C |
| Winter −5 °C trüb, ohne Heizung | −5,0 °C |
| Winter, 3 Zellen, 1 W Heizung | 3,8 °C (1,2 … 5,1) |
| Winter, 6 Zellen, 2 W Heizung | 5,8 °C (2,0 … 7,6) |

Das große Modul (64 °C) macht den Akku nicht wärmer: Die Hinterlüftung entkoppelt die Wanne. Die Ladegrenze von 45 °C
hält mit 3,5 K Abstand. Die Heizleistung je Zelle bleibt gleich (etwa 0,33 W je Zelle für +9 bis +11 K).

## Was sich konstruktiv ändert (im CAD umgesetzt)

| Teil | Änderung | Folge |
|---|---|---|
| Solarmodul | Glas-Glas, über die ganze Platte (470 × 440 mm), ca. 32 Wp | +0,9–1,3 kg; die GNSS-Antenne sitzt jetzt in der Firstkappe |
| Akku | 3 oder 6 × LiFePO4 26650, liegend neben der Platine auf 5 mm Schaum mit Heizfolie | gleiche Wanne für beide Varianten |
| Wanne | 340 × 220 × 45 mm statt 240 × 200 × 45 mm, Platine 220 × 90 mm | **Stapelbarkeit bleibt erhalten** (Kollisionsprüfung zugeklappt: 0 Überschneidungen, Paket 112 mm) |
| Heizung | Heizfolie 1–2 W, nur aus Solarüberschuss | im Modell enthalten |
| Lader | MPPT-Lader für 3 A | statt ca. 1,5 A |

Windlast neu gerechnet mit 3,6 kg Plattenmasse: Abheben bei Nordwind 34 N je Anker, Spannungen unverändert gering
(`ergebnisse/windlast_rahmen.md`). Schlagregen unverändert (`ergebnisse/schlagregen_rahmen.md`).

## Gibt es ein passendes Standardmodul?

Ein rahmenloses Standardmodul mit genau 470 × 440 mm habe ich nicht gefunden. Nahe Größen gibt es als gerahmte
12-V-Module (Rahmen 25–35 mm dick):

| Modul | Maße | Leistung | Quelle |
|---|---|---|---|
| Enjoy Solar 30 W mono | 465 × 400 × 25 mm | 30 Wp | [digitec](https://www.digitec.ch/en/s1/product/enjoy-solar-solarmodul-30-w-180-kg-solar-panels-67965249) |
| Seeit 30 W | 510 × 455 × 25 mm | 30 Wp | [RS](https://at.rs-online.com/web/p/solarpanels/2864039) |
| Phaesun Sun Peak SPR 40 | 510 × 415 × 35 mm | 40 Wp | [Conrad](https://www.conrad.de/de/p/phaesun-sun-peak-spr-40-monokristallines-solarmodul-40-wp-12-v-2369273.html) |
| Offgridtec 50 W | 520 × 550 × 25 mm | 50 Wp | [Datenblatt](https://www.offgridtec.com/media/product_attachements/Datenblatt_3-01-001260_EN.pdf) |
| Renogy RKIT50DST | 581 × 509 × 30 mm | 50 Wp | [Datenblatt](https://de.renogy.com/cdn/shop/files/spec-RKIT50DST-DE.pdf) |

- **Funktionsmuster:** Ein gerahmtes 30-W-Modul um 465 × 400 mm passt auf die Platte. Der Alurahmen steht aber über die
  Rohrhülle hinaus, das Gitter entfällt dann, und der Knoten ist zugeklappt etwa 2 cm dicker. Für Energie- und Feldtests reicht das.
- **Serie:** rahmenloses Glas-Glas-Laminat im Sondermaß 470 × 440 mm. Laminatoren für Kleinmodule fertigen Sondermaße
  üblicherweise ab einigen Hundert bis Tausend Stück; Preis und Mindestmenge per Angebot klären.

## Kosten (Material, Schätzung bei 5000 Stück)

| Posten | bisher | neu | Mehrkosten |
|---|---|---|---|
| Solarmodul | 10 Wp, 5–8 € | 32 Wp Glas-Glas, Sondermaß, 15–25 € | +10–17 € |
| Akku | 3 × 18650, ca. 6 € | 3 × 26650: 7–10 € / 6 × 26650: 14–19 € | +1–4 € / +8–13 € |
| Wanne, Halter, Heizfolie | | größer | +1–3 € |
| Lader | | höherer Strom | +2–4 € |
| **Summe** | | 3 Zellen / 6 Zellen | **+14–28 € / +21–37 €** |

Herstellkosten des Standardknotens damit ca. 100–115 € (mit Reserve, PSoC-Edge-Elektronik und Rahmen), Wald-Variante mit
GNSS ca. 15–20 € mehr. Das passt zu ca. 250 € bzw. 350 € Verkaufspreis.

| Variante | Modul | Akku | Einsatz | Preis (Vorschlag) |
|---|---|---|---|---|
| **Standard** | 32 Wp (Platte voll) | 3 × 26650 (32 Wh) | Freiland, Waldrand, Laub- und Nadelwald | ca. 250 € |
| **Wald/Nord** | 32 Wp | 6 × 26650 (63 Wh), GNSS | dichter Nadelwald, Nordhänge, Gebirge, Skandinavien | ca. 350 € |

Gleiche Wanne, gleiches Modul, gleiche Platine: Die Varianten unterscheiden sich nur in der Zahl der Zellen und in der
Bestückung mit GNSS. Für ein flächendeckendes Netz zählen die Kosten je km²; deshalb bleibt Standard der Regelfall.

## Offene Punkte

- Schnee auf dem Modul und Verschmutzung (Pollen, Harz) sind in der Rechnung nicht enthalten. Im Wald mit 30–50 %
  Abschlag rechnen; die Wald-Variante hat bei 1,5 % Licht noch 38–54 % Ladestand als Reserve.
- Lichtanteile unter dem Kronendach am Standort messen (z. B. Luxmeter-Logger über einen Winter).
- Angebote für ein Glas-Glas-Laminat 470 × 440 mm und für LiFePO4-26650-Zellen einholen.
