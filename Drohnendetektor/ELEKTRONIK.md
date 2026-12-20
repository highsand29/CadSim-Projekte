# Elektronik des Klapp-Knotens: Mikrofone, Prozessor, Peilung, LoRa, Server

Stand 20.12.2026. Entwurf: Stückliste und Energiezahlen sind Schätzungen aus Datenblättern und
Distributorpreisen und noch nicht an Musterplatinen gemessen. Rechnungen: `sim/doa_pipeline.py`
(Peilung im Knoten), `sim/fusion.py` (Triangulation am Server, LoRa-Funkzeit), Blockschaltbild
`sim/blockschaltbild.py` → `ergebnisse/elektronik_block.png`.

## Kurzfazit

- **Mikrofone: 6 × Infineon IM72D128VV01** (71,5 dB(A) SNR bei 3,072 MHz, 70 dB bei 1,536 MHz,
  0,35–0,43 mA). Das IM73D122V01 (73 dB) sitzt im selben Gehäuse PG-LLGA-5-3 mit gleicher
  Pinbelegung und passt ohne Änderung auf die Kapselplatine. Es bringt nachts nur etwa 2 % mehr
  Reichweite, kostet aber etwa 6 mW mehr für alle sechs. Deshalb nur als Option für sehr ruhige Standorte.
- **Prozessor: Infineon PSoC Edge E83 (PSE833GMS2DBZQ3).** Er hat 6 PDM-Eingänge in Hardware,
  einen sparsamen Cortex-M33 für den Dauerbetrieb und einen Cortex-M55 mit Helium und NPU (Ethos-U55),
  der nur bei Verdacht startet. Nachteile: BGA-Gehäuse mit 0,65 mm Raster (6-Lagen-Platine),
  externer Flash nötig, etwa 5–7 € teurer als die bisherige Lösung mit STM32U5. Der STM32U5 bleibt
  die dokumentierte Sparvariante (Abschnitt 3).
- **Peilung im Knoten:** GCC-PHAT/SRP-PHAT über alle 15 Mikrofonpaare, zweimal pro Sekunde.
  Bei −9 dB SNR je Mikrofon etwa 0,7° Azimut und 1,1° Elevation, bei −15 dB beginnen Ausreißer.
  Rechenlast etwa 20 Mio. Zyklen/s: Das schafft der M33 im Dauerbetrieb.
- **Ortung am Server:** Triangulation aus den Peilungen mehrerer Knoten. Bei 350 m Knotenabstand
  sehen nur 38 % der Positionen drei Knoten. Wichtigste Fehlerquelle ist die Nordrichtung der Knoten,
  nicht die akustische Peilung. Lagefehler im Median 4–10 m je nach Nordfehler.
- **Funk: LoRaWAN Klasse A über eigene Gateways**, Netzserver ChirpStack. Eine Peilmeldung hat 14 Byte;
  die 1-%-Funkzeitgrenze erlaubt im Mittel eine Meldung alle 7–23 s. Kurze Ereignisse
  mit Meldungen alle 2–6 s gehen, weil die Grenze über eine Stunde gemittelt wird.
- **Energie im Dauerbetrieb etwa 8–12 mW**, mit Ereignissen im Mittel etwa 10–14 mW, also
  unter den 23 mW, auf die Solar und Akku ausgelegt sind (`ENERGIEBILANZ.md`).
- **Elektronik-Stückliste etwa 40–45 €** bei 5000 Stück (bisher in `KOSTEN.md` etwa 30–33 €).

![Blockschaltbild](ergebnisse/elektronik_block.png)

## 1. Mikrofone

### 1.1 Auswahl

| | IM72D128VV01 (gewählt) | IM73D122V01 (Option) |
|---|---|---|
| SNR bei 768 kHz / 1,536 / 3,072 MHz | 67 / 70 / 71,5 dB(A) | 69 / 71 / 73 dB(A) |
| Strom bei 768 kHz / 1,536 / 3,072 MHz | 0,16 / 0,35 / 0,43 mA | 0,28 / 0,69 / 0,98 mA |
| 6 Stück bei 1,8 V, 3,072 MHz | 4,6 mW | 10,6 mW |
| Untere Grenzfrequenz (−3 dB) | 11 Hz | 20 Hz |
| Phase bei 75 Hz | 11° | 20° |
| Gruppenlaufzeit 250 Hz / 1 kHz | 60 / 6 µs | 60 / 7 µs |
| Empfindlichkeit, Übersteuerung | −36 dBFS, 128 dBSPL | −26 dBFS, 122 dBSPL |
| Gehäuse, Pins | PG-LLGA-5-3, 4 × 3 × 1,2 mm: DATA, VDD, CLOCK, LR, GND | gleich |
| Schutz, Temperatur | IP57, −40…85 °C | IP57, −40…85 °C |
| Reichweite (Tabelle `MIKROFON.md`), Nacht 30 dB(A) | 645 m | 656 m (+2 %) |

