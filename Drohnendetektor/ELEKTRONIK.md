# Elektronikkonzept des Rahmen-Knotens mit Funkpeilung (Version 3)

**Version 3 (23.12.2026):** auf den Rahmen-Knoten umgestellt: Solarmodul 32 Wp (12-V-Modul, Vmp ca. 18 V),
MPPT-Lader für ca. 3 A, Akku 3 oder 6 × LiFePO4 26650 (32/63 Wh, `PUFFER.md`), GNSS-Option u-blox MAX-M10S
mit Antenne in der Firstkappe (`GNSS.md`), Schaltplan Rev. C (Abschnitt 7.1). Firmware: `FIRMWARE.md`.
Die übrigen Abschnitte gelten unverändert; „Klapp-Knoten“ in älteren Textstellen ist als Rahmen-Knoten zu lesen.

Stand Version 2: 20.12.2026. Entwurf auf Basis von Datenblättern, Distributorpreisen und eigenen Überschlägen;
gemessen ist noch nichts. Gegenüber Version 1 neu: Funkkopf (Abschnitt 5), Funk-Peilstation
(Abschnitt 14), Aufteilung der Platinen, Steckverbinder, Lagenaufbau, Firmware-Zustände,
Fertigungsprüfung und Zulassung. Peilung im Knoten und Ortung am Server stammen unverändert aus
Version 1.

Rechnungen: `sim/doa_pipeline.py` (akustische Peilung), `sim/fusion.py` (Triangulation, LoRa-Funkzeit),
`sim/funkpeilung.py` (Funkbilanz, Sektorpeilung, Pilotenortung). Bilder: `sim/blockschaltbild.py`.
Hintergrund zur Funkpeilung: `FUNKPEILUNG.md`.

## Kurzfazit

| Baugruppe | Wahl | Begründung in |
|---|---|---|
| Mikrofone | 6 × Infineon IM72D128VV01, paarweise an 3 PDM-Leitungen | 3 |
| Prozessor | Infineon PSoC Edge E83 (M33 dauernd, M55 + NPU bei Verdacht); Sparvariante STM32U5 | 4 |
| Funkkopf (Option) | 7 Sektorantennen je Band; 2,4 GHz: SX1280 als Pegelempfänger (Reichweite rechnerisch 4 km); 5,8 GHz: LNA + Pegeldetektor (0,4 km, FPV-Sender stärker bis 1,7 km); eigene kleine MCU | 5 |
| LoRa | SX1262, LoRaWAN 1.0.4 Klasse A, λ/4-Stab auf der Firstkappe (mit Funkkopf: auf dem Kopf) | 6, 12 |
| Remote ID, Einrichtung | ESP32-C3-MINI-1, nur bei Alarm und Einrichtung an | 6 |
| Energie | 32 Wp, MPPT 3 A, 3 oder 6 × LiFePO4 26650 (32/63 Wh); 1V8 und 3V3 dauernd, alles andere schaltbar | 2 |
| GNSS (Option) | u-blox MAX-M10S, aktive Antenne in der Firstkappe, zeitweise an | 6, `GNSS.md` |
| Verbrauch | Grundknoten 10–14 mW, mit Funkkopf 12–16 mW (ausgelegt 23 mW) | 10 |
| Kosten Elektronik (5000 St.) | Grundknoten 40–45 €; Funkkopf 2,4 GHz +13–15 €, 2,4 + 5,8 GHz +20–24 € | 15 |
| Peilstation am Gateway-Mast | SDR mit 2 kohärenten Kanälen, je Band 8 Antennen im Kreis, Peilung 1–3°, 1,5–3 k€ | 14 |

![Blockschaltbild Knoten](ergebnisse/elektronik_block.png)

## 1. Aufteilung in Platinen

| Platine | Ort | Größe, Lagen | Inhalt |
|---|---|---|---|
| Hauptplatine | Elektronikwanne unter der Platte | ca. 90 × 70 mm, 6 Lagen | PSoC Edge, Flash, Energie, LoRa, ESP32, Sensoren, Steckverbinder |
| 6 Kapselplatinen | in den Rohrkapseln | Ø 12 mm, 2 Lagen, vergossen | Mikrofon, 1 µF, 33 Ω, Lötpads für das Kabel |
| Funkkopf-Basis (Option) | im Kopf über der Achsmitte (Rahmen-Knoten: auf der Firstkappe, Befestigung noch anzupassen) | Sechseck ca. Ø 60 mm, 4 Lagen | Umschalter, Empfangsketten, Kopf-MCU |
| 7 Antennenplatinen (Option) | 6 senkrecht im Sechseck, 1 waagrecht oben | ca. 35 × 55 mm bzw. Ø 55 mm, 2 Lagen | je ein Patch 2,4 GHz und ein Patch 5,8 GHz |
| Akkupaket | Wanne, liegend neben der Hauptplatine auf Schaum mit Heizfolie | – | 3 oder 6 × 26650 parallel, NTC an kältester und wärmster Zelle, Sicherung |

Die Hauptplatine ist für Grundknoten und Funkvariante gleich; der Funkkopf wird nur angesteckt.

## 2. Energieversorgung

### 2.1 Kette

| Stufe | Bauteil (Vorschlag) | Daten, Hinweise |
|---|---|---|
| Eingang Solar | P-MOSFET 40 V als Verpolschutz, TVS SMBJ26A, Sicherung 3 A, Eingangskondensatoren 50 V | Modul 32 Wp (12-V-Modul), Vmp ca. 18 V, Leerlauf ca. 22 V, bei −20 °C bis ca. 24 V |
| Laden | MPPT-Laderegler 1S LiFePO4, z. B. TI BQ24650 (Eingangsspannungsregelung), MPP-Sollwert 18 V, Ladestrom 3,1 A (13 mΩ), Spule 10 µH / 5 A, FETs 40 V | Bei 3,1 A nimmt der Akku höchstens ca. 11 W auf; das Modul liefert mehr nur in Sommermittagen, wenn der Akku ohnehin voll ist. Ladeschluss 3,6 V über Teiler; Ladesperre per Pin bei < +2 °C und > 45 °C an der jeweiligen Zelle. Typ am Muster mit Schwachlicht prüfen |
| Akku | 3 × LiFePO4 26650 parallel (32 Wh, Standard) oder 6 × (63 Wh, Wald/Nord) | gleiche Platine; Kapazität für die Fuel Gauge per Firmware. Schutz gegen Unter- und Überspannung sowie Überstrom (1S-Schutz-IC für LiFePO4), Sicherung im Halter |
| Ladezustand | Fuel Gauge mit Coulomb-Zähler (z. B. MAX17260, LiFePO4-Eignung prüfen) | flache Spannungskurve, Spannung allein reicht nicht |
| VBAT | 2,8–3,6 V | direkt an VBAT des PSoC Edge (zulässig 2,7–4,8 V), SX1262, Heizungs-FET |
| 1V8 (immer an) | TI TPS62840, Ruhestrom 60 nA | VDDx des PSoC, Mikrofone, Sensoren, Flash |
| 3V3 (immer an) | TI TPS63900 (Buck-Boost, 75 nA) | SX1262, VDDIO6 des PSoC, Fuel Gauge; über Lastschalter ESP32 und Funkkopf |
| Lastschalter | z. B. TI TPS22917 (je ca. 0,2 €) | ESP32-C3, Funkkopf, je Mikrofonpaar (3×), Piezo-Treiber, GNSS (Option) |
| Heizung | N-MOSFET an VBAT bzw. direkt am Solareingang | Heizfolie 1–2 W, mittags aus dem Modul (`THERMIK.md`) |

