# Firmware des Rahmen-Knotens: Konzept und Vorgehen

Stand 23.12.2026. Plan, noch kein Code. Hardware: `ELEKTRONIK.md` (Version 3, PSoC Edge E83). Zustände, Takte und
LoRa-Nachrichten dort in den Abschnitten 9 und 12; dieses Dokument beschreibt Aufbau, Erkennungsalgorithmus,
Daten, Tests und Fahrplan.

## Kurzfassung

- **Ein Kern, zwei Plattformen:** Die Signalverarbeitung (`dd_core`) ist reines C99 mit CMSIS-DSP, ohne Bezug zur
  Hardware. Sie läuft auf dem PC gegen aufgezeichnete oder simulierte 6-Kanal-Daten und unverändert auf dem Knoten.
  Die Python-Simulationen (`sim/doa_pipeline.py`, `sim/wecker2.py`) sind die Referenz, gegen die der C-Kern
  automatisch geprüft wird.
- **Erkennung in drei Stufen:** (1) dauernd auf dem M33: Spektren, Rauschboden, Richtungskohärenz, Rotorlinien,
  ohne KI; (2) bei Verdacht auf M55 + NPU: Ausrichten des Arrays und kleiner Klassifikator; (3) Spur und Meldung.
- **Engpass sind Daten, nicht Code:** Schwellen, Fehlalarmrate und Klassifikator brauchen 6-Kanal-Aufnahmen vom
  eigenen Array, vor allem viele Stunden Störgeräusche. Der erste Firmware-Meilenstein ist deshalb ein Datenlogger.
- **Aufwand:** ca. 4–6 Monate für eine Embedded-Entwicklerin bzw. einen Embedded-Entwickler mit Signalverarbeitung,
  dazu zeitweise maschinelles Lernen (Schätzung).

## 1. Aufbau

| Schicht | Inhalt | Sprache, Werkzeug |
|---|---|---|
| `dd_core` | Spektren, Kreuzspektren, GCC-PHAT, SRP-PHAT, Merkmale, Detektor, Spurfilter, Laufzeitkalibrierung | C99, CMSIS-DSP; keine dynamische Speicherverwaltung, feste Puffer |
| `dd_model` | Klassifikator (int8) mit Vorverarbeitung (Log-Mel) | DEEPCRAFT Studio bzw. TFLite Micro mit Ethos-U-Compiler (Vela) |
| `dd_app` | Zustandsautomat (`ELEKTRONIK.md` 9.1), Aufgabenplanung, Energieverwaltung, Selbsttest | C, FreeRTOS (ModusToolbox) |
| `dd_hal` | PDM/PCM, DMA, QSPI-Flash, SX1262, ESP32-UART, GNSS, Sensoren, Lader, Heizung | ModusToolbox PDL/HAL |
| `dd_net` | LoRaWAN 1.0.4 Klasse A (LoRaMac-node), Nachrichtenformate (`ELEKTRONIK.md` 12.2), FUOTA | C |
| Sicherheit | Secure Boot, Schlüssel, signierte Updates mit Rückfall | Trusted Firmware-M, MCUboot |
| PC-Seite | Prüfstand für `dd_core`, Abspielen von WAV-Dateien, Vergleich mit Python | C + Python (ctypes oder CFFI), pytest |

**Aufteilung auf die Kerne:**
- **M33 (LP-Bereich, immer an):** PDM-Aufnahme per DMA, Stufe 1 der Erkennung, Peilung 2/s, Ringpuffer,
  Zustandsautomat, LoRa, Energie. Rechenlast der Peilung laut `sim/doa_pipeline.py` ca. 40 % bei 50 MHz.
- **M55 + Ethos-U55 (HP-Bereich, nur bei Verdacht):** Ausrichten des Arrays, Klassifikator, feinere Peilung.
  Wird per Inter-Prozessor-Nachricht geweckt und schaltet sich nach dem Ereignis wieder ab.

**Speicher (Abschätzung):**
- Ringpuffer 2 s × 6 Kanäle × 16 kHz × 16 bit = 384 KB im LP-SRAM (1 MB), für den Rückblick bei Verdacht.
- Ereignis-Audio 10 s je Ereignis auf den QSPI-Flash (`ELEKTRONIK.md` 4.2), abrufbar per Wartungszugang.
- Modell ca. 50–200 KB int8 im Flash, Arbeitsspeicher im HP-SRAM.