Begründung: Tagsüber und bei Wind überdeckt der Umgebungslärm das Eigenrauschen beider Mikrofone.
Nachts gewinnt das IM73D122 nur 1,5 dB, und das Gesamtrauschen steigt dadurch kaum. Die 6 mW
Mehrverbrauch wären ein Viertel des Energiebudgets. Die tiefere Grenzfrequenz des IM72D128 hilft beim
Blattfolgeton (60–200 Hz).

Korrektur: In `MIKROFON.md` stand für beide Gehäusemaß 3,5 × 2,65 mm; richtig ist laut Datenblatt
4 × 3 × 1,2 mm. Ob der T5838 als Zweitquelle auf dieselbe Kapselplatine passt, muss deshalb mit
einem eigenen Footprint geprüft werden.

### 1.2 Betriebsarten

Die Mikrofone wählen ihre Betriebsart selbst nach dem PDM-Takt, den der Prozessor vorgibt; das
Umschalten dauert etwa 20 ms.

| Betrieb | PDM-Takt | SNR | 6 Mikrofone | Wann |
|---|---|---|---|---|
| Normal | 1,536 MHz | 70 dB(A) | 3,8 mW | Standard, tags und bei Wind |
| Hohe Leistung | 3,072 MHz | 71,5 dB(A) | 4,6 mW | ruhige Nächte (Pegel < 35 dB(A)) |
| Sparbetrieb | 768 kHz | 67 dB(A) | 1,7 mW | Akku unter 20 %, Notbetrieb |

Die Ausgangsabtastrate ist in allen Fällen 16 kHz (Auswerteband 0,3–5 kHz, Blattfolgeton ab 60 Hz).

### 1.3 Anschluss

- **Paare:** Je zwei Mikrofone teilen sich Takt- und Datenleitung. Das eine gibt an der steigenden, das
  andere an der fallenden Taktflanke aus (LR-Pin fest auf GND bzw. VDD). Die Paare entsprechen den Orten:
  M1/M2 (Firstkappen), M3/M4 (Plattenstutzen), M5/M6 (Bügelrohre).
- **Kapselplatine** (Ø 14 mm, 2 Lagen, in der Rohrkapsel vergossen): Mikrofon, 1 µF an VDD,
  33 Ω in Serie in der Datenleitung, Stecker oder Lötpads für das Kabel.
- **Kabel:** 4 Adern geschirmt (VDD 1,8 V, GND, CLK, DATA), 0,3–0,8 m. Die Kabel zu M5/M6 laufen durch
  die hohle Scharnierachse und werden beim Klappen verdreht. Dafür braucht es hochflexibles Kabel mit
  TPE-Mantel und eine Schlaufe im Scharnier.
- **Auf der Hauptplatine:** 33 Ω in Serie im Takt nahe am Prozessor. Ein TVS-Array mit niedriger
  Kapazität an jedem Kapselstecker. Je Paar ein Lastschalter in VDD, damit die Firmware ein defektes
  Paar abschalten kann.
- **Zeitreserve:** Das Mikrofon gibt seine Daten spätestens 100 ns nach der Taktflanke aus. Bei
  3,072 MHz dauert eine halbe Taktperiode 163 ns; Kabellaufzeit hin und zurück (etwa 10 ns bei 1 m)
  und 10 ns Setup-Zeit am Prozessor passen also hinein, aber knapp. Bei 1,536 MHz (325 ns) ist reichlich Reserve.
  Die Signalqualität an den langen Kabeln muss am Muster mit dem Oszilloskop geprüft werden.

## 2. Prozessor

### 2.1 Vergleich

| | PSoC Edge E83 (gewählt) | PSoC Edge E81 | STM32U5 (U575/U585) |
|---|---|---|---|
| PDM-Eingänge in Hardware | 6 Kanäle (PDM/PCM mit CIC, FIR, Hochpass) | 6 | 6 Filter (MDF) |
| Kerne | M33 (LP-Bereich) + M55 Helium | M33 + M55 | M33 160 MHz |
| KI-Beschleuniger | NNLite (M33) + Ethos-U55 | nur NNLite | keiner |
| SRAM | 1 MB (LP) + 2 MB | 1 MB + 2 MB | 786 KB |
| Programmspeicher | 512 KB RRAM + externer QSPI-Flash | gleich | 2 MB Flash intern |
| Strom Dauerbetrieb (M33, 50 MHz, aus SRAM) | 1,3 mA bei 3,3 V | 1,3 mA | ca. 0,8–1 mA (Herstellerangabe µA/MHz, nicht nachgerechnet) |
| PDM im Tiefschlaf | nein (nur aktiv/Schlaf) | nein | MDF nein, ADF (1 Kanal) ja |
| Gehäuse | BGA-220, 10 × 10 mm, 0,65 mm | gleich | LQFP-64 / UFQFPN-48 |
| Platine | 6 Lagen, Röntgenprüfung der Lötstellen | gleich | 4 Lagen |
| Temperaturbereich | −40…105 °C | gleich | −40…85/125 °C |
| Preis (Hinweise) | ca. 7 € (element14: 10,77 S$ ab 250 St., andere Endung) | ca. 5,5 € (Avnet 6,69 $ ab 1680 St.) | ca. 4 € |
| Sicherheit | Secure Enclave, Edge Protect | gleich | TrustZone, PSA-zertifiziert |

