# Gewölbte und pyramidenförmige Gehäuse

Stand 2026-12-13. Frage: Bringen ein gewölbtes oder pyramidenförmiges Gehäuse (1) Schutz vor Schnee und Laub
und (2) durch räumlich versetzte Mikrofone eine bessere 3D-Ortung? Gerechnet wurden der Solarertrag
(PVGIS), die Richtungsbestimmung mit Mikrofonen auf einem schallharten Körper (Kugel als Ersatzmodell)
und die Eigenfrequenzen einer Pyramide mit der FEM-Toolchain.

## Kurzfazit

1. **Die Idee ist gut. Die Neigung muss aber mindestens 30–35° betragen.** Der Vorschlag von 5–10° in
   `ENERGIEBILANZ.md` war zu flach. Erst ab etwa 30–35° rutscht Schnee zuverlässig, ab 45° deutlich schneller.
2. **3D-Ortung:** 9 Mikrofone auf einer Pyramide bzw. Kuppel mit 30 cm Grundfläche peilen bei −15 dB SNR je
   Mikrofon auf **0,5–0,8°** (Median) genau, das bisherige P5 auf 1,5°. In Horizontnähe ist der Fehler halb so groß.
   Das Gehäuse stört kaum, wenn die Auswertung es kennt (Kalibriertabelle). Es liefert sogar
   **+4 bis +6 dB Druckstau** an den Mikrofonen, die der Drohne zugewandt sind (1–4 kHz).
3. **Die Ortungsgrenze bei sehr leisen Signalen (−20 dB) verschiebt die Form nicht.** Dafür hilft nur eine größere
   Apertur, etwa N9 mit Außenmikrofonen (siehe `OPTIMIERUNG.md`).
4. **Solar:** Eine Pyramide mit 35° bringt auf gleicher Grundfläche 22 % mehr Zellen und im Winter 25–40 % mehr Ertrag.
   Bei Frost begrenzt aber weiterhin der Akku, nicht die Fläche. Die Nordseite kann ohne Zellen bleiben.
5. **Mechanik:** Die Pyramidenschale ist sehr steif (erste Eigenform der Schale 641 Hz), braucht aber
   **Rippen von der Mastnabe zu den Kanten**. Ohne Rippen kippt das Gehäuse auf der Bodenplatte bei 50 Hz.
   Mit Rippen sind es 526 Hz (35°) bzw. 407 Hz (50°), ähnlich wie die versteifte Scheibe V4 (582 Hz).
   Der Mikrofonstab für M5 entfällt, die Spitze trägt das Mikrofon.
6. **Empfehlung:** Vierseitige Pyramide, 35° Neigung, 28 × 28 cm Grundfläche, 10 cm hoch. Mikrofone an der Spitze,
   an den 4 Unterkanten und auf den 4 Graten (K9). Glatte, rahmenlose Glasoberfläche.

## 1. Schnee und Laub

| Neigung | Wirkung | Quelle |
|---|---|---|
| 23° → 33° → 43° | Abtau-/Abrutschzeit −40 % bzw. −85 % gegenüber 23° | Feldversuch Xi'an 2023 |
| 30–35° | deutliche Verbesserung, besser bis 60° | US DOE, Winter-Härtung von PV |
| 10° / 20° / 35° | steilere Anlagen werden früher und schneller frei | OSTI-Bericht |
| rahmenlos | schneller frei als gerahmte Module (Kante hält Schnee) | Michigan Tech / Sandia |
| ab ~20° | Abrutschen nur bei sehr glatter Oberfläche (Patentangabe, nicht validiert) | US 10,924,057 |

Folgerungen:
- **Mindestens 35° Neigung**, keine Kante oder Rahmen an der Unterkante, die Glasfläche läuft über die Traufe hinaus.
  Eine Pyramide mit 35° ist auf 28 cm Grundfläche nur 10 cm hoch.
