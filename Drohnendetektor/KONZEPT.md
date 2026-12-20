# Akustischer Drohnendetektor mit Richtungsbestimmung – Konzept (Stand 12.12.2026)

Ziel: autarkes Gerät (Batterie/Solar, 24 h und länger), das Drohnen am Geräusch erkennt, im
Schlafmodus mit minimaler Leistung lauscht und erst bei Verdacht das Mikrofonarray zur
Richtungsbestimmung (Azimut + Elevation) einschaltet.

Alle Zahlen stammen aus den Skripten in `sim/` (Ergebnisse in `ergebnisse/`). Quellpegel,
Hintergrundspektren und Bauteilströme sind **Annahmen** und müssen am Prototyp gemessen werden.
Die FEM-Toolchain (CalculiX) rechnet keine Akustik. Die akustischen Fragen ließen sich analytisch
und mit Python-Signalsimulation klären. Für Gehäuse, Mast und Thermik kommt sie später zum Einsatz
(siehe Abschnitt 8).

**Weitere Dokumente:** `PRODUKT.md` (Produktkonzept, Hardware-Entwurf), `OPTIMIERUNG.md` (Trichter und
Spiegel, Apertur, FEM-Eigenfrequenzen des Kopfes, Elektronik für mehr Kanäle), `ENERGIEBILANZ.md`,
`GEHAEUSE.md` (Pyramide/Kuppel/Satteldach: Schnee, Solar, 3D-Mikrofonanordnung, Eigenfrequenzen),
`ROBUSTHEIT.md` (verdeckte Mikrofone, Selbsterkennung, wartungsarme Gestaltung),
`KOSTEN.md` (Kostentreiber, Stückliste ≤ 200 € Verkaufspreis, Klapp-Knoten, Netzkosten pro km²),
`KLAPPKNOTEN.md` (Mikrofonplätze, Bodenreflexion, CAD-Modell in `cad/`).

**Update:** Die Quellmodelle sind jetzt mit den Messdaten aus Wunderli et al. 2023 (Empa)
abgeglichen (Abschnitt 4b). Das hat die Kernaussagen 2 und 3 sowie den Schlafmodus verändert: Er
läuft jetzt mit 2 statt 1 Mikrofon.

---

## 1. Kernaussagen

1. **Die Richtung kommt aus den Laufzeitunterschieden, nicht aus den Pegelunterschieden.** Im
   Fernfeld unterscheiden sich die Pegel an Mikrofonen im Abstand von 20 cm um 0,01–0,2 dB.
   Pegelunterschiede entstehen nur durch Abschattung am Gehäuse, und erst oberhalb von etwa
   1–2 kHz (Kugelgehäuse mit 10 cm Durchmesser: 1 kHz +3,7 dB, 4 kHz +11,6 dB Vorder- zu
   Schattenseite). Der Blattfolgeton (100–400 Hz) liefert keinen Pegelunterschied. Pegel taugen
   also höchstens als Plausibilitätsprüfung (vorne/hinten), nicht als Messgröße. MEMS-Mikrofone
   sind bei diesen Frequenzen praktisch kugelförmig empfindlich. Ihre Ausrichtung ist deshalb
   nebensächlich, ihre **Position** zählt.
2. **Die Reichweite hängt am Hintergrundgeräusch.** Mit den gemessenen Spektren (Empa,
   Drohnen von 0,8 bis 3,4 kg, Schwebeflug in 50 m Höhe) liegt die Richtungsbestimmung bei ca.
   550–900 m im ländlichen Raum nachts, 230–410 m tagsüber, 110–210 m am Stadtrand und
   30–70 m an einer Straße. Das sind Freifeldwerte, also eher Obergrenzen.
3. **Die Abstrahlung liegt überwiegend zwischen 0,5 und 8 kHz und ist breitbandig.** Der
   Blattfolgeton trägt nur bei kleinen, schnell drehenden Drohnen viel bei (SSE: 403 Hz). Bei
   größeren Drohnen (127–180 Hz) geht er im tieffrequenten Umgebungslärm unter. Deshalb ist ein
   einzelnes Mikrofon mit Harmonischen-Detektor im Schlafmodus der Engpass: Das Array bestimmt
   die Richtung weiter entfernt, als ein Mikrofon die Drohne erkennt. **Neuer Schlafmodus:**
   2 Mikrofone, die über die Kohärenz ihrer Signale (GCC-PHAT, 0,8–6 kHz) eine gerichtete Quelle
   erkennen, zusätzlich der Harmonischen-Detektor. Das kostet ca. +0,3 mW und reicht etwa so weit
   wie die Richtungsbestimmung (Abschnitt 4b).
