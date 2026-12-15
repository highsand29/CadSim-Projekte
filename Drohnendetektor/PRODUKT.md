# Akustischer Drohnendetektor als Produkt – Produktkonzept und Hardware-Entwurf (Stand 12.12.2026)

Grundlage: `KONZEPT.md` (Technik, Simulationen, Abgleich mit den Empa-Messungen). Die Markt- und
Preisangaben unten stammen aus einer kurzen Web-Recherche und sind Richtwerte, keine Marktstudie.

---

> **Update 13.12.2026:** Als Gehäuseform wird jetzt eine Pyramide mit 35° Neigung und 9 Mikrofonen (K9)
> empfohlen statt der flachen Scheibe: Schnee rutscht ab, die Richtung wird etwa doppelt so genau bestimmt, und der Mikrofonstab entfällt.
> Siehe `GEHAEUSE.md`. Der Hardware-Entwurf unten beschreibt noch die Scheibe.

> **Update 15.12.2026:** Kostenziel ≤ 200 € Verkaufspreis für ein flächendeckendes Netz: siehe `KOSTEN.md`
> (Klapp-Knoten mit A-Rahmen, Herstellkosten 60–75 €, LoRa-Mesh statt Mobilfunk in jedem Knoten).

## 1. Zusammenfassung

- **Empfehlung:** Das Produkt ist ein **autarkes, funkvernetztes Sensornetz zum Schutz von
  Geländegrenzen** für Gewerbe und kleinere Infrastruktur, z. B. Solarparks, Umspannwerke,
  Firmen- und Logistikgelände, Höfe, Veranstaltungsflächen. Es ist kein Einzelgerät für
  Privatleute.
- **Leistungsversprechen:**
  - Es braucht kein Kabel und keinen Strom. Montage am Zaun- oder Laternenpfahl in 15 min.
  - Jeder Knoten peilt die Drohne an. Zwei Knoten zusammen liefern ihre Position.
  - Drohnen, die ihre Fernidentifikation senden (EU-Pflicht für Klasse C1–C3), werden über diese
    erkannt und als „gemeldet“ eingestuft. Alarm gibt es vor allem bei Drohnen ohne Kennung.
  - Audio wird nie gespeichert.
- **Abgrenzung zum Wettbewerb:** Squarehead (128 Mikrofone, Militär) ist zu teuer. Neuron
  Soundware (ca. 100–150 € je Sensor, aber Netzstrom und Jetson-Server) braucht Infrastruktur.
  Wir bieten Autarkie, Peilung je Knoten und die Kombination mit der Fernidentifikation in einem
  günstigen Gerät.
- **Bauform:** Statt Mikrofonen auf Armen eine **steife Scheibe von ca. 32 cm Durchmesser**,
  deren Oberseite ein Solarmodul ist. 4 Mikrofone sitzen bündig im Rand, das 5. auf einem
  Mittelstab ca. 11 cm über der Scheibe. Die Anordnung ist damit akustisch dieselbe Pyramide P5
  wie in der Simulation. Die Scheibe hat keine Armresonanzen, das Modul liefert bis ca. 11 Wp (siehe `ENERGIEBILANZ.md`), und
  der Mast ist die Halterung.
- **Herstellkosten:** ca. 110–150 € je Knoten bei 1000 Stück (ohne Werkzeugkosten).
  Verkaufspreis ca. 600–900 € je Knoten plus Gateway und Software-Abo.
- **Ehrliche Grenze:** Tagsüber in normaler Umgebung beträgt die Reichweite ca. 150–250 m je
  Knoten. Das schützt keine Flughäfen, aber Gelände bis zu einigen Hektar. Für 1 km Zaunlänge
  braucht man ca. 6–10 Knoten.

## 2. Marktsegmente im Vergleich

