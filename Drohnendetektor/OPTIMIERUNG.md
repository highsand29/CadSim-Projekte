# Designoptimierung: Geometrie, Mechanik, Elektronik (Stand 12.12.2026)

Fragen von Alex:

1. Bringt eine Richtcharakteristik der Mikrofone unter 1 kHz wirklich nichts? Was bringen
   Schalltrichter oder Parabolspiegel?
2. Wenn die Laufzeitunterschiede so wichtig sind: Warum nur 35 cm Durchmesser und nicht 1–2 m?

Rechnungen: `sim/optimierung.py` (Gewinn und Reichweite), `sim/apertur_doa.py` (Richtungsfehler in
Abhängigkeit von Apertur und Mikrofonzahl), `fem/` (Eigenfrequenzen der Scheibe mit der
CalculiX-Toolchain). Alle Akustikrechnungen verwenden die Empa-Spektren (Wunderli et al. 2023),
Freifeld, Drohne im Schwebeflug in 50 m Höhe.

---

## 1. Richtwirkung: Trichter und Parabolspiegel

**Physikalische Grenze:** Richtwirkung braucht eine Öffnung, die groß gegen die Wellenlänge ist.
Die Wellenlänge beträgt 1,4 m bei 250 Hz, 34 cm bei 1 kHz und 17 cm bei 2 kHz. Das gilt für
Trichter und Spiegel genauso wie für Arrays, denn alle drei sind „Aperturen“.

Gewinn ≈ 0,5·(πD/λ)², Halbwertsbreite ≈ 58°·λ/D. Angegeben ist der Gewinn in dB bzw. die
Halbwertsbreite in Grad:

| Durchmesser D | 250 Hz | 500 Hz | 1 kHz | 2 kHz | 4 kHz |
|---|---|---|---|---|---|
| 20 cm | 0 / – | 0 / – | 2 / 99° | 8 / 50° | 14 / 25° |
| 30 cm | 0 / – | 0 / 133° | 6 / 66° | 12 / 33° | 18 / 17° |
| 50 cm | 0 / 159° | 4 / 80° | 10 / 40° | 16 / 20° | 22 / 10° |
| 1 m | 4 / 80° | 10 / 40° | 16 / 20° | 22 / 10° | 28 / 5° |

**Antwort auf Frage 1:**

- **Unter 1 kHz:** Ja, das stimmt für alles, was sich auf einen Mast schrauben lässt. Ein
  30-cm-Trichter bringt unter 500 Hz 0 dB. Für den Blattfolgeton großer Drohnen (127–180 Hz)
  bräuchte man Spiegel von mehreren Metern Durchmesser.
- **Über 1 kHz:** Hier hast du einen Punkt, den ich vorher zu knapp behandelt hatte. Laut Empa
  liegt **die meiste Schallleistung zwischen 1 und 5 kHz**, und dort bringt ein 30-cm-Trichter
  6–18 dB.
- **Der Haken:** Der Gewinn gilt nur innerhalb der Keule. Um die obere Halbkugel abzudecken,
  braucht man ungefähr G/2 Trichter. Bei D = 30 cm sind das bei 2 kHz ca. 8 Trichter, bei 4 kHz
  ca. 30. Ein Bündel aus 8 Trichtern mit 30 cm Öffnung ist ein Gerät von ca. 1 m Durchmesser.
- **Vergleich mit gleich vielen Mikrofonen als Array:** Das Array erreicht einen ähnlichen Gewinn
  (10·log N gegen Eigenrauschen und Wind, bei hohen Frequenzen auch gegen diffusen Lärm), und zwar
  **in alle Richtungen gleichzeitig**. Dazu liefert es die Laufzeiten für die Peilung.

| Konfiguration (Drohne liegt in der Keule) | Gewinn bei 250 Hz | Gewinn bei 2 kHz | Reichweite Classic, Stadtrand (Breitband) | Reichweite Classic, ländlich tags (Breitband) |
|---|---|---|---|---|
| 1 Kugelmikrofon | 0 dB | 0 dB | 83 m | 175 m |
| Trichter 30 cm (nur in der Keule, ca. 33°) | 0 dB | 11,8 dB | 241 m | 411 m |
| Parabolspiegel 50 cm (nur in der Keule, ca. 20°) | 0 dB | 16,2 dB | 325 m | 532 m |
| Array P5 30 cm (5 Mikrofone, alle Richtungen) | 1,1 dB | 6,9 dB | 148 m | 286 m |
| Array Ring 12 + 1, 30 cm (13 Mikrofone) | 1,2 dB | 10,7 dB | 187 m | 354 m |

