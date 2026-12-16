# Klapp-Knoten: Mikrofonplätze und CAD-Modell

Stand 2026-12-15, Kapseln und Wetterschutz 2026-12-16. Fragen: Wo sollen die Mikrofone am Klapp-Knoten sitzen, wie viele? CAD-Modell mit
Klappmechanismus, Solarmodul, Mikrofonen, Elektronik, Akku und LoRa-Antenne.

## Kurzfazit

- **6 Mikrofone:** 2 an den Firstenden, 2 an den Seitenkanten der Platte, 2 außen an den Bügelrohren.
  Die unteren 4 sitzen etwa 12 cm über dem Boden. Alle 6 sind Kapseln mit Sinterkuppel (`KAPSELN.md`) und
  Infineon IM72D128VV01 (`MIKROFON.md`), senkrecht eingebaut, Öffnung nach unten (Abschnitt 3).
- **6 ist das Optimum:** Mit 5 Mikrofonen geht die 3D-Peilung schon bei 2 Ausfällen verloren. Mit 7–8 ist sie nur 5–15 % genauer;
  dafür bräuchte es ein FPGA oder einen größeren Prozessor. Der STM32U5 verarbeitet genau 6 Mikrofone in Hardware.
- Bei 6 Mikrofonen peilt der Klapp-Knoten auch nach dem Ausfall zweier beliebiger Mikrofone noch genauer als das
  bisherige Scheibendesign im intakten Zustand.
- **Bodenreflexion:** Auf Wiese ist sie unkritisch. Auf hartem Boden (Asphalt, Beton) verdoppelt sie den Elevationsfehler
  am Horizont, wenn die Auswertung den Boden nicht kennt. Das Gerät sollte deshalb ein Bodenmodell verwenden und die Bodenart
  bei der Einrichtung abfragen oder selbst messen.
- **Wetterschutz der Elektronik:** abgedichtete Wanne mit Druckausgleich, mit 20 mm Luftspalt unter der Platte (hinterlüftet, `THERMIK.md`); dazu optional ein
  Nordschild zwischen den Bügelrohren (Abschnitt 3).
- **CAD-Modell:** `cad/klappknoten.step` (aufgeklappt, 101 Körper) und `cad/klappknoten_zu.step` (Transportzustand),
  erzeugt mit `cad/klappknoten.py` (CadQuery). Die Toolchain-Prüfung `step_check` meldet in beiden Zuständen einen
  zusammenhängenden Aufbau ohne Durchdringungen. Bild: `cad/klappknoten.png`.

## 1. Mikrofonplätze (`sim/mikrofone_klapp.py`, `ergebnisse/mikrofone_klapp.md`)

Kandidaten: G = Firstenden (Kappen auf der Scharnierachse), P = Seitenkanten der Platte, B = Bügelrohre außen,
PM = Plattenmitte (Unterseite), FM = Firstmitte. Cramér-Rao-Schranke im Freifeld, SNR −10 dB je Mikrofon,
Median σ Azimut / σ Elevation in Grad, Elevation 0–60°.

| Anordnung | intakt | σ El. am Horizont | schlechtester Einzelausfall | schlechtester Doppelausfall |
|---|---|---|---|---|
| 4 diagonal (G1 G2 P1 B2) | 0,10 / 0,13 | 0,14 | keine 3D-Peilung | keine 3D-Peilung |
| 4 ohne First (P1 P2 B1 B2) | 0,07 / 0,12 | 0,72 | keine 3D-Peilung | keine 3D-Peilung |
| 5 (G1 G2 P1 P2 B1) | 0,08 / 0,10 | 0,12 | 0,13 / 0,14 | keine 3D-Peilung |
| **6 (G, P, B je 2)** | **0,06 / 0,08** | **0,10** | **0,08 / 0,10** | **0,13 / 0,14** |
| 7 (+ Plattenmitte) | 0,06 / 0,07 | 0,10 | 0,07 / 0,09 | 0,10 / 0,12 |
| 8 (+ Plattenmitte + Firstmitte) | 0,05 / 0,07 | 0,08 | 0,07 / 0,08 | 0,11 / 0,10 |
| zum Vergleich: P5-Scheibe intakt | 0,16 / 0,22 | 0,31 | | |

- Mit 3 übrigen Mikrofonen ist keine eindeutige 3D-Richtung mehr möglich. Deshalb sind 4 Mikrofone für ein wartungsarmes
  Gerät zu wenige, 5 knapp.