## 2. Signalkette

```
PDM 1,536 MHz (nachts 3,072 MHz) → Dezimation im PDM/PCM-Block → 16 kHz, 16 bit, 6 Kanäle
→ Rahmen 512 Werte (32 ms), Versatz 256 (16 ms), Hann-Fenster → FFT je Kanal (62,5/s)
→ Rauschboden je Kanal und Frequenz (langsamer Minimum-Folger)
→ Stufe 1: Merkmale je 0,5 s → Detektorwert → Schwelle mit Haltezeit
→ Peilung 2/s: Kreuzspektren 15 Paare, PHAT, Mittelung 0,5–1 s → GCC → SRP-Gitter 2° → Feingitter 0,1°
→ Spurfilter (Azimut, Elevation, Winkelgeschwindigkeit)
```

Wie in `sim/doa_pipeline.py`. Für den Rahmen-Knoten werden dort die Mikrofonkoordinaten des Rahmens eingesetzt
(wie in `dossier/peilung_skizze.py`); in der Firmware stehen sie als Kalibrierdatensatz im Flash, nicht im Code.

## 3. Erkennungsalgorithmus

### 3.1 Stufe 1: dauernd, M33, ohne KI

Fünf Merkmale je 0,5 s, alle aus den ohnehin berechneten Spektren:

| Merkmal | Was es misst | Wogegen es hilft |
|---|---|---|
| Richtungskohärenz | Höhe des SRP-Maximums gegenüber dem Mittel der Karte (alle 6 Mikrofone) | Wind, Regen, Eigenrauschen: an jedem Mikrofon anders, keine Richtung |
| Richtungsstabilität | Streuung der Peilung über 2–5 s | kurze Knalle, Vögel, die nur einzeln rufen |
| Rotorlinien | Harmonischer Kamm: Grundton 80–600 Hz mit mehreren Obertönen über dem Rauschboden, Summe über die Harmonischen | Breitbandlärm ohne Linien (Wind, Wasser, ferne Straße) |
| Breitbandanteil | Pegel 1–5 kHz über dem Rauschboden, spektrale Flachheit | tieffrequente Maschinen ohne Rotorrauschen |
| Linienbewegung | Langsame Änderung des Grundtons (Drehzahlregelung, Doppler) | Maschinen mit fester Drehzahl (Pumpen, Lüfter, Trafos) |

**Detektorwert:** gewichtete Summe der normierten Merkmale; anfangs Handwerte, später Gewichte aus den
Aufnahmen (logistische Regression, wenige Parameter, passt auf den M33). **Entscheidung:** Verdacht, wenn der Wert
in mindestens 3 von 4 aufeinanderfolgenden Sekunden über der Schwelle liegt und die Richtung dabei stabil ist.
Die Schwelle passt sich dem Rauschboden an (nachts niedriger, bei Sturm höher).

**Grundlage aus der Simulation:** Schon ein 2-Mikrofon-Wecker erkennt bei −10 dB SNR zuverlässig
(`ergebnisse/wecker2.md`, Pfa 1 % je Sekunde). Mit 6 Mikrofonen und Haltezeit sinkt die Fehlalarmrate stark;
wie stark, zeigen erst echte Störgeräusche.

**Fehlalarm-Budget (Ziel, zu bestätigen):**
- Verdacht (weckt M55 für ca. 10 s): bis 20-mal am Tag, kostet ca. 0,2 mW im Mittel.
- Meldung an den Server: unter 1-mal pro Woche je Knoten.
- Alarm am Server: erst wenn mindestens 2 Knoten sich kreuzende Peilungen melden; das senkt Fehlalarme des Netzes
  um Größenordnungen.

### 3.2 Stufe 2: bei Verdacht, M55 + NPU

1. **Rückblick:** die letzten 2 s aus dem Ringpuffer plus die laufenden Daten.
2. **Ausrichten:** Delay-and-Sum (später MVDR) auf die Richtung aus Stufe 1, ca. +7,8 dB gegenüber einem
   Mikrofon (`ELEKTRONIK.md` 9.2).
