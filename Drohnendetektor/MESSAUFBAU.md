# Messaufbau Stufe 0: akustische Peilung mit Raspberry Pi 4

Stand 25.12.2026. Ziel: Reichweite, Peilgenauigkeit und Fehlalarme mit einfacher Hardware im Freien messen, bevor
Firmware für den PSoC Edge entsteht.

**Stand der Prüfung:** Entwurf, noch nicht aufgebaut. Schaltplan (ERC 0/0, Netzliste stimmt), Firmware (im Emulator) und
Auswertung (mit simulierten Signalen) sind geprüft. An echter Hardware ist nichts gemessen.

![Aufbau](messaufbau/aufbau.png)

## 1. 4 oder 6 Mikrofone?

**6 Mikrofone, mit einem Raspberry Pi Pico (ca. 5 €) zwischen Mikrofonen und Pi 4.** Der Pi 4 allein kann weder 4 noch 6:
Seine I2S-Schnittstelle hat nur einen Dateneingang für 2 Kanäle. Der Pico gibt den gemeinsamen Takt aus und liest alle
6 Datenleitungen im selben Augenblick ein. 4 Mikrofone würden denselben Pico brauchen und nur ca. 15 € sparen.

| Rechnung (`ergebnisse/messaufbau.md`) | 6 Mikrofone | 4 Mikrofone (2 oben, 2 unten) |
|---|---|---|
| Azimut / Elevation bei −12 dB SNR | 1,1° / 1,7°, 0 % Ausreißer | 2,6° / 2,4°, 5 % Ausreißer |
| Azimut / Elevation bei 0 dB SNR | 0,4° / 0,5° | 0,7° / 0,6° |
| Reichweite Nacht / Tag (0,76-kg-Drohne, 50 m hoch) | 582 / 310 m | 517 / 265 m |

Annahmen: 1 s Mittelung, 10 µs Restfehler je Mikrofon, Rauschen ohne Zusammenhang zwischen den Mikrofonen. Die Reichweiten
gelten für das ICS-43434 ohne Wind und sind gerechnet; real eher weniger. Tagsüber ist das spätere IM72D128 kaum besser (310 m), nachts
etwas (645 m), weil am Tag die Umgebung lauter ist als das Mikrofon.

**Alternativen:** Ein Raspberry Pi 5 hat 4 I2S-Datenleitungen, ist hier aber nicht erprobt. Fertige Arrays (ReSpeaker, UMA-8) haben zu kleine
Abstände. Der miniDSP MCHStreamer nimmt PDM-Mikrofone über USB auf, ohne eigene Firmware, ist aber teurer und braucht
eigene Kapselplatinen.

## 2. Schaltung

Schaltplan: `messaufbau/schaltplan/messaufbau.pdf` (KiCad-Dateien daneben).

![Schaltplan](messaufbau/schaltplan/schaltplan.png)

| Mikrofon | BCLK (über 68 Ω) | WS / LRCL (über 68 Ω) | DOUT (100 kΩ nach GND) |
|---|---|---|---|
| M1 | GP6, Pin 9, R1 | GP7, Pin 10, R2 | GP0, Pin 1, R13 |
| M2 | GP6, Pin 9, R3 | GP7, Pin 10, R4 | GP1, Pin 2, R14 |
| M3 | GP8, Pin 11, R5 | GP9, Pin 12, R6 | GP2, Pin 4, R15 |
| M4 | GP8, Pin 11, R7 | GP9, Pin 12, R8 | GP3, Pin 5, R16 |
| M5 | GP10, Pin 14, R9 | GP11, Pin 15, R10 | GP4, Pin 6, R17 |
| M6 | GP10, Pin 14, R11 | GP11, Pin 15, R12 | GP5, Pin 7, R18 |

- **Versorgung:** 3V3(OUT), Pin 36 → R19 10 Ω → VMIC, dort C1 47 µF und C2 100 nF nach GND. Masse z. B. Pin 3, 8, 13, 38.
  **Nie 5 V (VBUS) an die Mikrofone.**
- **GP15 (Pin 20) frei lassen:** Die Firmware benutzt ihn beim USB-Anmelden kurz, um einen Fehler der frühen Chip-Revisionen
  B0/B1 zu umgehen (Erratum RP2040-E5; Aufdruck auf dem Chip: RP2-B1).
