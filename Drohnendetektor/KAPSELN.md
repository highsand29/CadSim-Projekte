# Mikrofonkapseln: Konzepte A–D

Stand 16.12.2026, Konzept D (Rohrkapsel) 16.12.2026. Gehört zu `KLAPPKNOTEN.md` (6 Kapseln je Knoten: M1/M2 in den Firstkappen, M3–M6 an Platte und Bügeln).

**Aktueller Stand: Konzept D, die Rohrkapsel im Rahmen (Abschnitt „Konzept D“ unten).** Die Konzepte A–C sind die
Vorstufe; der Innenteil (Membran, Dichtung, Platine, MEMS) und der Sinterwerkstoff von C sind in D übernommen.

Dateien:
- `cad/kapseln.py`: CAD-Modell, Ausgabe `kapsel_A/B/C.step` und `kapseln_kennwerte.json` (Luftvolumina für das Akustikmodell).
- `cad/kapseln_render.py`: Bilder `kapseln_3d.png` und `kapseln_schnitt.png`.
- `sim/kapsel_akustik.py`: akustisches Ersatzschaltbild, Ausgabe `ergebnisse/kapsel_akustik.png` und `.md`.
- Konzept D: `kapseln.rohrkapsel()` in `cad/kapseln.py` → `kapsel_D.step`; Bild `cad/rohrkapsel.png` (`cad/rohrkapsel_render.py`).

## Ziel

Die Kapsel soll

- den Schall im Nutzband 80 Hz–6 kHz unverfälscht durchlassen;
- vor allem bei allen 6 Kapseln **dieselbe, stabile Laufzeit** haben, denn die Peilung beruht auf Laufzeitunterschieden;
- Regen, Schnee, Eis, Staub, Insekten, Spinnen, Schnecken, Vögel und Mäuse fernhalten;
- 5 Jahre ohne Wartung halten;
- bei 6 Stück je Knoten nur wenige Euro kosten.

## Gemeinsamer Innenteil (alle drei Konzepte)

Ein Innenteil für alle drei Konzepte bedeutet: eine Spritzgussform und gleiche Akustik an allen sechs Plätzen. Die Konzepte unterscheiden sich nur in der aufgeschnappten Frontkappe. So lassen sich alle drei am selben Muster vergleichen.

| Teil | Ausführung |
|---|---|
| Kapselkörper | Ø16 × 16 mm, ASA (UV-beständig), 2 mm Stirnwand mit Schallkanal Ø1, Schnappwulst für die Kappe |
| ePTFE-Membran | Ø7 eingeklebt in einer Senkung außen auf der Stirnwand, freie Fläche Ø3 (Typ Gore GAW / Donaldson Tetratex). Wasserdicht nach IP67, lässt Schall durch. **Die eigentliche Dichtung; alles davor ist Schutz der Membran.** |
| Dichtung, Platine | Silikondichtung 0,5 mm; Mikrofonplatine Ø11,6 mit Loch Ø0,8 |
| Mikrofon | MEMS mit Schallöffnung nach unten durch die Platine, an allen Plätzen Infineon IM72D128VV01 (siehe `MIKROFON.md`) |
| Rückseite | Verguss oder Deckel mit Kabeldurchführung; das Kabel läuft im Bügelrohr oder in der Platte (Schutz vor Mäusefraß) |
| **Einbaulage** | **Schallöffnung zeigt nach unten.** Senkrechter Regen trifft sie nicht, Wasser tropft ab, Schmutz setzt sich nicht ab. Im bisherigen Knotenmodell zeigen die Kapseln waagrecht nach außen; das ändere ich in der nächsten CAD-Runde. |

## Die drei Konzepte

![3D](cad/kapseln_3d.png)
![Schnitte](cad/kapseln_schnitt.png)

**A – Lochkappe mit Tropfkante (Ø19 × 11 mm).**
- Kappe aus Edelstahl (tiefgezogen) oder ASA, 7 Löcher Ø0,8 mm.
- 0,8 mm hohe Vorkammer vor der Membran.
- Darunter eine 3,7 mm lange Schürze: Tropfen reißen an ihrer Kante ab, nicht an den Löchern.
- Klein, billig, einfach. Prinzip wie die Mikrofonöffnung eines wasserdichten Handys.

**B – Windschutzhülse mit Netzschaum (Ø30 × 17 mm).**
- Bajonett- oder Schnapphülse mit Bodengitter (19 × Ø2,5) und 6 Seitenfenstern.
- Darin 8 mm offenporiger PU-Netzschaum (20 ppi). Prinzip eines Windschutzes für Messmikrofone, verkleinert.
- Eine frühere Version mit 15,5 mm Schaum habe ich verworfen. Die geschlossene Hülse wirkte als Resonator: +30 dB bei 2,7 kHz.