### 2.2 Schienen und Lasten

| Schiene | Spitze | Dauer (Wachbetrieb) | Lasten |
|---|---|---|---|
| 1V8 | ca. 60 mA | ca. 5 mA | 6 Mikrofone (2,1 mA), PDM-Block, IO, Flash im Tiefschlaf, LSM303AGR |
| VBAT direkt (PSoC-Kern) | ca. 40 mA (M55 + NPU) | ca. 1,1 mA | Regler im PSoC |
| 3V3 | ca. 200 mA (ESP32-Empfang + Funkkopf) | < 0,1 mA | SX1262 (TX 14 dBm ca. 45 mA), ESP32, Funkkopf (43 mA) |

## 3. Mikrofonkette

### 3.1 Mikrofon

| | IM72D128VV01 (gewählt) | IM73D122V01 (Option) |
|---|---|---|
| SNR bei 768 kHz / 1,536 / 3,072 MHz | 67 / 70 / 71,5 dB(A) | 69 / 71 / 73 dB(A) |
| Strom bei 768 kHz / 1,536 / 3,072 MHz | 0,16 / 0,35 / 0,43 mA | 0,28 / 0,69 / 0,98 mA |
| Untere Grenzfrequenz, Phase bei 75 Hz | 11 Hz, 11° | 20 Hz, 20° |
| Gruppenlaufzeit 250 Hz / 1 kHz | 60 / 6 µs | 60 / 7 µs |
| Empfindlichkeit, Übersteuerung | −36 dBFS, 128 dBSPL | −26 dBFS, 122 dBSPL |
| Gehäuse, Pins | PG-LLGA-5-3, 4 × 3 × 1,2 mm: DATA, VDD, CLOCK, LR, GND | gleich, ohne Änderung bestückbar |
| Reichweite nachts 30 dB(A) (`MIKROFON.md`) | 645 m | 656 m (+2 %) bei 6 mW Mehrverbrauch |

Betriebsarten über den PDM-Takt (Umschalten 20 ms): **Normal** 1,536 MHz (70 dB, 3,8 mW für 6 Stück),
**hohe Leistung** 3,072 MHz in ruhigen Nächten (71,5 dB, 4,6 mW), **Sparbetrieb** 768 kHz bei leerem
Akku (67 dB, 1,7 mW). Ausgabe immer 16 kHz.

### 3.2 Anschluss

- **Paare:** M1/M2 (Firstkappen), M3/M4 (Plattenstutzen), M5/M6 (Bügelrohre) teilen je Takt und Daten;
  LR-Pin fest auf GND bzw. VDD.
- **Kabel:** 4 Adern, geschirmt (VDD, GND, CLK, DATA), 0,3–0,8 m. M5/M6 laufen durch die hohle
  Scharnierachse: hochflexibles Kabel mit TPE-Mantel und Schlaufe.
- **Hauptplatine:** 33 Ω im Takt nahe am Prozessor, TVS-Array mit niedriger Kapazität an jedem
  Stecker, Lastschalter je Paar.
- **Zeitreserve:** Datenausgabe spätestens 100 ns nach der Taktflanke. SPICE (Abschnitt 7.2): bei 1,536 MHz
  über 180 ns Reserve, bei 3,072 MHz und 0,8 m nur ca. 20 ns, abhängig vom Mikrofontreiber. Am Muster messen.

## 4. Prozessor

### 4.1 Wahl

| | PSoC Edge E83 (gewählt) | PSoC Edge E81 | STM32U5 (Sparvariante) |
|---|---|---|---|
| PDM-Eingänge | 6 (CIC, FIR, Hochpass) | 6 | 6 Filter (MDF) |
| Kerne, KI | M33 (LP) + M55 Helium + Ethos-U55 + NNLite | ohne U55 | M33 160 MHz, kein Beschleuniger |
| SRAM | 1 MB (LP) + 2 MB | gleich | 786 KB |
| Programmspeicher | 512 KB RRAM + externer QSPI-Flash | gleich | 2 MB intern |
| M33 bei 50 MHz | 1,3 mA bei 3,3 V (Datenblatt) | gleich | ca. 0,8–1 mA (nicht nachgerechnet) |
| Gehäuse | BGA-220, 0,65 mm | gleich | LQFP-64 |
| Preis (Hinweise) | ca. 7 € | ca. 5,5 € | ca. 4 € |

Begründung: dauernd wacher M33 für Erkennung und Peilung, großer Kern mit NPU nur bei Verdacht
(Klassifikator wird nach dem Feldtest eher größer), 2-s-Ringpuffer aller 6 Kanäle (384 KB) für den
Rückblick, Mikrofone und Prozessor vom selben Hersteller. Dagegen: neu, lange Lieferzeiten,
6-Lagen-Platine. Die Signalverarbeitung bleibt in C mit CMSIS-DSP und lässt sich auf den STM32U5 portieren.

### 4.2 Speicher und Takt

| Bereich | Inhalt |
|---|---|
| RRAM 512 KB | sicherer Start, Schlüssel, Kalibrierdaten (Mikrofonlaufzeiten, Funkkopf-Antennenpegel) |
| SRAM LP 1 MB | Ringpuffer 384 KB, FFT- und Kreuzspektrenpuffer, M33-Programm |
| SRAM 2 MB | M55-Programm, Klassifikator (int8), Spur |
| QSPI-NOR 128 Mbit (1,8 V) | Firmware zweimal (Update mit Rückfall, je 4 MB), Ereignis-Audio (je 10 s ausgerichtet, ca. 320 KB) |
| Takt | Quarz für den Hauptoszillator nach Kit-Vorbild (z. B. 24 MHz), 32,768 kHz für Uhr und LoRaWAN |

### 4.3 Pinbelegung

| Funktion | Pins | Spannung |
|---|---|---|
| PDM M1/M2 | pdm0: CLK P14.1, DATA P14.4 | 1,8 V |
| PDM M3/M4 | pdm2: CLK P8.2, DATA P8.4 | 1,8 V |
| PDM M5/M6 | pdm4: CLK P9.2, DATA P9.3 | 1,8 V |
| PDM Reserve (Pro-Version) | pdm1 P13.2/P13.3, pdm3 P8.5/P8.6, pdm5 P9.0/P9.1 | 1,8 V |
| I²C Sensoren, Fuel Gauge | scb0: SCL P8.0, SDA P8.1 (Fuel Gauge über Pegelwandler oder 1,8-V-Typ) | 1,8 V |
| SPI SX1262 (+ BUSY, DIO1, NRESET) | Port P16/P17 (VDDIO6 = 3,3 V) | 3,3 V |
| UART ESP32 (+ EN, BOOT) | P16/P17 | 3,3 V |
| UART Funkkopf (+ EN, IRQ) | P16/P17; falls zu wenige Pins: Pegelwandler an 1,8-V-Port | 3,3 V |
| QSPI-Flash | SMIF-Pins | 1,8 V |
| Lastschalter, Heizung, Ladesperre | GPIO | 1,8 V |
| Piezo Gegentakt | 2 × TCPWM über Treiber-FETs an VBAT | 1,8 V Ansteuerung |
| Akkuspannung, 3 NTC, Solarspannung | SAR-ADC (Teiler schaltbar) | 1,8 V |