Ergebnis: Ein Trichter von 30 cm entspricht in seiner Keule etwa einem Array mit 13 Mikrofonen,
das aber überall gleichzeitig hört. Ein MEMS-Mikrofon kostet ca. 1,30 €, ein witterungsfester
Trichter mit 30 cm Öffnung deutlich mehr (Volumen, Windlast, Wasser, Schnee, Vogelnester). Dazu
kommt: Mikrofone in verschieden ausgerichteten Trichtern sehen dasselbe Signal unterschiedlich
gefiltert. Die Laufzeitmessung zwischen ihnen wird schlechter, weil Trichter abseits ihrer Achse
dämpfen und die Phase drehen.

**Empfehlung:** keine Trichter für das Rundum-Gerät. Mehr Mikrofone sind der billigere Weg zum
selben Gewinn. Ein Parabolspiegel ist nur für eine **Sektor-Variante** sinnvoll, z. B. die
Überwachung einer bekannten Anflugschneise oder einer Zufahrt. Dort holt er 2–3-fache Reichweite
im Sektor heraus, als eigenes Zubehör.

## 2. Apertur: 35 cm oder 1–2 m?

Der Richtungsfehler (Median) bei 1 s Mittelung für das Classic-Signal (Blattfolgeton 180 Hz) ist
unten angegeben. Je Feld: Median / Anteil der Ausreißer > 10°, SNR je Mikrofon im Band 150–6000 Hz.

| Array | −15 dB | −20 dB | −25 dB |
|---|---|---|---|
| P5 30 cm (5 Mikrofone) | 0,9° / 0 % | 36° / 60 % | versagt |
| P5 1 m (5) | 0,4° / 0 % | 1,7° / 42 % | versagt |
| P5 2 m (5) | 0,4° / 0 % | 34° / 57 % | versagt |
| Ring 12 + 1, 30 cm (13) | 0,7° / 0 % | 1,7° / 15 % | versagt |
| **N9: P5 30 cm + 4 Satelliten auf 1,5 m (9)** | **0,3° / 0 %** | **0,6° / 2 %** | versagt |

Mit dem SSE-Signal (breitbandig) ist das Bild ähnlich, N9 hat dort bei −20 dB aber 23 %
Ausreißer.

**Antwort auf Frage 2:** Eine größere Apertur macht die Peilung genauer (1,3° → 0,4°). Sie macht
das Gerät aber **kaum empfindlicher**:

1. **Genauigkeit unter 1° nützt nichts mehr.** Wind quer zur Ausbreitung verfälscht die Richtung
   um v/c: 0,8° bei 5 m/s, 1,7° bei 10 m/s. Die Ausrichtung des Knotens (Magnetometer) ist auf
   ca. 1–3° genau. Bei 30 cm Apertur liegt die Peilung schon darunter.
2. **Die Reichweite wird durch das SNR begrenzt, bei dem die Peilung zusammenbricht.** Diese
   Schwelle hängt von der Zahl der Mikrofone ab, kaum von der Apertur: P5 mit 30 cm, 1 m und 2 m
   bricht bei −20 dB gleichermaßen ein. Erst mit mehr Mikrofonen (13 oder 9) kommt man tiefer.
3. **Wo die Apertur wirklich hilft, ist bei tiefen Frequenzen.** Gegen diffusen Lärm bringt ein
   30-cm-Array bei 250 Hz nur ca. 1 dB, ein 1-m-Array ca. 7 dB. Damit wird der Blattfolgeton
   großer Drohnen nutzbar:

   | Array | Classic: BPF-Linie, ländlich tags | XL: BPF-Linie, ländlich tags |
   |---|---|---|
   | 30 cm | 136 m | 96 m |
   | 1 m | 252 m | 139 m |
   | 2 m | 268 m | 217 m |

4. **Nachteile großer Arrays:**
   - Lange Arme schwingen und erzeugen Windtöne (siehe Abschnitt 3).
   - Windlast, Transport und Montage.
   - Lange Kabel für die PDM-Signale.
   - Dünn besetzte große Arrays haben bei hohen Frequenzen Mehrdeutigkeiten (Grating Lobes), deshalb
     die Ausreißer bei P5 mit 2 m.
   - Bei 2 m Apertur ist die Wellenfront bis ca. 47 m Entfernung gekrümmt (Fraunhofer-Abstand bei
     2 kHz). Das ist lösbar mit Nahfeld-Steuerung und liefert dann sogar die Entfernung.
   - Über Meter hinweg verringert Turbulenz die Kohärenz zwischen den Mikrofonen (nicht simuliert).
5. **Die wirklich große Apertur ist das Netz.** Zwei Knoten im Abstand von 200 m geben die
   Position. Innerhalb eines Knotens lohnt sich mehr als ca. 1,5 m nicht.