**C – Sinterkuppel (Ø24 × 3,5 mm Stich).**
- Flache Kuppel aus hydrophobem Sinter-Polyethylen (Wand 1,5 mm, schwarz, UV-stabilisiert), auf einen Trägerring geschnappt.
- Hinter der Kuppel eine Vorkammer von 0,25 cm³, darin die Membran.
- Prinzip wie die Sinterkappen von Gassensoren und Druckausgleichselementen.
- Die Porengröße ist der entscheidende Parameter, siehe unten.

## Akustik: Ersatzschaltbild

Modell (`sim/kapsel_akustik.py`):
- Jede Kapsel ist eine Kette aus Löchern, Kammern, poröser Schicht, Membran und Rückraum bis zum Mikrofon.
- Löcher sind mit exakten Verlusten im Kreisrohr gerechnet. Schaum und Sinter haben einen Strömungswiderstand nach Darcy, Sinter geschätzt nach Kozeny-Carman.
- Die Kammervolumina stammen aus dem CAD.

**Annahmen (nicht gemessen):**
- Membrankennwerte so gewählt, dass sie trocken 1 dB dämpft (laut Datenblatt < 1,5–2 dB).
- „Nass“: 0,1 mm Wasserfilm auf der Membran, außerdem
  - A: 4 von 7 Löchern mit Wasser zu,
  - B: Schaum vollgesogen (30-facher Strömungswiderstand),
  - C: halbe Sinterfläche nass.
- „Eis“:
  - A: nur noch 1 Loch offen,
  - B: Schaum gefroren (1000-facher Strömungswiderstand),
  - C: 90 % der Sinterfläche zu.
- Peilfehler: Nur **eine** Kapsel ändert sich, die anderen bleiben trocken, bei 0,6 m Basis (M1–M2). Der Fehler ist der Unterschied zum trockenen Zustand.

![Akustik](ergebnisse/kapsel_akustik.png)

| Konzept | Zustand | Pegel 1 kHz | Pegel 3 kHz | Laufzeit 300 Hz | Änderung | Peilfehler | Streuung Fertigung¹ |
|---|---|---|---|---|---|---|---|
| A Lochkappe | trocken | −0,9 dB | −0,2 dB | 1,0 µs | – | – | < 0,1 µs |
| A Lochkappe | nass | −0,8 dB | +1,5 dB | 1,9 µs | 1,2 µs | 0,04° | |
| A Lochkappe | Eis | −0,6 dB | +3,7 dB | 1,4 µs | 0,9 µs | 0,03° | |
| B Schaum | trocken | −0,6 dB | +3,2 dB | 1,3 µs | – | – | 0,1 µs |
| B Schaum | nass | −0,6 dB | +3,0 dB | 8,3 µs | 7,6 µs | 0,25° | |
| B Schaum | Eis | −1,1 dB | −1,3 dB | 46 µs | 44 µs | **1,45°** | |
| C Sinter 30 µm | trocken | −1,2 dB | −1,9 dB | 35 µs | – | – | **10 µs** |
| C Sinter 30 µm | nass | −1,9 dB | −5,1 dB | 88 µs | 53 µs | **1,74°** | |
| C Sinter 30 µm | Eis | −6,2 dB | −14 dB | 234 µs | 199 µs | **6,5°** | |
| C Sinter 100 µm | trocken | −1,0 dB | −0,6 dB | 4,0 µs | – | – | 0,9 µs |
| C Sinter 100 µm | nass | −0,9 dB | +0,4 dB | 9,6 µs | 5,8 µs | 0,19° | |
| C Sinter 100 µm | Eis | −1,0 dB | −0,6 dB | 23 µs | 20 µs | 0,64° | |

¹ Strömungswiderstand ±30 %, Membransteifigkeit ±20 %. Diese feste Streuung misst der Prüflautsprecher einmal und rechnet sie heraus.

**Was die Zahlen bedeuten:**
- **Der Pegel ist bei allen unkritisch.** Kritisch ist die **Laufzeit**: 10 µs Unterschied zwischen zwei Kapseln kosten bei 0,6 m Basis etwa 0,33°. Das ist mehr als die theoretische Peilgenauigkeit des Knotens (0,06–0,08°).
- **Feiner Sinter (30 µm, Standard bei Druckausgleichselementen) ist ungeeignet.**
  - Er hat 35 µs Grundlaufzeit und 10 µs Fertigungsstreuung.
  - Nässe ändert die Laufzeit um 53 µs, Eis um 200 µs.
  - **Grober Sinter (≥ 80–100 µm Poren) verhält sich fast wie die Lochkappe.** Mit 100 µm Poren kommen Ameisen, Ohrwürmer und Spinnen trotzdem nicht durch.