- **Nasses Laub** und Vogelkot haften auch bei 35°. Regen wäscht sie meist ab, aber nicht sicher.
- **Vögel:** Die Spitze ist ein bevorzugter Sitzplatz. Ein sitzender Vogel macht Kratz- und Rufgeräusche direkt
  am Spitzenmikrofon und verschmutzt die Zellen. Abhilfe: Die Spitze als schmale Mikrofonkappe mit Windschutz
  ausführen, eventuell mit einem dünnen Abweiserdraht. Am Prototyp beobachten.
- **Regen auf Glas** ist eine breitbandige Störung, bei jedem Gehäuse. Auf schrägen Flächen läuft das Wasser schneller ab,
  ändert aber nichts am Aufprallgeräusch. Die Mikrofone müssen vom Glas entkoppelt sein.

## 2. Solarertrag (`sim/gehaeuse_solar.py`, `ergebnisse/gehaeuse_solar.md`)

Gleiche Grundfläche (Ø 32 cm bzw. 28 × 28 cm), PVGIS stündlich 2015–2020, PR 0,75. Bei einer Pyramide hat jede Seite
1/4 der Grundfläche projiziert. Ein Kegel ist näherungsweise gleich (Mittel über die Himmelsrichtungen).
P_max ist der höchste Dauerverbrauch ohne Ausfall in 6 Jahren mit 20-Wh-Akku.

| Form | Zellen | Winter, schlechteste 14 Tage HH / M [Wh/Tag] | P_max mit Frostsperre HH / M | P_max ohne Frostsperre HH / M |
|---|---|---|---|---|
| Scheibe waagrecht | 11,4 Wp | 2,7 / 5,6 | 86 / 51 mW | 142 / 221 mW |
| Pyramide 35°, 4 Seiten | 13,9 Wp | 3,4 / 6,8 | 86 / 51 mW | 172 / 234 mW |
| Pyramide 35°, ohne Nordseite | 10,4 Wp | 2,8 / 5,5 | 86 / 51 mW | 148 / 207 mW |
| Pyramide 50°, 4 Seiten | 17,7 Wp | 4,3 / 8,3 | 86 / 51 mW | 196 / 254 mW |
| Pultdach 35° Süd (Referenz) | 13,9 Wp | 4,7 / 9,0 | 86 / 51 mW | 198 / 241 mW |

- Jede Form liefert ein Vielfaches des Bedarfs von 23–35 mW. **Die Fläche ist bei jeder Form unkritisch.**
  Mit Frostsperre bestimmt allein die längste Frostperiode den Akku, die Form ändert daran nichts.
- **Pyramide ohne Zellen auf der Nordseite:** Ertrag etwa wie die Scheibe, aber 9 % weniger Zellfläche. Dort ist
  Platz für Antennen und Lüftung. Das Gerät müsste dann allerdings nach Süden ausgerichtet montiert werden.
  Mit Zellen auf allen 4 Seiten ist die Montagerichtung beliebig; das ist für Errichter einfacher.
- **Verschaltung:** Die Seiten werden unterschiedlich beschienen. Seitenweise Strings parallel mit Dioden genügen,
  denn die Spannung hängt kaum von der Einstrahlung ab. Ein MPPT-Eingang je Seite ist nicht nötig.
- Schnee ist in den PVGIS-Daten nicht enthalten. Der eigentliche Gewinn der Pyramide ist, dass sie nach
  Schneefall in Stunden statt Tagen wieder Strom liefert.

## 3. 3D-Mikrofonanordnung und Beugung am Gehäuse (`sim/gehaeuse_doa.py`)

**Modell:** starre Kugel mit r = 16 cm (analytische Lösung) als Ersatz für Kuppel und Pyramide, darauf die Anordnung K9:
4 Mikrofone am Rand (Elevation 0°), 4 auf halber Höhe (45°, um 45° versetzt, entspricht den Graten), 1 an der Spitze.
Signal: Empa-Spektrum „Classic“ 2,85 kg, 1 s Mittelung, diffuses Störfeld (ebenfalls gebeugt) plus Eigenrauschen.
Das SNR ist auf das ungestörte Schallfeld bezogen, d. h. dieselbe Drohne in derselben Entfernung.
n = 80 Richtungen je Zeile, Elevation 0–60°.