### 2.2 Entscheidung

PSoC Edge E83, aus drei Gründen:

1. **Eine Aufgabe teilt sich natürlich in zwei Kerne:** Der M33 im LP-Bereich hält das Array dauerhaft
   wach und peilt (etwa 40 % Last bei 50 MHz). Der M55 mit NPU startet nur, wenn eine Erkennung
   anschlägt, und rechnet dann einen größeren Klassifikator. Fehlalarme sind im Netz mit Hunderten
   Knoten das Hauptproblem. Der Klassifikator wird nach dem Feldtest eher größer als kleiner; die NPU
   gibt dafür Reserve, ohne den Dauerverbrauch zu erhöhen.
2. **Speicher für einen Rückblick:** Ein Ringpuffer mit 2 s aller 6 Kanäle (16 kHz, 16 bit) braucht
   384 KB. Damit wertet der M55 nach dem Wecken auch den Beginn des Ereignisses aus.
3. **Mikrofone und Prozessor vom selben Hersteller:** Infineon liefert für den PSoC Edge
   Audio-Software und ein Werkzeug für KI-Modelle (DEEPCRAFT). Das Evaluierungskit hat PDM-Mikrofone.

Dagegen spricht: Der Chip ist neu, die Lieferzeiten sind lang (DigiKey nennt für eine Variante
97 Wochen), und er kostet mit Platine 5–7 € mehr. **Plan B STM32U5:** Die Signalverarbeitung ist
in C mit CMSIS-DSP geschrieben und läuft auf beiden Cortex-M33. Zeigt der Feldtest, dass der
Klassifikator klein bleibt (unter etwa 100 000 Parametern), kann die Serie auf den STM32U5 wechseln.

Vor der Platine mit dem Evaluierungskit prüfen:
- ob die 6 PDM-Kanäle als 3 Stereo-Paare an je einer Takt-/Datenleitung laufen;
- den Strom im LP-Modus mit allen 6 PDM-Kanälen.

### 2.3 Pinbelegung (Vorschlag, aus dem Datenblatt)

| Funktion | Pins | Spannung |
|---|---|---|
| PDM-Paar M1/M2 | pdm0: CLK P14.1, DATA P14.4 | 1,8 V |
| PDM-Paar M3/M4 | pdm2: CLK P8.2, DATA P8.4 | 1,8 V |
| PDM-Paar M5/M6 | pdm4: CLK P9.2, DATA P9.3 | 1,8 V |
| Reserve (z. B. 7./8. Mikrofon, Pro-Version) | pdm1 P13.2/P13.3, pdm3 P8.5/P8.6, pdm5 P9.0/P9.1 | 1,8 V |
| I²C Sensoren | scb0: SCL P8.0, SDA P8.1 | 1,8 V |
| SPI SX1262, UART ESP32 | Port P16/P17 (VDDIO6 = 3,3 V) | 3,3 V |
| QSPI-Flash | SMIF-Pins | 1,8 V |
| Piezo (Gegentakt), Heizung, Lastschalter | TCPWM / GPIO | 1,8 V (Treiber-FETs) |
| Akku- und NTC-Messung | SAR-ADC | 1,8 V |

Die übrigen Pins werden im Device Configurator von ModusToolbox festgelegt.

## 3. Weitere Baugruppen

