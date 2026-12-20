# Apertur und Weg zur Fertigung (Stand 20.12.2026)

## 1. Mikrofonabstand: Wie groß ist er, und lohnt sich mehr?

**Jetzt** (Klapp-Knoten, `KLAPPKNOTEN.md`): M1–M2 66 cm, größter Abstand (M3–M6 über Kreuz) ca. 73 cm, Höhenunterschied
First zu Fuß 23 cm. Mikrofonkabel 0,3–0,8 m.

**Kabellänge begrenzt die Akustik nicht.** Alle Mikrofone laufen am selben Takt und werden gleichzeitig abgetastet. Die
Kabellaufzeit (5 ns/m) ist für alle Abtastwerte gleich und wird einmal kalibriert (Piezo-Prüfton). Zum Vergleich:
Schall braucht für 1 m Abstand 2,9 ms, ein Abtastwert bei 16 kHz dauert 62,5 µs. Das Kabel begrenzt nur die
digitale Übertragung (Zeitreserve, `ELEKTRONIK.md` 7.2): bei 1,536 MHz bis ca. 2 m unkritisch, 3 m knapp, 5 m Bitfehler.

**Was eine größere Apertur bringt** (`OPTIMIERUNG.md` Abschnitt 2):

- Genauigkeit: liegt schon bei 0,06–0,08° (Cramér-Rao) und damit weit unter dem, was Wind (0,8–1,7°) und die
  Ausrichtung des Knotens (1–3°) zulassen. Mehr Abstand nützt hier nichts.
- Reichweite: Die Schwelle, an der die Peilung zusammenbricht, hängt von der Zahl der Mikrofone ab, kaum vom Abstand.
- Tiefe Frequenzen: Hier hilft Abstand wirklich. Gegen diffusen Lärm bei 250 Hz bringt 30 cm ca. 1 dB, 1 m ca. 7 dB;
  der Blattfolgeton großer Drohnen wird damit weiter nutzbar (Classic ländlich tags: 136 m bei 30 cm, 252 m bei 1 m,
  268 m bei 2 m). Unser Knoten liegt mit ca. 0,7 m schon nahe am 1-m-Wert; von 0,7 auf 1,5 m sind nach dieser
  Rechnung grob +10 % zu erwarten (nicht gesondert gerechnet).

**Was dagegen spricht:**

- Mechanik: Mikrofone außerhalb von Platte und Bügel brauchen Arme oder Satelliten auf eigenen Pfosten. Freie Arme
  schwingen bei 10–20 Hz und pfeifen im Wind; Satelliten kosten Aufbauzeit und widersprechen dem Klappkonzept.
- Mehrdeutigkeiten bei hohen Frequenzen, wenn wenige Mikrofone weit auseinander stehen (Ausreißer bei 2 m mit 5 Mikrofonen).
- Kabel im Freien: ESD, Blitz, Tierfraß, Stecker als Schwachstelle.

**Empfehlung:** Beim Klapp-Knoten bleiben. Möglich und billig wäre nur, die Bügelrohre etwas zu spreizen (heute
x = ±300 mm) oder die Firstkappen länger zu machen; das bringt wenige Prozent. Die große Apertur ist das Netz:
Zwei Knoten im Abstand von 200 m ergeben die Position, nicht nur die Richtung. Als Ausbaustufe für Schutzobjekte
bleibt das verschachtelte Array N9 (Kern + 4 Satelliten auf 1,5 m, Kabel bis 2 m) möglich.

## 2. Was fehlt, um den Knoten bauen zu lassen

### Stufe 1: Funktionsmuster ohne eigene Platine (empfohlen als nächster Schritt)

Zweck: Akustik, Wecker, Peilung und Funk mit echter Hardware prüfen, bevor Layout und Werkzeuge Geld kosten.

| Teil | Bezug | Kosten grob |
|---|---|---|
| PSoC-Edge-E84-Evaluierungskit | Infineon, Distributor | 150–300 € |
| 6 Mikrofon-Evaluierungsplatinen IM72D128 (Infineon bietet Flex-Boards für die XENSIV-Mikrofone; Verfügbarkeit prüfen, sonst eigene Kapselplatine) | Infineon, Distributor | 100–200 € |
| LoRa-Modul SX1262 (Breakout), ESP32-C3-Board | Distributor | 30–50 € |
| Rahmen: Platte, Bügel aus Alu-Rohr, Kapseln und Firstkappen im 3D-Druck | eigener Drucker oder Druckdienst | 150–400 € |
| Solarmodul 10 Wp, 3 × LiFePO4 18650, Laderegler-Eval | Distributor | 80–150 € |