**Pegel am Mikrofon relativ zum ungestörten Feld [dB]** (`ergebnisse/gehaeuse_abschattung.md`):

| Lage zur Quelle | 250 Hz | 500 Hz | 1 kHz | 2 kHz | 4 kHz |
|---|---|---|---|---|---|
| zugewandt | +1,9 | +3,6 | +4,9 | +5,6 | +5,9 |
| seitlich | −0,4 | +0,7 | +1,4 | +2,3 | +2,5 |
| Schattenzone (135°) | −0,3 | −1,8 | −3,6 | −4,3 | −5,0 |

Unter 300 Hz (Blattfolgeton großer Drohnen) ist der Körper akustisch unsichtbar. Darüber entsteht eine milde
Richtwirkung von bis zu 10 dB vorne/hinten, ohne Trichter. Die Laufzeit zum zugewandten Mikrofon ist bei
tiefen Frequenzen 1,5-mal so lang wie im Freifeld; das muss die Auswertung wissen.

**Richtungsfehler [Grad]:** Median / 90-%-Quantil, Anteil Ausreißer > 10°, Elevationsfehler bei Elevation < 15°

| Fall | −15 dB | −10 dB | El.-Fehler bei −15 dB |
|---|---|---|---|
| P5 30 cm frei (bisheriges Design) | 1,5 / 3,2, 2 % | 0,5 / 0,8 | 1,6 |
| K9 ohne Körper (Freifeld) | 0,8 / 1,5, 0 % | 0,3 / 0,5 | 0,7 |
| K9 auf Kugel, Auswertung ignoriert Körper | 0,8 / 1,5, 0 % | 0,4 / 0,8 | 0,8 |
| K9 auf Kugel, Phasentabelle | 0,7 / 1,3, 0 % | 0,2 / 0,5 | 0,5 |
| K9 auf Kugel, Phase und Pegel | **0,5 / 1,2**, 0 % | 0,2 / 0,4 | **0,3** |

Bei −20 dB versagen alle Varianten mit 30 cm (Median 50–65°, 64–88 % Ausreißer).

Bewertung:
- **Die räumliche Anordnung bringt etwa einen Faktor 2** gegenüber P5. Ein Teil davon kommt von der Zahl der
  Mikrofone (9 statt 5). Die Pyramide ist aber genau die Form, die 9 Mikrofone in 3D ohne Stäbe und Arme trägt.
- **Das Gehäuse schadet nicht:** Eine 3D-Anordnung, die in alle Richtungen ähnlich ist, verträgt die
  Laufzeitdehnung durch den Körper gut, weil sie alle Mikrofone ähnlich betrifft. Mit Kalibriertabelle (Phase und Pegel)
  wird es noch etwas besser, weil die Abschattung zusätzlich verrät, aus welcher Richtung der Schall kommt.
  Bei einem flachen Array (P5) würde dieselbe Laufzeitdehnung die Elevation verfälschen.
- **Die Ortungsgrenze bleibt** bei etwa −15 dB je Mikrofon, gleich für alle 30-cm-Varianten. Mehr Reichweite für die
  Richtung bringen nur eine größere Apertur oder längere Mittelung (`OPTIMIERUNG.md`).
- **Grenzen des Modells:** Die Kugel hat keine Kanten. Eine Pyramide beugt an Graten und Unterkante anders,
  und der Mast stört von unten. Die echte Übertragungsfunktion muss gemessen werden
  (Drehteller im Freien, Lautsprecher in 10 m, je 5° Azimut und Elevation) oder mit einem BEM-Programm gerechnet
  werden (z. B. bempp-cl). Die CalculiX-Toolchain rechnet keine Akustik.
  Die Messung bekommt jedes Gerät ohnehin einmal als Typkalibrierung.

## 4. Mechanik: Eigenfrequenzen (FEM-Toolchain, `fem/p*.yaml`)

Schalenmodell (S8R), Seitenflächen Solarlaminat-Ersatz 6,2 mm, Bodenplatte PA6-GF30 3 mm, Nabe r 60 mm 5 mm,
Mastklemme starr. Werkstoffwerte sind Platzhalter. Netzstudie h 5 → 3 mm < 2 %. Alle Läufe gültig.