4. **Strom ist unkritisch.** Schlafmodus ca. 0,9 mW (mit 2-Mikrofon-Wecker ca. 1,2 mW), Aktivmodus ca. 13 mW. Bei 1 h aktiv pro Tag
   hält eine 18650-Zelle rechnerisch ca. 8 Monate. Selbst ein Dauerbetrieb aller Mikrofone braucht
   nur ca. 0,3 Wh pro Tag (ca. 2 Wp Solarmodul für den Winter). Die 24-h-Anforderung ist also mit
   großer Reserve erfüllt. Der Schlafmodus erlaubt eine Zelle und ein Solarmodul in
   Postkartengröße.
5. **Die eigentlichen Risiken sind Fehlalarme und Wind.** Rasenmäher, Motorräder, Insekten,
   Flugzeuge und Windgeräusche am Mikrofon begrenzen das System. Deshalb sind Klassifikator,
   Windschutz und Testaufnahmen wichtiger als die Wahl des Chips.

## 2. Systemarchitektur

```
                 ┌────────────── Mikrofonträger (Pyramide P5, Apertur 25–30 cm) ──────────────┐
   M1..M4 (Ring, waagrecht)  M5 (oben, Mitte); Weckpaar M5 + M1   alle PDM, gemeinsamer Takt
                 └───────────┬─────────────────────────────────────────────────────────────────┘
                             │ 3 PDM-Datenleitungen (je 2 Mics L/R) + 1 Takt
                 ┌───────────▼───────────────────────────────────────────────┐
                 │ MCU (STM32U5, Cortex-M33 + MDF/ADF)                       │
                 │  Schlaf: ADF + LPDMA in Stop 2 → Ringpuffer SRAM4         │
                 │          alle 250 ms: GCC-PHAT M1/M5 + Harmonischenkamm  │
                 │          bei Verdacht: kleines CNN (log-Mel)               │
                 │  Aktiv:  MDF 5 Kanäle 16 kHz → SRP-PHAT → Tracking        │
                 └───────┬──────────────────────────────┬────────────────────┘
                         │ SPI/UART                     │
                   LoRa / LTE-M (Alarm,           Laderegler (MPPT) + LiFePO4/Li-Ion
                   Richtung, Konfidenz)           + Solarmodul 1–3 Wp
```

### Betriebsarten

| Modus | Mikrofone | Verarbeitung | Leistung (Schätzung) |
|---|---|---|---|
| Schlaf / Lauschen | M5 und M1 im Low-Power-Modus | ADF/MDF filtert und dezimiert 2 Kanäle in Stop 2 (prüfen, ob dafür 2 Filter in Stop 2 laufen; sonst M1 per MDF in Stop 1). Die CPU wird alle 250 ms für ca. 2–3 ms geweckt und rechnet zwei 4096-Punkt-FFTs. Daraus bildet sie (a) die GCC-PHAT-Spitze von M1/M5 im Band 0,8–6 kHz, über 1 s gemittelt, die über mehrere Sekunden an derselben Verzögerung stehen muss, und (b) den Kamm-Detektor auf dem Blattfolgeton (f0 von 80 bis 500 Hz). | ca. 1,2 mW |
| Verdacht | M5 | Kleines CNN (log-Mel-Spektrogramm 1 s) prüft, ob es eine Drohne ist oder etwas anderes (Mäher, Motorrad, Insekt, Flugzeug). | +0,04 mW im Mittel |
| Aktiv | M1–M5 High-Performance | SRP-PHAT je 256 ms, Kreuzspektren über 1 s gemittelt, Kalman-Tracking von Azimut und Elevation, laufende Klassifikation. | ca. 13 mW |
| Alarm | – | LoRa-Telegramm mit Zeit, Azimut, Elevation, Konfidenz und f0. Kein Audio. | < 0,1 mW im Mittel |

Die Rückkehr in den Schlafmodus erfolgt, wenn N Sekunden lang kein Kamm erkannt wurde.

## 3. Mikrofonanordnung (Simulation `sim/doa.py`)

Monte-Carlo-Rechnung mit 200 Richtungen je Punkt. Simuliert wurden das Signal einer Drohne mit
4 Rotoren, 50 % diffuser und 50 % unkorrelierter Lärm sowie SRP-PHAT auf einem 1°-Raster der
oberen Halbkugel. Der Wert der Mittelwertbildung (Median) liegt durch das Raster bei mindestens
0,3°.

Median-Winkelfehler bei 20 cm Apertur (größter Mikrofonabstand) und 16 kHz:

| SNR je Mic | Q4 eben | H6 eben | T4 Tetraeder | P5 Pyramide | O6 Oktaeder |
|---|---|---|---|---|---|
| −10 dB | 39° | 26° | 27° | 35° | 26° |
| −5 dB | 3,5° | 2,1° | 1,9° | 2,3° | 1,9° |
| 0 dB | 1,1° | 1,0° | 0,7° | 0,9° | 0,7° |
| +10 dB | 0,5° | 0,4° | 0,4° | 0,4° | 0,4° |

Median-Winkelfehler bei 0 dB in Abhängigkeit von der Apertur:

| Apertur | 5 cm | 10 cm | 20 cm | 30 cm | 50 cm |
|---|---|---|---|---|---|
| Q4 | 11,5° | 2,7° | 1,1° | 0,7° | 0,5° |
| P5 | 8,4° | 2,2° | 0,9° | 0,6° | 0,4° |
| T4 | 3,7° | 1,5° | 0,7° | 0,5° | 0,4° |

Folgerungen:

- **Dreidimensionale Anordnung statt ebener.** Ein ebenes Quadrat misst die Elevation nahe dem
  Horizont schlecht (Elevationsfehler 1,9° bei 5° Elevation gegenüber 0,45° bei P5). Gerade
  niedrig anfliegende Drohnen sind aber der wichtigste Fall. Außerdem kann eine ebene Anordnung
  oben und unten nicht unterscheiden.
- **Apertur 20–30 cm.** Unter 10 cm steigt der Fehler stark an. Über 30 cm bringt sie wenig und
  macht das Gerät groß und windanfällig. Die Laufzeit-Mehrdeutigkeit bei hohen Frequenzen
  (räumliches Aliasing) stört nicht, weil GCC-PHAT über das ganze Band mittelt.
- **Empfehlung P5** (4 Mikrofone im Quadrat, 1 Mikrofon oben in der Mitte, 25–30 cm). Sie ist
  mechanisch einfach (Mast, 4 Arme, Mittelstütze), misst die Elevation am Horizont gut, und M5
  oben ist das natürliche Weckmikrofon (frei, nicht abgeschattet). T4 ist bei 4 Mikrofonen
  gleichwertig oder besser, aber schwerer an einem Mast zu bauen. O6 hat keinen Vorteil gegenüber
  T4 und braucht 6 Kanäle (am MDF-Limit).
- **Abtastrate 16 kHz reicht** (Interpolation der Korrelation). 48 kHz bringt keine Verbesserung
  (0,9° gegenüber 0,9°) und kostet Strom und Rechenzeit.
- **Die Mikrofone frei aufstellen** (dünne Arme, kleiner Fuß, Windschutz aus Fell/Schaum), nicht
  in einem großen geschlossenen Gehäuse. Ein Gehäuse verfälscht die Laufzeiten oberhalb von
  ca. 1 kHz (Beugung).
- **Die Richtungsgenauigkeit bricht unterhalb von etwa −5 dB SNR je Mikrofon ein** (256-ms-Fenster).
  Mit 1 s Mittelung der Kreuzspektren verschiebt sich die Grenze um ca. 5 dB nach unten: Bei
  −10 dB beträgt der Fehler 4° statt 33° (`ergebnisse/doa_lang.md`).

## 4. Reichweite (Simulation `sim/reichweite.py`)

Modell: Kugelwelle plus Luftabsorption nach ISO 9613-1 (20 °C, 70 % Luftfeuchte). Bodeneffekt,
Wind, Turbulenz und Abschattung durch Gebäude sind nicht berücksichtigt; die Werte sind deshalb
Obergrenzen.

Annahmen zu den Quellen (Gesamtpegel der Töne in 1 m Abstand):

| Klasse | Pegel in 1 m | Blattfolgeton |
|---|---|---|
| Mini (< 250 g) | 72 dB | 330 Hz |
| Mittel (ca. 1 kg) | 80 dB | 200 Hz |
| Groß (ca. 5 kg) | 88 dB | 110 Hz |

Die Harmonischen fallen um 2,5 dB je Ordnung ab, die Linien sind um 2 % verbreitert (Rotoren
laufen nicht synchron). Der Detektor verwendet ein Spektrogramm mit 4 Hz Auflösung, mittelt über
1 s und summiert über einen Harmonischenkamm. Die Schwelle ist auf weniger als 1 Fehlalarm pro
Tag (rein statistisch) und 90 % Treffer ausgelegt.