| Baugruppe | Bauteil | Aufgabe, Hinweise |
|---|---|---|
| LoRa | Semtech SX1262 + 32-MHz-TCXO, Anpassnetz | 868 MHz, 14 dBm (25 mW ERP-Grenze), LoRaWAN 1.0.4 Klasse A. TCXO, weil SF10–12 bei −30 °C sonst wegdriften. Erste Serie: vorzertifiziertes Modul (3–4 € teurer, spart Funkzulassung) |
| Antenne | λ/4-Stab (86 mm) auf dem mittleren Scharnier, Koax durch die Achse | Steht 49 cm über Boden, darüber nichts Leitendes |
| Remote ID | ESP32-C3-MINI-1 (WLAN 2,4 GHz, BLE 5 mit Long Range) | Empfängt Remote-ID-Sendungen (WLAN-Beacon, BLE) nach EN 4709-002. Nur bei Alarm und zur Einrichtung per Smartphone eingeschaltet: Empfang braucht etwa 0,3 W |
| Lage | ST LSM303AGR (Beschleunigung + Magnetometer) | Neigung auf etwa 0,3°, Nord als Startwert (2–3°), genauer über die Einmessung (Abschnitt 6.3) |
| Temperatur | 2 NTC an kältester und wärmster Zelle, 1 auf der Platine | Ladesperre unter +2 °C und über 45 °C (`THERMIK.md`) |
| Heizung | Heizfolie 1–2 W, N-MOSFET | wird mittags direkt aus dem Modul gespeist |
| Prüflautsprecher | Piezo 12 mm, Resonanz etwa 4 kHz, Gegentakt aus zwei Pins | prüft alle 15–60 min Laufzeit und Pegel jeder Kapsel (Nässe, Reif, Verdeckung) |
| Speicher | QSPI-NOR 128 Mbit, 1,8 V | Firmware zweimal (Update mit Rückfall), Kalibrierdaten, Audioausschnitte von Ereignissen |
| Takt | Quarz für den Hauptoszillator (Frequenz nach Kit-Vorbild, z. B. 24 MHz) und 32,768 kHz | PDM-Taktjitter unter 200 ps, LoRaWAN-Zeitfenster |
| Ladezustand | Fuel Gauge (z. B. MAX17260), optional | LiFePO4 hat eine flache Spannungskurve; nur über die Spannung ist der Ladestand kaum bestimmbar |
| Programmierung | Tag-Connect-Pads (SWD), UART-Testpunkte | Endprüfung und Flashen |

## 4. Energieversorgung

- **Solar:** Modul 10 Wp (Vmp etwa 6 V), Verpolschutz (P-MOSFET), TVS-Diode.
- **Laden:** MPPT-Laderegler für eine LiFePO4-Zelle (1S, 3,6 V Ladeschluss), etwa TI BQ24650
  (Eingangsspannungsregelung) oder ein günstiger Regler mit LiFePO4-Einstellung. Den genauen Typ
  am Muster mit dem echten Modul bei Schwachlicht prüfen. Der Prozessor sperrt das Laden über
  einen Pin, wenn die Zelle zu kalt oder zu warm ist.
- **Akku:** 3 × LiFePO4 18650 parallel (etwa 14 Wh). Schutzschaltung für LiFePO4 gegen Unter- und
  Überspannung sowie Überstrom, dazu eine Sicherung.
- **Schienen:**
  - **VBAT** (2,8–3,6 V): direkt an VBAT des PSoC Edge (zulässig 2,7–4,8 V).
  - **1V8, immer an:** TPS62840 (Ruhestrom 60 nA). Versorgt die VDDx-Pins des PSoC, Mikrofone, Sensoren und Flash.
  - **3V3, immer an:** TPS63900 (Buck-Boost, 75 nA). Versorgt SX1262, VDDIO6 und die Fuel Gauge.
    Über einen Lastschalter hängt hier auch der ESP32-C3; er braucht beim Empfang unter 150 mA.
- **Abschaltbar:** ESP32, jedes Mikrofonpaar, Heizung, Piezo.

## 5. Energiebudget

Annahmen: Strom des PSoC aus dem Datenblatt (LP-Modus, 3,3 V); PDM-Block nach Datenblatt (175 µA
Stereo bei 1 MHz, 600 µA bei 3 MHz) hochgerechnet; Wandler 90 %.

| Posten | Normal (1,536 MHz) | Hohe Leistung (3,072 MHz) | Sparbetrieb (768 kHz) |
|---|---|---|---|
| 6 Mikrofone | 3,8 mW | 4,6 mW | 1,7 mW |
| PDM-Block, 3 Paare | ca. 1,3 mW | ca. 3,2 mW | ca. 0,7 mW |
| CM33, 50–70 MHz, im Mittel 60 % aktiv | ca. 3,5 mW | 3,5 mW | 2,5 mW (weniger Schätzungen) |
| Sensoren, Flash, Fuel Gauge, Ruheströme | 0,3 mW | 0,3 mW | 0,3 mW |
| LoRa: Lebenszeichen alle 15 min, SF10 | 0,1 mW | 0,1 mW | 0,1 mW |
| Wandlerverluste | 0,9 mW | 1,2 mW | 0,5 mW |
| **Dauerbetrieb** | **ca. 10 mW** | **ca. 13 mW** | **ca. 6 mW** |

Ein Ereignis (3 min Drohne in Reichweite):

| Posten | Energie |
|---|---|
| M55 mit 140 MHz und NPU, 3 min | ca. 3,5 J |
| Remote-ID-Empfang 20 s | ca. 6 J |
| LoRa: 30 Meldungen SF9, 14 dBm | ca. 1 J |
| **Summe** | **ca. 10–11 J** |