| | Privat / Kleingewerbe | Gewerbe / Infrastruktur (Empfehlung) | Behörden / Forschung |
|---|---|---|---|
| Typischer Bedarf | „Wer fliegt über mein Grundstück?“ | Sicherheit auf der Geländegrenze, Nachweis gegenüber Versicherung oder Behörde, Frühwarnung | Erprobung, Sensorfusion, Lagebild |
| Zahlungsbereitschaft (Annahme) | 150–400 € einmalig | 500–1500 € je Knoten + Abo | hoch, aber Kleinmengen und lange Vergabeverfahren |
| Passt die Reichweite? | knapp: an der Straße 30–70 m, Fehlalarme ärgern stark | ja, bei Planung der Knotendichte | ja |
| Technischer Vorteil autark/solar | gering (Steckdose vorhanden) | **groß** (weite Flächen ohne Kabel) | mittel |
| Wettbewerb | kaum Geräte, aber Smartphone-Apps für die Fernidentifikation sind kostenlos | RF/Radar-Systeme ab ca. 5–50 k€; akustisch Neuron Soundware | etablierte Rüstungs- und Sicherheitsanbieter |
| Aufwand für uns | App, Support, Endkundenhaftung, Masse | Gateway, Dashboard, Pilotkunden | Zertifizierungen, Ausschreibungen |
| Einstufung | später als abgeleitetes Produkt | **erster Markt** | über Kooperationen oder Forschungsprojekte |

Begründung der Empfehlung: Der Vorteil „autark und vernetzt“ zählt nur dort, wo große Flächen ohne
Strom und Netzwerk abzudecken sind. Die begrenzte Reichweite akustischer Erkennung lässt sich dort
durch die Zahl der Knoten ausgleichen. Gewerbekunden kaufen außerdem Systeme mit Abo, was
Software-Updates (Klassifikator) finanziert.

Erste Schritte für die Marktprüfung: 10–15 Gespräche mit Betreibern von Solarparks und
Umspannwerken, Werkschutz, Sicherheitsdienstleistern und Errichtern von Sicherheitstechnik. Die
Errichter sind wahrscheinlich der beste Vertriebsweg. Fragen dafür: Wie oft gibt es Überflüge?
Was passiert heute? Wer bezahlt? Welche Fehlalarmrate wird akzeptiert?

### Wettbewerb und Referenzen

| Anbieter | Ansatz | Preis | Bemerkung |
|---|---|---|---|
| Squarehead Discovair G2+ | 128 Mikrofone + Kamera, akustisch | auf Anfrage, Militärbeschaffung | ITAR-frei, CE; Zielgruppe Militär |
| Neuron Soundware Sound Shield | KI-Akustik, Sensoren mit 1 W, Auswertung auf Nvidia Jetson | **100–150 € je Sensor** | zuerst Umspannwerke (Doppelnutzung zur Trafoüberwachung). Peilung je Sensor wird nicht beschrieben. Netzstrom. |
| DJI AeroScope und andere RF-Detektoren | Funk-/Protokollauswertung | oft im 4- bis 5-stelligen Bereich | erkennt nur bestimmte Hersteller bzw. Protokolle |
| Apps für die Fernidentifikation (Smartphone) | Bluetooth- und WLAN-Empfang | kostenlos | nur Drohnen, die eine Kennung senden; kein Dauerbetrieb |

Unser Platz ist zwischen den Apps für die Fernidentifikation (kostenlos, aber blind für Drohnen
ohne Kennung) und RF- oder Radar-Systemen (teuer, Netzstrom). Neuron Soundware zeigt, dass
Kunden akustische Sensoren zu ca. 150 € ernst nehmen. Es zeigt aber auch, dass der Preis je
Sensor niedrig sein muss.

## 3. Produktanforderungen (Lastenheft-Entwurf)

### Funktionen