| Drohne | Hintergrund | Detektion Schlaf (1 Mic) | Detektion Array P5 | Richtung ca. 1–2° | Richtung ca. 4° (1 s) |
|---|---|---|---|---|---|
| Mini | ländlich, Nacht, 30 dB(A) | 470 m | 710 m | 160 m | 270 m |
| Mini | Stadtrand, 48 dB(A) | 73 m | 130 m | 23 m | 40 m |
| Mittel | ländlich, Nacht, 30 dB(A) | 900 m | 1090 m | 390 m | 660 m |
| Mittel | ländlich, Tag, 40 dB(A) | 340 m | 460 m | 140 m | 240 m |
| Mittel | Stadtrand, 48 dB(A) | 144 m | 200 m | 56 m | 100 m |
| Mittel | Straße, 60 dB(A) | 37 m | 55 m | 14 m | 25 m |
| Groß | ländlich, Tag, 40 dB(A) | 630 m | 670 m | 255 m | 435 m |

Die vollständige Tabelle steht in `ergebnisse/reichweite.md`.

- Eine Verbesserung des Detektors um 6 dB verdoppelt die Reichweite etwa (Stadtrand: 144 m wird
  zu 273 m). Algorithmus, Integrationszeit und Klassifikator haben also den größten Hebel.
- Der Arraygewinn gegen diffusen Lärm liegt bei 20 cm Apertur unter 1 dB für Frequenzen unter
  300 Hz und bei ca. 6–7 dB über 1 kHz (`ergebnisse/reichweite.png`). Gegen Windgeräusche, die
  zwischen den Mikrofonen unkorreliert sind, hilft das Array dagegen voll (10·log N).
- **Lücke zwischen Detektion und Richtung:** Die Richtung per Breitband-SRP-PHAT reicht nur ca.
  40–70 % so weit wie die Detektion. Schließen ließe sich die Lücke mit schmalbandigem
  Beamforming nur auf den erkannten Harmonischen und einer Integration über mehrere Sekunden
  (z. B. MUSIC oder SRP auf den Kamm-Bins). Ein einfacher Versuch mit einer Spitzenmaske brachte
  in der Simulation noch keinen Gewinn. Das ist der nächste Simulationsschritt.

## 4b. Abgleich mit Messdaten: Wunderli et al. 2023 (Empa)

Quelle: J. M. Wunderli, J. Meister, O. Boolakee, K. Heutschi, *A Method to Measure and Model
Acoustic Emissions of Multicopters*, Int. J. Environ. Res. Public Health 2023, 20, 96.
Gemessen wurden drei Multicopter im reflexionsarmen Raum (5 Mikrofone in 1,5 m Abstand,
Abstrahlwinkel 10–120°, Drehzahl 20–100 %) und im Überflug (20–80 km/h, 6 m Höhe).

### Was das Paper für den Detektor liefert

| | Classic | XL | SSE |
|---|---|---|---|
| Bauart | Quadrocopter, 2,85 kg, Rotor 254 mm | Quadrocopter, 3,35 kg, Rotor 345 mm | Hexacopter, 0,76 kg, Rotor 127 mm |
| Referenzdrehzahl, Blattfolgeton | 5400 U/min, 180 Hz | 3800 U/min, 127 Hz | 12.100 U/min, 403 Hz |
| Schallleistung Lw (abgelesen, Abstrahlwinkel 60°) | ca. 98 dB(A) | ca. 97 dB(A) | ca. 94 dB(A) |
| entspricht Lp in 1 m | ca. 87 dB(A) | ca. 86 dB(A) | ca. 83 dB(A) |
| Mehrpegel im Vorwärtsflug gegenüber Schwebeflug bei gleicher Drehzahl | ca. 0 dB | ca. +10 dB | ca. +3 dB |

Die Terzspektren habe ich aus Fig. 3 und Fig. 6 abgelesen (Genauigkeit ca. ±3 dB). Sie stehen in
`sim/akustik.py` (`EMPA`). Für das SSE liegen Fig. 3b und Fig. 6 ca. 5 dB auseinander; ich habe
den niedrigeren Wert genommen.

Für den Detektor wichtige Befunde:

1. **Spektrum.** Oberhalb von ca. 500 Hz ist das Spektrum in Terzen fast flach (bis 8 kHz). Das
   meiste Leistung steckt bei 1–4 kHz und ist überwiegend breitbandig: Die Drehzahl-Normierung
   verbessert den Modellfit nur im Bereich der Töne unter 500 Hz. Mein erstes Modell (nur
   Harmonische, −2,5 dB je Ordnung) war für große Drohnen zu tonal und zu tieffrequent.
2. **Drehzahlstreuung.** Die Rotoren liefen selbst im Labor mit bis zu 15 % unterschiedlicher
   Drehzahl. Die Linien sind also breiter als die angenommenen 2 %. Ein schmalbandiger
   Kamm-Detektor verliert dadurch, bei 5 % bzw. 15 % Linienbreite ca. 20 % bzw. 40 % Reichweite.
