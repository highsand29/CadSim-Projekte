# Kosten: Sensorknoten für ein flächendeckendes Netz (Ziel ≤ 200 € Verkaufspreis)

Stand 2026-12-15. Ziel: verteiltes, redundantes Sensornetz über Hunderte km². Verkaufspreis je Knoten höchstens etwa 200 €.
Untersucht: die größten Kostentreiber, wie man sie vermeidet, und der vorgeschlagene Klapp-Knoten
(Platte 50 × 50 cm mit Solarzellen, 2 ausklappbare Stützen 50 cm, Dreieck mit 90° am Giebel).
Preise aus Web-Recherche und Distributorlisten, Stand Ende 2026. Sie sind Richtwerte und durch Angebote zu ersetzen.

## Kurzfazit

1. **Zielherstellkosten 70–85 € je Knoten**, damit 200 € Verkaufspreis eine gesunde Marge lassen.
   Der bisherige Entwurf lag bei 100–150 €. Erreichbar ist **etwa 65–80 €** (Abschnitt 3; mit den Mikrofonen aus `MIKROFON.md`).
2. **Die größten Kostentreiber und ihre Hebel:**
   - **Solarmodul:** Eine vollflächig belegte 50-cm-Platte wäre ein 45–50-Wp-Modul für 25–40 €.
     Nötig sind nur **5–10 Wp** für 4–8 €. Den Rest der Platte aus billigem Plattenmaterial fertigen.
   - **Mobilfunk in jedem Knoten:** Modul 12–20 € plus SIM. Stattdessen **LoRa-Funk zwischen den Knoten (Mesh, 3–4 €)**
     und nur wenige Gateway-Knoten mit Mobilfunk.
   - **Endprüfung mit akustischer Kalibrierung jedes Geräts** (15–20 €): Stattdessen kalibriert sich das Gerät
     im Feld selbst mit dem eingebauten Prüflautsprecher. Am Bandende bleibt nur ein automatischer 30-s-Test.
   - **Akku mit Heizung für die Frostperiode** (13 €) bzw. **Mikrofone vom Markenhersteller, FPGA, Stecker,
     Mikrofonplatinen, Gore-Membranen:** jeweils 3–10 € einsparbar (Abschnitt 3).
3. **Wichtiger als der Gerätepreis sind die Kosten pro km².** Sie hängen quadratisch von der Reichweite ab.
   Ein Knoten mit dauerhaft aktivem 6-Mikrofon-Array (310 m) braucht nur **die Hälfte der Knoten**
   wie einer, der nur mit 2 Mikrofonen lauscht (210 m). Pro 100 km² sind das **190 statt 335 k€**.
   Selbst ein 300-€-Knoten mit großem Array ist pro Fläche billiger als ein 150-€-Knoten mit kleinem.
   **Mikrofone sind der billigste Weg zu mehr Reichweite** (0,40 € je Stück).
4. **Der Klapp-Knoten ist eine sehr gute Grundform:** kein Mast, schnelle Montage, flach verpackt,
   45° Neigung gegen Schnee, rechteckiges Standardmodul. Die große Apertur (bis 87 cm) ergibt **die beste
   Winkelauflösung aller bisher untersuchten Formen**, etwa doppelt so gut wie das Satteldach.
   **Haupt-Risiko ist die Bodennähe:** Schnee, Gras, Tiere, Diebstahl, Bodenreflexion (Abschnitt 4).
5. **6 Mikrofone reichen.** 8 bringen nur 9 % mehr Reichweite, erfordern aber einen zusätzlichen Baustein (FPGA oder
   größerer Prozessor). Mit 6 Mikrofonen erledigt der STM32U5 die Umwandlung der Mikrofonsignale in Hardware.

## 1. Was der Verkaufspreis erlaubt