10 Ereignisse pro Tag ergeben im Mittel etwa 1,3 mW. Zusammen sind es 10–14 mW. Damit bleiben
gegenüber den 23 mW, auf die Modul und Akku ausgelegt sind, etwa 40 % Reserve für Heizung, schlechte
Wandler und Fehlalarme. Die Heizung läuft aus dem Modul und ist in `THERMIK.md` gerechnet.

## 6. Signalverarbeitung und Positionsbestimmung

### 6.1 Ablauf im Knoten

| Stufe | Kern | Was | Takt |
|---|---|---|---|
| 0 | PDM-Block | 6 Kanäle PDM → PCM 16 kHz, Hochpass 40 Hz | dauernd |
| 1 | M33 | Rahmen 512 (32 ms, 50 % Überlappung), FFT je Kanal, Rauschboden je Band, Kreuzspektren der 15 Paare | 62,5 Rahmen/s |
| 1 | M33 | **Erkennung**: Kamm aus Blattfolgeton und Harmonischen (60–400 Hz), Breitbandanteil 1–5 kHz über dem Rauschboden, räumliche Kohärenz (Wind ist zwischen den Mikrofonen unkorreliert, eine Drohne nicht), Elevation (Straßenverkehr liegt bei 0–3°) | 2 Bewertungen/s |
| 1 | M33 | **Peilung**: GCC-PHAT je Paar, SRP-Gitter 2°, Feingitter 0,1° | 2/s |
| 2 | M55 + NPU | nach 3 von 4 Treffern: Ausrichten des Arrays auf die Peilrichtung (+7,8 dB), Klassifikator (int8-CNN auf Log-Mel-Spektrogramm, 1 s): Multikopter, Starrflügler, Hubschrauber/Flugzeug, Fahrzeug, Landmaschine, Vogel/Insekt, Wind/Regen | 1/s |
| 2 | ESP32-C3 | Remote ID 20 s mitlesen; Seriennummer und Position der Drohne, falls gesendet | einmal je Ereignis |
| 3 | M55 | Spur im Knoten (Kalman auf Azimut/Elevation), Blattfolgeton als Merkmal, Meldung zusammenstellen | 2/s |
| 3 | M33 | Ringpuffer 2 s roh, Ereignis-Audio (ausgerichtet, 10 s) in den Flash | je Ereignis |

### 6.2 Genauigkeit der Peilung (Simulation)

`sim/doa_pipeline.py`: Fernfeldquelle mit Blattfolgeton-Kamm (4 Rotoren, ±8 % Drehzahlstreuung) und
Breitbandrauschen 0,3–5 kHz. Dazu unabhängiges Rauschen je Mikrofon. Mikrofonorte des Klapp-Knotens,
40 Durchläufe je Punkt. Ergebnisse (RMS ohne Ausreißer > 10°):

| SNR je Mikrofon | 6 Mik., 0,5 s | 6 Mik., 1 s | 6 Mik., 0,5 s, 5 µs Kalibrierrest | 4 Mik. (M3, M5 verdeckt) |
|---|---|---|---|---|
| +0 dB | 0,11° / 0,15° | 0,09° / 0,14° | 0,20° / 0,40° | 0,18° / 0,25° |
| −6 dB | 0,35° / 0,54° | 0,24° / 0,38° | 0,36° / 0,58° | 0,49° / 0,92° |
| −9 dB | 0,69° / 1,14° | 0,39° / 0,79° | 0,74° / 1,12° | 1,23° / 1,90° |
| −12 dB | 1,4° / 2,3°, 2 % Ausreißer | 0,9° / 1,4° | 1,6° / 2,4° | 2,2° / 3,1°, 12 % |
| −15 dB | 2,7° / 4,1°, 5 % | 2,3° / 2,8°, 2 % | gleich | 35 % Ausreißer |
| −18 dB | 65 % Ausreißer | 32 % | 65 % | 85 % |

(Azimut / Elevation, Azimut als Bogenwinkel.) Das deckt sich mit der Schranke aus `GEHAEUSE.md`: Bei etwa −18 dB bricht
jede kompakte Anordnung zusammen. Ein Kalibrierrest von 5 µs je Kapsel (Nässe, Reif) begrenzt die
Genauigkeit bei gutem SNR auf etwa 0,2–0,4°. Deshalb misst der Piezo die Kapsellaufzeiten regelmäßig nach.
Rechenlast nach CMSIS-DSP-Erfahrungswerten etwa 20 Mio. Zyklen/s (40 % des M33 bei 50 MHz).

### 6.3 Ortung am Server (Simulation)

`sim/fusion.py`: Quadratraster, Drohne in 50 m Höhe, Erfassungsradius 310 m (ländlich, tags).
Peilfehler je Knoten wie in 6.2, er wächst mit dem Quadrat der Entfernung. Nordfehler je Knoten fest,
Neigungsfehler 0,3°. Schätzung: gewichtete kleinste Quadrate der Abstände zu allen Peilstrahlen.