Die genaue Belegung legt der Device Configurator von ModusToolbox fest; ob die 6 PDM-Kanäle als
3 Stereo-Paare laufen, wird am Evaluierungskit geprüft.

## 5. Funkkopf (Option)

![Funkkopf](ergebnisse/funkkopf_block.png)

### 5.1 Aufbau

- **Gehäuse:** Sechseckiger Kopf aus ASA (Schlüsselweite 87 mm, Eckmaß 100 mm, 78 mm hoch; CAD `cad/funkkopf.py`) auf dem mittleren Scharnier, dicht
  verschlossen, mit Druckausgleichsmembran. Kunststoff ist für die Funkwellen durchlässig; die Wand
  sollte dünn und ohne Ruß sein (Ruß macht Kunststoff leitfähig und dämpft).
- **Antennen:** 6 senkrechte Antennenplatinen à 60° und eine waagrechte oben. Jede trägt ein Patch
  für 2,4 GHz (ca. 28 × 28 mm auf FR4) und eines für 5,8 GHz (ca. 12 × 12 mm). Jedes Patch hat einen
  Kurzschlussstift in der Mitte: Dort ist das Feld der Grundwelle null. Der Stift erdet das Patch
  und leitet so elektrostatische Ladung ab.
- **LoRa-Antenne:** Der λ/4-Stab für 868 MHz steht in der Mitte des oberen Patches; dort stört er aus
  demselben Grund wenig (Erfahrungswert, messen). Sein Koaxkabel läuft durch den Kopf zur Hauptplatine.
- **Verbindung Antennenplatinen–Basis:** Die Platinen stecken in Schlitzen der Basisplatine und sind an
  der Stoßkante verlötet; die Speisung läuft als Mikrostreifenleitung über die Lötstelle. Das ist billig,
  muss bei 5,8 GHz aber gemessen werden. Alternative: 14 kurze Koaxkabel, etwa 3–4 € mehr.

### 5.2 Empfangsketten

| | 2,4 GHz | 5,8 GHz |
|---|---|---|
| Umschalter | Skyworks SKY13418-485LF, SP8T, 0,1–6 GHz (Angaben der Distributoren widersprechen sich teils, Datenblatt prüfen), ca. 0,6–1 dB Verlust, 1,8-V-Steuerung, ca. 1,5 € | gleich |
| Eingang 8 | 50-Ω-Abschluss: misst laufend den Rauschboden | gleich |
| Filter | SAW-Bandpass 2400–2483,5 MHz (unterdrückt LTE-Bänder 7 und 40) | Bandpass 5725–5875 MHz (LTCC/keramisch) |
| Verstärker | – (im SX1280) | 2 × Infineon BGAU1A10 (5,15–5,925 GHz, NF 1,6 dB, 5 mA) |
| Empfänger / Detektor | Semtech SX1280 als schmalbandiger Pegelempfänger (ca. 1,6 MHz), RSSI je Kanal, Sprung über das Band; erkennt auch ELRS-2,4-Pakete | Analog Devices AD8317 Log-Detektor (bei 5,8 GHz −54…−4 dBm mit ±1 dB, 22 mA) |
| Empfindlichkeit (Überschlag) | Rauschen −103 dBm in 1,6 MHz, Schwelle −97 dBm; für ein 20-MHz-Drohnensignal entspricht das −86 dBm Gesamtleistung | Detektorbegrenzt: ca. −80 dBm |
| Reichweite Drohne (Freiraum, EIRP nach CE) | ca. 4 km (20 dBm), realistisch 1–3 km | ca. 0,4 km (14 dBm); FPV-Sender mit 500 mW bis ca. 1,7 km |
| Strom | ca. 8 mA (SX1280) | ca. 32 mA (2 LNA + Detektor) |

Die 5,8-GHz-Kette ist mit dem Pegeldetektor deutlich weniger empfindlich als die 2,4-GHz-Kette mit
Schmalbandempfänger. DJI-Drohnen nutzen in der EU wegen der höheren erlaubten Leistung meist 2,4 GHz.
Deshalb gibt es zwei Ausbaustufen: **Funkkopf 2,4** (nur die obere Kette) und **Funkkopf 2,4 + 5,8**.
Die Peilstation (Abschnitt 14) deckt 5,8 GHz mit voller Empfindlichkeit ab.

### 5.3 Kopf-MCU und Messablauf

- **MCU:** kleiner Cortex-M0+ mit schnellem ADC, z. B. STM32G031 (ADC 2,5 MS/s, ca. 0,8 €). Sie
  schaltet die Antennen, liest den SX1280 per SPI und tastet das Detektorsignal ab.
- **Ablauf 2,4 GHz:**
  1. Das Band in 1,6-MHz-Schritten abtasten. Je Kanal alle 8 Eingänge der Reihe nach messen: 7 Antennen
     und den Referenzabschluss, je ca. 50 µs.
  2. Je Antenne den Spitzenwert über das Messfenster (0,2 s) behalten. So spielt es keine Rolle, ob die
     Drohne gerade sendet oder pausiert, solange sie im Fenster einmal sendet.
- **Ablauf 5,8 GHz:** Die Antennen werden reihum umgeschaltet, je etwa 20 µs. Der ADC tastet den
  Detektor mit 2 MS/s ab. Daraus entstehen je Antenne Spitzen- und Mittelwert sowie das Zeitmuster
  (Burstlänge, Pausen, Tastgrad).
- **Erkennen des Verbindungstyps:** Bandbelegung über die Kanäle (OFDM-Breite, Sprungmuster), Zeitmuster
  der Bursts, ELRS-Pakete (SX1280). Die Merkmale gehen an die Hauptplatine; dort entscheidet ein
  kleiner Klassifikator, damit WLAN-Router und Bluetooth nicht als Drohne gelten.
- **Peilung:** auf der Hauptplatine durch Amplitudenvergleich der zwei stärksten Nachbarsektoren mit
  gespeichertem Antennendiagramm (je Gerätetyp gemessen) und Pegelabgleich je Gerät (Endprüfung).
  Elevation grob: Pegel oben gegenüber dem stärksten Sektor, Einteilung „von oben, Horizont, Boden“.
  Erwartete Genauigkeit 5–15° (`FUNKPEILUNG.md`, 6 Sektoren, Mehrwege 1–4 dB).

### 5.4 Schnittstelle zur Hauptplatine

Kabel 6-adrig: 3V3, GND, UART TX, UART RX (1 Mbit/s), EN, IRQ.

| Befehl / Meldung | Inhalt |
|---|---|
| `SCAN band, fenster, takt` | Wachbetrieb: alle `takt` Sekunden ein Fenster messen, dann Kopf aus |
| `DAUER band` | Dauerbetrieb bei Ereignis |
| `STOP` | aus |
| Meldung je Fenster (ca. 40 Byte) | Band; je Antenne Spitzen- und Mittelpegel (7 × 2 Byte, 0,5 dB); Rauschboden; belegte Kanäle (Bitmaske 2,4 GHz, 10 Byte); Burstmerkmale (Länge, Periode, Tastgrad); ELRS-Pakete; Zeitstempel |

### 5.5 Energie