| Posten | Anteil am Verkaufspreis 200 € |
|---|---|
| Herstellkosten (Material, Bestückung, Test, Verpackung) | 70–85 € |
| Einmalkosten umgelegt (Werkzeuge, Zulassung) bei 5000 Stück | 8–15 € |
| Garantie, Ausfälle, Ersatz | 8–10 € |
| Vertrieb, Support, Software/Server, Entwicklung, Gewinn | Rest, etwa 90–110 € |

Bei Verkauf über Errichter oder Händler (deren Marge 20–35 %) muss das Gerät nochmals 10–15 € billiger werden.

## 2. Wo die Kosten im bisherigen Entwurf lagen

Bisherige Stückliste (`PRODUKT.md` 4.3, 1000 Stück): 100–120 €, mit Reserve 110–150 €.

| Rang | Posten | bisher | Ursache |
|---|---|---|---|
| 1 | Bestückung und Endprüfung mit Akustik-Kalibrierung | 15–20 € | Prüfbox, Minuten pro Gerät |
| 2 | Solarmodul in Sonderform | 12–20 € | Sonderzuschnitt, kleine Menge |
| 3 | Gehäuse, 2–3 Spritzgussteile, Mittelstab | 10–15 € | Mast-Kopf mit vielen Teilen |
| 4 | Akku 4 × LiFePO4 + Heizfolie | 13 € | Frost-Ladesperre: Akku muss eine ganze Frostperiode überbrücken |
| 5 | Leiterplatten, 5 Mikrofonplatinen, Flexkabel und Stecker | 10 € | Stecker und Zusatzplatinen |
| 6 | Akustik: Gore-Membranen, Windschutz | 8 € | Markenteile, 1,5 € je Öffnung |
| 7 | Funk (LoRa-Modul) + Remote-ID-Empfänger | 10,5 € | fertige Module |
| 8 | Prozessor | 7 € | STM32U585, größte Variante |
| 9 | Mikrofone | 6,5 € | T5838 für alle 5 |
| – | **Bei Mobilfunk in jedem Knoten zusätzlich** | 22–35 € | LTE-M-Modul 12–20 €, SIM 10 € für 10 Jahre, Antenne |

## 3. Kostengünstige Stückliste für den Klapp-Knoten (Schätzung bei 5000 Stück)

| Baugruppe | Lösung | € |
|---|---|---|
| Mikrofone | 6 × Infineon IM72D128VV01 (ca. 1,2–1,5 €), alle gleich, Array dauerhaft aktiv; Begründung in `MIKROFON.md`. Sparvariante: 2 × T5838 + 4 × einfache PDM-Mikrofone, 4,5 € | 7–9 |
| Prozessor | STM32U5 kleine Variante; 6 Mikrofone über die Hardware-Filter (MDF), kein FPGA. Neuer Stand `ELEKTRONIK.md`: PSoC Edge E83 (+5 € mit 6-Lagen-Platine), STM32U5 als Sparvariante | 4 |
| Funk | LoRa-Chip SX1262 direkt auf der Platine, Leiterbahnantenne oder Draht in der Stütze | 4 |
| Remote-ID-Empfänger | ESP32-C3-Modul (Wi-Fi + Bluetooth); dient auch für die Einrichtung per Smartphone | 2 |
| Lage | Beschleunigung + Magnetometer (Ausrichtung automatisch) | 1,5 |
| Energie | MPPT-Lader, Regler, Schutz | 2,5 |
| Akku | 2–3 × LiFePO4 18650 (10–15 Wh) + Heizfolie, die mittags direkt vom Modul geheizt wird; Natrium-Ionen-Zellen als Option (siehe unten) | 6 |
| Solarmodul | **Standard-Kleinmodul 5–10 Wp** (ca. 25 × 30 cm), eingelegt in die Platte | 5–8 |
| Platte und Elektronikwanne | 1 Spritzgussteil (ASA, UV-fest) mit Rippen; Modul eingeklebt; Dichtung, Druckausgleich | 7 |
| Stützen und Scharniere | 2 Alu-Rohre oder GFK-Profile, Scharnier im Spritzguss, Rastung, 2 Erdanker | 3,5 |
| Leiterplatte | 1 Hauptplatine; Stützen-Mikrofone über eingegossene Kabel, **keine Stecker** | 3 |
| Akustik | 6 × einfache ePTFE-Membran (Massenware) + Prüflautsprecher (Piezo) | 2 |
| Bestückung | SMT, Kleinteile | 4 |
| Endprüfung | automatisch 30 s: Funk, Akku, Chirp 80 Hz–6 kHz aus einem Prüflautsprecher der Vorrichtung über alle Mikrofone; Laufzeit und Pegel jedes Mikrofons werden gespeichert (**Messung, kein Abgleich**) | 2 |
| Verpackung | flach, Erdanker, Kurzanleitung mit QR-Code | 1,5 |
| **Summe** | | **55–63 €**, mit 15–25 % Reserve **65–80 €** |