| Knotenabstand | sichtbare Knoten | ≥ 2 | ≥ 3 | Lage Median / 90 % bei Nordfehler 0,5° | 1,5° | 3° |
|---|---|---|---|---|---|---|
| 250 m | 4,7 | 100 % | 100 % | 1,5 / 3,4 m | 2,8 / 5,7 m | 5,1 / 10,5 m |
| 350 m | 2,4 | 93 % | 38 % | 3,9 / 10 m | 6,1 / 13 m | 9,8 / 20 m |
| 450 m | 1,5 | 46 % | 0 % | 7,7 / 21 m | 10,5 / 24 m | 17 / 33 m |

Höhe: im Median 1–4 m Fehler. Spur (350 m, Nordfehler 1°, Meldungen alle 2 s, 15 m/s): Kalman-Spur im
Median 6 m, 90 % 11 m. Um 1,5 s Latenz vorausgerechnet, 7 m.

Folgerungen:
- **Nordrichtung genau einmessen.** Das Magnetometer allein liefert etwa 2–3°: Die Alu-Rohre stören
  wenig, aber Akkuströme und Edelstahlteile nahe dem Sensor tun es. Besser:
  1. **Einmessflug** nach dem Aufbau: Eine Drohne mit GNSS-Protokoll fliegt das Gebiet ab, der Server
     schätzt für jeden Knoten den Nordfehler (Erwartung unter 0,5°).
  2. **Laufende Selbstkalibrierung** aus Spuren, die mehrere Knoten sehen (auch Autos, Flugzeuge).
- **Knotenabstand:** 350 m reicht zum Erkennen und meist für zwei Peilungen. Für zuverlässige
  Dreifachpeilungen braucht es etwa 250–300 m oder die Nachtreichweite. Das erhöht die Knotenzahl
  um 35–95 %. Entscheidung je Gebiet: Wo nur gewarnt wird, 350 m; wo geortet werden muss, 250 m.
- **Zeitabgleich:** Die Peilungen tragen Zeitstempel. Bei 15 m/s reichen 100 ms Genauigkeit;
  LoRaWAN liefert die Uhrzeit per DeviceTimeReq mit Millisekunden-Auflösung, die Genauigkeit
  liegt im Bereich von Zehntel- bis Hundertstelsekunden. Ein akustischer Laufzeitvergleich zwischen
  Knoten (TDOA über Knoten) ist nicht vorgesehen: Er bräuchte Rohdaten über Funk.

## 7. Kommunikation über LoRa

### 7.1 Netzaufbau

- **LoRaWAN statt eigenem Mesh.** Standard, verschlüsselt (AES-128), mit fertigem Netzserver
  (ChirpStack, Open Source), Firmware-Update über Funk (FUOTA) und Zeitabgleich.
- **Gateways:** 8-Kanal-Außengateway auf 10–30 m Mast (Gebäude, Funkmast, Silo), Rückkanal LTE oder
  Glasfaser, Akku für Netzausfall. Reichweite zu Knoten mit Antenne in 0,5 m Höhe geschätzt 2–5 km
  bei SF9–10. Das muss gemessen werden (offener Punkt). Jeder Knoten sollte zwei Gateways
  erreichen, damit ein Ausfall keine Lücke reißt.
- **Lücken:** Knoten ohne Gateway-Empfang senden über einen Nachbarknoten als Relais
  (LoRaWAN Relay, TS011). Der Relaisknoten hört dafür periodisch auf einem Weckkanal; das kostet
  Energie und ist nur für wenige Knoten vorgesehen.
- **Kapazität:** Etwa 80 Knoten je 10 km². Lebenszeichen belegen 0,5 % der Gateway-Funkzeit;
  bei einem Ereignis melden 8 Knoten alle 2 s und belegen bei 8 Kanälen etwa 11 %.

### 7.2 Nachrichten (Uplink)

Kompakte Binärformate, Port je Nachrichtentyp:

**Peilung (Port 10, 14 Byte):**

| Byte | Inhalt |
|---|---|
| 0 | Typ (4 bit), Folgenummer (4 bit) |
| 1–3 | Zeit: 1/64 s, modulo 2²⁴ (läuft nach 72 h über, der Server ergänzt) |
| 4–7 | Azimut 12 bit (0,09°), Elevation 10 bit (−10…90°, 0,1°), σ Azimut 4 bit und σ Elevation 4 bit (logarithmisch), 2 bit frei |
| 8 | Pegel dB SPL am Array |
| 9 | Klasse (3 bit), Konfidenz (5 bit) |
| 10 | Blattfolgeton-Grundfrequenz (2 Hz/Schritt) |
| 11 | lokale Spurnummer |
| 12 | aktive Mikrofone (6 bit), Remote ID empfangen (1 bit), Ereignisende (1 bit) |
| 13 | Reserve |

**Bündel (Port 11, 34 Byte):** 3 Peilungen mit gemeinsamem Kopf, je 10 Byte.