- **Schaum ist trocken gut, nass und gefroren schlecht.** Er hält Wasser lange und gefriert als Block.
- **A ist akustisch am stabilsten.** Bei Eis ist das Modell aber zu optimistisch: Sind alle 7 Löcher zu oder liegt Eis auf der Membran, ist die Kapsel taub. Das erkennt die Selbstprüfung aus `ROBUSTHEIT.md`; die Peilung läuft dann mit 5 Mikrofonen weiter.
- **Resonanzen über 4–8 kHz** (Spitzen in den Kurven) liegen über dem Nutzband oder an dessen Rand. Bei A und C sind sie unkritisch, bei B mit Hülse knapp. Im Modell sind sie wenig gedämpft, real fallen sie flacher aus.
- **Der Prüflautsprecher gleicht langsame Änderungen aus.** Wenn er die Laufzeit jeder Kapsel alle 15–60 min neu misst, fallen Nässe und Reif zum großen Teil heraus. Nur schnelle Änderungen (Schauer, Tropfen) bleiben übrig. Das kostet kaum Energie und sollte in die Firmware.

## Wind

Das Windgeräusch habe ich nicht simuliert. Die Werte unten stammen aus Literatur und Faustregeln.

- **Kleine Windschirme helfen nur bei hohen Frequenzen.** Ein poröser Windschirm wirkt, weil er die Druckschwankungen über seine Fläche mittelt. Am besten wirkt er, wenn sein Durchmesser 2–4 Turbulenzwellenlängen beträgt (UTS/RMIT). Er hilft also erst oberhalb von etwa f ≈ (2–4) · U / D (U Windgeschwindigkeit, D Durchmesser):

  | Konzept | wirksamer Ø | Wind 3 m/s | Wind 8 m/s |
  |---|---|---|---|
  | A | ≈ 9 mm (Lochfeld) | ab 0,7–1,3 kHz | ab 1,8–3,6 kHz |
  | B | ≈ 26–30 mm | ab 0,2–0,5 kHz | ab 0,5–1,2 kHz |
  | C | ≈ 24 mm | ab 0,25–0,5 kHz | ab 0,7–1,3 kHz |

  Große Mess-Windschirme (Ø90 mm) dämpfen das Windgeräusch um etwa 15 dB, Schaum-Windschirme allgemein um 15–25 dB. Kapseln in Daumengröße erreichen das nicht. **Gegen Windgeräusch im Rotorton-Band (100–500 Hz) hilft keine der drei Kapseln wesentlich.** B hilft am meisten, C etwas weniger. Ob eine starre Sinterkuppel ähnlich mittelt wie Schaum, ist nicht belegt.
- **Mehr bringt der Knoten selbst:**
  1. **Bodennähe.** Mit logarithmischem Windprofil über Wiese (Rauhigkeit 3 cm) ist der Wind in 12 cm Höhe etwa ein Drittel, in 36 cm Höhe etwa 60 % des Winds in 2 m Höhe. Das Windgeräusch steigt ungefähr mit U², also grob 9–19 dB weniger. Wegen der stärkeren Turbulenz in Bodennähe eher die untere Hälfte annehmen.
  2. **Windschatten.** Die Kapseln an der Plattenseite liegen im Lee der Platte.
  3. **Array.** Das Windgeräusch ist schon zwischen Kapseln in wenigen Zentimetern Abstand unkorreliert, der Drohnenschall nicht. Die Strahlformung mit 6 Kapseln unterdrückt Wind deshalb um etwa 10·log 6 ≈ 8 dB gegenüber dem Nutzsignal.
- Die Firstkappen M1/M2 sitzen am höchsten und am exponiertesten. Dort kann eine größere Ausführung von C sinnvoll sein (Ø30–40, gleiche Kammerhöhe).

## Bewertung

Noten 1 (schlecht) bis 5 (sehr gut), gewichtet nach dem Ziel: robust, wartungsarm, billig.