Einmalkosten: Spritzgusswerkzeuge 25–45 k€ (weniger Teile als bisher), CE/RED-Prüfung 15–30 k€.
Ein vorzertifiziertes LoRa-Modul statt Chip-Design kostet 3–4 € mehr pro Stück, spart aber Funkzulassung und Entwicklungsrisiko.
Sinnvoll für die erste Serie, Umstellung ab einigen tausend Stück.

**Zu den Hebeln im Einzelnen**
- **Solar** (`sim/energiebilanz.py`, PVGIS 2015–2020, Platte 50° geneigt): Mit 5 Wp reichen 35 mW Dauerverbrauch
  in jeder Himmelsrichtung, auch nach Norden. Der Akku braucht dann ohne Frost-Ladesperre nur 2–4 Wh, mit Ladesperre
  8 Wh (Hamburg) bzw. 15–18 Wh (München). Mit Ausrichtung nach Süden reichen 5 Wp auch für 50 mW. Eine vollflächige
  Belegung (ca. 45–50 Wp) brächte nichts außer Kosten. Kleinmodule kosten im Großhandel etwa 0,25–0,6 $/Wp
  (hohe Mindestmengen), im Einzelhandel 2,5–8 €/Wp.
- **Akku:** Die Frost-Ladesperre bestimmt die Größe. Billigste Lösung: 2–3 LiFePO4-Zellen und eine kleine Heizfolie, die
  **nur dann heizt, wenn das Modul Strom liefert**. Natrium-Ionen-Zellen entladen sehr gut bei Kälte. Das Laden unter
  0 °C ist laut einer Studie von 2026 aber noch eine Schwäche. Bitte nicht ohne Datenblatt und eigenen Test einplanen.
- **Funk:** Bei 310–380 m Knotenabstand (siehe Abschnitt 5) reicht LoRa auch mit Antenne in Bodennähe
  für Mesh-Sprünge zum Nachbarn. Je 5–10 km² ein Gateway mit Mobilfunk (die gleiche Hardware als
  „Gateway-Variante“ oder ein Standard-Gateway für 150–300 €). Das sind 10–20 Gateways je 100 km², also 3–6 k€, statt
  25–35 € Mehrkosten in jedem der etwa 1000 Knoten. Zusätzlich robuster: Das Netz funktioniert auch, wenn das
  Mobilfunknetz ausfällt oder überlastet ist.
  Mobilfunk-Datenkosten sind dagegen kein Treiber mehr: 1NCE bietet 500 MB für 10 Jahre zum Einmalpreis von 10 €.
- **Prozessor und Mikrofonzahl:** Der STM32U5 wandelt bis zu 6 Mikrofonsignale in Hardware um. Für 8 oder mehr Mikrofone
  braucht es ein FPGA (ca. 5 €) oder einen leistungsstärkeren, stromhungrigeren Prozessor. Der Gewinn von 6 auf 8 Mikrofone
  ist klein (Abschnitt 5).