| Nr. | Anforderung | Ziel |
|---|---|---|
| F1 | Erkennen von Multicoptern am Geräusch | P_d ≥ 90 % für Drohnen ab 0,7 kg in 150 m Entfernung bei 40 dB(A) Hintergrund |
| F2 | Peilung Azimut und Elevation | ≤ 3° RMS bei SNR ≥ −10 dB je Mikrofon |
| F3 | Position aus ≥ 2 Knoten (Kreuzpeilung) | ≤ 10 % der Entfernung |
| F4 | Empfang der Fernidentifikation (Bluetooth und WLAN, ASTM F3411 / EN 4709-002) und Zuordnung zur Peilung | „gemeldet / nicht gemeldet“ |
| F5 | Alarm per Funk | ≤ 3 s nach der Erkennung |
| F6 | Fehlalarmrate | ≤ 1 pro Knoten und Woche nach 2 Wochen Lernphase am Standort |
| F7 | Ausrichtung automatisch: Neigung über Beschleunigungssensor, Nordrichtung über Magnetometer, App-Korrektur mit einer Referenzdrohne | Restfehler ≤ 3° |
| F8 | Firmware-Updates über Funk, Klassifikator als austauschbares Modell | – |
| F9 | Datenschutz: kein Audio speichern oder senden, nur Ereignisse und Merkmale | DSGVO- und § 201 StGB-konform |

### Umgebung und Betrieb

| Nr. | Anforderung | Ziel |
|---|---|---|
| U1 | Temperatur | −20…+55 °C Betrieb, Laden nur 0…45 °C |
| U2 | Schutzart | IP65, Mikrofone hinter akustischen Membranen (Gore-Vents, < 2 dB Einfügedämpfung) |
| U3 | Wind | arbeitsfähig bis 8 m/s, überlebt 30 m/s Böen |
| U4 | Autarkie | 7 Tage ohne Sonne mit vollem Betrieb. Ganzjährig in Deutschland ohne Netz. |
| U5 | Lebensdauer | 5 Jahre, Akku tauschbar |
| U6 | Montage | Rohrschelle 40–60 mm, Höhe ≥ 2 m. Montagedauer ≤ 15 min mit App. |
| U7 | Konformität | CE (RED 2014/53/EU inkl. EN 18031 Cybersicherheit), RoHS, WEEE, Batterieverordnung (EU) 2023/1542 |

Gesondert prüfen: Die Delegierte Verordnung zur RED-Cybersicherheit gilt seit 01.08.2025. Für
die Verwaltung und den Funk ist die EN 18031-1 einzuplanen.

## 4. Hardware-Entwurf

### 4.1 Bauform „Scheibe“ statt „Arme“

Eine Handrechnung für Kragarme von 15 cm mit 5–15 g Mikrofonplatine und Windschutz an der Spitze
ergibt folgende erste Eigenfrequenzen:

| Arm | Eigenfrequenz f1 |
|---|---|
| CFK-Rohr 10×8 mm | 200–315 Hz |
| Alu-Rohr 10×8 mm | 160–245 Hz |
| GFK 8×6 mm | 80–130 Hz |

Das ist **genau der Bereich des Blattfolgetons**. Der Wind regt die Arme an, sie schwingen, und
die Mikrofone (Beschleunigungsempfindlichkeit, Körperschall) liefern Störlinien, die einem
Drohnenton ähneln. Arme bräuchten f1 > 600 Hz und Dämpfung, also dicke kurze Rohre. Das macht sie
schwer und windanfällig.

Vorschlag: eine **Scheibe** (Ansicht von der Seite):

```
                         ● M5  (auf Stab, 11 cm über der Scheibe, Windschutzkappe)
                         │
     ●M1 ════════════════╪════════════════ M3●   ← Solarmodul als Deckel, Ø ca. 32 cm
         ╲  Elektronik / Akku (unter dem Modul, wärmegetrennt)  ╱
          ╲_____________________________________________________╱
                         ║  Rohrschelle / Mast
   M1..M4: bündig im senkrechten Rand, um 90° versetzt, hinter akustischer Membran
```

- Die Geometrie ist dieselbe Pyramide P5, Apertur 30 cm. Die Simulationen in `KONZEPT.md`
  gelten, ohne die Beugung an der Scheibe (siehe Risiken).
- Die Scheibe ist sehr steif, die ersten Eigenfrequenzen liegen deutlich über 1 kHz (mit der
  FEM-Toolchain prüfen). Der Mittelstab ist kurz und dick (z. B. GFK Ø 16 mm, f1 ≫ 500 Hz).