- Die Firstmikrofone sind für die Elevation am Horizont wichtig: Ohne sie (4 ohne First) wird sie 5-mal schlechter.

**Höhe der unteren 4 Mikrofone** (Anteil f der Länge vom First):

| f | Höhe über Boden | σ Azimut | σ Elevation | σ El. am Horizont |
|---|---|---|---|---|
| 0,33 | 24 cm | 0,09 | 0,15 | 0,21 |
| 0,50 | 18 cm | 0,07 | 0,10 | 0,14 |
| **0,67** | **12 cm** | **0,06** | **0,08** | **0,10** |
| 0,80 | 7 cm | 0,05 | 0,07 | 0,09 |
| 0,95 | 2 cm | 0,05 | 0,06 | 0,07 |

Je tiefer, desto größer die Höhenspanne und desto genauer, aber der Gewinn unter 12 cm ist klein.
Darunter wachsen die Risiken durch Schnee, Gras, Spritzwasser und Schmutz (`ROBUSTHEIT.md`). 12 cm ist der Kompromiss.
In Gebieten mit viel Schnee oder hohem Gras: f = 0,5 (18 cm), dabei etwa 30 % ungenauer.

**Bodenreflexion** (Monte Carlo, 6 Mikrofone, Spiegelquelle; Wiese nach Delany-Bazley, Strömungswiderstand 200 kPa·s/m²;
hart: Reflexionsfaktor 0,95; SNR −10 dB, n = 60, Median in Grad):

| Fall | Gesamtfehler | Elevation | Elevation bei El < 15° | mittlere Verfälschung bei El < 15° | Ausreißer |
|---|---|---|---|---|---|
| Freifeld | 0,22 | 0,16 | 0,16 | +0,0° | 0 % |
| Wiese, Auswertung ohne Boden | 0,24 | 0,19 | 0,21 | −0,7° | 0 % |
| Wiese, mit Bodenmodell | 0,22 | 0,17 | 0,17 | 0,0° | 0 % |
| hart, ohne Boden | 0,33 | 0,29 | 1,22 | −0,8° | 2 % |
| hart, mit Bodenmodell | 0,26 | 0,19 | 0,17 | −2,8° (durch 3 % Ausreißer) | 3 % |

- Auf weichem Boden schluckt die Wiese den Großteil der Reflexion über 1 kHz. Mit Bodenmodell verschwindet der Effekt.
- Auf hartem Boden kommt die Reflexion fast so stark an wie der Direktschall. Nahe am Horizont verschmelzen Quelle
  und Spiegelquelle, und die Elevation wird nach unten gezogen. Das Bodenmodell hilft im Median, aber einzelne Peilungen
  springen auf die Spiegelquelle. Abhilfe: Bodenart bei der Einrichtung angeben oder per Prüflautsprecher messen,
  auf hartem Untergrund eine Gummi- oder Kunstrasenmatte unterlegen, oder den Knoten auf einen Pfahl setzen.
- Vereinfachungen: ebene Wellen, ebener Boden, keine Beugung am Gehäuse. Am Muster auf Wiese und Asphalt messen.

**Was nicht gerechnet ist:** Windgeräusch an den Kapseln und an der Platte. In Bodennähe ist der Wind schwächer;
die Firstkappen stehen aber in der Strömung über der Kante. Windschutz (offenporiger Schaum oder Gewebe) vorsehen.
Ausführung der Kapseln: siehe `KAPSELN.md` (Empfehlung: Sinterkuppel aus grobem PE, Öffnung nach unten).

## 2. CAD-Modell (`cad/klappknoten.py`)

Einheit mm. Ursprung am Boden unter der Mitte der Scharnierachse, Platte nach −y (Süden), Bügel nach +y.
Parameter stehen oben im Skript (Plattengröße, Bügellänge, Kapselhöhe `Z_PORT`, Modul, Wanne, Nordschild `SCHILD`).
Die Kapseln kommen aus `cad/kapseln.py` (Konzept C).
Aufruf `python klappknoten.py` (aufgeklappt) bzw. `python klappknoten.py --zu` (Transport), `--ohne-schild` ohne Nordschild;
Bilder mit `python render.py`.