- **Kalibrierung:** Die Geometrie ist durch Spritzguss und Rastung bekannt. Mikrofon-Empfindlichkeit
  (±1 dB) und Laufzeiten misst das Gerät selbst mit dem Prüflautsprecher, beim ersten Start und danach täglich (siehe `ROBUSTHEIT.md`).
- **GNSS weglassen:** Die Position kommt bei der Einrichtung vom Smartphone des Monteurs über Bluetooth (ESP32-C3).
  Die Ausrichtung bestimmt das Magnetometer. Die Uhrzeit wird über LoRa abgeglichen, auf Millisekunden genau; das reicht für die Peilstrahlen.
  Nur wenn mehrere Knoten später gemeinsam als ein großes Array mit Laufzeitmessung zwischen den Knoten arbeiten sollen, braucht es
  GNSS-Zeit (3–5 €). Das wäre eine Ausbaustufe.

## 4. Bewertung des Klapp-Knotens

**Geometrie** (Platte 50 × 50 cm, Stützen 50 cm, 90° am Giebel): Firsthöhe 35 cm, Standfläche 50 × 71 cm.
Cramér-Rao-Schranke, Freifeld, SNR −10 dB (`ergebnisse/netzkosten.md`):

| Geometrie | Apertur | Höhe | σ Azimut | σ Elevation | σ El. am Horizont | nach schlechtestem Einzelausfall σ El. |
|---|---|---|---|---|---|---|
| P5 Scheibe 30 cm (bisher) | 30 cm | 11 cm | 0,16° | 0,22° | 0,31° | 0,30° |
| Satteldach 28 cm, 10 Mics | 40 cm | 11 cm | 0,08° | 0,12° | 0,20° | 0,14° |
| A-Rahmen, 6 Mics an Giebelecken, Plattenecken, Stützenfüßen | 87 cm | 35 cm | 0,05° | 0,06° | 0,07° | 0,08° |
| **A-Rahmen, 6 Mics, Platten- und Stützenmikrofone auf 1/3 Höhe** | 69 cm | 24 cm | **0,06°** | **0,08°** | **0,10°** | 0,10° |
| A-Rahmen, 8 Mics (+ Firstmitte, Plattenmitte) | 69 cm | 24 cm | 0,06° | 0,07° | 0,09° | 0,09° |

Empfehlung: **6 Mikrofone**, 2 an den Giebelecken (Scharnier), 2 an den Plattenkanten auf 1/3 Höhe, 2 an den Stützen
auf 1/3 Höhe. Nicht an den Füßen: Dort liegen Schnee, Schmutz, Gras und Spritzwasser. Die Wecker-Mikrofone
sitzen an den beiden Giebelecken, unter einer kleinen Kappe über dem Scharnier.

**Vorteile**
- Kein Mast, kein Fundament, keine Rohrschelle. Montage in Minuten, das ist bei Hunderten Knoten der größte Einzelposten
  nach dem Gerät.
- Flach verpackt und leicht: günstiger Versand und Transport ins Gelände.
- 45° Neigung: Schnee rutscht ab (siehe `GEHAEUSE.md`), Modul steht günstig für die Wintersonne.
- Rechteckiges Standardmodul, eine Platte, zwei Stützen: wenig Teile.
- Große Apertur und Höhe ohne Zusatzteile: beste Peilgenauigkeit aller untersuchten Formen.
- Wind in Bodennähe ist schwächer: weniger Windgeräusch an den Mikrofonen.

**Risiken, die geklärt werden müssen**
- **Schneehöhe:** Ein 35 cm hohes Gerät wird bei 30–50 cm Schnee begraben (Mittelgebirge, Alpenvorland). Für solche
  Gebiete: Stützen länger oder auf einen Pfahl, Zaunpfosten oder ein Dach setzen. Die Form lässt sich so auch an
  vorhandener Infrastruktur befestigen.
- **Bewuchs:** Gras und Kräuter bis 50–100 cm verschatten das Modul und dämpfen hohe Frequenzen. Standorte auf
  Wegen, Schotter, Dächern, Mauern wählen oder Pfahlmontage vorsehen.