- **SEL (L/R)** direkt am Mikrofonmodul mit GND verbinden, bei allen sechs.
- **Kabel:** Cat5e, höchstens 1 m; im Rahmen reichen ca. 0,7–0,8 m. Vorschlag je Adernpaar (farbig / weiß-farbig = GND):
  orange BCLK, grün WS, blau DOUT, braun VMIC.
- **Warum je Mikrofon eine eigene Datenleitung:** Der Datenausgang des ICS-43434 darf höchstens 85 pF treiben. 1 m Cat5e hat ca. 50 pF;
  zwei Mikrofone an einer Leitung, wie bei I2S üblich, wären zu viel.
- **Warum 68 Ω:** Ohne Widerstand schwingt der Takt am Kabelende bis 5,8 V über. Mit 68 Ω bleibt er bei
  höchstens 3,34 V, Flanke 8–16 ns, erlaubt sind 25 ns (`schaltplan/takt_spice.md`, 1 m Kabel, Pico-Ausgang mit 25–50 Ω angenommen).

## 3. Einkaufsliste (Preise geschätzt)

| Menge | Teil | Hinweis | € ca. |
|---|---|---|---|
| 6 (+1 Reserve) | I2S-Mikrofonmodul ICS-43434 | z. B. Adafruit 6049 (bei Adafruit als eingestellt markiert, bei Händlern noch gelistet) | 45 |
| 1 | Raspberry Pi Pico (RP2040) | vorhanden (Revision B1); zwei Stiftleisten 1 × 20, 2,54 mm anlöten. **Nicht** Pico 2 und kein Arduino Uno (zu langsam, 5-V-Pegel) | – |
| 1 | Lochrasterplatine, Buchsenleisten 2 × 20 | | 5 |
| 6 | Schraubklemme 5-polig, 2,54 oder 3,5 mm | | 5 |
| 12 / 6 / 1 | Widerstand 68 Ω / 100 kΩ / 10 Ω | 0,25 W | 2 |
| 1 / 1 | Kondensator 47 µF 10 V / 100 nF | | 1 |
| 3 | Netzwerkkabel Cat5e, 2 m, massiv oder Litze | halbieren ergibt 6 × 1 m | 8 |
| 1 | USB-Kabel A auf Micro-B mit Datenadern, 3–5 m | Pi mit Lüfter weit weg vom Rahmen | 7 |
| 6 | Schaumstoff-Windschutz, zusätzlich Fell | ohne Windschutz ist Wind der größte Störer | 10 |
| ca. 5 m | Holzlatte 20 × 20 mm, Schrauben, Winkel | | 10 |
| – | Raspberry Pi 4, SD-Karte 64 GB, USB-Powerbank 3 A | vorhanden angenommen | – |
| | **Summe ohne Pi 4** | | **ca. 100** |

**Ersatz für das ICS-43434:** Module mit INMP441 (61 dB SNR, 508 m nachts, 299 m tags, ca. 3–4 €) nutzen dasselbe Format und
sind die günstige Wahl. Ihre Datenleitung vorab mit kurzem Kabel prüfen. Das SPH0645 (Adafruit 3421) meiden: Sein Datentiming
weicht nach meiner Kenntnis von der I2S-Norm ab, damit ist die Firmware nicht geprüft. Alle sechs vom selben Typ nehmen.

## 4. Aufbau

1. Rahmen aus Latten: 529 × 677 mm zwischen den Mikrofonmitten, Mikrofone 123 mm über dem Boden. M1 und M2 auf 247 mm
   hohen Pfosten auf den Längsseiten. Das sind die Mikrofonpositionen des Rahmen-Knotens.

   | mm | M1 | M2 | M3 | M4 | M5 | M6 |
   |---|---|---|---|---|---|---|
   | x (Ost) | 264,6 | −264,6 | 264,6 | −264,6 | 264,6 | −264,6 |
   | y (Nord) | −91,6 | 91,6 | −338,7 | −338,7 | 338,7 | 338,7 |
   | z (oben) | 370,2 | 370,2 | 123,0 | 123,0 | 123,0 | 123,0 |

2. Die Maße müssen nicht genau getroffen, aber genau gemessen werden: Istwerte in `pi/mikrofone.json` eintragen
   (3 mm Fehler ≈ 10 µs). Bei den Modulen sitzt die Schallöffnung auf der Unterseite; sie muss frei nach außen zeigen.