| Kriterium (Gewicht) | A Lochkappe | B Schaum | C Sinter grob (≥ 80–100 µm) |
|---|---|---|---|
| Akustik und Laufzeitstabilität (20 %) | **5**: kleinste Laufzeit, kaum Änderung | 3: nass/gefroren +8 bis +44 µs | 4: 4 µs, nass +6 µs, Eis +20 µs |
| Wind (15 %) | 2: wirkt erst ab ≈ 1–3 kHz | **4**: bester Kapselwindschutz | 3: ähnlich groß wie B, Wirkung unbelegt |
| Regen, Schnee, Eis (20 %) | 3: Schürze schützt; Löcher können zufrieren | 2: Schaum saugt sich voll und gefriert als Block | **4**: hydrophob, große Fläche, trocknet schnell; Glatteis kann zudecken |
| Tiere (15 %) | 3: Löcher 0,8 mm halten Insekten fern; die Schürze ist ein geschützter Platz für Spinnennetze; Schneckenschleim kann Löcher zusetzen | 1: Schaum ist Unterschlupf für Insekten, Vögel zupfen Schaum für Nester, Mäuse nagen | **5**: keine Öffnung über 0,1 mm; Netze und Schleim decken nur Teile ab |
| Lebensdauer, Wartung (20 %) | 4: Edelstahl/ASA hält; Löcher gelegentlich frei spülen | 1: PU-Schaum zerfällt unter UV in 1–3 Jahren, muss getauscht werden | **5**: schwarzes PE-Sinter UV-stabil; Regen reinigt |
| Kosten (10 %)² | **5**: ≈ 0,15–0,25 € Kappe | 4: ≈ 0,30–0,40 € Hülse + Schaum | 3: ≈ 0,25–0,55 € Kuppel + Ring |
| **Gewichtete Note** | **3,7** | **2,4** | **4,1** |

² Kappe zusätzlich zum Innenteil (≈ 0,6–0,9 €: Körper, Dichtung, Platine, Membran, Montage; ohne Mikrofon). Schätzung für 10.000 Stück, keine Angebote. Selbst C kostet je Knoten nur etwa 2 € mehr als A; über die Kosten entscheidet sich die Wahl also nicht.

## Empfehlung

1. **Serie: Konzept C mit grobem, hydrophobem Sinter-PE.**
   - Porengröße 80–120 µm, schwarz, UV-stabilisiert, Wand 1,5 mm.
   - **Keine Standard-Sinterkappe für Druckausgleich mit 20–40 µm Poren.** Sie ist akustisch zu träge.
   - Kammer hinter der Kuppel so flach wie möglich (≤ 0,25 cm³).
   - Dahinter bleibt die ePTFE-Membran als eigentliche Wasserdichtung.
   - Die Kuppel ist aufgeschnappt und von außen tauschbar.
2. **Muster und Feldtest zuerst mit A.**
   - Sie ist billig, mit dem 3D-Drucker oder aus Edelstahlblech machbar und akustisch die Referenz.
   - Der Innenteil ist derselbe; die Kappen A und C lassen sich am selben Knoten direkt vergleichen.
3. **B nur als Zubehör** für windreiche Standorte mit Wartungsvertrag, oder gar nicht.
4. **Für alle Konzepte:**
   - Öffnung nach unten.
   - Laufzeit jeder Kapsel mit dem Prüflautsprecher regelmäßig nachmessen.
   - Taube Kapsel erkennen und aus der Peilung nehmen.
   - Kabel im Rohr führen.
   - Die Firstkappen M1/M2 wegen des Winds eventuell größer ausführen (C mit Ø30–40).

## Konzept D: Rohrkapsel im Rahmen (aktueller Stand)

Ziel (Vorgabe Alex): Kapseln mechanisch und gegen Umwelt besser schützen. Alles liegt im Rohr, außen ist nur eine
kleine Öffnung zu sehen, aus der die Sinterkappe herausschaut.

![Rohrkapsel](cad/rohrkapsel.png)

**Aufbau** (von außen nach innen):
1. **Sinterstopfen** Ø10 aus schwarzem, rußstabilisiertem PE-Sinter, außen flache Kuppel mit 1,5 mm Überstand über das Rohr.
   Er wird **von außen** durch eine Bohrung Ø10,2 in der Rohrwand in den Einsatz gedrückt (Presssitz) und lässt sich
   ohne Werkzeug tauschen. Ein O-Ring in einer Nut des Stopfens dichtet gegen die Rohrbohrung, damit kein Wasser
   in den Ringspalt läuft.
2. **Vorkammer** im Stopfen, Ø4,4 mm, etwa 0,05 cm³. Sie ist nur über den Sinter offen und gegen das Rohrinnere dicht.
   So koppelt das Mikrofon nicht an die Luftsäule im Rohr (Rohrresonanzen) an.
3. **ePTFE-Membran** in einer Senkung der Stirnwand; der Rand des Stopfens klemmt sie zusätzlich.
4. Schallkanal Ø1, Silikondichtung, **Mikrofonplatine** mit IM72D128VV01 (Bottom-Port), darüber Verguss.
5. **Rohreinsatz** (ASA, Länge 30–44 mm) mit zwei O-Ringen, die den Ringspalt zum Rohr an beiden Enden schließen,
   und einem Kabelkanal oben. Das Kabel läuft im Rohr weiter.