3. **Pegel und Drehzahl.** Die Schallleistung steigt etwa mit 50·log10 des Drehzahlverhältnisses
   (+5…7 dB bei 1,2- bis 1,6-facher Drehzahl). Nutzlast und Wind machen eine Drohne also lauter.
4. **Richtwirkung.** Ein Multicopter strahlt nach unten am stärksten und zur Seite am schwächsten
   ab. Oberhalb von ca. 500 Hz liegt der Pegel in der Rotorebene ca. 5 dB unter dem bei 60°, nach
   unten (10°) ca. +3…5 dB darüber. Die Richtwirkung hängt kaum von Drehzahl und Flugzustand ab
   und lässt sich nach Heutschi et al. mit
   D(f,θ) = G(θ)/π · (arctan(5,8·(log10 f − 2,66)) + π/2) mit
   G(θ) = −0,0011θ² + 0,194|θ| − 4,9 beschreiben. Dabei ist θ = 90° − ζ, also für einen Detektor am
   Boden die **Elevation**, unter der er die Drohne sieht. Konsequenz: Eine weit entfernte, flach
   über dem Horizont stehende Drohne ist bis zu 5 dB leiser als eine steil darüber. Das ist jetzt
   in der Rechnung enthalten.
5. **Schwebeflug ist der leiseste Fall.** Für die Auslegung ist das konservativ.
6. **Messmethode** für die eigenen Prototyp-Messungen: Drohne schwebend oder auf einem Stativ,
   5 Mikrofone auf einem Bogen in 1,5 m Abstand, Lw = Lp + 14,51 dB. Die Drehzahl wird über die
   Nutzlast variiert. Für das unterste Mikrofon im Rotorabwind ist ein Hochleistungs-Windschutz
   nötig. Mit unserem Array lässt sich das direkt so nachbauen.

### Neu gerechnete Reichweiten (`sim/reichweite_empa.py`, `doa_empa.py`, `wecker2.py`)

Angegeben ist die horizontale Entfernung bei einer Drohne im Schwebeflug in 50 m Höhe, mit
Richtwirkung, Freifeld und 1 s Mittelung. „<“ bedeutet, dass die Drohne schon senkrecht über dem
Gerät zu leise ist.

| Drohne | Hintergrund | 1 Mic: Blattfolgeton-Linie | 1 Mic: Breitband ≥ −5 dB | 2 Mics kohärent (Wecker) ≈ Richtung 1,5° | Array 1 s, Richtung ca. 2,5° |
|---|---|---|---|---|---|
| Classic 2,85 kg | ländlich, Nacht | 390 m | 430 m | 610 m | 920 m |
| Classic | ländlich, Tag | 125 m | 225 m | 270 m | 410 m |
| Classic | Stadtrand | 30 m | 115 m | 135 m | 210 m |
| XL 3,35 kg | ländlich, Tag | 95 m | 210 m | 250 m | 380 m |
| XL | Stadtrand | < | 105 m | 125 m | 195 m |
| SSE 0,76 kg | ländlich, Nacht | 790 m | 320 m | 550 m | 860 m |
| SSE | ländlich, Tag | 300 m | 160 m | 230 m | 370 m |
| SSE | Stadtrand | 127 m | 80 m | 107 m | 176 m |
| SSE | Straße, 60 dB(A) | < | < | < | 47 m |

Die Tabelle beruht auf diesen Teilergebnissen:

- **Richtungsbestimmung mit dem Empa-Spektrum** (`doa_empa.py`, P5, 20 cm). Weil das Spektrum
  breitbandig ist, arbeitet SRP-PHAT ca. 5 dB besser als mit dem Harmonischen-Modell:
  - −10 dB SNR je Mikrofon: 1,5° Median im 256-ms-Fenster
  - −15 dB SNR je Mikrofon: 2,5° Median bei 1 s Mittelung (vorher 33° bzw. 43°)

  Damit ist die frühere „Lücke zwischen Detektion und Richtung“ aus Abschnitt 4 nicht mehr da.
- **Wecker mit 2 Mikrofonen** (`wecker2.py`; 20 cm Abstand, GCC-PHAT im Band 0,8–6 kHz, 1 s,
  1 % Fehlalarm je Entscheidung). Ab ca. −12 dB SNR je Mikrofon wird die Drohne zu 67 %
  erkannt, ab −10 dB zu 100 %. Er reicht damit so weit wie die Richtungsbestimmung mit 1,5°.
  Fehlalarme senkt er zusätzlich, weil er verlangt, dass die Verzögerung mehrere Sekunden stabil
  bleibt. Gerichtete Störquellen wie Straße oder Mäher erkennt er aber ebenfalls; der
  Klassifikator bleibt also nötig.