- **Solar:** ca. 0,078 m² Fläche ergeben bei 70 % Zellbelegung ca. 11 Wp (`ENERGIEBILANZ.md`; nötig sind nur 1–2 Wp). Das reicht für **Dauerbetrieb des
  vollen Arrays** einschließlich zyklischem Empfang der Fernidentifikation, auch im Winter. Der
  Schlafmodus bleibt als Reserve bei langen Schlechtwetterphasen und für eine Akku-Variante.
- Die Randmikrofone schauen zur Seite: kein Schnee und kein Wasser auf der Membran.
- **Windschutz:** glatter Rand, offenporiger Schaumstoffring bzw. Akustikvlies vor den
  Membranen, Kappe auf M5.

### 4.2 Blockschaltbild

```
 M1..M5 T5838 (PDM) ──3 Datenleitungen + Takt──► STM32U585 (M33, MDF/ADF, 2 MB Flash)
                                                   │  SPI          │ UART           │ I2C
                               ┌───────────────────┘               │                │
                          SX1262 LoRa                  ESP32-C3 (Fernidentifikation:  IMU: Beschl. + Magnetometer
                          (868 MHz, Alarm)             BLE-Scan + WLAN-Beacon,        (Neigung, Nordrichtung,
                          optional LTE-M-Modul         zyklisch eingeschaltet)        Manipulationserkennung)
                                                                                     Temperatursensor (Akku)
 Solarmodul ≤ 11 Wp ─► MPPT-Laderegler (z. B. bq25798 oder SPV1050-Klasse) ─► LiFePO4 4× 18650 (ca. 20 Wh)
                                                                    └► 3,3 V Buck (geringer Ruhestrom) + 1,8 V LDO für die Mikrofone
 optional: GNSS (Knotenposition bei Montage, Zeit) – oder Position per App
```

Entscheidungen:

- **LiFePO4 statt Li-Ion.** Höhere Temperaturreserve (Sommer unter einem dunklen Modul) und lange
  Lebensdauer. Laden nur oberhalb von 0 °C, gesteuert über den Temperatursensor. Der Akku wird nach der
  längsten Frostperiode ausgelegt (München 2015–2020: 13 Tage ohne Laden): 20–25 Wh, dazu Akkuheizung aus
  Solarstrom. Siehe `ENERGIEBILANZ.md`.
- **ESP32-C3 nur zyklisch.** Das WLAN-Empfangsteil braucht ca. 60–90 mA. Er läuft z. B. 2 s alle
  20 s, also ca. 10–20 mW im Mittel, und nach einer akustischen Erkennung dauerhaft. Mit
  11 Wp Solar ist das tragbar, bei reinem Akkubetrieb nicht.
- **GNSS optional.** Position und Nordrichtung lassen sich bei der Montage per Smartphone-App
  setzen. Das spart ca. 5 € und Strom.

### 4.3 Stückliste und Herstellkosten (Schätzung bei 1000 Stück)

| Baugruppe | Teile | € je Knoten |
|---|---|---|
| Mikrofone | 5× TDK T5838 (Farnell 1000+: ca. 1,27 €) | 6,5 |
| Rechner | STM32U585 | 7 |
| Funk | SX1262-Modul inkl. Antenne | 8 |
| Fernidentifikation | ESP32-C3-Modul | 2,5 |
| Sensorik | IMU (Beschl. + Magnetometer), Temperatur, EEPROM | 3 |
| Energie | MPPT-Lader, Buck/LDO, Schutzbeschaltung | 5 |
| Akku | 4× LiFePO4 18650 (ca. 20 Wh) + Halter, Heizfolie | 13 |
| Solarmodul | bis 11 Wp, rund oder segmentiert, Sonderform (Annahme) | 12–20 |
| Leiterplatten | Hauptplatine 4-lagig, 5 Mikrofonplatinen, Flexkabel/Stecker | 10 |
| Gehäuse | 2–3 Spritzgussteile (UV-stabil ASA/PC), Mittelstab, Dichtungen | 10–15 |
| Akustik | 5× Gore-Vent, Windschutzschaum, Kappe | 8 |
| Montage | Rohrschelle Edelstahl, Schrauben | 4 |
| Bestückung und Endprüfung | SMT, Akustik-Endtest (Lautsprecher-Chirp in Prüfbox), Kalibrierung, Verpackung | 15–20 |
| **Summe** | | **ca. 100–120 €, mit Reserve 110–150 €** |