- **Tiere und Menschen:** Weidetiere, Wildschweine, Mähmaschinen, Diebstahl und Vandalismus. Erdanker, unauffällige
  Farbe, Bewegungs- und Lagesensor schlägt Alarm, wenn das Gerät bewegt wird. Diebstahl ist bei einem 200-€-Gerät
  verkraftbar, wenn das Netz redundant ist.
- **Bodenreflexion:** Mikrofone 10–35 cm über dem Boden empfangen Direktschall und Bodenreflexion. Das gibt
  Kammfilter-Einbrüche ab etwa 0,5–2 kHz, abhängig von Höhe und Einfallswinkel. Weicher Boden reflektiert schwächer.
  Für die Peilung muss das im Modell oder in der Kalibrierung berücksichtigt werden. **Noch nicht gerechnet; das ist der nächste
  Simulationsschritt.** Ein Mikrofon direkt am Boden hätte keinen Einbruch, aber +6 dB Pegel; das scheitert aber an Schnee und Schmutz.
- **Ausrichtung:** Das Modul zeigt in eine Richtung. 5 Wp reichen auch nach Norden für 35 mW (siehe oben). Die
  Einrichtungs-App sollte trotzdem auf Süden hinweisen.
- **Platte 50 × 50 cm** ist von der Peilung her richtig (große Apertur), aber sie muss nicht aus Solarzellen bestehen.
  Nur ein 5–10-Wp-Modul (ca. 25 × 30 cm) einlegen, den Rest aus der Spritzgussplatte. Alternativ die Platte verkleinern
  und die Apertur über längere Stützen holen.

> **Nachtrag:** Mikrofonplätze, Bodenreflexion und CAD-Modell des Klapp-Knotens: siehe `KLAPPKNOTEN.md`.

## 5. Netzkosten pro Fläche (`sim/netzkosten.py`)

Reichweite je Knoten für die Detektion: Drohne SSE (0,76 kg, Empa), schwebt in 50 m Höhe, ländlich tagsüber (40 dB(A)),
Breitband-Kriterium mit Arraygewinn 10·log10(N). Knoten je Fläche im Dreiecksgitter: k = 2 heißt überall mindestens 2
Knoten in Reichweite (Kreuzpeilung), k = 3 heißt, auch nach Ausfall eines Knotens bleibt die Kreuzpeilung.
Installation: 40 € je Knoten angenommen.

| Knoten | Reichweite | Preis | Knoten je 100 km², k = 2 | Kosten je 100 km², k = 2 | Knoten, k = 3 | Kosten, k = 3 |
|---|---|---|---|---|---|---|
| nur Wecker (2 Mics), Array erst bei Verdacht | 209 m | 150 € | 1760 | 335 k€ | 2640 | 500 k€ |
| **Array 6 Mics dauerhaft aktiv** | **310 m** | **200 €** | **800** | **193 k€** | **1200** | **289 k€** |
| Array 8 Mics dauerhaft | 337 m | 210 € | 680 | 169 k€ | 1020 | 254 k€ |
| Array 8 Mics, teurer Knoten | 337 m | 300 € | 680 | 230 k€ | 1020 | 345 k€ |

Weitere Reichweiten (Array 6 Mics): SSE nachts 580 m, Stadtrand 160 m; Classic (2,85 kg) tagsüber 410 m.

> **Korrektur (`sim/abdeckung.py`, `ergebnisse/abdeckung.md`):** 800 Geräte je 100 km² decken tagsüber (310 m) nur etwa 83 % der
> Fläche doppelt ab, nicht 100 %. Für lückenlose Kreuzpeilung am Tag sind mehr als 1000 nötig; 1200 reichen überall für drei. Nachts (645 m) reichen 800.

- **Die Reichweite bestimmt die Netzkosten.** Ein dauerhaft rechnendes Array kostet etwa 10–20 mW mehr. Das deckt das
  5–10-Wp-Modul. Es halbiert aber die Zahl der Knoten.