**Empfehlung: verschachteltes Array (N9).** Ein dichter Kern (Scheibe 32 cm, 5 Mikrofone) sorgt
für eindeutige Peilung bei hohen Frequenzen. Dazu kommen 4 Satelliten-Mikrofone auf ca.
0,75 m Radius (1,5 m Apertur) für den Gewinn bei tiefen Frequenzen und eine robustere Peilung. Das
ist in der Simulation die beste Konfiguration.

Produktidee daraus:

- **Grundgerät:** Scheibe mit 5 Mikrofonen.
- **Pro-Variante:** zusätzlich 4 Satelliten per Kabel (1–1,5 m), die der Kunde an Zaunpfosten,
  Mast oder Dachkante befestigt. Ihre Positionen misst das Gerät selbst ein: Ein kleiner
  Piezolautsprecher im Kopf sendet einen Chirp, aus den Laufzeiten ergeben sich die Positionen.

## 3. Mechanik: Eigenfrequenzen der Scheibe (FEM, CalculiX-Toolchain)

**Modell:** Schalenmodell (S8R).

- **Scheibe:** Solarglas 3,2 mm auf 3 mm PA6-GF30, als Biege-Ersatzschale 6,2 mm. Neuer
  Platzhalter-Werkstoff `materials/solarlaminat_ersatz.yaml`, nach Laminattheorie abgeleitet.
- **Lagerung:** Klemmkragen (Nabe) im Bereich z = −30…−15 mm starr eingespannt.
- **Netz:** Netzstudie mit h = 8/5/3 mm, Abweichung < 2 %. Alle Läufe gültig.
- **Handrechnung V1:** mittig eingespannte Kreisplatte, λ² ≈ 3,75, ergibt ca. 137 Hz; die FEM
  liefert 132 Hz.

| Variante | Aufbau | f1 / f2 / f3 (h = 3 mm) | Ziel f1 > 500 Hz |
|---|---|---|---|
| V1 | ebene Scheibe, Nabe r = 40 mm | 132 / 132 / 145 Hz | nein, mitten im Band |
| V2 | + Randschürze 30 mm, 8 Rippen 25 mm hoch, je 3 mm | 271 / 272 / 337 Hz | nein |
| V3 | Nabe r = 60 mm, Rippen 35 mm hoch | 491 / 492 / 566 Hz | knapp |
| **V4** | **Nabe r = 60 mm, 5 mm dick, Rippen 50 mm hoch und 4 mm dick** | **582 / 583 / 639 Hz** | **ja, ca. 15 % Abstand** |

Die ersten Eigenformen sind jeweils Biegung der Scheibe mit einer Knotenlinie (n = 1, der Rand
kippt), danach Sattelform (n = 2). Mit den Rippen kommt etwas Radialbewegung der Schürze hinzu.

Die Mikrofone am Rand liegen bei V1/V2 im Schwingungsbauch der Moden, die mitten im Band des
Blattfolgetons liegen. Der Wind regt die Scheibe an, und die Mikrofone hören die Schwingung als
Ton, der wie eine Drohne aussieht. Deshalb:

- **Mindestens V4.** Ziel ist f1 ≥ 700 Hz, weil die reale Klemmung weicher ist als „starr“ und die
  Elektronikmasse an der Nabe die Frequenzen senkt.
- **Wege zu mehr Steifigkeit:**
  - Nabe und Klemme aus Aluminium-Druckguss, Rippen als Kasten.
  - Oder die Scheibe auf 3 Streben an einem größeren Radius abstützen.
- **Mikrofonplatinen elastisch lagern:** Elastomer mit einer Eigenfrequenz von ca. 50 Hz für
  Platine und Kapsel. Darüber werden Körperschall und Plattenschwingung gedämpft (ab ca. 150 Hz
  deutlich). Das ist die zweite Verteidigungslinie, falls die Scheibe doch im Band schwingt.

**Mittelstab** (Mikrofon M5, 110 mm, 10 g an der Spitze, Handrechnung Kragbalken):

| Stab | f1 |
|---|---|
| GFK 16×2 mm | ca. 550 Hz, zu knapp |
| CFK 16×2 mm | ca. 930 Hz |
| Alu 20×2 mm | ca. 1000 Hz |

**Windtöne:** Wirbelablösung am Stab erzeugt Töne bei f = 0,2·v/d. Für einen 16-mm-Stab sind das
60 Hz bei 5 m/s und 125 Hz bei 10 m/s, also genau im Band des Blattfolgetons und direkt am
Mikrofon. Gegenmaßnahmen: Mikrofonkapsel in einer Windschutzkugel (Ø 40–50 mm, offenporiger
Schaum) deutlich über dem Stabende, Stab nach oben verjüngen, kein freies Rohrende in
Mikrofonnähe.