3. **Klassifikator:** Log-Mel-Spektrogramm 1 s (64 Bänder, 0,1–8 kHz) → kleines CNN, int8, ca. 50–200 k Parameter.
   Klassen: Multikopter, Starrflügler-Drohne, Flugzeug, Hubschrauber, Straßenfahrzeug, Motorrad, Landmaschine,
   Rasenmäher/Motorsense, Vogel, Wind/Regen, Sonstiges. Laufzeit auf Ethos-U55 im Bereich weniger ms (zu messen).
4. **Entscheidung:** Drohnen-Wahrscheinlichkeit über 3–5 s gemittelt; Remote-ID-Empfang (ESP32) und Funkkopf
   laufen parallel und fließen ein (`ELEKTRONIK.md` 9.3).

Das Modell ist austauschbar (`PRODUKT.md`, F8) und wird per Update verteilt. Solange es nicht trainiert ist, meldet
der Knoten nach Stufe 1 und markiert die Meldung als „unklassifiziert“.

### 3.3 Stufe 3: Spur und Meldung

- **Spurfilter im Knoten:** Kalman-Filter auf Azimut, Elevation und deren Änderungsraten; bis zu 3 Spuren
  gleichzeitig, Zuordnung nach Winkelabstand.
- **Plausibilität:** Verkehrsflugzeug = hohe Elevation, gleichmäßig, Klassifikator „Flugzeug“ → keine Meldung,
  nur Statistik. Drohne = Elevation meist unter 45°, Schweben oder unregelmäßige Bahn.
- **Meldung:** erste Meldung sofort, danach gestaffelt (`ELEKTRONIK.md` 12.3); Inhalt Zeit, Azimut, Elevation,
  Güte, Klasse, Pegel, Spurnummer. Die Ortung macht der Server (`sim/fusion.py`).

## 4. Selbsttest und Kalibrierung

- **Kapselprüfung alle 15–60 min:** Der Prüflautsprecher spielt einen kurzen Sweep 2–6 kHz. Gemessen werden je
  Kapsel Pegel, Laufzeit und Frequenzgang. Verdeckte oder nasse Kapseln (`KAPSELN.md`, `ROBUSTHEIT.md`) werden aus
  der Peilung genommen oder neu gewichtet; die Laufzeiten korrigieren die Kalibrierwerte.
- **Lage und Nord:** LSM303AGR liefert Neigung und eine erste Nordrichtung. Genauer wird Nord am Server aus
  Peilungen bekannter Quellen (Flugzeuge mit ADS-B, Remote-ID-Drohnen) nachgeführt.
- **Zeit:** über LoRa (ca. 1 ms) oder GNSS-PPS (1 µs, Option, `GNSS.md`). Für die Kreuzpeilung reicht 1 ms.

## 5. Daten

| Datensatz | Inhalt | Zweck |
|---|---|---|
| Simulation | Empa-Spektren + Rauschmodelle (`sim/`) | erste Tests, Grenzfälle |
| Öffentliche Drohnen-Aufnahmen | einkanalig, andere Mikrofone | nur Vortraining des Klassifikators |
| **Eigene Drohnenflüge** | 6 Kanäle vom Funktionsmuster, 3–5 Modelle, 50–800 m, Bahn per GPS-Log der Drohne, Tag und Nacht | Peilgenauigkeit, Reichweite, Training |
| **Eigene Störgeräusche** | ≥ 200 Stunden an 3–5 Standorten: Wind, Regen, Straße, Bahn, Landwirtschaft, Flugzeuge, Vögel, Industrie | Schwellen, Fehlalarmrate, Training |

- **Logger-Firmware zuerst:** Das Funktionsmuster zeichnet dauernd 6 Kanäle auf (16 kHz, verlustfrei komprimiert auf
  SD-Karte im Muster), mit Zeitstempel und Wetterdaten (Wind, Regen aus dem Knoten bzw. einer Wetterstation).
- **Beschriftung:** Drohnenflüge automatisch aus dem GPS-Log; Störgeräusche halbautomatisch (Stufe 1 schlägt
  Abschnitte vor, ein Mensch prüft).