| Betrieb | Leistung |
|---|---|
| 2,4-GHz-Kette aktiv (SX1280 + MCU) | ca. 36 mW |
| 5,8-GHz-Kette aktiv (2 LNA + AD8317 + MCU) | ca. 115 mW |
| Wachbetrieb: alle 15 s 0,3 s bei 2,4 GHz und 0,1 s bei 5,8 GHz | ca. 1,5–2 mW im Mittel |
| Ereignis: 3 min dauernd beide Bänder | ca. 25 J |

## 6. Weitere Baugruppen

| Baugruppe | Bauteil | Anschluss, Hinweise |
|---|---|---|
| LoRa | Semtech SX1262 + 32-MHz-TCXO, Anpassnetz, U.FL | SPI an 3V3-Port; 14 dBm (25 mW ERP-Grenze). TCXO wegen SF10–12 bei Kälte. Erste Serie optional als vorzertifiziertes Modul (+3–4 €) |
| Antenne LoRa | λ/4-Stab 86 mm auf der Firstkappe (Grundknoten) bzw. auf dem Funkkopf; gleichstromgeerdet über Anpassinduktivität | Koax RG178 entlang der Achse zur Wanne |
| Remote ID, Einrichtung | Espressif ESP32-C3-MINI-1 (Leiterplattenantenne) | UART + EN, Lastschalter; liest Remote ID (WLAN-Beacon, BLE 5 mit Long Range) und WLAN-Drohnen (Kennung, Pegel). Antennenbereich am Platinenrand freihalten |
| GNSS (Option) | u-blox MAX-M10S, aktive Patchantenne 25 mm in der Firstkappe, U.FL, ca. 0,6 m Kabel | UART + PPS (TCPWM-Eingang) an 3V3-Port, Reset, Lastschalter; V_BCKP an 1V8 (Uhr und Bahndaten bleiben erhalten). Zeitweise an: täglicher Positionscheck, Zeitabgleich (`GNSS.md`) |
| Lage | ST LSM303AGR (Beschleunigung + Magnetometer) | I²C; Neigung ca. 0,3°, Nord als Startwert; Abstand zu Akku und Stromschleifen > 3 cm |
| Temperatur | 3 NTC 10 k (2 an Zellen, 1 Platine) | ADC über geschalteten Teiler |
| Prüflautsprecher | Piezo 12 mm, Resonanz ca. 4 kHz | Gegentakt aus 2 TCPWM über FETs an VBAT, ca. 7 V Spitze-Spitze; prüft alle 15–60 min die Kapseln |
| Debug, Programmierung | Tag-Connect TC2050 (SWD + UART) | Endprüfung, Flashen |

## 7. Steckverbinder und Kabel

| Stecker | Gegenstelle | Pole | Typ (Vorschlag) |
|---|---|---|---|
| J1 | Solarmodul | 2 | Federklemme, verpolgeschützt |
| J2 | Akkupaket (+, −, 2 NTC, NTC-Masse) | 5 | JST XH oder vergleichbar (5. Pol: eigene NTC-Masse, da Akku-Minus hinter den Schutz-FETs liegt) |
| J3 | Heizfolie | 2 | JST PH |
| J4–J6 | Mikrofonpaare | je 2 × 4 | JST GH 1,25 mm, verriegelnd |
| J7 | Funkkopf | 6 | JST GH, verriegelnd |
| J8 | LoRa-Antenne | Koax | U.FL |
| J9 | Piezo | 2 | Lötpads |
| J10 | Debug | – | Tag-Connect-Pads |
| J11 | GNSS-Antenne (Option) | Koax | U.FL |

In der Serie können die Mikrofonkabel direkt verlötet und vergossen werden (spart ca. 1,5 €, siehe
`KOSTEN.md`); im Muster werden Stecker verwendet, damit Kapseln getauscht werden können.

### 7.1 Schaltpläne und CAD (Hauptplatine Rev. C, 23.12.2026)

| Baugruppe | Schaltplan (KiCad 9, PDF) | Bauteile | ERC |
|---|---|---|---|
| Hauptplatine | `elektronik/hauptplatine/hauptplatine.pdf` (Energie, Prozessor, Audio, Funk und Sensoren, GNSS-Option) | 173 | 0 Fehler, 0 Warnungen |
| Funkkopf | `elektronik/funkkopf/funkkopf.pdf` (Antennen und Umschalter, Empfänger, MCU und Versorgung) | 82 | 0 Fehler, 0 Warnungen |
| Kapselplatine | `elektronik/kapsel/kapsel.pdf` | 5 | 0 Fehler, 0 Warnungen |

- **Rev. C (23.12.2026), Rahmen-Knoten:** Solareingang für 32 Wp / 12-V-Modul (SMBJ26A, Verpolschutz-FET 40 V,
  Sicherung 3 A, Eingangskondensatoren 50 V, Messteiler bis 24 V), BQ24650 mit MPP-Sollwert 18 V, 13 mΩ (3,1 A),
  10 µH / 5 A und 40-V-FETs; Akkupaket 3 oder 6 × 26650 an J2 (Schutz-FETs ≥ 6 A). Neues Blatt „GNSS (Option)“:
  MAX-M10S hinter eigenem Lastschalter, UART, Reset, PPS an einen TCPWM-Eingang des PSoC, Antennenspeisung und
  U.FL J11. Bauteilnummern der Blätter 1–4 bleiben gleich. Mikrofonkabel im Rahmen bis ca. 1,5 m (zu den
  Nordkapseln über das Scharnier); die SPICE-Rechnung (7.2) deckt bis 2 m ab.
- Erzeugt aus Python-Netzlisten (`elektronik/hauptplatine.py`, `elektronik/funkkopf_schaltplan.py`,
  Generator `elektronik/kisch.py`); Änderungen dort vornehmen und neu erzeugen, nicht im KiCad-Editor.
  Je Projekt liegen KiCad-Dateien, PDF, ERC-Bericht, Netzliste und Stückliste (CSV) im Ordner.
- Darstellung Entwurf A: Netzlabels an den Pinenden statt gezeichneter Leitungen; gleiche Namen sind verbunden.
- **Entwurf B mit gezeichneten Leitungen** (gleiche Netzliste, nur andere Darstellung):
  `elektronik/hauptplatine_linien/hauptplatine.pdf` (Energie auf 2 Blätter geteilt, GNSS eigenes Blatt, 6 Blätter A3),
  `elektronik/funkkopf_linien/funkkopf.pdf`, `elektronik/kapsel_linien/kapsel.pdf`.
  - Erzeugt mit `elektronik/hauptplatine_linien.py` und `elektronik/funkkopf_linien.py` (Platzierung von
    Hand im Skript, Leitungen automatisch gesucht mit `elektronik/linien.py`).
  - Versorgungen als Versorgungssymbole, Netze zwischen den Blättern als globale Labels. Wo keine Leitung
    gefunden wird, setzt das Skript lokale Labels (Hauptplatine: ESP_IO2, GNSS_RFIN, Funkkopf: SWDIO).
  - Prüfung: ERC 0 Fehler, 0 Warnungen. Die von KiCad exportierte Netzliste wird automatisch mit der
    Soll-Netzliste verglichen: Hauptplatine 153/153, Funkkopf 87/87, Kapsel 5/5 Netze gleich.
  - Schönheitsfehler: Lange Leitungswege und einzelne überlappende Texte (Versorgungssymbole an
    Pinnamen). Für das Layout ist das ohne Bedeutung; für eine Freigabefassung im Editor nachziehen.
