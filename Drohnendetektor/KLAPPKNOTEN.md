# Klapp-Knoten: Mikrofonplätze und CAD-Modell

Stand 2026-12-15. Fragen: Wo sollen die Mikrofone am Klapp-Knoten sitzen, wie viele? CAD-Modell mit
Klappmechanismus, Solarmodul, Mikrofonen, Elektronik, Akku und LoRa-Antenne.

## Kurzfazit

- **6 Mikrofone:** 2 an den Firstenden (Wecker), 2 an den Seitenkanten der Platte, 2 außen an den Bügelrohren.
  Die unteren 4 sitzen auf 2/3 der Länge vom First, also etwa 12 cm über dem Boden.
- **6 ist das Optimum:** Mit 5 Mikrofonen geht die 3D-Peilung schon bei 2 Ausfällen verloren. Mit 7–8 ist sie nur 5–15 % genauer;
  dafür bräuchte es ein FPGA oder einen größeren Prozessor. Der STM32U5 verarbeitet genau 6 Mikrofone in Hardware.
- Bei 6 Mikrofonen peilt der Klapp-Knoten auch nach dem Ausfall zweier beliebiger Mikrofone noch genauer als das
  bisherige Scheibendesign im intakten Zustand.
- **Bodenreflexion:** Auf Wiese ist sie unkritisch. Auf hartem Boden (Asphalt, Beton) verdoppelt sie den Elevationsfehler
  am Horizont, wenn die Auswertung den Boden nicht kennt. Das Gerät sollte deshalb ein Bodenmodell verwenden und die Bodenart
  bei der Einrichtung abfragen oder selbst messen.
- **CAD-Modell:** `cad/klappknoten.step` (aufgeklappt, 41 Körper) und `cad/klappknoten_zu.step` (Transportzustand),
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
Parameter stehen oben im Skript (Plattengröße, Bügellänge, Mikrofonhöhe `F_UNTEN`, Modul, Wanne).
Aufruf `python klappknoten.py` (aufgeklappt) bzw. `python klappknoten.py --zu` (Transport), Bilder mit `python render.py`.

| Baugruppe | Ausführung im Modell | Hinweise für die Konstruktion |
|---|---|---|
| Plattenträger | 500 × 500 × 6 mm, 45° geneigt, Unterkante auf dem Boden; 3 Scharnieraugen (Ecken und Mitte) an der Oberkante | real Spritzguss ASA, verrippt (ca. 0,6 kg); Modul eingeklebt |
| Solarmodul | 340 × 250 × 3,2 mm (Glas-Glas, ca. 10 Wp), 40 mm unter dem First | oberer Plattenbereich: weniger Verschattung durch Gras, Schnee rutscht ab |
| Stützbügel | 2 Rohre Ø20 (Alu 20 × 1,5 oder GFK) + Fußtraverse, Länge 520 mm | 520 statt 500 mm, damit die Traverse beim Zuklappen hinter der Plattenkante liegt; Öffnungswinkel am First 93°; Kabel zu M5/M6 im Rohr |
| Klappmechanismus | Scharnierachse Ø8 Edelstahl durch alle Augen; Spreizbänder links und rechts halten den Winkel | Spreizband real zweiteilig mit Knickgelenk und Raste (Flachstahl 15 × 2); im Modell als Block |
| Firstkappen M1/M2 | Ø24 auf den Achsenden, sichern die Achse; darin die Wecker-Mikrofone (T5838) | Schallkanal nach außen, mit ePTFE-Membran und Windschutz |
| Kapseln M3/M4 | Ø16 an den Plattenseitenkanten, 12 cm über Boden | beim Zuklappen 6 mm Abstand zum Bügelrohr |
| Kapseln M5/M6 | Ø16 außen an den Bügelrohren, mit Sattel am Rohr, 13,5 cm über Boden | Kabel durch das Rohr zum Scharnier und weiter zur Wanne |
| Elektronikwanne | 240 × 200 × 45 mm unter der Platte, oben im Dreieck: geschützt vor Regen, Schnee und Sonne | Platine auf 4 Abstandsbolzen; STM32U5, SX1262, ESP32-C3, MPPT-Lader; 3 × LiFePO4 18650 im Halter; Prüf-Lautsprecher (Piezo) über einem Schallloch im Boden |
| LoRa-Antenne | senkrechtes Radom Ø12 × 120 mm auf dem mittleren Scharnierauge, Spitze 49 cm über Boden | höchster Punkt = beste Funkreichweite, rundstrahlend; steckbar für den Transport; Vogelabweiser vorsehen |
| Erdanker | 2 unter der Fußtraverse, 2 durch Bohrungen nahe der Plattenunterkante | Wind von Süden hebt die 45°-Platte an: bei 25 m/s etwa 100 N gegen ca. 25 N Eigengewicht |

**Maße:** aufgeklappt 630 × 750 × 490 mm (B × T × H, ohne Erdanker), First 358 mm hoch.
Zugeklappt etwa 630 × 520 × 70 mm (ohne Antenne), Masse geschätzt 2,5–3 kg.

**Mikrofonpositionen** (Mitte Mikrofonplatine, mm):

| Mikrofon | x | y | z | Aufgabe |
|---|---|---|---|---|
| M1, M2 | ±312 | 0 | 358 | Wecker (T5838, Geräuscherkennung im Schlafmodus), Peilung |
| M3, M4 | ±261 | −234 | 120 | Peilung |
| M5, M6 | ±301 | +248 | 135 | Peilung |

Die beiden Wecker-Mikrofone sind 62 cm voneinander entfernt und liegen am höchsten, also am weitesten von Schnee und Gras weg.

## 3. Offene Punkte

1. **Windgeräusch** an Firstkappen, Kapseln und Platte: am Muster messen; Form der Kappen danach festlegen.
2. **Standsicherheit:** Windlast und Erdanker nachrechnen (FEM-Toolchain), Ankerlänge je Bodenart.
3. **Spreizband und Raste** konstruieren (Aufklappen ohne Werkzeug, Einrasten hörbar).
4. **Antenne:** LoRa-Reichweite in 49 cm Höhe messen; Radom so gestalten, dass Vögel nicht darauf sitzen.
5. **Plattenverrippung** und Spritzgussgerechtigkeit; Eigenfrequenzen der Platte mit der FEM-Toolchain
   (Ziel über 500 Hz, wie in `OPTIMIERUNG.md`).
6. **Thermik** der Elektronikwanne unter der Platte (Sommer) und Heizung der Akkus (Winter).