| Variante | f1 | f2 | f3 | Eigenform |
|---|---|---|---|---|
| Scheibe V1 (eben) | 132 Hz | | | Plattenbiegung |
| Scheibe V4 (Rippen 50 mm, Schürze) | 582 Hz | | | Kippen/Biegung |
| Pyramide 35°, nur Bodenplatte | **50** | 50 | 61 | ganzes Gehäuse kippt/dreht auf der Bodenplatte |
| Pyramide 35° + 4 Diagonalrippen 4 mm | **526** | 527 | 641 | Kippen auf Rippen und Nabe |
| Pyramide 50° + 4 Diagonalrippen 4 mm | 407 | 407 | 568 | Kippen (höherer Schwerpunkt) |

- Die Schale selbst ist durch ihre Faltung sehr steif. Die erste Eigenform, bei der sich die Flächen selbst verformen,
  liegt über 640 Hz. Die Schwachstelle ist die Verbindung zur Mastnabe.
- Ziel bleibt mindestens 700 Hz (Abstand zum Drohnenband 80–500 Hz). Möglich mit einer Aluminiumnabe, höheren Rippen
  oder einem Mittelrohr von der Nabe bis zur Spitze, das zugleich das Spitzenmikrofon trägt.
  Die 35°-Form ist hier günstiger als 50°.
- Gegenüber der Scheibe entfällt der Mikrofonstab für M5 (550–1000 Hz, Windtöne bei 60–125 Hz).
- Die Masse von Elektronik und Akku fehlt noch. Sitzen sie unten auf der Bodenplatte oder an der Nabe, senken
  sie die Frequenz kaum.

## 5. Formvergleich

| Form | Schnee | Solarzellen | Wind- und Strömungsgeräusch | Akustik (Beugung) | Fertigung |
|---|---|---|---|---|---|
| Scheibe (bisher) | schlecht | eben, Standard | gering (flach) | gering | einfach |
| Pyramide 4-seitig | gut ab 35° | eben, 4 Dreiecke | Grate und Spitze erzeugen Wirbel | Kantenbeugung, messen | einfach, Glas zuschneiden |
| Polyeder 6–8-seitig | gut | eben, mehr Zuschnitt | weniger als 4-seitig | näher an Kegel | mittel |
| Kegel/Kuppel | gut | gebogen: flexible Zellen, teurer, kürzere Lebensdauer | am geringsten | glatt, gut modellierbar | Spritzguss, teure Form |

**Mikrofonplätze auf einer Pyramide:**
- **Spitze:** unter einer kleinen Kappe mit Windschutz und Membran, Öffnung seitlich oder nach unten. Kein Wasser von oben.
- **Grate auf halber Höhe:** Am Grat läuft das Wasser nach beiden Seiten ab, er ist der trockenste Platz einer
  geneigten Fläche. Kleiner Buckel mit Membran (Gore) und Öffnung zur Seite.
- **Unterkante (Traufe):** unter dem Glasüberstand, Öffnung nach unten, geschützt vor Regen und Schnee.
  Für Quellen über dem Horizont liegen sie leicht im Schatten der Traufe, das ist in der Kalibriertabelle enthalten.
- **Nicht** mitten in eine Fläche: Dort läuft Wasser über die Öffnung.

## 6. Empfehlung

> **Nachtrag:** Das Satteldach mit 8–10 Mikrofonen (Abschnitt 6b) ist akustisch gleichwertig oder etwas besser als die
> Pyramide, hat rechteckige Standard-Solarflächen und geschütztere Mikrofonplätze. Es ist damit der neue Favorit;
> die Pyramide bleibt die Alternative, wenn die Genauigkeit in alle Richtungen gleich sein soll.

- **Vierseitige Pyramide 35°, Grundfläche 28 × 28 cm, Höhe 10 cm**, rahmenlose Glas-Solarflächen auf allen Seiten,
  4 Diagonalrippen und eine Nabe aus Aluminium. FEM-Ziel ≥ 700 Hz.