**Satelliten:** keine freien Arme von 0,75 m. Ihre Eigenfrequenzen lägen bei ca. 10–20 Hz, die
höheren Moden mitten im Band, dazu kämen Windtöne. Stattdessen werden sie direkt auf steife
vorhandene Strukturen geklemmt (Pfosten, Mast) und dort elastisch gelagert, mit Windschutz.

## 4. Elektronik für 9 oder mehr Mikrofone

| Thema | Problem | Vorschlag |
|---|---|---|
| Kanäle | STM32U5: MDF mit 6 Filtern, das reicht nicht für 9–13 PDM-Mikrofone | **Kleines FPGA als PDM-Sammler** (z. B. Lattice iCE40UP5K): bis zu 16 PDM-Kanäle, Dezimierung auf 16 kHz, Ausgabe per TDM/SPI an den Mikrocontroller. Ruhestrom ca. 0,1 mA, im Betrieb einige mW. Prüfen, ob SAI-PDM und MDF zusammen auf dem U5 reichen. |
| Rechenlast | SRP-PHAT wächst mit der Zahl der Paare (9 Mikrofone: 36 statt 10 Paare) | Erkennen mit 2–5 Mikrofonen, Peilen mit allen nur bei Verdacht. Für den Peil-Burst eine CPU mit Vektoreinheit (Cortex-M55 mit Helium, z. B. STM32N6 oder Alif Ensemble) oder Frequenz-Gruppierung. Grob-fein-Raster. |
| Kabel zu den Satelliten | PDM mit 1–3 MHz über 1–1,5 m | CMOS mit Serienterminierung und niedrigem PDM-Takt (ca. 1,0–1,5 MHz, Low-Power-Modus des T5838). Das ist am Funktionsmuster zu prüfen. Bei > 1,5 m stromsparende differenzielle Treiber oder analoge MEMS mit symmetrischer Leitung und ADC im Kopf. |
| Synchronität | Laufzeitfehler > 10 µs verfälschen die Peilung | Ein gemeinsamer PDM-Takt für alle Mikrofone, Kabellängen in der Kalibrierung berücksichtigen (ca. 5 ns/m, vernachlässigbar) |
| Selbstkalibrierung | Positionen der Satelliten und Empfindlichkeit der Mikrofone | Piezolautsprecher im Kopf (ca. 0,50 €): Chirp → Laufzeiten → Positionen auf mm genau, dazu laufende Diagnose verschmutzter Membranen |
| Energie | 9 Mikrofone im High-Performance-Modus ca. 5,4 mW, FPGA ca. 3 mW, Peil-Bursts | weiterhin innerhalb von 5 Wp Solar. Neu bilanzieren, sobald die CPU feststeht. |

## 5. Empfohlenes Design (Stand dieser Optimierung)

1. **Kopf:** Scheibe 32 cm nach Variante V4 (oder steifer), 4 Randmikrofone elastisch gelagert,
   M5 auf CFK- oder Alu-Stab mit Windschutzkugel, Solarmodul als Deckel.
2. **Optional (Pro):** 4 Satelliten auf ca. 0,75 m Radius, direkt auf steife Strukturen geklemmt,
   Positionen über Selbstkalibrierung.
3. **Elektronik:** iCE40 als PDM-Sammler, STM32U5 für Erkennung und Funk, CPU mit Vektoreinheit
   nur für Peil-Bursts (Auswahl offen). Piezolautsprecher für die Kalibrierung.
4. **Keine Trichter im Rundum-Gerät.** Ein Parabolspiegel ist allenfalls Zubehör für eine Variante
   mit festem Sektor.

## 6. Grenzen dieser Rechnungen

- Das Trichter- und Spiegelmodell ist eine Faustformel (Wirkungsgrad 0,5). Echte Trichter haben
  Nebenkeulen und Resonanzen.
- Die Richtungssimulationen rechnen im Freifeld, ohne Beugung an der Scheibe und ohne Turbulenz.
- Bei der FEM sind Klemmung und Verklebung starr idealisiert. Elektronik-, Akku- und
  Mikrofonmassen fehlen. Die Werkstoffe sind Platzhalter (PA6-GF30, Laminat-Ersatz). Die
  Frequenzen sind deshalb eher Obergrenzen.
- Die Werte für Windtöne und Stäbe sind Handrechnungen.

**Nächste FEM-Schritte**, sobald es ein CAD gibt: echte Klemmung als Volumen- bzw. Federmodell,
Massen von Akku und Elektronik, Satellitenhalter, dazu die Thermik unter dem Solarmodul.
