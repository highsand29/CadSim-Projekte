# Funkpeilung als zweiter Sensor neben der Akustik

Stand 20.12.2026. Überschlag `sim/funkpeilung.py` → `ergebnisse/funkpeilung.md` und `.png`.
Alle Reichweiten sind Rechnungen mit vereinfachten Ausbreitungsmodellen (Freiraum, Zweistrahl,
pauschal 10 dB für Bewuchs). Sie müssen im Gelände gemessen werden.

## Kurzfazit

1. **Was Funk leistet, was Akustik nicht kann:**
   - **Größere Reichweite:** Die Video- und Steuerverbindung einer Drohne ist an einem Knoten am Boden
     rechnerisch 1–6 km weit zu empfangen, akustisch sind es etwa 0,3 km.
   - **Unabhängig von Wind** und Umgebungslärm.
   - **Zeigt den Piloten:** Die Fernsteuerung sendet ebenfalls; damit wird ihre Richtung und Position bestimmbar.
2. **Was Funk nicht kann:**
   - Drohnen ohne Funkverbindung (programmierte Flüge mit abgeschalteter Verbindung) und Drohnen über Mobilfunk bleiben unsichtbar.
   - Im Ort ist 2,4 GHz voll mit WLAN und Bluetooth.

   Akustik und Funk ergänzen sich also.
3. **Im Knoten** (optional, nicht in jedem): ein kleiner **Funkkopf auf dem First** mit 6 Sektorantennen
   und einer nach oben, für 2,4 und 5,8 GHz, mit Pegeldetektor statt Empfänger.
   - Leistung: Er erkennt Drohnen auf 1–6 km und peilt sie auf etwa 5–15°.
   - Kosten und Energie: etwa 12–18 € mehr, im Wachbetrieb etwa 2 mW.
4. **Pilotenortung gelingt von Knoten am Boden kaum.** Zwischen zwei bodennahen Antennen reicht das
   Signal der Fernsteuerung nur etwa 150–220 m. Ein Mast mit 20 m Höhe hört sie dagegen bis etwa
   1,4 km (2,4 GHz).
5. Deshalb eine **Funk-Peilstation an jedem LoRa-Gateway-Mast** (Strom, Mast und Datenverbindung sind schon da):
   - Technik: SDR-Empfänger mit 8-Element-Antennenkreis, Peilung auf 2–5°.
   - Ergebnis: Drohne und Pilot werden mit zwei Stationen trianguliert.
   - Kosten: etwa 1,5–3 k€ je Station.
6. **Rechtlich:**
   - Unproblematisch: Remote ID ist für alle bestimmt; Pegel und Richtung zu messen dürfte ebenfalls zulässig sein.
   - Kritisch: Den Inhalt fremder Funkverbindungen auszuwerten (z. B. DJI DroneID mit Pilotenposition) fällt
     in Deutschland unter das Abhörverbot (§ 5 TDDDG). Das bleibt Behörden mit gesetzlicher Grundlage
     vorbehalten und muss vor jeder Umsetzung juristisch geprüft werden.

![Funkbilanz](ergebnisse/funkpeilung.png)

## 1. Welche Signale senden Drohnen?

| Verbindung | Band | Sendeleistung (EU) | Merkmale |
|---|---|---|---|
| DJI OcuSync / O3 / O4 (Video runter, Steuerung hoch) | 2,4 und 5,8 GHz | laut DJI-CE-Angaben < 20 dBm (2,4) bzw. < 14 dBm (5,8) | OFDM, bis 40 MHz breit, Frequenzwechsel; sendet im Flug dauernd |
| DJI DroneID (in OcuSync) | 2,4 / 5,8 GHz | wie oben | enthält Position von Drohne, Startpunkt und Pilot, laut Forschern unverschlüsselt |
| WLAN-Drohnen (Spielzeug, ältere Modelle) | 2,4 / 5 GHz | ≤ 20 dBm | normales WLAN, Kennung (MAC, SSID) lesbar |
| Analoges und digitales FPV-Video | 5,8 GHz | 25 mW erlaubt, oft mehr | Dauerträger bzw. breitbandig |
| ELRS, Crossfire (Fernsteuerung FPV, Langstrecke) | 868 MHz, 2,4 GHz | 25 mW (868) | LoRa- bzw. FSK-Pakete, schnell springend |
| Remote ID (EU, Pflicht für Klassen C1–C3 u. a.) | 2,4 GHz WLAN/BLE | gering | für alle bestimmt; Kennung, Position Drohne und Pilot |
| Mobilfunk-Drohnen | LTE/5G | – | nicht von Handys zu unterscheiden, hier nicht erfassbar |

