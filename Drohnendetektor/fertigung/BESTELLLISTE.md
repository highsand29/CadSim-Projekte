# Bestellliste Funktionsmuster (Stufe 1, BAUEN.md), Stand 20.12.2026

Ein Funktionsmuster ohne eigene Platine: Evaluierungskits statt Hauptplatine, Mikrofone auf Flex-Platinen in den
gedruckten Rohreinsätzen, Rahmen aus Aluminiumrohr, Druckteilen und einer zugeschnittenen Platte.
Preise sind grobe Nettopreise aus Distributorlisten bzw. Schätzungen (gekennzeichnet); Verfügbarkeit und
Teilenummer vor der Bestellung prüfen. Maschinenlesbar: `bestellliste.csv`.

## A. Elektronik

| Pos. | Anzahl | Teil | Bestellnummer (Hersteller) | Bezug | Preis ca. | Bemerkung |
|---|---|---|---|---|---|---|
| A1 | 1 | PSoC-Edge-E84-Evaluierungskit | KITPSE84EVALTOBO1 (Infineon, KIT_PSE84_EVAL) | DigiKey, Farnell, RS | 240–320 € | E84 ist die größere Schwester des geplanten E83; gleiche Kerne und PDM-Schnittstelle. Debugger (KitProg3) auf dem Kit |
| A2 | 2 | Flex-Kit Mikrofon IM72D128VV01 (je 5 Flex-Platinen + 1 Adapter) | KITIM72D128VV01FLEXTOBO1 (Infineon) | Farnell, RS, DigiKey | ca. 50–80 € je Kit (Schätzung) | 6 Mikrofone + Reserve. Flex 25 × 4,5 mm passt gefaltet in die Tasche des Rohreinsatzes. **Lieferzeit prüfen** (bei einzelnen Händlern bis 48 Wochen); Alternative: Variante KITIM72D128V01FLEXTOBO1 oder eigene Kapselplatine |
| A3 | 6 | ZIF-Buchse 6-pol., 0,5 mm (für Flex) | Molex 0527450697 | DigiKey, Mouser | ca. 1 € | nur falls nicht direkt gelötet; auf Lochraster am Kit |
| A4 | 1 | LoRa-Modul SX1262, 868 MHz, 22 dBm | Ebyte E22-900M22S (LCSC C411293) | LCSC, Ebyte-Shop | ca. 6–10 € | SPI; braucht Adapterplatine 1,27→2,54 mm und Antenne. Alternative: Semtech SX1261DVK1BAS (EU-Kit, 15 dBm) |
| A5 | 1 | LoRa-Antenne 868 MHz, λ/4, SMA, + Pigtail u.FL–SMA | z. B. Taoglas, Linx (Typ nach Verfügbarkeit) | Distributor | 10–20 € | für den Funktest auf dem Scharnier |
| A6 | 1 | ESP32-C3-Entwicklungsboard | ESP32-C3-DevKitM-1 (Espressif) | DigiKey, Mouser | ca. 10 € | Remote-ID-Empfang (WLAN-Beacon, BLE) |
| A7 | 1 | Lage-Sensor LSM303AGR (Beschleunigung + Magnetometer) | Adafruit 4413 oder ST STEVAL-MKI172V1 (Nummern prüfen) | Distributor | 10–20 € | I²C; Neigung und Nordrichtung |
| A8 | 1 | H-Brücke für den Prüflautsprecher | DRV8837EVM (TI) | DigiKey, TI | ca. 20–40 € | dazu 2 × 22 Ω (Abschnitt 7.2 ELEKTRONIK.md) |
| A9 | 1 | Piezo-Schallgeber für den Prüfton | Murata 7BB-27-4L0 (27 mm, ca. 4,6 kHz) | DigiKey, Mouser | ca. 1–2 € | im Muster größer als der geplante 12-mm-Typ (der wird nach dem Muster festgelegt) |
| A10 | 1 | Solar-Laderegler mit MPPT (Evaluierungsmodul) | BQ24650EVM-639 (TI) | TI, DigiKey | ca. 50–100 € | ab Werk für einen anderen Akku eingestellt: Spannungsteiler auf 3,6 V (1S LiFePO4) und Ladestrom umbauen |
| A11 | 3 (+1) | LiFePO4-Zelle 18650, 3,2 V, 1500 mAh | Power-Sonic PSL-FP-IFR18650EC | nkon.nl u. a. | ca. 1–3 € | parallel geschaltet, 14 Wh |
| A12 | 1 | Akkuhalter 3 × 18650 parallel + Schutzschaltung 1S LiFePO4 | Typ nach Verfügbarkeit | Distributor | 10–20 € | Schutz gegen Unter-/Überspannung und Überstrom, Sicherung |
| A13 | 1 | Solarmodul 10 Wp, mono, ca. 340 × 250 mm | Standardmodul 12 V (z. B. Offgridtec, Typ nach Maß) | Fachhandel | 25–40 € | Maß auf die Platte abstimmen (Modulfläche 340 × 250 im CAD) |
| A14 | 1 | Heizfolie 3,3–5 V, 1–2 W, ca. 55 × 66 mm + NTC 10 k (3) | Typ nach Verfügbarkeit | Distributor | 10–15 € | Frost-Laden; im Sommer-Feldtest entbehrlich |
| A15 | 10 m | Mikrofonkabel 4 Adern geschirmt, 0,14 mm² | LAPP UNITRONIC LiYCY 4 × 0,14 (Artikelnummer im LAPP-Katalog prüfen; besser paarig verseilt 2 × 2 × 0,14) | Bürklin, Conrad | 15–25 € | Adernpaare CLK+GND und DATA+VDD |
| A16 | 1 | Kleinteile: Lochrasterplatine, Litze, Schrumpfschlauch, Stiftleisten, 22-Ω- und 33-Ω-Widerstände, Kondensatoren 1 µF/100 nF | – | – | 20–30 € | |