- **K9-Mikrofonanordnung:** 1 Spitze, 4 Grate, 4 Traufe. Der Wecker bleibt bei 2 Mikrofonen (Spitze + 1 Traufe).
  Das Spitzenmikrofon ist für Drohnen von oben fast immer zugewandt und bekommt +3 bis +6 dB Druckstau.
- **Auswertung mit Kalibriertabelle** (Phase und Pegel je Richtung und Frequenz), einmal je Typ gemessen.
- Für die Pro-Version mit großer Apertur bleiben die Außenmikrofone (N9) zusätzlich möglich.
- Gegenüber der Scheibe entfallen der Mikrofonstab und dessen Windtöne. Schnee rutscht ab, und es kommen 4 Mikrofone
  ohne zusätzliche Mechanik hinzu. Dafür kosten die 4 zugeschnittenen Glas-Solarflächen mehr als eine runde Scheibe,
  und der Wind am Gehäuse muss am Prototyp gemessen werden.

## 6b. Satteldach (Nachtrag 13.12.2026)

Form: quadratische Grundfläche 28 × 28 cm, zwei Dachflächen mit 37° Neigung, First 10,5 cm hoch, First entlang y.
Mikrofone: 2 Giebelspitzen, 4 Ortgang-Mitten (schräge Giebelkanten), wahlweise 2 Traufmitten, 4 untere Ecken,
Firstmitte. Skript `sim/geometrien_aufloesung.py`, Ergebnisse `ergebnisse/geometrien_crb.md/.png`, `geometrien_mc.md`.

**Methode.** (A) Cramér-Rao-Schranke: die bestmögliche Standardabweichung in Azimut und Elevation, getrennt für
jede Einfallsrichtung. Sie ist schnell und für beliebige Geometrien rechenbar, gilt aber nur oberhalb der
Ortungsschwelle. (B) Monte Carlo mit dem echten Schätzer (SRP-PHAT, diffuses Störfeld): zeigt auch die Schwelle.
Beide im Freifeld, Drohne Classic, 1 s Mittelung, SNR je Mikrofon. Die Beugung am Gehäuse ist nicht enthalten;
nach Abschnitt 3 ändert sie mit Kalibriertabelle wenig.

**A: Cramér-Rao-Schranke, SNR −10 dB** (σ in Grad, Median über alle Richtungen mit Elevation 0–60° / schlechteste Richtung)

| Geometrie | Mics | Apertur | Höhenspanne | σ Azimut | σ Elevation | σ El. am Horizont (0–10°) | Azimut-Anisotropie |
|---|---|---|---|---|---|---|---|
| Q4 flach (nur zum Vergleich) | 4 | 30 cm | 0 | 0,17 / 0,30 | 0,30 / ∞ | 1,7 / ∞ | 1,0 |
| P5 Scheibe (bisher) | 5 | 30 cm | 10,6 cm | 0,16 / 0,28 | 0,22 / 0,32 | 0,31 | 1,0 |
| Pyramide 35°, 9 Mics | 9 | 40 cm | 9,8 cm | 0,10 / 0,17 | 0,15 / 0,27 | 0,26 | 1,0 |
| Satteldach, 6 Mics (Giebel + Ortgang) | 6 | 31 cm | 5,3 cm | 0,17 / **0,41** | 0,27 / **0,47** | 0,46 | **2,5** |
| Satteldach, 8 Mics (+ Traufmitten) | 8 | 31 cm | 10,5 cm | 0,11 / 0,22 | 0,16 / 0,25 | 0,25 | 1,4 |
| Satteldach, 10 Mics (+ Ecken) | 10 | 40 cm | 10,5 cm | **0,08 / 0,16** | **0,12 / 0,21** | **0,20** | 1,4 |
| Satteldach, 11 Mics (+ Ecken + Firstmitte) | 11 | 40 cm | 10,5 cm | 0,08 / 0,16 | 0,12 / 0,18 | 0,18 | 1,4 |
| N9 1 m (Pro, Außenmikrofone) | 9 | 100 cm | 10,6 cm | 0,04 / 0,07 | 0,07 / 0,28 | 0,23 | 1,0 |