## 2. Reichweite (Rechnung)

Annahmen: Rauschen −96 dBm (20 MHz Bandbreite, Rauschzahl 5 dB), Sektorantenne 6 dBi,
Erkennung ab 6 dB SNR (Pegeldetektor, über viele Bursts gemittelt).

| Band | Drohne 100 m hoch → Knoten (0,5 m) | Fernsteuerung (1,5 m) → Knoten | Fernsteuerung → Mast 20 m |
|---|---|---|---|
| 2,4 GHz, 20 dBm | 6,2 km | 220 m | 1,4 km |
| 5,8 GHz, 14 dBm | 1,3 km | 150 m | 0,4 km |

- **Die Drohne ist weit zu hören**, weil sie hoch fliegt und freie Sicht zum Knoten hat. Die 6 km bei
  2,4 GHz sind Freiraum und damit eine Obergrenze. Bäume, Häuser und die Antennenkeule der Drohne
  verkürzen das. Realistisch erwarte ich 1–3 km.
- **Die Fernsteuerung am Boden ist schlecht zu hören**, weil sich bei zwei bodennahen Antennen direkte
  und am Boden reflektierte Welle schon ab etwa 25 m gegenseitig auslöschen; die Leistung fällt dann
  mit der vierten Potenz der Entfernung. Erst ein Mast ändert das.

## 3. Funkkopf im Knoten (Option)

> Die Schaltung mit Bauteilen steht in `ELEKTRONIK.md`, Abschnitt 5. Dort ist die 5,8-GHz-Kette mit
> Pegeldetektor weniger empfindlich als hier angenommen (Reichweite ca. 0,4 km statt 1,3 km); 2,4 GHz
> erreicht mit dem Schmalbandempfänger SX1280 rechnerisch etwa 4 km.

**Aufbau**
- **Ort:** Ein sechseckiger Kunststoffkopf (Ø etwa 70 mm, 60 mm hoch) auf dem mittleren Scharnier unter
  dem LoRa-Stab. Außerhalb der Solarzellen und des Metallrahmens.
- **Antennen:** 6 Patch-Antennen für 2,4 und 5,8 GHz, je 60° versetzt, und eine siebte nach oben. Die
  obere unterscheidet die Drohne (Signal von oben) von der Fernsteuerung (vom Boden).
- **Elektronik im Kopf:**
  1. HF-Umschalter für die 7 Antennen.
  2. Bandfilter und rauscharmer Vorverstärker.
  3. Logarithmischer Pegeldetektor je Band.
  Nach unten gehen nur Versorgung, 3 Steuerleitungen und das analoge Pegelsignal.
- **Auswertung:** Der ADC des PSoC Edge tastet das Pegelsignal mit bis zu 5 MS/s ab, viel schneller,
  als die Bursts kommen. Damit misst die Firmware je Burst alle Antennen nacheinander. Aus dem
  Zeitmuster der Bursts (Rahmenlänge, Pausen, Sprungtakt) erkennt sie den Verbindungstyp (OcuSync,
  WLAN, FPV-Video) und trennt so Drohnen von WLAN-Routern.
- **Weitere Empfänger im Knoten:**
  - Der vorhandene ESP32 liest WLAN-Drohnen und Remote ID mit Kennung und Pegel.
  - Der LoRa-Chip SX1262 kann in Funkpausen prüfen, ob auf 868 MHz ELRS-Pakete laufen. Die eigenen
    LoRaWAN-Pakete erkennt er an der Netzkennung. Das ist noch zu prüfen.

**Peilgenauigkeit (Rechnung, Amplitudenvergleich)**

RMS-Fehler / 90-%-Wert. Die Mehrwege-Welligkeit beschreibt Reflexionen an Boden, Rahmen und Umgebung
als zufälligen Pegelfehler je Antenne.