3. Erst mit einem Mikrofon an 3V3 und GND prüfen, dann die übrigen anschließen.
4. Rahmen mit Kompass nach Norden ausrichten (M5/M6 im Norden). Nur bei trockenem Wetter, die Module sind nicht wetterfest.

## 5. Inbetriebnahme

1. **Pico:** BOOTSEL gedrückt halten, per USB anstecken, `messaufbau/firmware/mic6_usb.uf2` auf das Laufwerk RPI-RP2
   kopieren. Danach blinkt die LED und wartet auf den Pi.
2. **Raspberry Pi OS:** `sudo apt install python3-numpy python3-serial`, Ordner `messaufbau/pi` auf den Pi kopieren.
3. **Ohne Hardware prüfen:** `python3 test_ddmess.py` muss mit „ALLE PRÜFUNGEN BESTANDEN“ enden.
4. **Mikrofone prüfen:** `python3 ddmess.py pegel`, dann jedes Mikrofon einzeln antippen: M1…M6 müssen in der richtigen
   Spalte ausschlagen. „verloren“ muss 0 bleiben. LED dauerhaft an heißt in Ordnung, aus heißt: Es gingen Daten verloren.
5. **Laufzeiten prüfen:** Lautsprecher mit Rauschen in ca. 5 m Abstand an gemessener Stelle,
   `python3 ddmess.py abgleich --quelle 0 5000 1200` (x y z in mm). Abweichungen über 60 µs deuten auf vertauschte Kabel oder falsche Maße.
   Den Lautsprecherort auf 1–2 cm genau messen.
6. **Live:** `python3 ddmess.py live --csv lauf1.csv` zeigt zweimal je Sekunde Azimut, Elevation, Kohärenz und Obertonwert.
7. **Aufnehmen:** `python3 ddmess.py aufnahme --minuten 10 --name wiese_wind3` (ca. 2,1 GB je Stunde). Später auswerten mit
   `python3 ddmess.py live --wav datei.wav`.

„DROHNE?“ ist ein einfacher Schwellwert auf Obertonreihe und Kohärenz, eingestellt an simulierten Signalen. Auch Rasenmäher,
Mopeds oder Flugzeuge haben Obertöne und werden ihn auslösen. Die echten Schwellen kommen aus den Aufnahmen.

## 5a. Signal am USB und Auswertung am Laptop

**Signal:** Der Pico meldet sich als serieller Anschluss (USB CDC), nicht als Soundkarte. Er sendet Rohdaten ohne Filterung, sobald
ein Programm den Anschluss öffnet: 509 Pakete/s zu 1168 Byte, 0,59 MB/s. Die eingestellte Baudrate ist ohne Bedeutung.

| Byte | Inhalt |
|---|---|
| 0–3 | Kennung `DDM1` |
| 4–7 | laufende Blocknummer (uint32, little endian); Lücke = verlorene Daten |
| 8–11 | Anzahl verlorener Blöcke (uint32) |
| 12–15 | 64 Abtastwerte, 6 Kanäle (je uint16) |
| 16–1167 | 64 × 18 Byte. Je Abtastzeitpunkt 24 Gruppen zu 6 Bit, höchstwertiges Bit zuerst; in jeder Gruppe M6 … M1 |

Abtastrate 32 552,083 Hz, 24 Bit mit Vorzeichen. Beim ICS-43434 entsprechen 94 dB Schalldruckpegel −26 dBFS. `ddmess.py` packt das
aus; `aufnahme` schreibt eine normale 6-Kanal-WAV (24 Bit, 32 552 Hz), die z. B. Audacity und MATLAB lesen.

**Laptop statt Pi 4:** Python ≥ 3.11 installieren, dann

```
pip install numpy pyserial matplotlib pyroomacoustics acoular
python demo_erzeugen.py                                  # simulierter Überflug, ohne Hardware
python auswertung.py demo.wav --wahr demo_wahr.csv       # Spektrogramm, Richtung, Verfahrensvergleich
python acoular_karte.py demo.wav --zeit 12 --hoehe 30    # Schallkarte in Drohnenhöhe
python ddmess.py live                                    # mit Pico; findet ihn über die USB-Kennung
```

Findet das Programm den Pico nicht: `--port COM5` (Windows) bzw. `--port /dev/cu.usbmodem…` (macOS). Geprüft ist nur Linux.

**Vergleich am simulierten Überflug** (12 m/s, nächster Punkt 50 m, 0,5 s Mittelung; ohne Bodenreflexion und Wind):