- **Entwurf A1 (20.12.2026):** R50/R51 (je 22 Ω) zwischen DRV8837 und Piezo, aus der SPICE-Rechnung (7.2).
- **Grenzen:** Pinnummern der ICs sind Platzhalter (Pins nach Funktion benannt), außer W25Q128JW,
  IM72D128VV01 und Steckverbindern. Werte sind Startwerte; HF-Anpassungen (SX1262, SX1280, LNA) als
  Blöcke „nach Referenzdesign“. Footprints fehlen noch. Der ERC prüft Verbindungen und Pintypen,
  nicht die Schaltungsfunktion.
- CAD Funkkopf: `cad/funkkopf.py` → `funkkopf.step`, Ansichten `cad/funkkopf_ansichten.png`. Der Kopf
  sitzt mit einem Sattel und 2 × M3 auf dem mittleren Scharnierauge, der LoRa-Stab oben auf dem Radom.

### 7.2 Schaltungssimulation (SPICE, ngspice)

Modelle und Skripte in `elektronik/spice/`, Ergebnisse in `pdm_ergebnis.md` und `piezo_ergebnis.md`. Werte,
die nicht aus dem Schaltplan stammen (Treiberstärken, Kapazitäten, Kabeldaten, Piezo-Ersatzschaltbild),
sind Annahmen und in den Skripten aufgeführt. Gemessen ist nichts.

**PDM-Leitungen** (`pdm.py`): Takt über 33 Ω und Stern auf zwei Kabel, Daten beider Mikrofone zurück; Takt-
und Datenader als gekoppelte Leitung im Schirm (5 ns/m, ca. 50 Ω). Reserve = Zeit, um die die Daten vor
Abtastzeitpunkt minus 10 ns Setup stabil anliegen; Datenausgabe 100 ns nach der Taktflanke (Grenzwert).

| Takt | Kabel | Reserve | Bemerkung |
|---|---|---|---|
| 1,536 MHz | 0,3–0,8 m | 185–201 ns | reichlich |
| 3,072 MHz | 0,3 m | 38 ns | ausreichend |
| 3,072 MHz | 0,8 m | 23 ns | knapp; mit schwachem Mikrofontreiber (200 Ω) −3 ns, also Bitfehler möglich |
| 3,072 MHz | 1,5 m | 2 ns, bei starker Ader-Kopplung Bitfehler | nicht zulässig |

- Der Takt kommt an beiden Mikrofonen ohne Doppelflanken an, auch ohne Serienwiderstand und mit
  verschieden langen Kabeln. 33 Ω sind gut, 68 Ω verzögern ihn durch eine Stufe in der Flanke um 8 ns.
- Engpass ist der Rückweg der Daten: Der Mikrofontreiber lädt das Kabel in mehreren Stufen um. Ein
  Serienwiderstand in der Datenader an der Kapsel verschlechtert das (33 Ω: 15 statt 23 ns), also keiner.
- Längere Kabel bei 1,536 MHz (Mikrofontreiber 100 / 200 Ω): 1,5 m 164 / 118 ns, 2 m 149 / 87 ns,
  3 m 118 / 27 ns, 5 m 59 ns / Bitfehler. Bis ca. 2 m ist der Normalbetrieb also unkritisch.
- Folgerung: Normalbetrieb 1,536 MHz ist sicher. Die Betriebsart 3,072 MHz (+1,5 dB SNR, +2 % Reichweite)
  nur nach Messung am Muster freigeben oder auf die kurzen Kabel (M1–M4) beschränken. Kabel mit
  Masseader zwischen CLK und DATA wählen (Kopplung klein halten). Am Muster: Augendiagramm an J4–J6
  mit dem echten Kabel und Ausgangsstrom des IM72D128 aus dem Datenblatt nachtragen.

**Prüflautsprecher** (`piezo.py`): DRV8837 an VBAT_PIEZO (1 µF), Piezo als Butterworth-Van-Dyke-Modell
(C0 10 nF, Resonanz 4 kHz, Güte 30), Zuleitung 30–100 nH. Schall = Grundwelle des Stroms in der
Bewegungsreihe; Handrechnung 3,2 mA, SPICE 3,1 mA.

| Serienwiderstand gesamt | Spitzenstrom | Nachschwingen | Störung VBAT_PIEZO | Schall |
|---|---|---|---|---|
| 0 Ω (Entwurf A) | 1,5–1,7 A | 5–8 MHz | 80–110 mVss | Bezug |
| 2 × 10 Ω | 0,45 A | keins | 50 mVss | −0,1 dB |
| **2 × 22 Ω (übernommen)** | **0,13 A** | **keins** | **17 mVss** | **−0,3 dB** |
| 2 × 47 Ω | 0,06 A | keins | 9 mVss | −0,6 dB |

- Ohne Widerstand lädt die H-Brücke C0 über die Zuleitungsinduktivität: Spitzen bis 1,7 A (Grenze des
  DRV8837 ca. 1,8 A) und ein Schwingen bei 5–8 MHz, genau während die Mikrofone den Prüfton aufnehmen.
- Die Umladeverluste C0 · (2 · VBAT)² · f ≈ 1,7–1,9 mW hängen nicht vom Widerstand ab, sie entstehen nur
  an einer anderen Stelle. Je 22 Ω in 0603 reichen (ca. 1 mW je Widerstand).

## 8. Leiterplatten, EMV und Schutz

- **Lagenaufbau Hauptplatine (6 Lagen):** L1 Bauteile/Signale, L2 Masse, L3 Signale (BGA-Ausfächerung),
  L4 Versorgung, L5 Masse, L6 Signale. BGA mit 0,65 mm Raster: Durchkontaktierungen 0,2 mm zwischen den
  Pads, Leiterbahnen 0,1 mm; keine Microvias nötig (mit dem Leiterplattenhersteller klären).
- **Funkbereiche:** SX1262 mit Anpassung an einer Ecke, 50-Ω-Leitung kurz zum U.FL; ESP32-Antenne am
  Rand ohne Kupfer darunter; Abstand beider Funkteile zu den PDM-Leitungen.
- **PDM-Leitungen:** Takt mit Serienwiderstand an der Quelle, Masse daneben; Schirm der Kabel am
  Stecker auf Masse.
- **Schutz:** TVS-Dioden an allen Leitungen, die die Wanne verlassen (Mikrofone, Solar, Funkkopf,
  Heizung); Antennen gleichstromgeerdet. Der Knoten ist nicht geerdet; ein direkter Blitzeinschlag
  ist nicht beherrschbar, eingekoppelte Spannungen schon.
- **Feuchte:** Schutzlack auf Haupt- und Kopfbasisplatine, außer an Steckern, Antennenbereichen und
  Mikrofonöffnungen.
- **Funkkopf-Basis (4 Lagen):** HF-Leitungen als geerdete Koplanarleitung auf L1, durchgehende Masse
  auf L2, MCU und Versorgung auf der Unterseite.

## 9. Firmware

### 9.1 Zustände

| Zustand | Mikrofone | M33 | M55/NPU | Funkkopf | ESP32 | LoRa |
|---|---|---|---|---|---|---|
| Spar (Akku < 15 %) | 768 kHz | Erkennung, Peilung 0,5/s | aus | aus | aus | Lebenszeichen 1/h |
| Wache (Standard) | 1,536 MHz, nachts 3,072 MHz | Erkennung + Peilung 2/s | aus | alle 15 s ein Fenster | aus | Lebenszeichen 1/15 min |
| Verdacht (akustisch oder Funk) | wie Wache | weiter | an: Klassifikator, Rückblick 2 s | dauernd | Remote ID 20 s | erste Meldung sofort |
| Ereignis | wie Wache | weiter | Spur, Zuordnung Funk ↔ Schall | dauernd | bei Bedarf | gestaffelter Meldetakt (12.3) |
| Einrichtung, Wartung | – | Selbsttest | – | Selbsttest | BLE zur App | – |
| Update | Wache | – | – | aus | aus | Klasse C im Zeitfenster |