Dazu nötig: **Firmware** für PDM-Aufnahme, Wecker, Peilung und LoRa (der größte Posten, mehrere Wochen), ein einfacher
Server für 2–3 Knoten, Messplan aus `ELEKTRONIK.md` (Prüfstand, Feldtest mit Drohne).

### Stufe 2: Prototyp mit eigenen Platinen (3–10 Stück)

Elektronik:

1. **Schaltplan fertigstellen:** echte Pinbelegung aus den Datenblättern (heute Platzhalter), Bauteilwerte nach
   Referenzdesigns prüfen, HF-Anpassungen ausrechnen, Herstellerteilenummern (MPN) und Ersatztypen festlegen.
2. **Footprints und Layout:** Hauptplatine 6 Lagen, Funkkopf mit 5,8-GHz-Leitungen (Impedanz nach Lagenaufbau des
   Fertigers), Kapselplatine. Das Layout würde ich einem Layouter geben (geschätzt 3–8 k€ für alle Platinen); ich
   kann es vorbereiten (Pinbelegung, Bauteilplatzierung, Regeln), aber ein HF- und BGA-Layout nicht verlässlich allein
   erstellen.
3. **Fertigungsdaten:** Gerber oder ODB++, Bohrdaten, Bestückliste mit MPN, Bestückungsdaten (Pick and Place),
   Bestückungszeichnung, Lagenaufbau. Fertigung mit Bestückung z. B. bei Eurocircuits, Aisler, JLCPCB oder PCBWay
   (5 Hauptplatinen geschätzt 1,5–3 k€ inkl. Bauteile).
4. **Kabel:** Kabelkonfektion (4-adrig geschirmt mit Masseader zwischen CLK und DATA, JST GH), Zeichnung mit Längen.

Mechanik:

1. **Fertigungs-CAD:** heutige Modelle sind Entwurfsgeometrie (volle Platte, Blöcke für Spreizbänder). Nötig sind
   die verrippte Platte, Spreizband und Raste, Dichtungen, Kabelführung, Toleranzen.
2. **Zeichnungen** (2D mit Maßen, Toleranzen, Werkstoff, Oberfläche) für Rohre, Achse, Kappen, Wanne.
3. **Prototypfertigung:** Kunststoffteile im 3D-Druck (MJF PA12, UV-geschützt lackiert) oder CNC, Rohre gesägt und
   gebohrt, Achse gedreht; Sinterstopfen als Muster bei Porex/Porvair anfragen; Solarmodul in Sondergröße
   (34 × 25 cm) beim Modulhersteller anfragen oder Standardmodul nehmen.
4. **Montage- und Prüfanweisung:** Reihenfolge, Vergießen der Kapseln, Kalibrierung, Endprüfung.

### Stufe 3: Verkauf (Serie)

- **CE:** Funkanlagenrichtlinie (RED) mit EMV, Funk (LoRa 868 MHz, 2,4 GHz, ESP32-C3), Sicherheit und RED-Cybersicherheit
  (EN 18031, seit 08/2025 Pflicht für vernetzte Funkgeräte). Ein vorzertifiziertes Funkmodul spart Prüfaufwand.
  Prüflabor geschätzt 8–20 k€.
- **Akku:** EU-Batterieverordnung, UN 38.3 für den Versand, IEC 62133 für Zellen/Pack (Zellen mit Zertifikat kaufen).
- RoHS, REACH, WEEE-Registrierung (stiftung ear), Verpackungsregister (LUCID).
- **Rechtliche Prüfung** der Detektion und Funkpeilung (Datenschutz, § 5 TDDDG, `FUNKPEILUNG.md`).
- **Serienfertigung:** Spritzgusswerkzeuge für Platte, Wanne und Kappen (geschätzt 30–80 k€), Fertiger (EMS) für
  Elektronik und Endmontage, Prüfadapter für die Endprüfung.

### Was ich als Nächstes vorbereiten kann

- Bestellliste für das Funktionsmuster (Stufe 1) mit Artikelnummern.
- Druckbare Rahmenteile (STL) und Maßzeichnungen aus dem CAD.
- Pinbelegung aus den Datenblättern in die Schaltpläne übernehmen, Bestückliste mit MPN.
- Ein Firmware-Gerüst (Aufnahme, Wecker, Peilung) für das PSoC-Edge-Kit.