| Verfahren | Fehler Median / 90 %, SNR +3 dB am nächsten Punkt | SNR −6 dB | Zeit je Schätzung |
|---|---|---|---|
| SRP-PHAT (eigenes, `ddmess.py`) | 0,2° / 0,5° | 0,8° / 2,8° | ca. 10 ms |
| NormMUSIC (pyroomacoustics) | 1,1° / 1,7° | 1,3° / 2,6° | ca. 370 ms |
| MUSIC (pyroomacoustics) | 1,2° / 2,0° | 1,5° / 3,4° | ca. 360 ms |

Bei gutem SNR begrenzt das Suchraster von pyroomacoustics (6000 Richtungen, ca. 2–3°) dessen Fehler, nicht das Verfahren. Keine Ausreißer
über 10°. Eine Entscheidung zwischen den Verfahren braucht echte Aufnahmen.

## 6. Messprogramm

| Schritt | Messung | Weiter, wenn |
|---|---|---|
| 1. Zimmer/Garten | Lautsprecher mit Rauschen aus 8 Richtungen in 5–10 m | Peilfehler < 3° |
| 2. Freifeld, Lautsprecher | Drohnenaufnahme in 25, 50, 100 m, Pegel mit Schallpegelmesser notieren | Fehler < 3°, Pegelabnahme ca. 6 dB je Verdopplung |
| 3. Drohne | Schwebeflug und Überflug in 25, 50, 100, 200, 300 m Abstand, 30–100 m Höhe; Flugprotokoll (GPS) als Referenz | Reichweite und Fehler über Abstand liegen vor |
| 4. Störgeräusche | je mehrere Stunden Wind, Straße, Vögel, Landmaschinen, Regen auf Blätter, ohne Drohne | Verteilung der Merkmale, Fehlalarme je Tag |
| 5. Entscheidung | Vergleich mit den Rechnungen (Tag ca. 310 m, Nacht ca. 580 m) | mindestens die halbe gerechnete Reichweite |

**Recht:** Die Drohne nur in Sichtweite und nach den Regeln der offenen Kategorie fliegen. Der Aufbau zeichnet auch Gespräche
auf; nicht öffentlich gesprochene Worte heimlich aufzunehmen ist strafbar (§ 201 StGB). Standort entsprechend wählen, Anwesende
informieren, Aufnahmen mit Sprache löschen.

## 7. Was geprüft ist und was nicht

| Punkt | Ergebnis |
|---|---|
| Firmware im Emulator (rp2040js) mit 6 nachgebildeten Mikrofonen (Datenblatt: Daten 75 ns nach der Taktflanke) | 40 von 40 Paketen bitgenau, Takt 2,0833 MHz, 32 552 Hz |
| USB-Empfang, Lückenerkennung, WAV-Datei | bitgenau |
| Peilung simulierter Drohnen aus 4 Richtungen | größter Fehler 0,1° bei 0 dB, 0,8° bei −9 dB (ideale Geometrie) |
| Schwellwert | 0 von 50 Fehlalarmen bei Rauschen, 75 von 75 Drohnen bis −9 dB (simuliert) |
| Rechenzeit | Lesen ca. 1 %, eine Schätzung 37 ms alle 500 ms auf einem Serverkern; Pi 4 geschätzt 3–5-mal langsamer, reicht |
| **Offen: USB-Anmeldung mit Chip-Revision B1** | Umgehung aus dem Pico-SDK ist eingebaut; ob sie greift, zeigt erst der echte Pico am Pi 4 |
| **Offen: USB-Datenrate am echten Pico** | nötig 0,59 MB/s; USB Full Speed erlaubt theoretisch ca. 1,2 MB/s. Der Emulator bildet das nicht ab. Anzeige „verloren“ beachten |
| **Offen: alles Akustische** | Wind, Bodenreflexion, Streuung der Mikrofone |

## 8. Dateien

- `messaufbau/firmware/`: `mic6_usb.uf2` (fertig), Quellen, `bauen.sh`, `emulator_test.mts`
- `messaufbau/pi/`: `ddmess.py`, `mikrofone.json`, `test_ddmess.py`, `demo_erzeugen.py`, `auswertung.py`, `acoular_karte.py`
- `messaufbau/schaltplan/`: KiCad-Schaltplan, PDF, Netzliste, SPICE-Rechnung
- `sim/messaufbau_vergleich.py` → `ergebnisse/messaufbau.md`