### 9.2 Aufgaben und Takte

| Takt | Aufgabe | Kern |
|---|---|---|
| 62,5/s | FFT je Kanal, Kreuzspektren, Rauschboden | M33 |
| 2/s | Erkennungsmerkmale, SRP-PHAT-Peilung | M33 |
| 1/s (bei Verdacht) | Klassifikator, Ausrichten des Arrays (+7,8 dB) | M55 + NPU |
| je Funkfenster | Funkpeilung, Verbindungstyp | M33 |
| 15–60 min | Kapselprüfung mit Piezo, Funkkopf-Rauschboden | M33 |
| 15 min | Lebenszeichen | M33 |

Betriebssystem: FreeRTOS aus ModusToolbox, Trusted Firmware-M für Schlüssel und Start. Gemeinsamer
Kern der Signalverarbeitung in C mit CMSIS-DSP, damit er auf den STM32U5 und auf einen PC (Tests mit
aufgezeichneten Daten) portierbar bleibt.

### 9.3 Zusammenführen von Funk und Schall im Knoten

Eine Funkmeldung und eine akustische Spur gelten als dieselbe Drohne, wenn:
- die Azimute innerhalb von 3 σ der Funkpeilung liegen,
- die Funk-Elevation „von oben“ ist,
- die Verbindung vor oder mit der akustischen Erkennung begonnen hat.

Dann trägt die Funkmeldung die Nummer der akustischen Spur. Eine Funkmeldung „vom Boden“ in anderer
Richtung ist ein Kandidat für die Fernsteuerung. Eine Funkerkennung ohne akustische Spur schaltet
die Akustik in den Verdachtszustand, mit niedrigerer Schwelle in Funkrichtung.

## 10. Energiebudget

| Posten | Grundknoten Normal | Nacht (3,072 MHz) | Spar | mit Funkkopf (Wache) |
|---|---|---|---|---|
| 6 Mikrofone | 3,8 mW | 4,6 mW | 1,7 mW | wie links |
| PDM-Block | ca. 1,3 mW | ca. 3,2 mW | ca. 0,7 mW | |
| M33, 50–70 MHz | ca. 3,5 mW | 3,5 mW | 2,5 mW | |
| Sensoren, Flash, Fuel Gauge, Ruheströme | 0,3 mW | 0,3 mW | 0,3 mW | |
| LoRa-Lebenszeichen | 0,1 mW | 0,1 mW | < 0,1 mW | |
| Wandlerverluste | 0,9 mW | 1,2 mW | 0,5 mW | |
| Funkkopf Wachbetrieb | – | – | – | +1,5–2 mW |
| **Dauer** | **ca. 10 mW** | **ca. 13 mW** | **ca. 6 mW** | **ca. 12–15 mW** |

Je Ereignis (3 min): M55 3,5 J, Remote ID 6 J, LoRa 1 J, Funkkopf 25 J. Bei 10 Ereignissen am Tag
sind das im Mittel 1,3 mW (ohne Funkkopf) bzw. 4,2 mW (mit). Gesamt 10–14 mW bzw. 15–19 mW; ausgelegt
sind Modul und Akku auf 23 mW. Mit Funkkopf wird die Reserve knapp: Bei vielen Ereignissen
(z. B. Modellflugplatz in der Nähe) fasst die Firmware Funkfenster zusammen und senkt deren Takt.

## 11. Peilung und Ortung

### 11.1 Akustisch im Knoten (`sim/doa_pipeline.py`)

| SNR je Mikrofon | 6 Mik., 0,5 s | 6 Mik., 1 s | 5 µs Kalibrierrest | 4 Mik. (2 verdeckt) |
|---|---|---|---|---|
| +0 dB | 0,11° / 0,15° | 0,09° / 0,14° | 0,20° / 0,40° | 0,18° / 0,25° |
| −6 dB | 0,35° / 0,54° | 0,24° / 0,38° | 0,36° / 0,58° | 0,49° / 0,92° |
| −9 dB | 0,69° / 1,14° | 0,39° / 0,79° | 0,74° / 1,12° | 1,23° / 1,90° |
| −12 dB | 1,4° / 2,3°, 2 % Ausreißer | 0,9° / 1,4° | 1,6° / 2,4° | 2,2° / 3,1°, 12 % |
| −15 dB | 2,7° / 4,1°, 5 % | 2,3° / 2,8°, 2 % | gleich | 35 % Ausreißer |
| −18 dB | 65 % Ausreißer | 32 % | 65 % | 85 % |

(Azimut / Elevation.) Rechenlast etwa 20 Mio. Zyklen/s, 40 % des M33 bei 50 MHz.

### 11.2 Funk im Knoten

Sektorpeilung 5–15° (Azimut), Elevation nur grob. Wert: frühe Warnung (bis 1–3 km), Zuordnung,
Unterscheidung Drohne/Fernsteuerung.

### 11.3 Am Server (`sim/fusion.py`, `sim/funkpeilung.py`)

| Fall | Ergebnis |
|---|---|
| Drohne, 350-m-Raster, Nordfehler 0,5 / 1,5 / 3° | Lage im Median 3,9 / 6,1 / 9,8 m, ≥ 3 Knoten bei 38 % |
| Drohne, 250-m-Raster | 1,5 / 2,8 / 5,1 m, ≥ 3 Knoten bei 100 % |
| Kalman-Spur (350 m, 1°, alle 2 s) | Median 6 m, 90 % 11 m |
| Pilot aus Knoten-Funkpeilung (Fernsteuerung reicht 200 m) | nur bei 11 % der Positionen 2 Knoten |
| Pilot aus 2 Peilstationen (1–3°, 1–2 km) | Suchgebiet ca. 30–100 m |

Nordrichtung jedes Knotens per Einmessflug und laufender Selbstkalibrierung bestimmen; das
Magnetometer liefert nur 2–3°.

## 12. LoRa-Kommunikation

### 12.1 Netz

- LoRaWAN 1.0.4, Klasse A, eigene Gateways auf 10–30 m Masten; Netzserver ChirpStack.
- Jeder Knoten soll zwei Gateways erreichen. Knoten ohne Empfang senden über einen Nachbarn
  (LoRaWAN Relay, TS011).
- Etwa 80 Knoten je 10 km². Lebenszeichen belegen 0,5 % der Gateway-Funkzeit.

### 12.2 Nachrichten

| Port | Nachricht | Byte | Inhalt |
|---|---|---|---|
| 1 | Lebenszeichen (15 min) | 18 | Ladezustand, Solarleistung, Temperaturen, aktive Mikrofone, Kapselprüfung, Rauschpegel akustisch und Funk, Zähler Erkennungen/Fehlalarme, Firmware, Fehlerbits |
| 10 | Peilung akustisch | 14 | Zeit (1/64 s), Azimut 12 bit, Elevation 10 bit, σ, Pegel, Klasse, Konfidenz, Blattfolgeton, Spur-Nr., aktive Mikrofone, Flags |
| 11 | Bündel | 34 | 3 Peilungen |
| 12 | Remote ID | 30 | gekürzte Kennung, Position Drohne und Pilot |
| **13** | **Funkmeldung (neu)** | **12** | siehe unten |