**Einbau am Klapp-Knoten** (`cad/klappknoten.py`):
- **M1/M2:** in den Firstkappen. Diese sind jetzt Hohlkappen Ø24 (Wand 2 mm) auf den Achsenden, außen mit Endstopfen.
- **M3/M4:** in Kapselstutzen Ø20 an den Plattenseitenkanten. Sie sind an die Platte angeformt und ersetzen die Klammern.
- **M5/M6:** direkt in den Bügelrohren, mit einem EPDM-Tropfring 25 mm oberhalb der Öffnung.
- **Lage der Öffnung:** 40° aus der untersten Rohrlinie gedreht (M1–M4 nach Süden, M5/M6 nach außen).
  - Auf der untersten Linie sammelt sich das Regenwasser eines Rohrs und tropft dort ab; ein Stopfen genau dort
    wäre bei Regen dauernd mit einem Tropfen bedeckt.
  - Bei 40° läuft nur ein dünner Wasserfilm über den wasserabweisenden Sinter.
  - Am Schrägrohr läuft das Wasser entlang der untersten Linie abwärts. Der Tropfring lenkt es vorher ab, und die
    gedrehte Öffnung liegt neben dieser Linie.
  - Das ist eine Annahme; der Beregnungstest muss sie bestätigen (unten). Die Alternative wäre die Öffnung genau
    unten mit einer Tropfnase daneben.
- Stopfenspitze M3–M6 auf 120 mm über Boden (wie bisher), M1/M2 auf 348 mm.

**Akustik** (Ersatzschaltbild wie oben, Stopfen statt Kuppel; frei liegende Sinterfläche 86 mm², wirksam gerechnet
mit dem Mittel aus Außenfläche und Vorkammerquerschnitt):

| Variante | Zustand | Pegel 1 kHz | Pegel 3 kHz | Laufzeit 300 Hz | Änderung | Peilfehler (0,6 m Basis) | Streuung Fertigung |
|---|---|---|---|---|---|---|---|
| C Kuppel Ø24, 100 µm | trocken / nass / Eis | −1,0 / −0,9 / −1,0 dB | −0,6 / +0,4 / −0,6 dB | 4,0 µs | – / 5,8 / 20 µs | – / 0,19 / 0,64° | 0,9 µs |
| D Stopfen Ø10, 100 µm | trocken / nass / Eis | −1,0 / −0,9 / −1,1 dB | −0,5 / +0,4 / −1,3 dB | 5,3 µs | – / 8,5 / 31 µs | – / 0,28 / 1,02° | 1,3 µs |
| **D Stopfen Ø10, 150 µm** | trocken / nass / Eis | −1,0 / −0,9 / −0,9 dB | −0,5 / +0,5 / +0,3 dB | **2,9 µs** | – / **4,3 / 15 µs** | – / **0,14 / 0,48°** | 0,6 µs |

(Werte für D mit Vorkammer Ø4,4. Mit Ø7,2, also dünnwandigem Stopfen, waren es bei 100 µm 64 µs bei Eis.
Die Vorkammer klein zu halten ist deshalb wichtig.)

- **Mit gröberem Sinter (≈ 150 µm) ist D bei der Laufzeit so gut wie C** oder etwas besser. Weil die Fläche kleiner
  ist, braucht D gröbere Poren. 150 µm halten Insekten, Spinnen und Ohrwürmer weiterhin fern; Hersteller bieten
  PE-Sinter bis etwa 250 µm an (Werkstoffabschnitt unten). Proben mit 100, 150 und 200 µm messen.
- **Schwäche: kleine Fläche.** Ein einzelner großer Tropfen, Reif oder Eis kann den Ø10-Stopfen ganz bedecken; bei der
  Ø24-Kuppel bleibt eher ein Teil frei. Das Modell rechnet bei Eis mit 90 % Fläche zu; ganz zu heißt taub. Das
  erkennt die Selbstprüfung mit dem Prüflautsprecher, die Peilung läuft dann mit 5 Mikrofonen weiter (`ROBUSTHEIT.md`).
  Gegen Tropfen hilft die gedrehte Öffnung, gegen Eis nichts außer Abwarten.