| Baugruppe | Ausführung im Modell | Hinweise für die Konstruktion |
|---|---|---|
| Plattenträger | 500 × 500 × 6 mm, 45° geneigt, Unterkante auf dem Boden; 3 Scharnieraugen (Ecken und Mitte) an der Oberkante | real Spritzguss ASA, verrippt (ca. 0,6 kg); Modul eingeklebt |
| Solarmodul | 340 × 250 × 3,2 mm (Glas-Glas, ca. 10 Wp), 40 mm unter dem First | oberer Plattenbereich: weniger Verschattung durch Gras, Schnee rutscht ab |
| Stützbügel | 2 Rohre Ø20 (Alu 20 × 1,5 oder GFK) bei x = ±300 + Fußtraverse, Länge 520 mm | 520 statt 500 mm, damit die Traverse beim Zuklappen hinter der Plattenkante liegt; Öffnungswinkel am First 93°; Kabel zu M5/M6 im Rohr |
| Klappmechanismus | Scharnierachse Ø8 Edelstahl (±310 mm) durch alle Augen; Spreizbänder links und rechts halten den Winkel | Spreizband real zweiteilig mit Knickgelenk und Raste (Flachstahl 15 × 2); im Modell als Block |
| Firstkappen M1/M2 | Ø24 × 40 auf den Achsenden, sichern die Achse; Konsole, an der die Kapsel M1/M2 senkrecht hängt | Kabel durch die hohle Achse zum mittleren Auge und in die Wanne |
| Kapseln M3/M4 | Kapsel C an einer Klammer über die Plattenseitenkante, Achse 13 mm neben der Kante, Kuppelspitze 12 cm über Boden | beim Zuklappen 15 mm Abstand zum Bügelrohr; Kabel in einer Rinne an der Plattenunterseite zur Wanne |
| Kapseln M5/M6 | Kapsel C an einer Schelle außen am Bügelrohr, Kuppelspitze 12 cm über Boden | Kabel durch das Rohr zum Scharnier, dort Schlaufe (biegt sich beim Klappen) und in die Wanne |
| Elektronikwanne | 240 × 200 × 45 mm, oben im Dreieck, **hinterlüftet**: eigener Deckel (3 mm, oben Reflexfolie), hängt an 4 Haltedomen Ø12 mit 20 mm offenem Luftspalt unter der Platte; Dichtung (2 mm) zwischen Wanne und Deckel; 7 mm PE-Schaum unter dem Deckel; Druckausgleichselement im Boden | Auslegung in `THERMIK.md`. Platine auf 4 Abstandsbolzen, Bauteile zum Deckel hin; STM32U5, SX1262, ESP32-C3, MPPT-Lader; 3 × LiFePO4 18650 im Halter auf 5 mm Schaumunterlage mit Heizfolie (1–2 W) und zwei NTC an den Zellenden; Prüf-Lautsprecher (Piezo) über einem Schallloch im Boden. Spalt mit Insektengitter (nicht modelliert) |
| LoRa-Antenne | senkrechtes Radom Ø12 × 120 mm auf dem mittleren Scharnierauge, Spitze 49 cm über Boden | höchster Punkt = beste Funkreichweite, rundstrahlend; steckbar für den Transport; Vogelabweiser vorsehen |
| Nordschild (optional) | Hohlkammerplatte PP 480 × 340 × 3 mm zwischen den Bügelrohren, 65 mm nach innen versetzt, 4 Halter | Abschnitt 3; beim Zuklappen liegt es 65 mm über dem Solarmodul und schützt das Glas |
| Erdanker | 2 unter der Fußtraverse, 2 durch Bohrungen nahe der Plattenunterkante | Wind von Süden hebt die 45°-Platte an: bei 25 m/s etwa 100 N gegen ca. 25 N Eigengewicht |

**Maße:** aufgeklappt 700 × 750 × 490 mm (B × T × H, ohne Erdanker), First 358 mm hoch.
Zugeklappt etwa 700 × 540 × 150 mm (ohne Antenne; ohne Nordschild ca. 115 mm; die hinterlüftete Wanne kostet 23 mm),
Masse geschätzt 2,8–3,3 kg. Schnitt durch die Wanne: `cad/wanne_schnitt.png`.

**Mikrofonpositionen** (Mitte MEMS-Mikrofon, mm; bisherige Werte in Klammern):

| Mikrofon | x | y | z | Kuppelspitze über Boden |
|---|---|---|---|---|
| M1, M2 | ±338 (±312) | 0 | 334 (358) | 326 |
| M3, M4 | ±263 (±261) | −203 (−234) | 128 (120) | 120 |
| M5, M6 | ±323 (±301) | +229 (+248) | 128 (135) | 120 |