Optional für Labor und Feldtest:

| Pos. | Anzahl | Teil | Bestellnummer | Preis ca. | Zweck |
|---|---|---|---|---|---|
| O1 | 1 | LoRaWAN-Gateway 868 MHz für innen | z. B. The Things Indoor Gateway, RAK7268 | 80–200 € | eigener Server-Test mit 2–3 Knoten |
| O2 | 1 | Messmikrofon USB, kalibriert | z. B. miniDSP UMIK-1 | ca. 100 € | Referenz für Prüfstand und Piezo-Kalibrierung |
| O3 | 1 | SDR-Empfänger 1 MHz–6 GHz | z. B. HackRF One | ca. 300 € | Aufzeichnung der Drohnenfunksignale (FUNKPEILUNG.md) |
| O4 | 1 | Lineares Labornetzteil, Multimeter, Oszilloskop ≥ 100 MHz | vorhanden? | – | PDM-Signale an J4–J6 messen |

## B. Mechanik (Zeichnungen: `massblaetter.pdf`, Teile: `teile_fertigung.csv`)

| Pos. | Anzahl | Teil | Ausführung | Bezug | Preis ca. |
|---|---|---|---|---|---|
| B1 | 2 m | Alu-Rundrohr 20 × 1,5 | EN AW-6060 T66; Zuschnitt 2 × 490 mm (Bügel) + 1 × 570 mm (Traverse) | Metallhandel, Online-Zuschnitt | 10–20 € |
| B2 | 1 | Edelstahl-Rundstab D8 h9, 1.4305 | Zuschnitt 620 mm, Enden M4 × 12 | Metallhandel | 5–10 € |
| B3 | 1 | Platte 500 × 500 × 6 | Alu-Verbundplatte 6 mm oder PP; Bohrungen nach `platte.dxf` | Plattenzuschnitt (z. B. Online-Laserzuschnitt) | 20–40 € |
| B4 | 1 | Nordschild 480 × 165 × 3 (optional) | PP-Hohlkammerplatte, `nordschild.dxf` | Zuschnitt | 5–10 € |
| B5 | 33 Teile | Druckteile nach `stl/` | ASA (eigener Drucker, Bauraum ≥ 245 × 205 mm für die Wanne) oder PA12 MJF (Druckdienst, z. B. JLC3DP, Protolabs, Craftcloud) | Druckdienst | 150–350 € (MJF, Schätzung) |
| B6 | 6 + Muster | Sinterstopfen D10, PE schwarz, ca. 150 µm | Muster bei Porex bzw. Porvair (Vyon) anfragen; für das Muster: Scheiben D10 aus Sinter-PE-Platte stanzen | Hersteller | Muster meist kostenlos |
| B7 | 6 | ePTFE-Akustikmembran D7, IP67 | Muster z. B. GORE Acoustic Vents, Donaldson Tetratex | Hersteller | Muster |
| B8 | je 15 | O-Ringe NBR/EPDM ca. 17 × 1,5 (Firstkappe), ca. 14,5 × 1,5 (Stutzen, Bügel), ca. 9 × 1 (Stopfen) | Nutmaß im Muster an Normmaß anpassen | O-Ring-Sortiment | 15–25 € |
| B9 | 1 | Verguss 2K-Polyurethan (elektronikgeeignet), 2K-Epoxid-Klebstoff | z. B. Electrolube, UHU Endfest | Fachhandel | 20–30 € |
| B10 | 1 | Schrauben/Einsätze: M4 × 20/30 (12), M3 × 8 (8), Gewindeeinsätze M3 (4), Stifte D4 × 30 (2), Scheiben | Edelstahl A2 | Baumarkt, Online | 10–15 € |
| B11 | 4 | Erdanker D6, ca. 300 mm | Zeltheringe aus Stahl oder Erdnägel | Baumarkt | 5–10 € |
| B12 | 2 | Spreizband: Gurtband 15 mm, 2 × ca. 450 mm, mit Klemmschnalle | Anlenkpunkte 361 mm auseinander | Outdoor-Bedarf | 5–10 € |
| B13 | 1 | Druckausgleichselement M12, IP68 | z. B. GORE PolyVent, Typ nach Verfügbarkeit | Distributor | 5–10 € |
| B14 | 1 | Dichtschnur EPDM/Moosgummi 2 mm (Wannendeckel) | selbstklebend | Baumarkt | 5 € |