- **Wind:** Ein poröser Schirm mittelt erst oberhalb von etwa (2–4)·U/D. Bei Ø10 sind das 0,6–1,2 kHz bei 3 m/s und
  1,6–3,2 kHz bei 8 m/s (C: 0,25–0,5 bzw. 0,7–1,3 kHz). **Im Band 0,5–3 kHz hat D also weniger Windschutz als C.**
  Im Rotorton-Band unter 500 Hz half auch C kaum. Das glatte Rohr ohne Vorsprünge (keine Kuppel, kein Halter)
  erzeugt dagegen weniger eigene Wirbel als eine abstehende Kapsel. Netto: offen, am Muster messen (Windkanal oder
  Autodach, C gegen D). Für stark windige Standorte ließe sich an M1/M2 ein größerer Stopfen (Ø14 in der Ø24-Kappe)
  vorsehen.
- **Peilgenauigkeit** (Cramér-Rao, `sim/kapseln_einbau_crb.py`): σ Azimut / Elevation 0,060° / 0,080°, bei 2 Ausfällen
  0,134° / 0,141°; etwas besser als Kapsel C (0,062° / 0,085°), weil M1/M2 wieder höher sitzen.

**Bewertung gegenüber C** (gleiche Kriterien und Gewichte wie oben):

| Kriterium (Gewicht) | C Sinterkuppel | D Rohrkapsel (150 µm) |
|---|---|---|
| Akustik und Laufzeit (20 %) | 4 | 4: gleich gut bei gröberem Sinter; kleine Fläche → schneller ganz zu |
| Wind (15 %) | 3 | 2–3: kleinerer Schirm, dafür nichts Abstehendes; offen |
| Regen, Schnee, Eis (20 %) | 4 | 4: Öffnung neben der Tropflinie, Tropfring; Eis kann den kleinen Stopfen ganz zudecken |
| Tiere (15 %) | 5 | **5**: nichts zum Anfassen, Bepicken oder Daraufsitzen; kein Spalt für Spinnen |
| Lebensdauer, Wartung, Mechanik (20 %) | 5 | **5+**: Mikrofon, Platine, Kabel im Metallrohr gegen Schlag, Tritt, Mäher, Hagel und UV geschützt; nur der Stopfen liegt außen und ist tauschbar |
| Kosten (10 %) | 3 | **4**: keine Klammern, Schellen, Konsolen; Stopfen kleiner. Dafür Bohrung im Rohr und O-Ringe (ca. 0,1 €) |
| **Gewichtete Note** | 4,1 | **≈ 4,2** |

**Empfehlung:** D als Serienkonzept. Im Muster D mit Stopfen 100/150/200 µm bauen und am selben Knoten eine Kapsel C
als Referenz mitlaufen lassen. Messen: Laufzeit trocken, nass, nach Gefrieren; Windgeräusch C gegen D; Beregnung mit
Öffnung 0°, 40° und 90° aus der Tropflinie.

**Fertigung:**
- Bohrung Ø10,2 ins Alurohr: entgraten, eloxieren erst nach dem Bohren.
- Einsatz: Spritzguss ASA; Platine vor dem Einschieben verguss-fertig.
- Montage: Einsatz mit Kabel von der Scharnierseite bzw. vom offenen Stutzen-/Kappenende einschieben. Ausrichten
  über eine Markierung, oder besser über eine Nase im Einsatz, die beim Eindrücken des Stopfens einrastet. Dann
  den Stopfen von außen eindrücken.
- Die O-Ringe sind gegen das Rohr angenommen. Bei GFK-Rohren statt Alu bleibt alles gleich.

## Werkstoff Sinterkunststoff (für Konzept C)

**Herstellung:**
- Kunststoffpulver wird drucklos in eine Form gefüllt, meist ultrahochmolekulares Polyethylen (PE-UHMW). Andere Kunststoffe sind PP, PVDF und PTFE.
- Die Form wird auf etwa 160–220 °C erhitzt. PE-UHMW fließt dabei kaum: Die Körner schmelzen nur an der Oberfläche an und verkleben an ihren Berührungsstellen, ähnlich wie Popcorn in einem Popcornriegel.
- Zwischen den Körnern bleibt ein zusammenhängendes Porennetz. Die Korngröße bestimmt die Porengröße.
- Die Formen sind billig (kein Spritzdruck); eine eigene Kuppelform ist realistisch.

**Eigenschaften:**
- Porengröße wählbar, etwa 5–250 µm; Porenanteil 35–78 %, je nach Sorte.
- PE ist von Natur aus wasserabweisend, aber nicht ölabweisend.
- Zäh und schlagfest, leicht, chemisch beständig, nicht korrosiv.
- Nicht verklebbar (PE hat eine sehr niedrige Oberflächenenergie). Deshalb wird die Kuppel geklemmt, geschnappt oder im Spritzguss umspritzt.