M1 und M2 sind 68 cm voneinander entfernt und liegen am höchsten, also am weitesten von Schnee und Gras weg.

## 3. Kapseleinbau und Wetterschutz der Elektronik

### Kapseln

- Alle 6 Kapseln sind gleich: Konzept C aus `KAPSELN.md` mit Sinterkuppel aus rußstabilisiertem, grobporigem PE,
  ePTFE-Membran und IM72D128VV01. Sie hängen **senkrecht mit der Öffnung nach unten**. Damit keine Kapsel quer im Regen
  steht, sitzen sie nicht mehr direkt an Kante oder Rohr, sondern an kleinen Haltern:
  - **M1/M2:** an einer Konsole unter der Firstkappe.
  - **M3/M4:** an einer Klammer über die Plattenkante.
  - **M5/M6:** an einer Schelle am Bügelrohr.
- Damit die Kapseln M3/M4 beim Zuklappen neben die Bügelrohre passen, sitzen die Rohre jetzt bei x = ±300 statt ±280.
  Das Gerät wird dadurch 7 cm breiter (700 mm).
- **Peilgenauigkeit** (Cramér-Rao, `sim/kapseln_einbau_crb.py`): σ Azimut / Elevation 0,062° / 0,085° statt 0,060° / 0,078°.
  Bei Ausfall von 2 Mikrofonen sind es 0,137° / 0,153° statt 0,132° / 0,136°. Der kleine Verlust entsteht, weil M1/M2
  jetzt 2,4 cm tiefer hängen. Das ist unkritisch.
- Kabelwege: M1/M2 durch die hohle Achse, M3/M4 in einer Rinne an der Plattenunterseite, M5/M6 durch die Bügelrohre
  und mit einer Schlaufe über das Scharnier. Keine Stecker im Freien.

### Elektronik: was sie schützt (nach Wichtigkeit)

1. **Die Wanne selbst ist dicht (Ziel IP67).** Das ist der eigentliche Schutz; alles andere hält nur Last von ihr fern.
   - Umlaufende Dichtung gegen die Platte. Die Schrauben sitzen außerhalb der Dichtung.
   - Kabel durch vergossene Durchführungen.
   - Die Antenne ist eingeschraubt und gedichtet.
2. **Druckausgleichselement** (ePTFE, z. B. Schraubelement M12, ca. 1–2 €) an der tiefsten Stelle des Wannenbodens.
   - Ohne Druckausgleich „atmet“ die Wanne: Tag-Nacht-Wechsel und Regenschauer auf der warmen Platte erzeugen Unterdruck.
     Er drückt über Jahre feuchte Luft an der Dichtung vorbei, und die Feuchte kondensiert innen.
   - Mit dem Element bleibt der Druck ausgeglichen, Wasser kommt nicht hinein, und Wasserdampf kann wieder hinaus.
3. **Gegen Kondensat:**
   - Platine mit Schutzlack.
   - Bauteile nicht am Wannenboden, Akku im Halter mit Abstand zum Boden.
   - Kein Trockenmittel: Bei offenem Druckausgleich ist es nach wenigen Monaten gesättigt.
   - Die Abwärme der Elektronik ist zu gering, um zu helfen. Die tägliche Erwärmung durch das Solarmodul trocknet die
     Wanne über das Element aber aus.
4. **Lage:**
   - Die Platte ist das Dach: kein direkter Regen, keine Sonne, kein Schnee auf der Wanne.
   - Die Wanne liegt oben im Dreieck, weit weg vom Boden, von Spritzwasser und von Schneeverwehungen.
5. **Hitze ist das größere Risiko als Wasser.**
   - Das Solarmodul wird im Sommer 70–90 °C warm, direkt über der Wanne.
   - LiFePO4 darf nur bis etwa 45 °C geladen werden.
   - Gerechnet in `THERMIK.md`: Wanne direkt an der Platte bis 61 °C, Dämmlage allein reicht nicht. Deshalb hängt die
     Wanne jetzt mit 20 mm Luftspalt und reflektierendem Deckel unter der Platte (Akku 42 °C); im Winter heizt eine
     Heizfolie den Akku vor dem Laden.

### Nordschild zwischen den Bügelrohren (dein Vorschlag)