**Lebenszeichen (Port 1, 18 Byte, alle 15 min):** Ladezustand, Solarleistung, Akku- und
Wannentemperatur, aktive Mikrofone und Ergebnis der Kapselprüfung, Rauschpegel (Median, 90 %),
Zahl der Erkennungen und Fehlalarme, Firmwarestand, Fehlerbits, Neustartzähler.

**Remote ID (Port 12, 30 Byte):** gekürzte Kennung und Position der Drohne, Zuordnung zur Spur.

### 7.3 Funkzeit und Meldetakt

| Nachricht | SF7 | SF9 | SF10 | SF12 |
|---|---|---|---|---|
| Peilung 14 B | 67 ms | 226 ms | 412 ms | 1,65 s |
| Bündel 34 B | 92 ms | 308 ms | 575 ms | 2,30 s |
| Lebenszeichen 18 B | 72 ms | 247 ms | 453 ms | 1,81 s |

Die Funkzeitgrenze im Band 868,0–868,6 MHz beträgt 1 %, also 36 s je Stunde. Das reicht für
160 Peilungen mit SF9 oder 540 mit SF7. Meldetakt deshalb gestaffelt:
1. **Erste Erkennung:** sofort eine Peilung.
2. **Die nächsten 2 min:** alle 6 s ein Bündel mit 3 Peilungen (2-s-Raster).
3. **Danach:** alle 20 s eine Peilung, bis das Ereignis endet.
4. **Bei knappem Budget** (Spreizfaktor hoch, viele Ereignisse): nur noch Spuränderungen.

Das Band 869,4–869,65 MHz erlaubt 10 % Funkzeit. Ob ein zusätzlicher Uplink-Kanal dort mit
ChirpStack und den Gateways sauber funktioniert (der Kanal dient sonst für Downlinks), ist zu prüfen.

### 7.4 Downlink, Steuerung, Update

- **Klasse A:** Downlinks nur nach einem Uplink. Konfiguration (Schwellen, Meldetakt, Betriebsart der
  Mikrofone, Ruhezeiten, Klassenfilter) erreicht jeden Knoten spätestens nach 15 min.
- **Gruppenbefehle und Firmware-Update:** zeitweise Klasse C (Empfänger dauerhaft an, etwa 15 mW)
  in einem geplanten Fenster mittags bei Sonne. Multicast (TS005) und Fragmentierung (TS004),
  von ChirpStack unterstützt. Ein Update mit 300 KB braucht mit SF9 etwa 1–2 h und wird geprüft
  (Signatur) in die zweite Flash-Hälfte geschrieben; bei Fehlern springt der Knoten zurück.
- **Sicherheit:** Schlüssel (AppKey) je Knoten bei der Fertigung im Secure Enclave abgelegt; Firmware
  signiert, sicherer Start. Störsender erkennt der Knoten am angehobenen Rauschpegel im Funkkanal;
  er speichert dann Ereignisse und sendet sie nach.

## 8. Server und Flottensteuerung

| Baustein | Aufgabe | Technik (Vorschlag) |
|---|---|---|
| Netzserver | LoRaWAN, Schlüssel, Gateways, FUOTA | ChirpStack v4 |
| Nachrichtenbus | Uplinks und Befehle | MQTT |
| Dekoder | Binärformate → Datensätze | kleiner Dienst (Python oder Rust) |
| **Fusion** | Zuordnen der Peilungen über Zeitfenster ±1 s, Plausibilität der Strahlen und Blattfolgeton, Triangulation, Spur (Kalman, später IMM für Manöver), Einzelpeilungen als Sektor | Python/NumPy, später Rust |
| Kalibrierung | Nordfehler je Knoten aus Einmessflug und Mehrfachspuren | Ausgleichsrechnung, nachts |
| Datenbank | Knoten, Peilungen, Spuren, Lebenszeichen | PostgreSQL + PostGIS + TimescaleDB |
| Lagebild | Karte mit Knoten, Peilstrahlen, Spuren, Remote-ID-Daten | Web (MapLibre), WebSocket |
| Alarmierung | Regeln je Gebiet (Sperrzone, Uhrzeit, Klasse) | Push, SMS, E-Mail, Webhook |
| Flottenverwaltung | Register (Ort, Ausrichtung, Kalibrierung, Firmware), Zustand, Wartungsliste, Konfigurationsprofile, Update-Kampagnen | Web-Oberfläche + API |

Flottenregeln:
- **Ausfall:** Fehlt das Lebenszeichen zweimal, wird der Knoten in der Karte markiert und seine
  Fläche als Lücke angezeigt.
- **Wartung:** Fallen Mikrofone dauerhaft aus oder sinkt der Ladestand über Tage, kommt der Knoten
  auf die Wartungsliste.
- **Selbsteinstellung:** Fehlalarmquote und Rauschpegel je Knoten steuern seine Schwellen und
  Betriebsart automatisch, Grenzen setzt der Betreiber.