**Hersteller:**
- Porex (Filtration Group, USA, weltweit).
- Porvair Filtration Group (Marke Vyon, Großbritannien).
- KÖPP Aachen (Vyon und Guron, auch Schalldämpfer aus Sinter-PE).
- Herding Amberg (Sinterlamellenfilter, eher große Industriefilter).
- GenPore (USA).
- Viele Anbieter in China.

**Versteckte Nachteile und was dagegen hilft:**

| Risiko | Warum | Gegenmaßnahme |
|---|---|---|
| **UV-Alterung** | Ungeschütztes PE versprödet im Freien in wenigen Jahren. Dazu kommt ein Punkt, der beim Sinterteil schwerer wiegt als bei Vollmaterial: Bei einem Vollmaterialteil schützt die geschädigte Oberfläche das Innere. Ein poröses Teil besteht dagegen fast nur aus Oberfläche, die Körner hängen an dünnen Brücken. Versprödet die Oberfläche, zerbröselt das ganze Teil. | 2–3 % fein verteilter Ruß im Pulver, nicht nur als Farbe. So ist PE-Rohr und Kabelmantel für Jahrzehnte im Freien geschützt; für Sinterteile habe ich keine Langzeitdaten gefunden. Beim Hersteller eine schwarze, UV-stabilisierte Sorte anfragen und eine Xenon-Bewitterung (ISO 4892-2, ca. 2000 h) mit Messung der Luftdurchlässigkeit machen. Die Kuppel liegt nach unten und bekommt nur Streulicht. |
| **Benetzung durch Schmutz** | Wasserabweisend heißt nicht ölabweisend. Pollen, Honigtau von Blattläusen, Vogelkot, Ruß und Tenside senken die Oberflächenspannung des Wassers; dann bleibt Wasser in den Poren und kann gefrieren. | Grobe Poren (≥ 80–100 µm) entwässern trotzdem; Öffnung nach unten. Eine ölabweisende Fluorbeschichtung ist möglich, aber die Stoffe (PFAS) werden in der EU voraussichtlich beschränkt. Deshalb vermeiden. |
| **Zusetzen** | Staub, Pollen, Pilzsporen, Algen und Biofilm in dauerfeuchten Poren | Grobe Poren, Öffnung nach unten. Die Laufzeitmessung mit dem Prüflautsprecher zeigt das Zusetzen; die Kuppel ist tauschbar. |
| **Streuung der Durchlässigkeit** | Porosität und Strömungswiderstand schwanken von Charge zu Charge, ich rechne mit ±20–30 %. Das ändert die Laufzeit (siehe Tabelle oben). | Luftdurchlässigkeit mit Toleranz in die Bestellspezifikation schreiben; Kapseln beim Hersteller oder im Gerät per Prüflautsprecher einmessen. |
| **Festigkeit, Befestigung** | Weniger fest als Vollmaterial, Schnapphaken am porösen Teil brechen; nicht klebbar | Kuppel in einen ASA-Trägerring einlegen und klemmen oder umspritzen (wie im CAD). Wand nicht unter 1,5 mm. |
| **Maßhaltigkeit** | Toleranzen eher ±0,1–0,3 mm, Schwindung beim Sintern | Dichtung über den Ring, nicht über die Kuppel. |
| **Brennbarkeit** | Poröses PE brennt wegen der großen Oberfläche leicht | Kleines Teil, nachrangig; bei Graslandbrand ist der Knoten ohnehin verloren. |
| **Fluorkunststoffe als Ausweg** | PTFE und PVDF wären von Natur aus UV-fest, fallen aber unter die geplante EU-PFAS-Beschränkung (breite Definition) und sind teurer | Nur als Rückfallebene. |

**Rückfallebene ohne UV-Risiko:**
- Sinterkuppel aus Edelstahl 316L, gleiches Prinzip und gleiche Porengröße. UV-fest und unverwüstlich.
- Dafür teurer (geschätzt 1–3 € statt 0,2–0,5 €) und schwerer. Wird sie kalt, bildet sich schneller Reif an ihr.
- Hinweis: Auch die ePTFE-Membran im Innenteil ist ein Fluorkunststoff. Sie liegt geschützt und ist UV-fest; ob die EU-Beschränkung sie trifft, ist offen. Alternativen sind PE- oder PET-Vliesmembranen mit Fluor-freier Imprägnierung.

## Messungen am Muster (ersetzen die Annahmen oben)