Einmalkosten (grob):

| Posten | Kosten |
|---|---|
| Spritzgusswerkzeuge | 25–60 k€ |
| CE/RED-Prüfungen inkl. EN 18031 | 15–30 k€ |
| Sonderform Solarmodul (Mindestmenge) | 5–10 k€ |
| Prüfbox für den Akustik-Endtest | 3–5 k€ |

Für eine Kleinserie von 20–50 Stück: Gehäuse aus 3D-Druck (ASA) bzw. Fräsen und ein rechteckiges
Standard-Solarmodul. So entsteht kein Werkzeug, bis der Markt bestätigt ist.

### 4.4 Gateway und Software

- **Gateway:** handelsübliches LoRaWAN-Gateway (ca. 150–300 €). Oder eigene LoRa-Punkt-zu-Punkt-
  Verbindung zu einem Raspberry-Pi-Gateway mit LTE.
- **Server bzw. Dashboard:** Karte mit Peilstrahlen und Schnittpunkten, Liste der gemeldeten
  Drohnen (aus der Fernidentifikation), Alarmierung per App, SMS oder E-Mail, Ereignisprotokoll
  als Nachweis.
- **Firmware auf dem Knoten:** Detektion, SRP-PHAT, Tracking, Klassifikator (int8-CNN),
  Verknüpfung mit der Fernidentifikation (Peilung gegen die gemeldete Position).
- **Datenschutz:** Die Fernidentifikation enthält die Position des Piloten und Kennungen, also
  personenbezogene Daten. Speicherfrist und Zweck sind festzulegen. Das Auftragsverarbeitungs-
  Konzept sollte juristisch geprüft werden.

### 4.5 Energiebudget im Produkt (Dauerbetrieb, Annahmen)

| Verbraucher | mW |
|---|---|
| 5 Mikrofone High-Performance | 3,0 |
| MCU mit SRP-PHAT, ca. 30 % Auslastung (Rest Stop) | ca. 4 |
| ESP32-C3 zyklisch (10 %) | ca. 10–20 |
| LoRa, IMU, Regler | ca. 0,5 |
| **Summe** | **ca. 18–28 mW, also 0,45–0,7 Wh pro Tag** |

Nach der stündlichen PVGIS-Simulation (`ENERGIEBILANZ.md`) reichen horizontal in Hamburg 1–2 Wp für 0 Ausfälle.
Die Scheibe liefert ca. 11 Wp. Kritisch sind nicht die Fläche, sondern Frost-Ladesperre, Schnee und Akkugröße.

## 5. Technische Risiken des Produkts und Gegenmaßnahmen

| Risiko | Gegenmaßnahme |
|---|---|
| Beugung an der Scheibe verändert die Laufzeiten oberhalb von ca. 1 kHz | Richtungsabhängige Laufzeittabelle statt Freifeldmodell: einmal je Bauform im reflexionsarmen Raum oder per BEM-Rechnung bestimmen, in der Firmware hinterlegen |
| Sonnenerwärmung: Modul ca. 70 °C, Akku darunter | Akku räumlich getrennt im Unterteil, Luftspalt oder Isolation. Mit der FEM-Toolchain thermisch rechnen (Falltyp Thermik), Ladesperre über 45 °C |
| Windgeräusch am Rand | Form im Windkanal bzw. im Freifeld testen, Wind-Erkennung über die Kohärenz zwischen den Mikrofonen |
| Fehlalarme | Lernphase am Standort, Ausschlusszonen (Richtungen von Straße oder Mäher), Abgleich mit der Fernidentifikation |
| Ausrichtungsfehler durch Stahlmast (Magnetometer) | Kalibrierung per App mit einer gemeldeten Drohne (Fernidentifikation liefert die wahre Position, also eine automatische Nachkalibrierung im Betrieb) |
| Membranen verschmutzen oder vereisen | Messung der Mikrofonempfindlichkeit untereinander im Betrieb (Diagnose), Wartungshinweis |
| Herstellkosten des Sonder-Solarmoduls | Für Kleinserie ein Standardmodul als Deckelaufsatz |
| Recht: Kunden wollen „Abwehr“ | Produkt klar als Detektion bzw. Meldesystem positionieren, keine Störsender (in DE verboten) |

