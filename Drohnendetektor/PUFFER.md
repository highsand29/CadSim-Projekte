# Größeres Solarmodul und größerer Akku (Winter, Wald)

Stand 2026-12-21. Rechnung: `sim/puffer.py` → `ergebnisse/puffer.md` (stündliche Bilanz mit PVGIS-Daten 2015–2020,
Hamburg und München, Plattenneigung 45° Süd, Lichtanteile unter dem Kronendach aus `WALD.md`, Heizen vor dem Laden
unter +2 °C aus dem Solarstrom, Akku nutzbar 80 %). Schnee auf dem Modul und Verschmutzung sind nicht enthalten.
Kosten sind Schätzungen ohne Angebote.

## Ergebnis

Ausfallstunden in 6 Jahren / tiefster Ladestand, Verbrauch 23 mW (Auslegungswert; Wache mit Funkkopf 12–15 mW):

| Konfiguration | Freiland | Laubwald | Nadelwald (6–8 % Licht) | Fichte dicht (3 %) | Fichte, 1,5 % Licht (Reserve) |
|---|---|---|---|---|---|
| Basis: 10 Wp, 3 × 18650 (14 Wh) | 0 h / 83–90 % | 0 h / 71–72 % | **233–954 h** | **2700–7700 h** | ausgefallen |
| Platte voll 32 Wp, 14 Wh | 0 h | 0 h | 0 h / 37–67 % | 0–38 h | ausgefallen |
| 10 Wp, 4 × 32700 (77 Wh) | 0 h | 0 h | 0 h / 61–71 % | 0 h / 18–44 % | ausgefallen |
| Platte voll 32 Wp, 2 × 32700 (38 Wh) | 0 h | 0 h | 0 h / 67–85 % | 0 h / 57–69 % | 0–17 h |
| **Platte voll 32 Wp, 4 × 32700 (77 Wh)** | 0 h / 98 % | 0 h / 95–96 % | 0 h / 80–91 % | 0 h / 78–83 % | **0 h / 49–62 %** |
| Süd + Nord 2 × 32 Wp, 77 Wh | 0 h | 0 h | 0 h / 82–92 % | 0 h / 79–88 % | 0 h / 62–71 % |

(Bereich = Hamburg … München. In München ist es kälter; Heizen kostet dort mehr.)

- **Das Modul bringt mehr als der Akku.** Im Wald fehlt Licht über Monate, nicht über Tage. Ein größerer Akku allein
  überbrückt das nur, solange der Lichtanteil nicht zu klein ist.
- **Platte voll belegen** (ca. 32 Wp statt 10 Wp auf derselben Platte): Das Modul hat dann die dreifache Leistung bei gleicher
  Windlast, weil die Platte gleich groß bleibt.
- **Größerer Akku:** LiFePO4-Rundzellen 32700 (ca. 6 Ah, 19 Wh je Zelle). Mit 4 Zellen (77 Wh) reicht der Akku
  ohne jede Sonne etwa 110 Tage bei 23 mW (170 Tage bei 15 mW). Unter 100 Wh je Akku gelten die einfacheren Transportregeln.
- **Zweites Modul auf der Nordseite lohnt nicht:** Es bringt nur wenige Prozent, verdoppelt aber Windlast und
  Modulkosten und schließt das Dreieck.

## Was sich konstruktiv ändert

| Teil | Änderung | Folge |
|---|---|---|
| Solarmodul | Glas-Glas, über die ganze Platte (ca. 470 × 440 mm), ca. 32 Wp | +0,9–1,3 kg; die GNSS-Antenne wandert vom freien Plattenstreifen in die Firstkappe |
| Akku | 2 oder 4 × LiFePO4 32700 statt 3 × 18650 | Zellen Ø 32 mm passen nicht unter die Platine: Die Wanne wird in der Plattenebene größer (z. B. 340 × 220 statt 240 × 200 mm), die Höhe bleibt 45 mm. **Stapelbarkeit bleibt erhalten.** |
| Heizung | Heizfolie für das größere Paket, 2–3 W, nur aus Solarüberschuss | im Modell enthalten |
| Lader | MPPT-Lader für 3–5 A | statt ca. 1,5 A |
| Thermik | größeres Modul, größere Wanne | Sommerrechnung wiederholen (Akku-Grenze 45 °C) |

## Kosten (Material, Schätzung bei 5000 Stück)

| Posten | bisher | neu | Mehrkosten |
|---|---|---|---|
| Solarmodul | 10 Wp, 5–8 € | 32 Wp Glas-Glas, Sondermaß, 15–25 € | +10–17 € |
| Akku | 3 × 18650, ca. 6 € | 2 × 32700: 7–10 € / 4 × 32700: 14–20 € | +1–4 € / +8–14 € |
| Wanne, Halter, Heizfolie | | größer | +1–3 € |
| Lader | | höherer Strom | +2–4 € |
| **Summe** | | 2 Zellen / 4 Zellen | **+14–28 € / +21–38 €** |

Bei 350 € Verkaufspreis und gleicher Kalkulation wie in `KOSTEN.md` (Herstellkosten etwa 35–42 % des Preises) wären
120–150 € Herstellkosten möglich statt 70–85 €. Die größere Energieversorgung passt also gut hinein; zusätzlich ist Platz
für GNSS (+5–12 €) und den Funkkopf.

**Aber:** Für ein flächendeckendes Netz zählen die Kosten je km². Bei gleicher Knotendichte steigen sie mit dem Preis
um 75 %. Deshalb würde ich zwei Varianten auf derselben Mechanik anbieten:

| Variante | Modul | Akku | Einsatz | Preis (Vorschlag) |
|---|---|---|---|---|
| **Standard** | 32 Wp (Platte voll) | 2 × 32700 (38 Wh) | Freiland, Waldrand, Laub- und lichter Nadelwald | ca. 250 € |
| **Wald/Nord** | 32 Wp | 4 × 32700 (77 Wh), GNSS | dichter Nadelwald, Nordhänge, Gebirge, Skandinavien | ca. 350 € |

Gleiche Wanne, gleiches Modul, gleiche Platine: Die Varianten unterscheiden sich nur in der Zahl der Zellen und in der Bestückung
mit GNSS. Die volle Platte lohnt sich auch im Freiland: Sie gleicht Verschattung durch Gras, Schnee auf dem unteren
Modulrand, Verschmutzung und eine Aufstellung nach Osten oder Westen aus.

## Offene Punkte

- Schnee auf dem Modul und Verschmutzung (Pollen, Harz) sind in der Rechnung nicht enthalten. Im Wald mit 30–50 %
  Abschlag rechnen; die Wald-Variante hat bei 1,5 % Licht noch 49–62 % Ladestand als Reserve.
- Lichtanteile unter dem Kronendach am Standort messen (z. B. Luxmeter-Logger über einen Winter).
- Sommer-Thermik mit großem Modul und großer Wanne neu rechnen; CAD anpassen.
- Angebote für ein Sonder-Glas-Glas-Modul und für 32700-Zellen einholen.