- **Array im Dauerbetrieb.** Das volle Array mit 1 s Mittelung reicht noch ca. 50 % weiter. Wer
  diese Reichweite auch beim Aufwecken will, schaltet das ganze Array periodisch ein, z. B. 1 s
  alle 10 s. Das kostet ca. 1,3 mW zusätzlich, verzögert den Alarm um höchstens 10 s und ist bei
  großem Solarmodul eine sinnvolle Option.

Folgerungen:

- Ein Harmonischen-Detektor allein ist für große Drohnen mit tiefem Blattfolgeton (unter ca.
  200 Hz) schwach. Für kleine, schnell drehende Drohnen ist er der beste Einzeldetektor.
- Erkennung und Klassifikation brauchen deshalb **beide Merkmale**: tonal (Blattfolgeton) und
  breitbandig mit Kohärenz (1–5 kHz).
- Das Signal liegt hauptsächlich bei 1–5 kHz. Dort hilft auch die Abschattung durch das Gehäuse
  (Abschnitt 1, Punkt 1) für eine Prüfung vorne/hinten. Der Arraygewinn erreicht dort seine vollen
  6–7 dB.
- Die erste Reichweitentabelle in Abschnitt 4 (Harmonischen-Modell) gilt damit nur noch als
  grobe Größenordnung. Maßgeblich ist diese Tabelle.

## 5. Bauteile

> **Stand Dezember 2026:** Die Elektronik ist in `ELEKTRONIK.md` neu ausgelegt: PSoC Edge E83 statt STM32U5
> (STM32U5 bleibt Sparvariante), 6 × IM72D128VV01, LoRaWAN mit Server-Fusion. Dieser Abschnitt ist der ältere Stand.

### Mikrofone

- **TDK T5838** (PDM, 68 dB(A) SNR, Low-Power 130 µA, High-Performance 330 µA, eingebaute
  Schallaktivitäts-Erkennung ab 20 µA).
- Alternativ **Infineon IM73D122** (73 dB SNR, also 5 dB weniger Eigenrauschen, dafür mehr Strom).
  Lohnt sich nur an sehr ruhigen Standorten: Bei 30 dB(A) Hintergrund ist das Eigenrauschen von
  ca. 26 dB(A) nicht mehr vernachlässigbar.
- Die eingebaute Schallaktivitäts-Erkennung des T5838 arbeitet mit einer Pegelschwelle. Eine
  entfernte Drohne liegt im Pegel unter dem Hintergrund und löst sie nicht aus. Deshalb nur als
  optionale „Stufe 0“ für Nahbereich oder sehr ruhige Standorte, nicht als Haupt-Wecker.

### Mikrocontroller

**Empfehlung: STM32U5** (z. B. U575/U585). Gründe:

- Der MDF hat 6 digitale Filter, also bis zu 6 PDM-Mikrofone synchron an einem Takt, ohne
  Codec-Baustein.
- Der ADF läuft in Stop 0/1/2 (laut RM0456; das Ablegen der Daten per LPDMA in SRAM4 in Stop 2
  ist noch zu verifizieren).
- Ruhestrom ca. 5 µA in Stop 2, ca. 19 µA/MHz im Betrieb.
- SRP-PHAT für 5 Mikrofone (10 Paare, 4096er FFT, 33.000 Rasterrichtungen) braucht auf dem M33
  in der Form der Simulation (8-fach interpolierte Korrelation) ca. 120 Mio. Zyklen/s, also zu
  viel. Mit parabolischer Interpolation statt 8-facher FFT und einem Raster, das von grob
  (5°) nach fein verfeinert wird, sind es geschätzt 20–40 % CPU bei 160 MHz. Das ist am Board zu
  messen.
- Die Schallaktivitäts-Erkennung des ADF ist laut RM0456 nicht bei allen U5-Varianten vorhanden.
  Sie wird hier aber nicht benötigt, weil der eigene Kamm-Detektor besser ist.

**Alternative mit mehr lokaler KI: Infineon PSoC Edge E84.** Er hat Cortex-M55 plus Ethos-U55-NPU
und eine stromsparende Always-on-Domäne mit eingebauter Schallaktivitäts-Erkennung. Er ist dann
sinnvoll, wenn sich zeigt, dass ein deutlich größeres Netz nötig ist (z. B. Unterscheidung
zwischen Drohnentypen). Der Strom der Always-on-Domäne ist noch nicht belegt (Datenblatt).

**Optionaler KI-Koprozessor: Syntiant NDP120.** Laut Hersteller ca. 280 µW für die
Schlüsselwort-Erkennung. Nur nötig, wenn der Klassifikator dauernd laufen soll und der STM32U5
dafür zu viel Strom braucht. Nach der Abschätzung in `ergebnisse/energie.md` ist das nicht der
Fall: Das kleine CNN kostet ca. 0,04 mW im Mittel, wenn es nur bei Verdacht läuft.