## C. Summe (grob)

| Block | ca. |
|---|---|
| Elektronik A1–A16 | 500–800 € |
| Mechanik B1–B14 | 300–600 € (mit MJF-Druck); mit eigenem Drucker ca. 150–250 € |
| Optional O1–O3 | 200–600 € |
| **Funktionsmuster gesamt** | **ca. 0,8–1,4 k€** ohne Messgeräte und ohne Arbeitszeit |

## D. Hinweise

- **Firmware** fehlt noch und ist der größte Aufwand (PDM-Aufnahme 6 Kanäle, Wecker, Peilung, LoRa). Die
  Evaluierungskits haben Beispielprojekte für PDM und Audio, die als Ausgangspunkt dienen.
- Die Mikrofone sitzen im Muster auf den Flex-Platinen des Kits, nicht auf der eigenen Kapselplatine. Die
  Schallöffnung muss über dem Schallkanal D1 des Rohreinsatzes liegen; Flex mit dünnem doppelseitigem Klebeband
  auf die Dichtung kleben, dann vergießen (erst nach dem ersten Akustiktest).
- Kabel M1/M2: im Muster außen entlang der Achse (Schrumpfschlauch), da die Achse voll ist.
- Druckteile aus PA12 (MJF) sind porös; für Wanne und Kapselteile mit Lack oder Tauchimprägnierung abdichten.