## 6. Nächste Schritte (Vorschlag)

1. **Marktprüfung:** 10–15 Gespräche mit Zielkunden und Errichtern (Fragen siehe Abschnitt 2).
   Ergebnis: Segment und Preisrahmen bestätigen.
2. **Funktionsmuster (Hardware v0):** Nucleo-U585 plus 5 T5838-Breakouts auf einer gefrästen
   Holz- oder Alu-Scheibe mit 32 cm Durchmesser und Mittelstab. Messungen: Stromaufnahme,
   Drohnenaufnahmen nach der Empa-Methode, Feldtest 10–300 m, Peilfehler gegen die
   GPS-Position der Drohne.
3. **Simulation bzw. FEM:**
   - Thermik des Gehäuses unter dem Solarmodul (Toolchain).
   - Eigenfrequenzen von Scheibe und Mittelstab (Toolchain).
   - Beugung an der Scheibe für die Laufzeittabelle. Das braucht einen Akustik-Löser (BEM); das
     kann unsere CalculiX-Toolchain nicht. Alternativ messen.
4. **Hardware v1:** eigene Platine, 3D-gedrucktes Gehäuse, Gore-Vents. 10 Stück für 2–3
   Pilotkunden.
5. **Software:** Gateway und Dashboard (zuerst einfach: Karte und Alarmliste), Klassifikator mit
   Pilotdaten trainieren.
6. **Vor einer Serie:** CE/RED-Vorprüfung, Werkzeugentscheidung, Schutzrechtsrecherche (es gibt
   Patente zur akustischen Drohnendetektion; US 12,106,674 B1 tauchte in der Recherche auf, Inhalt
   ungeprüft. Freedom-to-Operate prüfen lassen).

## Quellen

- Neuron Soundware Sound Shield: [The Next Web, 16.06.2026](https://thenextweb.com/news/neuron-soundware-sound-shield-acoustic-drone-detection-czech-ai)
- Squarehead Discovair G2+: [cuashub.com](https://cuashub.com/product/discovair-g2/), [Robin Radar Blog: Acoustic sensors](https://www.robinradar.com/blog/acoustic-sensors-drone-detection)
- Fernidentifikation EU: [EASA Easy Access Rules UAS](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-unmanned-aircraft-systems?page=19), [DJI: Remote ID in der EU](https://enterprise-insights.dji.com/blog/navigating-remote-id-compliance-for-drone-operations-in-the-eu)
- Preis T5838: [Farnell](https://de.farnell.com/en-DE/tdk/mmict5838-00-012/mems-microphone-85deg-c-lga-cav/dp/4717225)
- Akustische Membranen: [Gore GAW334 Datenblatt](https://www.gore.com/sites/g/files/ypyipe116/files/2017-01/GORE-Acoustic-Vent-GAW334-Datasheet-en.pdf), [Gore Acoustic Vents Industrie](https://www.gore.com/node/34862)
- Rechtliches (Ratgeber, nicht verbindlich): [drohnen.de: Drohnenabwehr privat](https://www.drohnen.de/68414/drohnenabwehr-privat/), [Bundestag WD 5 – 084/25](https://www.bundestag.de/resource/blob/1117058/WD-5-084-25.pdf)
- Patent (Inhalt ungeprüft): [US 12,106,674 B1](https://patentsgazette.uspto.gov/week40/OG/html/1527-1/US12106674-20241001.html)