**Funkmeldung, Port 13:**

| Byte | Inhalt |
|---|---|
| 0 | Typ (4 bit), Folgenummer (4 bit) |
| 1–3 | Zeit (1/64 s) |
| 4 | Band (2 bit), Verbindungstyp (4 bit: OcuSync-ähnlich, WLAN, FPV analog, FPV digital, ELRS, unbekannt …), Elevation (2 bit: oben, Horizont, Boden, unbestimmt) |
| 5 | Azimut 8 bit (1,4°) |
| 6 | σ Azimut (4 bit), Güte (4 bit) |
| 7 | Pegel am besten Sektor (dBm + 128) |
| 8 | Burstmuster-Kennung (Periode, Tastgrad, codiert) |
| 9 | Dauer der Aktivität (logarithmisch) |
| 10 | Funkspur-Nr. |
| 11 | zugeordnete akustische Spur-Nr. (0 = keine) |

### 12.3 Funkzeit und Meldetakt

| Nachricht | SF7 | SF9 | SF10 | SF12 |
|---|---|---|---|---|
| Peilung 14 B | 67 ms | 226 ms | 412 ms | 1,65 s |
| Funkmeldung 12 B | 62 ms | 206 ms | 412 ms | 1,48 s |
| Bündel 34 B | 92 ms | 308 ms | 575 ms | 2,30 s |
| Lebenszeichen 18 B | 72 ms | 247 ms | 453 ms | 1,81 s |

Die Grenze von 1 % Funkzeit (36 s/h) reicht mit SF9 für etwa 160 Meldungen je Stunde. Meldetakt bei
einem Ereignis:
1. sofort eine Meldung;
2. 2 min lang alle 6 s ein Bündel;
3. danach alle 20 s;
4. Funkmeldungen höchstens alle 10 s und nur bei Änderung.

### 12.4 Steuerung, Update, Sicherheit

- **Konfiguration** per Klasse-A-Downlink nach dem Lebenszeichen (spätestens 15 min).
- **Gruppenbefehle und Firmware-Update:** zeitweise Klasse C mittags, Multicast (TS005) und
  Fragmentierung (TS004). Firmware signiert; bei Fehlern startet der Knoten die alte Version.
- **Schlüssel** im Secure Enclave, sicherer Start.
- **Störsender** erkennt der Knoten am Rauschboden; er speichert Meldungen und sendet sie nach.

## 13. Server und Flotte

| Baustein | Aufgabe | Technik (Vorschlag) |
|---|---|---|
| Netzserver | LoRaWAN, Gateways, FUOTA | ChirpStack v4 |
| Dekoder | Binärformate → Datensätze | Python oder Rust |
| Fusion | Peilungen zuordnen (±1 s, Strahlen, Blattfolgeton, Funkspur), Triangulation, Kalman-/IMM-Spur, Pilotenschätzung aus Funkpeilungen und Stationen | Python/NumPy, später Rust |
| Kalibrierung | Nordfehler je Knoten aus Einmessflug, Mehrfachspuren und Stationspeilungen | Ausgleichsrechnung, nachts |
| Datenbank | Knoten, Peilungen, Spuren, Lebenszeichen, Funkbelegung | PostgreSQL + PostGIS + TimescaleDB |
| Lagebild | Karte: Knoten, Peilstrahlen, Spuren, Funksektoren, Pilotengebiet, Remote ID | Web (MapLibre), WebSocket |
| Alarmierung | Regeln je Gebiet | Push, SMS, E-Mail, Webhook |
| Flottenverwaltung | Register, Zustand, Wartungsliste, Profile, Update-Kampagnen | Web + API |

## 14. Funk-Peilstation am Gateway-Mast

![Peilstation](ergebnisse/peilstation_block.png)

| Baugruppe | Ausführung |
|---|---|
| Antennen | je Band 8 Monopole im Kreis über einer Grundplatte plus eine Referenz in der Mitte. 2,4 GHz: Radius 7 cm (Abstand 0,44 λ); 5,8 GHz: Radius 3 cm. Abstand unter λ/2, damit die Peilung eindeutig ist. Unter einer Haube aus Kunststoff |
| Umschaltmatrix | 2 × SP8T + Umschalter je Band, LNA, Kalibrier-Rauschquelle, die über einen Verteiler gleichzeitig auf alle Antennenwege eingespeist werden kann |
| Empfänger | SDR mit 2 kohärenten Empfangskanälen, 47 MHz–6 GHz, bis 56 MHz Bandbreite (bladeRF-2.0-Klasse). Kanal 1 an der Referenz, Kanal 2 an der umgeschalteten Antenne |
| Peilung | Phasen- und Pegelvergleich jeder Antenne mit der Referenz, über einen Burst; Schätzung von Azimut und Elevation durch Vergleich mit dem gemessenen Antennenmodell (korrelatives Interferometer). Erwartet 1–3° bei Sichtverbindung |
| Rechner | Mini-PC oder ARM-Rechner: Spektrum, Erkennung, Verbindungstyp, Peilung, Meldung über LTE/Ethernet (nicht über LoRa) |
| Zeit, Ort | GNSS mit PPS. Ausbaustufe: Mit GNSS-diszipliniertem Takt sind Laufzeitdifferenzen (TDOA) zwischen 3 Stationen auf 20–50 ns möglich, also etwa 6–15 m |
| Energie | 15–25 W; Netzstrom bevorzugt, sonst Solar 400–600 Wp und LiFePO4 1–2 kWh |
| Kosten | SDR 0,5–0,8 k€, Umschaltmatrix und Antennen 0,3–0,6 k€, Rechner 0,2–0,6 k€, GNSS, LTE, Gehäuse 0,4–0,8 k€: **1,5–3 k€** ohne Mast und Gateway |
| Rechtliche Ausbaustufe | Auslesen von DJI DroneID nur für Behörden mit gesetzlicher Grundlage (`FUNKPEILUNG.md`, Abschnitt 6) |

## 15. Stücklisten (Schätzung bei 5000 Stück, Station Einzelstücke)

### 15.1 Grundknoten

| Posten | € |
|---|---|
| PSoC Edge E83 | 6–7 |
| 6 × IM72D128VV01 | 7–9 |
| 6 Kapselplatinen, Kabel, Stecker | 4–5 |
| QSPI-Flash 128 Mbit | 0,8 |
| SX1262 + TCXO + Anpassung (Modul: +3–4 €) | 3,5 |
| ESP32-C3-MINI-1 | 1,8 |
| LSM303AGR, 3 NTC | 1,5 |
| MPPT-Lader (3 A), Akkuschutz, 2 Wandler, 6 Lastschalter | 6–7 |
| Fuel Gauge (optional) | 1,5 |
| Piezo und Treiber, Heizungs-FET, TVS | 1,5 |
| Quarze, Passivbauteile, Stecker | 2 |
| Hauptplatine 6 Lagen | 2,5 |
| Bestückung inkl. Röntgenprüfung | 4 |
| **Summe** | **ca. 43–49 €** (GNSS-Option +5–12 €, `GNSS.md`) |

### 15.2 Funkkopf