1. **Übertragungsfunktion:** Kapsel und Referenzmikrofon nebeneinander vor einem Lautsprecher, Sinusdurchlauf 50 Hz–10 kHz. Daraus Pegel und Laufzeit, trocken, nach Besprühen und nach einer Nacht im Gefrierfach mit Sprühnebel. Sinterproben mit 30, 60, 100 und 150 µm Poren (z. B. Porex, GenPore) vergleichen.
2. **Wind:** Kapseln mit A, B und C nebeneinander am Autodach oder vor einem Ventilator, 2–10 m/s. Gemessen wird das Windgeräusch im Band 100 Hz–2 kHz.
3. **Beregnung und Staub:** IPX4/IPX5 mit Schlauch, Staubkammer, danach erneut Übertragungsfunktion.
4. **Feld:** je zwei Kapseln jeder Art ein Jahr an einem Knoten, monatlich Laufzeit über den Prüflautsprecher protokollieren und Fotos der Kappen.

## Grenzen der Rechnung

- Konzentriertes Ersatzschaltbild ohne Beugung am Kapselkörper und ohne Schallfeld im Schaum. Die Werkstoffkennwerte (Membran, Schaum, Sinter) sind Annahmen oder geschätzt. Die Fälle „nass“ und „Eis“ sind gedachte Zustände, keine Messung.
- Wind, Regenaufprall und Hagel sind nicht gerechnet, nur aus der Literatur abgeschätzt.
- CAD-Prüfung (`toolchain.step_check`): Alle drei Modelle sind zusammenhängend und überschneidungsfrei. C nur mit `--no-heal`, weil die Reparaturfunktion von Gmsh die Kuppelspitze (Rotationskörper mit Spitze auf der Achse) verwirft; in CadQuery ist der Körper gültig.

## Quellen

- Windschirme, Wirkprinzip und Durchmesser: [Zhao et al., UTS (JASA)](https://opus.lib.uts.edu.au/bitstream/10453/126017/1/Sipei%20JASA%20On%20the%20wind%20noise%20reduction%20mechanism%20of%20porous%20microphone.pdf), [BYU](https://physics.byu.edu/docs/publication/1581), [NBS-IR 79-1599](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nbsir79-1599.pdf), [ETSU-Bericht](https://generic.wordpress.soton.ac.uk/isvr-new/wp-content/uploads/sites/422/2022/07/ETSU-noise-measurements-in-windy-conditions-ocr.pdf)
- Außenmikrofone (Vogelabweiser, Regenmembran, abnehmbarer Windschirm, Wärme gegen Kondensat): [B&K Outdoor Protection](https://www.bksv.com/transducers/acoustic/accessories/outdoor-protection), [NTi Outdoor-Mikrofone](https://www.nti-audio.com/en/products/measurement-microphones/outdoor-measurement-microphones), [Rasmussen, IOA](https://www.ioa.org.uk/system/files/proceedings/g_rasmussen_outdoor_microphone_performance.pdf)
- Sinterkunststoff: [Porex Technologie](https://www.porex.com/technologies/sintered-porous-plastic/), [Porex hydrophobe Werkstoffe](https://porex.com/?p=25849), Datenblätter [S001316](https://www.porex.com/wp-content/uploads/2023/06/TDS_S001316.pdf), [4904](https://www.porex.com/wp-content/uploads/2023/03/TDS_4904_v2.pdf), [4913](https://www.porex.com/wp-content/uploads/2023/03/TDS_4913_v3.pdf); [Porvair Vyon](https://directindustry.com/prod/porvair/product-57896-1787995.html), [Porvair PTFE](https://www.news-medical.net/news/20221019/Porous-PTFE-components-for-demanding-applications.aspx), [KÖPP](https://koepp.de/en/products/filter-technology.php), [Herding](https://www.bayern-innovativ.de/en/profiles/herding-gmbh-filtertechnik/), [GenPore](https://www.environmental-expert.com/companies/genpore-a-division-of-general-polymeric-corporation-112246)
- UV-Schutz von PE mit Ruß: [Corning AEN084](https://www.corning.com/catalog/coc/documents/application-engineering-notes/AEN084.pdf), [Dura-Line Weatherability](https://www.duraline.com/globalassets/general/product/ngd/infobrief/ib-19-1.0-weatherability.pdf), [Cabot Pipe](https://cabotcorp.com/solutions/applications/plastics/pipe), [Fraunhofer LBF](https://www.lbf.fraunhofer.de/content/dam/lbf/de/documents/EPL-0010828_article.pdf)
- ePTFE-Membranen: [Gore GAW334](https://www.gore.com/sites/g/files/ypyipe116/files/2017-01/GORE-Acoustic-Vent-GAW334-Datasheet-en.pdf), [Gore GAW342](https://www.gore.com/system/files/2019-12/GORE-Acoustic-Vents-Product-Model-GAW342-Flyer-EN.pdf)