Die Schranke skaliert mit dem SNR (σ Elevation, Satteldach 10 / P5): −20 dB 0,80 / 1,70°, −15 dB 0,29 / 0,58°,
−10 dB 0,12 / 0,22°, −5 dB 0,06 / 0,10°.

**B: Monte Carlo** (Median / 90-%-Quantil des Betrags in Grad, Ausreißer = Gesamtfehler > 10°, n = 60)

| Geometrie | SNR | Azimut | Elevation | Elevation bei El < 15° | Ausreißer |
|---|---|---|---|---|---|
| P5 Scheibe | −15 dB | 0,77 / 1,9 | 0,90 / 2,5 | 1,16 | 3 % |
| Pyramide 9 | −15 dB | 0,36 / 1,0 | 0,69 / 1,5 | 1,11 | 0 % |
| Satteldach 6 | −15 dB | 0,80 / 2,8 | 1,30 / 3,6 | 2,30 | 7 % |
| Satteldach 10 | −15 dB | **0,37 / 1,1** | **0,45 / 1,1** | **0,70** | 0 % |
| P5 Scheibe | −10 dB | 0,30 / 0,6 | 0,44 / 1,0 | 0,53 | 0 % |
| Pyramide 9 | −10 dB | 0,17 / 0,4 | 0,30 / 0,8 | 0,33 | 0 % |
| Satteldach 6 | −10 dB | 0,23 / 0,6 | 0,38 / 1,0 | 1,00 | 0 % |
| Satteldach 10 | −10 dB | **0,12 / 0,3** | **0,21 / 0,6** | **0,29** | 0 % |
| alle | −18 dB | Median 1,4–61°, 32–63 % Ausreißer: Schwelle erreicht (P5 50 %, Pyramide 32 %, Satteldach 10: 43 %, Satteldach 6: 63 %) | | | |

Der echte Schätzer liegt etwa beim 1,5- bis 2-Fachen der Schranke; die Rangfolge ist in beiden Rechnungen gleich.

**Bewertung**
- **Nur Giebel + Ortgang (6 Mics) reicht nicht.** Die Mikrofone liegen quer zum First nur ±7 cm auseinander und
  in der Höhe nur 5 cm. Kommt der Schall aus Firstrichtung, ist der Azimut 2,5-mal schlechter, und die Elevation ist
  insgesamt schlechter als bei der bisherigen Scheibe. Diese Variante ist außerdem am frühesten an der Schwelle.
- **Mit Mikrofonen unten (Traufmitten oder Ecken) ist das Satteldach die beste der kompakten Formen.**
  Die 10-Mic-Variante ist etwa doppelt so genau wie P5 und so gut wie die Pyramide, in der Elevation am Horizont besser.
  Die Ecken vergrößern die Apertur auf 40 cm (Diagonale) und bringen die Höhenspanne auf die volle Firsthöhe.
  Mit den 2 Traufmitten statt der Ecken (8 Mics) erreicht man den Großteil davon mit 2 Mikrofonen weniger.
- **Restliche Richtungsabhängigkeit:** Azimut quer zum First 1,4-mal besser als längs. Für einen Sensor, der eine
  Grundstücksgrenze überwacht, lässt sich der First so legen, dass die wichtige Richtung quer dazu liegt.
- Eine Firstmitte bringt kaum etwas.
- **Gegen die Schwelle bei sehr leisen Signalen hilft auch das Satteldach nicht.** Mehr Reichweite für die Richtung
  bringt nur eine größere Apertur (N9) oder längere Mittelung.

**Weitere Eigenschaften des Satteldachs**
- **Solar:** zwei rechteckige Flächen 28 × 17,5 cm, Standardzellen ohne Dreieckszuschnitt. Ertrag wie bei der Pyramide
  (13,9 Wp; schlechteste 14 Wintertage Hamburg 3,6 Wh/Tag bei First Ost-West, 3,2 bei Nord-Süd), also unabhängig
  von der Montagerichtung ausreichend (`ergebnisse/gehaeuse_solar.md`).