| Sektoren | SNR | Mehrwege 1 dB | 2 dB | 4 dB |
|---|---|---|---|---|
| 4 | 25 dB | 7° / 11° | 12° / 20° | 23° / 38° |
| **6** | **25 dB** | **5° / 8°** | **8° / 14°** | **15° / 26°** |
| 8 | 25 dB | 4° / 6° | 6° / 10° | 12° / 19° |
| 6 | 10 dB | 14° / 9° (Ausreißer) | 17° / 15° | 28° / 30° |

6 Sektoren sind der Kompromiss aus Genauigkeit, Größe und Kosten. Mit 5–15° ist die Funkpeilung
10- bis 50-mal ungenauer als die akustische, für die Vorwarnung und die Zuordnung reicht das aber.

**Energie**
- **Wachbetrieb:** etwa 0,1 W, wenn aktiv. Alle 10 s 0,2 s lauschen ergibt im Mittel etwa 2 mW. Weil
  die Videoverbindung im Flug dauernd sendet, fällt eine Drohne spätestens nach 10 s auf.
- **Bei Ereignis:** dauernd an; 3 min kosten etwa 18 J.
- Der Knoten hat dafür noch Reserve (Dauerbetrieb 10–14 mW, ausgelegt 23 mW, siehe `ELEKTRONIK.md`).

**Kosten (Schätzung bei 5000 Stück)**

| Posten | € |
|---|---|
| 7 Patch-Antennen (Leiterplatte) | 2–3 |
| HF-Umschalter, Filter, Vorverstärker, 2 Pegeldetektoren | 6–9 |
| Kopfgehäuse, Kabel | 2–3 |
| Bestückung, Prüfung | 2–3 |
| **Summe** | **12–18** |

**Wie viele Knoten brauchen den Funkkopf?** Eine Drohne ist per Funk 1–3 km weit zu hören. Damit
reicht ein Funkkopf in etwa jedem 5. bis 10. Knoten, also etwa einer je km². Mein Vorschlag: zwei
Varianten des Knotens, mit und ohne Funkkopf.

## 4. Funk-Peilstation am Gateway-Mast

| Merkmal | Wert |
|---|---|
| Empfänger | SDR mit 2 kohärenten Kanälen bis 6 GHz (bladeRF-Klasse) und Umschaltmatrix auf 8 Antennen im Kreis (Durchmesser etwa 1 λ bei 2,4 GHz) |
| Peilung | Phasenvergleich (Interferometer), 2–5° bei Sichtverbindung; Azimut und grobe Elevation |
| Reichweite | Drohne mehrere km, Fernsteuerung bis etwa 1,4 km (2,4 GHz) bzw. 0,4 km (5,8 GHz) |
| Auswertung | Mini-PC: Erkennen und Unterscheiden der Verbindungstypen, Peilung, Meldung an den Server |
| Energie | etwa 15–25 W, aus der Stromversorgung des Gateways |
| Kosten | SDR 0,5–1 k€, Antennenkreis und Umschalter 0,3–0,6 k€, Rechner 0,3–0,6 k€, Einbau 0,5 k€: etwa 1,5–3 k€ |

- **Pilotenortung:** Zwei Stationen in 2–3 km Abstand peilen die Fernsteuerung. Bei 3° Fehler und 1 km
  Entfernung ergibt das etwa 50 m Querfehler je Station; im Schnitt beider Peilungen entsteht ein
  Suchgebiet von etwa 50–100 m. Mit der Pegelverteilung an den Knoten in der Nähe lässt es sich weiter eingrenzen.
- **Pilotenortung aus Knoten allein** (Rechnung, 350-m-Raster, Sektorpeilung 10°):
  - Reichweite 200 m (realistisch bei Bewuchs): Nur bei 11 % der Positionen hören zwei Knoten die
    Fernsteuerung; Fehler im Median 76 m.
  - Reichweite 600 m (freies Feld, Annahme): Zwei Knoten hören sie immer; Fehler 30 m im Median,
    58 m bei 90 % der Positionen.
  - Folgerung: Knoten helfen nur in offenem Gelände.

## 5. Zusammenspiel mit der Akustik

| Phase | Funk | Akustik |
|---|---|---|
| Start, Drohne noch weit weg | Funkkopf/Station hört die Verbindung (1–3 km), meldet Richtung und Typ | nichts |
| Annäherung | Peilungen 5–15° (Knoten) bzw. 2–5° (Station) | ab etwa 300 m Erkennung, Peilung < 1° |
| Überflug | bestätigt „Drohne mit Funkverbindung“ und deren Typ | genaue Spur, Höhe |
| Pilot | Richtung und Gebiet aus Peilstationen; Remote ID, falls gesendet | nicht möglich |
| Drohne ohne Funk | nicht sichtbar | Erkennung und Spur wie bisher |