| Posten | 2,4 GHz | 2,4 + 5,8 GHz |
|---|---|---|
| 7 Antennenplatinen | 2 | 2,5 |
| SP8T-Umschalter | 1,5 | 3 |
| Filter | 0,3 | 0,8 |
| SX1280 + Quarz | 2,5 | 2,5 |
| 2 × BGAU1A10, AD8317 (geschätzt) | – | 6 |
| Kopf-MCU, Regler, Passivbauteile | 1,5 | 1,5 |
| Basisplatine 4 Lagen | 1,5 | 1,5 |
| Kopfgehäuse, Membran, Kabel | 2 | 2 |
| Bestückung, HF-Prüfung | 2 | 3 |
| **Summe** | **ca. 13–15 €** | **ca. 20–24 €** |

Herstellkosten Knoten: Grundknoten etwa 70–90 €, mit Funkkopf 2,4 GHz etwa 85–105 €. Wenn jeder
5. bis 10. Knoten einen Funkkopf hat, steigen die mittleren Kosten je Knoten nur um 1,5–3 €.

### 15.3 Peilstation

1,5–3 k€ (Abschnitt 14), zusätzlich Mast, Gateway (ca. 0,5–1 k€) und Anschluss.

## 16. Prüfung in der Fertigung

| Schritt | Prüfung | Gespeichert |
|---|---|---|
| 1 | Ruhestrom und Wachstrom (Grenzwerte) | – |
| 2 | Akustik: Chirp 80 Hz–6 kHz aus Lautsprecher der Vorrichtung | Laufzeit und Pegel je Mikrofon |
| 3 | Piezo gegen alle Mikrofone | Referenz für die Kapselprüfung im Feld |
| 4 | LoRa: Frequenzfehler, Sendeleistung, Empfang | – |
| 5 | Funkkopf: Prüfsender in der Vorrichtung aus 2 bekannten Richtungen und von oben | Pegelabgleich je Antenne |
| 6 | Magnetometer und Beschleunigung: Plausibilität | Startwerte |
| 7 | Schlüssel einspielen, Firmware signiert, Seriennummer | Gerätedaten |

Dauer etwa 60–90 s; die Kosten dafür sind in `KOSTEN.md` mit 2 € angesetzt und steigen mit Funkkopf um etwa 0,5–1 €.

## 17. Zulassung

- **Sender:** LoRa nach EN 300 220; ESP32 als zertifiziertes Modul (Funkteil übernommen, Gerät
  trotzdem prüfen).
- **Funkkopf:** Er sendet nicht, fällt als Empfänger aber ebenfalls unter die Funkanlagenrichtlinie
  (RED). Die anzuwendenden Normen für die Empfänger (EMV nach EN 301 489, Empfängeranforderungen)
  und den Prüfumfang mit dem Prüflabor klären.
- **EMV, Sicherheit:** EN 301 489, EN 62368-1. Für den Akku: Transport UN 38.3 (Zellen), IEC 62133-2.
- **Recht Funkpeilung:** § 5 TDDDG (siehe `FUNKPEILUNG.md`).

## 18. Offene Punkte und nächste Schritte

1. **Evaluierungskit PSoC Edge E84:** 6 PDM-Kanäle, Strom im LP-Modus, SRP-PHAT-Zyklen.
2. **Funktionsmuster Grundknoten:** 6 Kapseln mit echten Kabellängen, Signalqualität bei 3,072 MHz,
   Laderegler mit Schwachlicht.
3. **Funkkopf-Muster:** Antennendiagramme im Kopf (mit Rahmen, Modul, LoRa-Stab) auf dem Drehteller;
   Empfindlichkeit beider Ketten; Lötübergang bei 5,8 GHz.
4. **Messung echter Drohnensignale** mit SDR (2–3 DJI-Modelle, FPV): Pegel, Zeitmuster, Kanalwahl in
   der EU; danach Klassifikator für den Verbindungstyp.
5. **LoRa-Reichweite** Knoten–Gateway; Probelauf einer Peilstation an einem Gateway-Mast.
6. **Datensammlung** für den akustischen Klassifikator; Entscheidung PSoC Edge oder STM32U5 für die Serie.
7. **Juristische Prüfung** (§ 5 TDDDG, Datenschutz) und Prüflabor für RED/EMV.
8. **Stufe 0, Messaufbau ohne eigene Platine:** 6 Kapseln (IM72D128 auf Kapselplatinen) in Rahmengeometrie an einem
   USB-Interface mit PDM-Eingängen (z. B. miniDSP MCHStreamer, laut Hersteller bis 16 PDM-Kanäle über USB Audio Class 2.0;
   Kabellängen bis 1,5 m prüfen) an Raspberry Pi 5 oder Laptop. Klärt Reichweite, Peilgenauigkeit und Fehlalarme mit
   Python (einfachere Variante mit I2S-Mikrofonen, Pico und Raspberry Pi 4: `MESSAUFBAU.md`), bevor die Firmware auf dem PSoC Edge entsteht (`FIRMWARE.md`, Abschnitt 7).
9. **Vor dem Layout:** echte Pinbelegung (Ballnummern PSoC Edge), Footprints, HF-Anpassung nach Referenzdesigns,
   Laderegler mit 32-Wp-Modul am Muster prüfen (Schwachlicht, 3 A, Wärme in FETs und Spule).
10. **Firmware:** `FIRMWARE.md`. **Stückliste mit Bestellnummern:** `elektronik/STUECKLISTE.md`.

## Quellen

- Infineon IM72D128VV01: https://www.infineon.com/assets/row/public/documents/24/49/infineon-im72d128v-datasheet-cn.pdf
- Infineon IM73D122V01: https://www.infineon.com/assets/row/public/documents/30/49/infineon-im73d122-datasheet-cn.pdf
- PSoC Edge E8x Industrial (002-33162): https://www.infineon.com/assets/row/public/documents/30/49/infineon-psoc-edge-e8x-industrial-datasheet-datasheet-en.pdf
- PSoC Edge E84 Produktbrief: https://www.infineon.com/assets/row/public/documents/30/45/infineon-psoc-edge-e84-productbrief-en.pdf
- AN242253: https://www.infineon.com/assets/row/public/documents/30/42/infineon-an242253-psoc-edge-e8x-mcu-voice-audio-fw-components-guide-applicationnotes-en.pdf
- Infineon BGAU1A10: https://www.infineon.com/assets/row/public/documents/24/49/infineon-bgau1a10-ds-en.pdf
- Analog Devices AD8317: https://www.analog.com/en/products/ad8317.html
- Skyworks SKY13418-485LF: https://www.digikey.co.uk/en/products/detail/skyworks-solutions-inc/SKY13418-485LF/5214175, https://shop.richardsonrfpd.com/Products/Product/SKY13418-485LF
- Semtech SX1280: https://www.semtech.com/products/wireless-rf/lora-connect/sx1280, Datenblatt https://www.mouser.com/datasheet/2/761/DS_SX1280-1_V2.2-1511144.pdf
- Preise PSoC Edge: https://sg.element14.com/infineon/pse833gos2dbzc4/mcu-32bit-400mhz-arm-cortex-m55f/dp/4755312, https://www.avnet.com/americas/product/infineon/pse813gms2dbzc4xqla1/evolve-122168057, https://www.digikey.hk/en/products/detail/infineon-technologies/PSE846GPS2DBZC4XQSA1/27279745
- LoRa-Funkzeit: Semtech AN1200.13; LoRaWAN TS004, TS005, TS011