- **Datenschutz:** Die Mikrofone nehmen auch Sprache auf. Rohaufnahmen nur im Muster und auf eigenem Gelände bzw. mit
  Zustimmung; im Serienknoten werden keine Rohdaten dauerhaft gespeichert oder gesendet, Ereignis-Audio nur auf
  Abruf und zeitlich begrenzt (juristisch zu prüfen, `FUNKPEILUNG.md`).

## 6. Tests

| Ebene | Was | Wie |
|---|---|---|
| Einheit | FFT, GCC, SRP, Merkmale gegen Python-Referenz | pytest auf dem PC; Toleranz je Größe (z. B. Peilung ±0,05°) |
| Algorithmus | Erkennungsrate und Fehlalarme auf dem gesamten Datensatz | Abspielen aller Aufnahmen durch `dd_core` auf dem PC, Bericht je Klasse und Standort |
| Ziel | Rechenzeit, Stromaufnahme, Speicher | Evaluierungskit, Strommessung (z. B. Otii oder PPK2), Zyklenzähler |
| Hardware im Kreis | gleiche Aufnahmen über die echte Kette | Dateien statt PDM einspeisen; Vergleich Knoten ↔ PC bitgenau bzw. innerhalb Toleranz |
| Feld | 2–3 Muster gleichzeitig, Ortung am Server | Flüge mit GPS-Log; Fehlalarme je Knoten und Woche |

Jede Änderung an Schwellen oder Modell läuft automatisch über den gesamten Datensatz (CI auf dem PC), damit
Verbesserungen bei einer Klasse nicht unbemerkt eine andere verschlechtern.

## 7. Fahrplan

| Schritt | Inhalt | Ergebnis | Dauer (Schätzung) |
|---|---|---|---|
| 1 | `dd_core` auf dem PC: Rahmen, FFT, Kreuzspektren, GCC-PHAT, SRP-PHAT, Merkmale, Detektor; Prüfung gegen Python | C-Bibliothek mit Tests | 2–3 Wochen |
| 2 | Evaluierungskit PSoC Edge E84 mit 6 MEMS-Mikrofonen: PDM per DMA, Ringpuffer, Logger, Strom- und Zeitmessung | Datenlogger, gemessene Rechenzeit und Strom | 3–4 Wochen |
| 3 | Messkampagne mit Funktionsmuster und Logger | Datensatz Drohnen + Störgeräusche | 2–4 Wochen (parallel zu 4) |
| 4 | Stufe 1 abstimmen, Klassifikator trainieren und auf den NPU bringen, Fehlalarmrate messen | Detektor + Modell v1 | 3–6 Wochen |
| 5 | Zustandsautomat, LoRaWAN, Selbsttest, Energieverwaltung, Secure Boot, Update über Funk | Firmware v1 für das Muster | 4–6 Wochen |
| 6 | Funkkopf-Anbindung, Remote ID, GNSS-Option | Firmware v1.1 | 2–4 Wochen |

Schritt 1 und die Trainingsumgebung (Python) kann ich hier weitgehend übernehmen. Schritte 2, 3 und 5 brauchen
Hardware, Drohne und Messplatz.

## 8. Offene Entscheidungen

1. **PSoC Edge oder STM32U5 für die Serie:** abhängig von Strom und Rechenzeit am Kit (Schritt 2). `dd_core` bleibt
   auf beiden lauffähig; ohne NPU läuft der Klassifikator langsamer auf dem M33/M55-Ersatz.
2. **DEEPCRAFT Studio oder TFLite Micro + Vela:** DEEPCRAFT ist bequemer für Infineon, TFLite Micro offener.
   Entscheidung beim ersten Modell.
3. **Umfang Stufe 1:** ob die logistische Regression reicht oder ein winziges Netz auf dem NNLite-Beschleuniger
   im LP-Bereich sinnvoll ist (Strom gegen Fehlalarme).
4. **Ereignis-Audio:** Speicherdauer und Abruf, rechtlich prüfen.
5. **Lizenz und Schutzrechte:** eigener Code proprietär; Open-Source-Teile (LoRaMac-node, MCUboot, TF-M, CMSIS)
   haben verträgliche Lizenzen, trotzdem eine Liste führen.