- **Die Auslegungsdrohne entscheidet:** Für Drohnen unter 250 g (DJI Mini) fehlen Messdaten. Sie sind leiser, und ihre
  Reichweite wird deutlich kleiner sein. Wenn diese Klasse erfasst werden muss, steigt die Knotenzahl entsprechend.
  Die Anforderung muss früh mit den Kunden geklärt werden.
- **Im Netz muss der einzelne Knoten nicht sehr genau peilen.** Die Position kommt aus dem Schnitt der Peilstrahlen
  mehrerer Knoten. 1–2° genügen; die Empfindlichkeit (Reichweite) zählt mehr als die Winkelauflösung.
- **Installation und Betrieb** werden bei Hunderten Knoten so teuer wie die Geräte. Deshalb: „Aufstellen und vergessen“.
  Selbstvermessung (Smartphone-Position, Magnetometer), Selbstkalibrierung, Selbstdiagnose mit
  Fernmeldung, keine geplanten Wartungen. Akkutausch nach 6–10 Jahren.

## 6. Nächste Schritte

1. **Bodenreflexion simulieren:** Kammfilter und Peilfehler für Mikrofone in 10–35 cm Höhe über hartem und weichem Boden
   (Spiegelquellenmodell mit Bodenimpedanz). Das entscheidet über die Mikrofonhöhen am A-Rahmen.
2. Angebote einholen: Kleinmodul 5–10 Wp in 5000 Stück, LiFePO4- und Natrium-Ionen-Zellen (Datenblatt für Laden bei Frost),
   SX1262, STM32U5-Kleinvariante, einfache PDM-Mikrofone, ePTFE-Membranen.
3. Funktionsmuster aus Holz oder Alu mit 6 Mikrofonen auf dem Entwicklungsboard. Feldtest mit Drohne auf Wiese und Schotter.
4. LoRa-Reichweite zwischen zwei Knoten in Bodennähe messen; danach Mesh- und Gateway-Dichte festlegen.
5. Mit Kunden die Auslegungsdrohne und die geforderte Abdeckung klären (k = 2 oder 3, Tag/Nacht).

## Dateien

- `sim/netzkosten.py` → `ergebnisse/netzkosten.md` (Reichweite je Variante, Netzkosten, CRB des A-Rahmens)

## Quellen

- Solarmodule: [Alibaba Kleinmodul-Großhandel](https://www.alibaba.com/product-introduction/Mini-Small-Flexible-Solar-Panel-10W_1601000439510.html), [Denver SOP-10200 (Einzelhandel EU)](https://aio.lv/en/product--denver-sop-10200--10473546.md), [MrSolar (Einzelhandel US)](https://mrsolar.com/10w-to-20w)
- Mobilfunk: [Quectel BG95 bei Future Electronics](https://www.futureelectronics.com/p/semiconductors--wireless-rf--rf-modules-solutions--cellular--4g-lte/bg95m3la-64-sgns-quectel-8210117), [DigiKey BG95](https://www.digikey.ie/en/products/detail/quectel/BG95S5LA-64-SGNS/24352436), [RS BG95](https://uk.rs-online.com/web/p/rf-modules/2069145), [1NCE Preise](https://www.1nce.com/en-eu/1nce-connect/pricing)
- Mikrofone: [LCSC MSM261DDB019](https://www.lcsc.com/product-detail/C51928210.html), [Farnell T5838](https://de.farnell.com/en-DE/tdk/mmict5838-00-012/mems-microphone-85deg-c-lga-cav/dp/4717225)
- Natrium-Ionen: [Cell-Press-Studie via EurekAlert](https://www.eurekalert.org/news-releases/1129233), [Argus Media](https://www.argusmedia.com/en/news-and-insights/market-opinion-and-analysis-blog/sodium-ion-battery-market), [IEA](https://www.iea.org/commentaries/sodium-ion-battery-momentum-grows-but-challenges-remain)