- **Einrichtung:** Ort aus dem Smartphone (GNSS der App über BLE) und Foto, dann Einmessflug; ohne
  GNSS im Knoten.

## 9. Stückliste Elektronik (Schätzung bei 5000 Stück)

| Posten | € |
|---|---|
| PSoC Edge E83 | 6–7 |
| 6 × IM72D128VV01 | 7–9 |
| 6 Kapselplatinen, Kabel, Stecker | 4–5 |
| QSPI-Flash 128 Mbit | 0,8 |
| SX1262 + TCXO + Anpassung (Modul: +3–4 €) | 3,5 |
| ESP32-C3-MINI-1 | 1,8 |
| LSM303AGR, NTC | 1,5 |
| MPPT-Lader, Schutz, 2 Wandler, Lastschalter | 4 |
| Fuel Gauge (optional) | 1,5 |
| Piezo und Treiber, Heizungs-FET, ESD | 1,5 |
| Quarze, Passivbauteile | 1,5 |
| Hauptplatine 6 Lagen, ca. 80 × 60 mm | 2,5 |
| Bestückung inkl. Röntgenprüfung | 4 |
| **Summe** | **ca. 40–45 €** |

Gegenüber `KOSTEN.md` (Elektronik etwa 30–33 €) sind das etwa 10 € mehr: PSoC Edge statt STM32U5
mit 6-Lagen-Platine (+5 €), Flash, Fuel Gauge und eigene Kapselplatinen. Mit STM32U5, ohne
Fuel Gauge und mit eingegossenen Kabeln statt Steckern sind es etwa 33–36 €. Die Herstellkosten des
Knotens steigen damit von 65–80 € auf etwa 70–90 €; der Verkaufspreis von 200 € bleibt erreichbar.

> Ergänzung: Ein optionaler Funkkopf (2,4/5,8 GHz, 6+1 Sektorantennen, Pegeldetektor am ADC) ist in
> `FUNKPEILUNG.md` beschrieben. Auf der Hauptplatine dafür einen Stecker, 3 GPIO und einen ADC-Eingang vorsehen.

## 10. Offene Punkte und nächste Schritte

1. **Evaluierungskit PSoC Edge E84** (Kit mit Mikrofonen) beschaffen: 6 PDM-Kanäle, Strom im LP-Modus,
   SRP-PHAT auf dem M33 messen (Zyklen je Schätzung).
2. **Funktionsmuster:** 6 Kapseln an Kabeln mit den echten Längen, Signalqualität bei 3,072 MHz.
3. **LoRa-Reichweite** Knoten (0,5 m) zu Gateway (10–30 m) in flachem und hügeligem Gelände.
4. **Klassifikator:** Datensammlung mit dem Muster (Drohnen, Verkehr, Landmaschinen, Wind) und
   Training; Größe des Modells entscheidet zwischen PSoC Edge und STM32U5 für die Serie.
5. **Einmessflug** am Testfeld mit 5–9 Knoten: Nordfehler, Triangulation und Spur gegen GNSS.
6. **Funkzulassung (RED)** und Remote-ID-Empfang nach EN 4709-002 prüfen.

## Quellen

- Infineon IM72D128VV01 Datenblatt: https://www.infineon.com/assets/row/public/documents/24/49/infineon-im72d128v-datasheet-cn.pdf
- Infineon IM73D122V01 Datenblatt: https://www.infineon.com/assets/row/public/documents/30/49/infineon-im73d122-datasheet-cn.pdf
- PSoC Edge E8x Industrial Datenblatt (002-33162): https://www.infineon.com/assets/row/public/documents/30/49/infineon-psoc-edge-e8x-industrial-datasheet-datasheet-en.pdf
- PSoC Edge E84 Produktbrief: https://www.infineon.com/assets/row/public/documents/30/45/infineon-psoc-edge-e84-productbrief-en.pdf
- AN242253 Voice/Audio auf PSoC Edge: https://www.infineon.com/assets/row/public/documents/30/42/infineon-an242253-psoc-edge-e8x-mcu-voice-audio-fw-components-guide-applicationnotes-en.pdf
- Preise: element14 PSE833GOS2DBZC4 https://sg.element14.com/infineon/pse833gos2dbzc4/mcu-32bit-400mhz-arm-cortex-m55f/dp/4755312, Avnet PSE813GMS2DBZC4XQLA1 https://www.avnet.com/americas/product/infineon/pse813gms2dbzc4xqla1/evolve-122168057, DigiKey PSE846 https://www.digikey.hk/en/products/detail/infineon-technologies/PSE846GPS2DBZC4XQSA1/27279745
- LoRa-Funkzeit: Semtech AN1200.13 (Formel in `sim/fusion.py`); LoRaWAN-Spezifikationen TS004 (Fragmentierung), TS005 (Multicast), TS011 (Relay)