Am Server ordnet die Fusion Funk- und Schallmeldungen einander zu: zeitlicher Verlauf (die Verbindung
beginnt mit dem Start), Richtung und Elevation (Drohne oben, Fernsteuerung unten). Dazu Kennungen
aus Remote ID oder WLAN. Weitere Vorteile:
- Das Netz wird vorgewarnt, bevor die Drohne in akustische Reichweite kommt; die Knoten in
  Flugrichtung können dann empfindlicher schalten.
- Fehlalarme der Akustik sinken, wenn gleichzeitig eine passende Funkverbindung zu sehen ist.
- Die Spuren von Stationen und Netz eignen sich zur Nordkalibrierung der Knoten, ähnlich wie der
  Einmessflug.

## 6. Recht und Grenzen

- **§ 5 TDDDG (Abhörverbot):** Mit einer Funkanlage dürfen nur Nachrichten abgehört oder zur Kenntnis
  genommen werden, die für den Betreiber, für die Allgemeinheit oder einen unbestimmten
  Personenkreis bestimmt sind. Andere Nachrichten und sogar die Tatsache ihres Empfangs dürfen nicht
  weitergegeben werden. Daraus folgt:
  - **Remote ID** ist für die Allgemeinheit bestimmt: Auswerten zulässig.
  - **Pegel, Richtung, Zeitmuster** ohne Inhalt: Ich halte das für zulässig, weil keine Nachricht zur Kenntnis
    genommen wird. Es muss aber juristisch bestätigt werden, auch wegen der Weitergabe „Verbindung erkannt“.
  - **DJI DroneID** (Position von Drohne und Pilot): Die Forscher der Ruhr-Uni Bochum haben gezeigt, dass
    sie mit einfacher Hardware lesbar ist. Für private Betreiber ist das Auslesen nach meiner
    Einschätzung unzulässig. Für Behörden mit gesetzlicher Grundlage (§ 5 Abs. 3) kann es eine
    Ausbaustufe der Peilstation sein.
- **Kein Stören:** Der Detektor sendet nichts außer LoRaWAN. Stören oder Übernehmen von Drohnen ist
  nicht Teil des Konzepts und Behörden vorbehalten.
- **Grenzen:** Drohnen ohne Funk oder über Mobilfunk werden so nicht erfasst. Im Ort ist 2,4 GHz
  überfüllt; das Erkennen der Verbindungstypen am Zeitmuster muss im Feld zeigen, wie viele
  Fehlalarme bleiben.

## 7. Nächste Schritte

1. **Messung mit einem SDR** (z. B. HackRF) an einem Testfeld: Pegel und Zeitmuster von 2–3
   DJI-Modellen und einem FPV-Copter, Empfang am Boden (0,5 m) und auf einem Mast, in 0,1–3 km
   Entfernung.
2. **Funkkopf-Muster** mit 6+1 Patches und Pegeldetektor bauen und auf dem Drehteller
   die Peilgenauigkeit messen. Dabei prüfen, wie stark Rahmen und Solarmodul die Keulen verformen.
3. **Juristische Prüfung** zu § 5 TDDDG und Datenschutz (Pilotenposition ist personenbezogen).
4. **Server:** Funkmeldungen ins Nachrichtenformat aufnehmen. Die Peilmeldung hat noch 2 Reservebits
   und 1 Reservebyte; eine eigene Funkmeldung mit 12 Byte ist sauberer.

## Quellen

- Schiller et al., *Drone Security and the Mysterious Case of DJI's DroneID*, NDSS 2023:
  https://www.ndss-symposium.org/wp-content/uploads/2023-217-paper.pdf, Werkzeug:
  https://github.com/RUB-SysSec/DroneSecurity
- DJI-Sendeleistungen CE: https://www.dji.com/ie/rc-pro/specs, https://www.dji.com/de/transmission/specs
- § 5 TDDDG: https://www.gesetze-im-internet.de/ttdsg/__5.html, https://lxgesetze.de/tdddg/5