Nicht empfohlen:

- **ESP32-S3:** Der Schlafstrom bei laufender Audioaufnahme ist zu hoch.
- **nRF5340:** Er hat nur einen PDM-Kanal für 2 Mikrofone.
- **I2S/TDM-Mikrofone über SAI:** Der SAI läuft nicht in Stop-Modi. PDM über MDF/ADF ist für
  dieses Konzept der passende Weg.

### Funk

- **LoRa (SX1262):** Mittelwert ca. 0,02 mW bei Heartbeat alle 15 min und 20 Alarmen pro Tag.
- **LTE-M/NB-IoT:** ca. 0,5 mW im Mittel, wenn kein Gateway vorhanden ist.

### Stromversorgung

- **Li-Ion 18650** mit 1–3 Wp Solarmodul und MPPT-Laderegler mit geringem Ruhestrom (z. B. für
  Energy Harvesting ausgelegte Bausteine).
- **Bei Frost:** Li-Ion und LiFePO4 nicht unter 0 °C laden. Ladesperre über einen
  Temperatursensor vorsehen, oder LTO-Zellen bzw. einen Superkondensator als Puffer prüfen.

## 6. Energiebudget (`ergebnisse/energie.md`)

| Betriebsart | mittlere Leistung | Energie pro Tag | Laufzeit mit 18650 (10,8 Wh, 80 %) | Solar Winter (Reserve ×2) |
|---|---|---|---|---|
| Schlaf + 1 h/Tag aktiv | 1,4 mW (mit 2-Mikrofon-Wecker ca. 1,7 mW) | 35 mWh (ca. 41 mWh) | ca. 250 Tage* (ca. 210 Tage) | 0,25 Wp (ca. 0,3 Wp) |
| Schlaf + 4 h/Tag aktiv | 3,0 mW | 71 mWh | ca. 120 Tage* | – |
| Immer aktiv | 13 mW | 315 mWh | ca. 27 Tage | 2,1 Wp |

\* Die Selbstentladung der Zelle (2–3 % pro Monat) begrenzt die Laufzeit zusätzlich.

Der größte unsichere Posten ist der Strom von ADF, Taktquelle und LPDMA in Stop 2 (angenommen
150 µA). Er ist am Nucleo-Board in der ersten Woche zu messen.

## 7. Risiken und offene Punkte

1. **Quellpegel und Spektren realer Drohnen.** Mit den Empa-Daten (Abschnitt 4b) ist das jetzt
   für drei Multicopter von 0,8 bis 3,4 kg belegt. Weiterhin offen sind Drohnen unter 250 g
   (z. B. DJI Mini), deren Pegel deutlich niedriger liegen dürften, und Starrflügler. Diese mit
   dem Prototyp nach der Empa-Methode messen.
2. **Wind.** Er erzeugt Pegel unter 500 Hz, die den Blattfolgeton überdecken. Gegenmaßnahmen:
   Fell-Windschutz (ca. 20–30 dB Dämpfung bei Wind) und Wind-Erkennung über die geringe Kohärenz
   zwischen den Mikrofonen, damit Wind nicht als Signal gewertet wird.
3. **Fehlalarme** durch Rasenmäher, Motorroller, Generatoren, Insekten, Kleinflugzeuge und
   Hubschrauber. Gegenmaßnahmen: Klassifikator mit Trainingsdaten vom Standort, außerdem
   Plausibilitätsprüfungen auf den Richtungsverlauf (Elevation > 3°, Bewegung, f0-Schwankung beim
   Manövrieren).
4. **Entfernung.** Ein einzelner Knoten liefert nur die Richtung. Entfernung bzw. Position gibt es
   nur durch Kreuzpeilung mit 2 oder mehr Knoten (Zeitsynchronisation per GPS-PPS oder LoRa)
   oder grob über den Pegel bei bekannter Klasse (Faktor 2 unsicher).
5. **Mehrwege und Reflexionen** an Gebäuden und am Boden. Den Standort frei wählen und das
   Mikrofonarray mindestens ca. 1,5 m über dem Boden montieren.
6. **Datenschutz und Recht.** Audio nur flüchtig im RAM verarbeiten, nie speichern oder senden.
   Das Aufzeichnen nicht öffentlich gesprochener Worte ist nach § 201 StGB strafbar und
   DSGVO-relevant. Nur Merkmale und Ereignisse übertragen. Die passive Detektion selbst ist
   unproblematisch. Abwehrmaßnahmen sind es nicht.

## 8. Nächste Schritte