- **Mikrofonplätze:** Die Giebelspitzen liegen unter dem First- und Ortgangüberstand, Öffnung waagrecht nach außen
  in der senkrechten Giebelwand. Das ist der geschützteste Platz der ganzen Form, wie ein Lüftungsgitter am Hausgiebel.
  Die Ortgangmitten sitzen ebenfalls in der Giebelwand dicht unter der Kante. Ecken und Traufmitten liegen unter dem Traufüberstand,
  Öffnung nach unten. Kein Mikrofon sitzt in einer Fläche, über die Wasser läuft.
- **Schnee:** 37° rutscht ab. Die senkrechten Giebelwände bleiben frei. Auf dem First kann sich ein Schneegrat halten; er bedeckt keine Zellen.
- **Mechanik:** Die gefaltete Dachplatte mit zwei Giebelwänden ist längs des Firsts sehr steif. Wie bei der Pyramide
  braucht sie eine steife Verbindung zur Mastnabe (Rippen oder Mittelrohr). Noch nicht mit FEM gerechnet.
- **Wind:** Am First und an den Giebelkanten reißt die Strömung ab. Die Giebelmikrofone brauchen einen Windschutz;
  das Windgeräusch muss am Muster gemessen werden, wie bei der Pyramide.
- **Elektronik:** 8–10 Mikrofone brauchen den PDM-Sammler (iCE40) aus `OPTIMIERUNG.md`.

> **Robustheit gegen verdeckte Mikrofone:** siehe `ROBUSTHEIT.md`. Folge für das Satteldach: alle Mikrofone in die Giebelwände
> (10-Mic-Variante), keine an der Traufe; First quer zur Hauptwindrichtung.

## 7. Offen und nächste Schritte

1. **Muster:** Pyramide aus 3D-Druck oder Sperrholz mit 9 Mikrofonen. Übertragungsfunktion auf dem Drehteller messen,
   Windgeräusch im Freien bei 3–10 m/s an Spitze, Grat und Traufe vergleichen.
2. BEM-Rechnung der echten Pyramide, oder die Messung ersetzt sie.
3. FEM mit Aluminiumnabe oder Mittelrohr und den Massen von Elektronik und Akku. Danach die Thermik:
   Die schrägen Flächen bekommen mittags im Sommer weniger Sonne als die waagrechte Scheibe, das Gehäuse
   ist aber höher und hat mehr Innenvolumen.
4. Zuschnittkosten für Solarglas (Dreiecke) beim Modulhersteller anfragen.

## Dateien

- `sim/geometrien_aufloesung.py` → `ergebnisse/geometrien_crb.md`, `geometrien_crb.png`, `geometrien_mc.md` (Satteldach und andere Geometrien)

- `sim/gehaeuse_solar.py` → `ergebnisse/gehaeuse_solar.md`
- `sim/gehaeuse_doa.py` → `ergebnisse/gehaeuse_doa.md`, `ergebnisse/gehaeuse_abschattung.md`
- `fem/geometrie_pyramide.py`, `fem/p35.yaml`, `fem/p50.yaml`, `fem/p35r.yaml`, `fem/p50r.yaml` (Läufe lokal in `fem/runs/`, nicht im Repo)
- `daten/pvgis/ts_{ort}_{35,50}_{0,90,-90,180}.json` (geneigte Flächen, alle Himmelsrichtungen)

## Quellen

- [Xi'an Polytechnic University 2023, Neigung und Schneeabwurf](https://doaj.org/article/7653f15158224a678954e5b43a49f8e1)
- [US DOE: Solar Photovoltaic Hardening for Resilience – Winter Weather](https://www.energy.gov/node/4829003)
- [Michigan Tech: Snow Shedding Strategies (rahmenlose Module)](https://digitalcommons.mtu.edu/michigantech-p2/1308)
- [OSTI-Bericht zu Schneeverlusten fester Anlagen](https://www.osti.gov/servlets/purl/2003416)
- [US 10,924,057: Snow shedding apparatus](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10924057)
- Streuung an der starren Kugel: Rayleigh-Reihe, wie `sim/pegeldifferenz.py`