Modelliert als Hohlkammerplatte aus PP, 480 × 340 × 3 mm, 65 mm nach innen versetzt, mit 4 Haltern an den Rohren.
Sie lässt oben unter dem First und unten über dem Boden je etwa 9 cm frei. Beim Zuklappen schwenkt sie mit dem Bügel
und legt sich mit 65 mm Abstand über das Solarmodul; dort schützt sie das Glas beim Transport. Die Prüfung `step_check`
findet in beiden Zuständen keine Durchdringung.

| | Wirkung |
|---|---|
| + Schlagregen, Schnee | hält Schlagregen und Treibschnee aus Norden von Wanne und Innenraum fern; weniger Schneeverwehung im Dreieck |
| + Winter | bremst den Wind im Innenraum, die Wanne kühlt langsamer aus. Das hilft dem Akku beim Laden bei Frost (`ENERGIEBILANZ.md`) |
| + Mechanik | steift den Bügel gegen Verschieben aus, schützt das Solarglas beim Transport |
| + Schutz | Hagel, Vögel, neugierige Hände und Tiere kommen nicht direkt an Wanne und Kabel |
| − Sommer | weniger Durchlüftung unter dem heißen Modul. Deshalb die Lücken oben und unten offen lassen (Kamineffekt) |
| − Wind | zusätzlich etwa 70 N bei 25 m/s aus Norden (0,16 m², Staudruck 375 Pa, c ≈ 1,2). Die Erdanker an der Traverse nehmen das auf; nachrechnen |
| − Klappern, Eigenschwingungen | Eine dünne Platte schwingt im Wind bei einigen 10 Hz und kann über die Rohre zu M5/M6 übertragen werden. Deshalb Hohlkammer- oder Wellplatte (steif, leicht), Halter mit Gummipuffern |
| − Tiere | ein geschützter, halbdunkler Raum lockt Wespen und Mäuse an. Die offenen Stirnseiten und Lücken machen ihn heller und zugiger; an der Wanne keine Spalten und Vorsprünge |
| − Akustik | M3–M6 liegen außerhalb des Schilds (Schild ±240 mm, Kapseln bei ±263 und ±323 mm). Schall aus Norden erreicht sie frei; die Beugung am größeren Körper ist nicht gerechnet |
| − Transport | zugeklappt 150 statt ca. 115 mm dick |
| Kosten | Hohlkammerplatte PP gestanzt + 4 Halter: ca. 2–3 €, ca. 0,15 kg |

**Empfehlung:**
- Die dichte Wanne mit Druckausgleich ist Pflicht.
- Das Nordschild lohnt sich vor allem in Lagen mit Schnee und Wind. Es ist billig, und der Transportschutz für das Glas
  kommt als Bonus dazu.
- Ich würde es im Muster vorsehen, aber als abnehmbares Teil, und im Feldtest die Wannentemperatur (Sommer, Winter) und
  das Windgeräusch an M5/M6 mit und ohne Schild messen.

## 4. Offene Punkte

1. **Windgeräusch** an Firstkappen, Kapseln und Platte: am Muster messen; Form der Kappen danach festlegen.
2. **Standsicherheit:** Windlast und Erdanker nachrechnen (FEM-Toolchain), Ankerlänge je Bodenart.
3. **Spreizband und Raste** konstruieren (Aufklappen ohne Werkzeug, Einrasten hörbar).
4. **Antenne:** LoRa-Reichweite in 49 cm Höhe messen; Radom so gestalten, dass Vögel nicht darauf sitzen.
5. **Plattenverrippung** und Spritzgussgerechtigkeit; Eigenfrequenzen der Platte mit der FEM-Toolchain
   (Ziel über 500 Hz, wie in `OPTIMIERUNG.md`).
6. **Thermik:** gerechnet in `THERMIK.md`. Ergebnis: Die Wanne direkt unter dem Modul wird im Sommer zu heiß
   (Akku bis 61 °C). Die Wanne bekommt deshalb einen eigenen, reflektierenden Deckel und hängt mit 20 mm Luftspalt
   unter der Platte (Akku 42 °C); dazu 1–2 W Akkuheizung aus Solarüberschuss für das Laden bei Frost.
   Im CAD-Modell umgesetzt. Offen: Haltedome und Kabeldurchführung Platte → Deckel konstruieren, Insektengitter
   am Spalt, Messung am Muster (Abschnitt 6 in `THERMIK.md`).
7. **Nordschild:** Eigenfrequenz und Befestigung, Windlast auf die Erdanker.
8. **Kapselhalter** (Klammer, Schelle, Konsole) spritzgussgerecht konstruieren; Kabeldurchführungen dicht.