1. **Messplatz:** STM32U5-Nucleo mit 5 T5838 auf einer P5-Holzlehre (25 cm). Strom in Stop 2
   mit 1 und mit 2 Kanälen messen. Quellmessung einer eigenen Drohne nach der Empa-Methode
   (Abschnitt 4b, Punkt 6), danach Aufnahmen in 10/50/100/200 m Entfernung, um die
   Reichweitentabelle zu prüfen.
2. **Simulation erweitern:** schmalbandige Richtungsbestimmung auf den erkannten Harmonischen mit
   2–5 s Integration (Lücke zwischen Detektion und Richtung schließen). Einfluss von
   Positionstoleranzen (±1 mm) und Phasenstreuung der Mikrofone. Kreuzpeilung mit 2 Knoten.
3. **Detektor und Klassifikator:** Kamm-Detektor in C (CMSIS-DSP). Kleines CNN (log-Mel 40×32,
   ca. 30k Parameter, int8) zuerst auf dem PC mit eigenen und öffentlichen Daten trainieren.
4. **FEM-Toolchain** für die Mechanik, sobald das Gehäuse feststeht:
   - Eigenfrequenzen von Mast und Mikrofonarmen. Sie sollten nicht im Bereich 80–500 Hz liegen,
     damit Wind und Körperschall den Blattfolgeton nicht überdecken.
   - Thermik des Elektronikgehäuses in der Sonne: Akkutemperatur im Sommer, Laderegler.
   - Gegebenenfalls Festigkeit des Masts unter Windlast.

## Dateien

- `sim/akustik.py`: Ausbreitung (ISO 9613-1), A-Bewertung, Modelle für Hintergrund und Drohne,
  Geometrien.
- `sim/reichweite.py`: Detektions- und Richtungsreichweite, Arraygewinn
  → `ergebnisse/reichweite.{md,png}`
- `sim/doa.py`: Monte-Carlo-Simulation von SRP-PHAT (Geometrie, Apertur, SNR, Abtastrate,
  Elevation) → `ergebnisse/doa.{md,png}`
- `sim/doa_lang.py`: Mittelung über 1 s → `ergebnisse/doa_lang.md`
- `sim/pegeldifferenz.py`: Abschattung durch ein Kugelgehäuse (analytisch)
  → `ergebnisse/pegeldifferenz.{md,png}`
- `sim/energie.py`: Leistungsbudget → `ergebnisse/energie.md`
- `sim/reichweite_empa.py`: Reichweiten mit Empa-Spektren und Richtwirkung
  → `ergebnisse/reichweite_empa.{md,png}`
- `sim/doa_empa.py`: Richtungsfehler mit Empa-Spektrum → `ergebnisse/doa_empa.md`
- `sim/wecker2.py`: Detektionswahrscheinlichkeit des Weckers mit 2 Mikrofonen
  → `ergebnisse/wecker2.md`

Ausführen: `cd sim && python3 reichweite.py` usw. Benötigt numpy, scipy und matplotlib.
`doa.py 200` läuft ca. 7 min.

### Quellen (Bauteildaten)

- [TDK T5838 Produktseite](https://invensense.tdk.com/products/digital/t5838/),
  [Pressemitteilung T5838](https://invensense.tdk.com/news-media/tdk-introduces-worlds-lowest-power-PDM-microphone-with-acoustic-activity-detect/)
- [STM32U5 RM0456 – ADF](https://stm32.dirba.io/rm0456-stm32u5/40-audio-digital-filter-adf/),
  [AN5795 MDF/ADF](https://www.st.com/resource/en/application_note/an5795-sound-capture-with-multifunction-digital-filter-on-stm32u5-series-stmicroelectronics.pdf)
- [Syntiant NDP120 (Hackster)](https://www.hackster.io/news/syntiant-s-ndp120-deep-learning-chip-offers-a-25x-performance-boost-for-always-on-applications-ad648bc51cd4)
- [Infineon PSoC Edge E84 Produktbrief](https://www.infineon.com/assets/row/public/documents/30/45/infineon-psoc-edge-e84-productbrief-en.pdf),
  [CNX-Übersicht](https://www.cnx-software.com/2024/04/19/infineon-psoc-edge-e81-e83-e84-cortex-m55-m33-mcu-machine-learning-iot-consumer-industrial-applications/?amp=1&noamp=mobile)
- Drohnenakustik: Wunderli et al. 2023, [doi:10.3390/ijerph20010096](https://doi.org/10.3390/ijerph20010096) (Messdaten für Abschnitt 4b);
  [TU Delft Überflugmessungen](https://repository.tudelft.nl/file/File_fd8ff51b-a695-4ee7-9b49-11ee87791313),
  [EAA Forum Acusticum 2025](https://dael.euracoustics.org/confs/fa2025/data/articles/000137.pdf)
