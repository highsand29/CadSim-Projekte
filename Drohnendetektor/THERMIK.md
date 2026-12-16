# Thermik der Elektronikwanne (Klapp-Knoten)

Stand 16.12.2026. FEM-Konzeptrechnung mit der Toolchain aus `highsand29/Simulations` (CalculiX, stationäre
Wärmeleitung mit Konvektion und Strahlung). Modelle, Skripte und Startbefehle in `fem/thermik/`, Diagramm
`ergebnisse/thermik_wanne.png`. Internes Projekt, kein Kundenauftrag; alle neuen Werkstoffwerte sind Platzhalter.

## Kurzfazit

1. **Im Ausgangsentwurf wird der Akku im Sommer zu heiß.** Wanne direkt unter dem Solarmodul, dunkle Platte:
   Akku 54–61 °C (Akku voll, 35 °C Luft, 1000 W/m²), bei Windstille bis 69 °C. LiFePO4 darf nur bis ca. 45 °C
   geladen werden und altert über 60 °C stark. Eine 10-mm-Dämmlage allein bringt nur 5 K.
2. **Abhilfe: Wanne hinterlüften.** Die Wanne bekommt einen eigenen Deckel und hängt mit 20 mm offenem Luftspalt
   unter der Platte; die Deckeloberseite ist reflektierend (Alufolie oder helle, metallisierte Oberfläche).
   Akku dann 42–43 °C mit Nordschild, 38 °C ohne. Ohne Reflexion und mit sehr warmer Spaltluft 46–49 °C.
   Die Wanne bleibt dabei oben im Dreieck, weit vom Boden; Plattenfarbe und Modullage bleiben frei.
3. **Im Winter muss der Akku zum Laden geheizt werden.** Bei −5 °C und Sonne bleibt der Akku in der
   hinterlüfteten Wanne bei −3 °C (direkt montiert wären es +3 °C). Mit 1 W Heizleistung im Akkupaket liegt er
   10 K über dem Ausgangswert (mit Nordschild), 8 K ohne. **1 W reicht bis etwa −8 °C Lufttemperatur, 2 W bis
   etwa −18 °C.** Die Heizung läuft nur, wenn das Modul Überschuss liefert; an trüben Frosttagen reicht der
   Solarstrom ohnehin nicht zum Laden, dann überbrückt der Akku (`ENERGIEBILANZ.md`).
4. **Das Nordschild ist thermisch fast neutral.** Sommer +3 bis +5 K am Akku (der Innenraum unter der Platte wird
   wärmer, Annahme +5 K), Winter +2 K und etwa 20 % weniger Heizleistung. Den Ausschlag geben Wetter- und
   Schneeschutz (`KLAPPKNOTEN.md`), nicht die Thermik. Die Innenraumtemperatur ist die größte Unsicherheit und
   muss am Muster gemessen werden.

## 1. Modell

**Geometrie** (`fem/thermik/geometrie.py`): Halbmodell (Symmetrieebene x = 0, adiabat) in plattenlokalen
Koordinaten, Maße wie im CAD-Modell (`cad/klappknoten.py`):

| Körper | Maße (Halbmodell) | Werkstoff |
|---|---|---|
| Platte | 250 × 500 × 6 mm, voll (Rippen nicht modelliert) | ASA |
| Solarmodul | 170 × 250 × 3,2 mm, oberer Plattenbereich | Glas ESG als Ersatz für das Laminat |
| Wanne | außen 120 × 200 × 45 mm, Wand 3 mm, 60 mm unter dem First | ASA |
| Dämmlage | 10 mm unter der Platte (hinterlüftet: 7 mm unter dem Deckel) | PE-Schaum oder Luft |
| Luft in der Wanne | Rest des Innenraums | Ersatzleitfähigkeit für Leitung + Strahlung |
| Platine | 110 × 180 × 1,6 mm, 14 mm unter dem Wannenrand | FR4 |
| Akkupaket | 3 × 18650 im Halter als Block 66 × 66 × 18 mm (Hälfte), auf dem Wannenboden | homogenisiert |

Varianten: Wanne um 220 mm in den modulfreien unteren Plattenteil versetzt (`geometrie.py unten`), Wanne mit
eigenem Deckel 20 mm unter der Platte und zwei Haltestegen (`geometrie.py spalt`).

**Netz:** Tetraeder 2. Ordnung, 73 000–84 000 Knoten. Netzstudie an drei Feinheiten (h_max 12 / 8 / 5 mm,
35 000–190 000 Knoten): Akkutemperatur ändert sich um weniger als 0,1 K (Ausgangsentwurf und hinterlüftete
Wanne).

**Randbedingungen** (Annahmen, Platte 45° nach Süden):

| | Sommer | Winter Sonne | Winter trüb |
|---|---|---|---|
| Luft | 35 °C | −5 °C | −5 °C |
| Einstrahlung Modulebene | 1000 W/m² | 600 W/m² | 100 W/m² |
| Wärme im Modul (Absorption 0,9) | 900 W/m² (Akku voll), 720 W/m² (lädt) | 430 W/m² (lädt) | 72 W/m² |
| Platte (dunkel 0,8 / hell 0,4) | 800 / 400 W/m² | 480 / 240 W/m² | 80 / 40 W/m² |
| Oberseite Konvektion | 8 W/m²K (windstill 4) | 12 W/m²K | 12 W/m²K |
| Oberseite Strahlung (ε 0,85) | gegen 30 °C (halb Himmel, halb Boden) | gegen −15 °C | gegen −8 °C |
| Unterseite ohne Schild | 4 W/m²K, Strahlung gegen 38 °C (besonnter Boden) | 8 W/m²K, −5 °C | 8 W/m²K, −5 °C |
| Unterseite mit Schild | 2,5 W/m²K, Innenraum 40 °C | 3 W/m²K, −3 °C | 3 W/m²K, −3 °C |
| Hinterlüftungsspalt (Deckel) | 3 W/m²K, Spaltluft 45 °C, ε 0,1 gegen 70 °C | wie Unterseite | wie Unterseite |
| Elektronik | 0,1 W (Platine, mit Ladeverlusten) | 0,1 W, Heizung 1 W im Akku | wie links |

Stationär gerechnet, also eine obere Schranke für die Mittagsstunden. Zeitkonstanten aus Wärmekapazität und
Wärmewiderstand: Platte und Modul ca. 10 min, Akkupaket ca. 30 min, Wanne mit Inhalt ca. 1 h. Nach 2–3 Stunden
Mittagssonne ist der stationäre Wert also fast erreicht. Ein transienter FEM-Lauf ist an der Zeitschrittsteuerung
gescheitert (quadratische Elemente im schlecht leitenden Kunststoff schwingen bei kleinen Zeitschritten nach);
die Schranke `deltmx` habe ich dafür nicht gelockert.

## 2. Sommer

Akkutemperatur (Mittel, in Klammern min–max), Luft 35 °C, 1000 W/m²:

| Variante | Akku voll | Akku lädt | Modul max |
|---|---|---|---|
| Ausgangsentwurf, ohne Schild | 57,6 (53,9–60,7) | 53,5 (50,6–56,0) | 81 °C |
| Ausgangsentwurf, mit Schild | 60,7 (57,3–63,5) | 56,4 (53,8–58,6) | 82 °C |
| … mit Schild, windstill (h oben 4) | 65,9 (61,6–69,4) | | 93 °C |
| … mit Schild, Innenraum +10 K statt +5 K | 63,5 (60,4–66,0) | | 83 °C |
| … mit Schild + 10 mm PE-Schaum | 52,6 (50,5–54,3) | 50,0 (48,4–51,4) | 86 °C |
| Wanne versetzt (unter modulfreiem Teil), dunkle Platte | 58,7 | 58,6 | 76 °C |
| … helle Platte | 48,7 ¹ | 48,6 ¹ | 76 °C |
| … helle Platte + Dämmung | 45,4 ¹ | 45,3 | 69 °C |
| **Hinterlüftet**, mit Schild | 42,9 (42,4–43,3) | 42,9 | 77 °C |
| **Hinterlüftet + 7 mm PE-Schaum**, mit Schild | 42,3 (42,0–42,7) | **42,3** | 77 °C |
| … Deckel schwarz (ε 0,9), Spaltluft 55 °C | | 47,5 (46,3–48,5) | 69 °C |
| … ohne Schild | | 37,6 (37,2–38,0) | 67 °C |

¹ Prüfung „Energiebilanz“ knapp verfehlt, siehe Abschnitt 5.

Beobachtungen:
- Der Akku hängt am Modul: 6 mm Kunststoff und 15–40 mm ruhende Luft isolieren kaum gegen ein Modul mit
  70–80 °C. Die Wärme geht im Ausgangsentwurf zu einem großen Teil durch die Wanne nach unten.
- **Die versetzte Wanne taugt nicht als Lösung**, obwohl sie mit heller Platte 45 °C erreicht. Die Plattenunterkante
  liegt fast auf dem Boden; die Wanne säße dann nur 1–5 cm über dem Boden, in Spritzwasser, Schnee und Laub. Und
  eine dunkle Platte ist ohne Modul genauso heiß wie mit (Absorption 0,8 gegen 0,9).
- **Der Luftspalt wirkt, weil er die Wanne vom heißen Teil trennt.** Die Platte gibt ihre Wärme oben und unten an
  die Luft ab; die Wanne sieht nur noch die Spaltluft und, über den reflektierenden Deckel, kaum Strahlung.
  Wichtig sind: Spalt seitlich und oben/unten offen (Kaminzug entlang der geneigten Platte), mindestens 15–20 mm,
  Deckel mit niedriger Emission.
- Das Modul selbst wird 67–93 °C heiß. Das ist für Glas-Folie-Module normal (Prüfung bis 85 °C nach IEC 61215,
  kurzzeitig mehr), kostet aber ca. 0,4 %/K Wirkungsgrad.
- Die Platine wird 1–6 K wärmer als der Akku; für Industriebauteile (bis 85 °C) unkritisch.

## 3. Winter

| Variante (alle mit Dämmung) | Sonne, ohne Heizung | trüb, ohne Heizung | trüb, 1 W Heizung |
|---|---|---|---|
| Wanne direkt an der Platte, mit Schild | **+3,4** (2,4–4,3) | | 7,4 (4,5–9,0) |
| Hinterlüftet, mit Schild | −2,7 | −2,7 ¹ | 7,3 (4,3–8,8) |
| Hinterlüftet, ohne Schild | −4,8 | | 3,1 (0,3–4,5) |
| Versetzt, mit Schild | +0,3 | −2,8 ¹ | 6,9 ¹ |
| Versetzt, mit Schild, ohne Dämmung | | −2,9 ¹ | 5,6 ¹ |
| Versetzt, klare Nacht (Himmel −25 °C), 1 W | | | 5,2 (2,3–6,8) |

Luft −5 °C, Akkutemperatur in °C (Mittel, min–max). ¹ siehe Abschnitt 5.

- **Heizwirkung:** 1 W im Akkupaket hebt es um 10 K (mit Schild) bzw. 8 K (ohne Schild) über den Wert ohne
  Heizung. Die kälteste Zelle liegt 3 K unter dem Mittel; für die Ladefreigabe zählt sie (Sensor an der Zelle
  außen am Wannenboden).
- **Ladefreigabe ab ca. +2 °C an der kältesten Zelle** braucht bei −5 °C knapp 1 W, bei −10 °C ca. 1,3 W, bei
  −20 °C ca. 2,3 W (linear hochgerechnet, mit Schild, trüb). Zum Vergleich: Das Modul liefert an einem sonnigen
  Wintermittag 5–6 W, an einem trüben Tag unter 1 W.
- **Energie:** Aufheizen um 10 K braucht ca. 0,5 Wh (Wärmekapazität Akku und Halter ca. 200 J/K plus Verluste),
  Heizen während 3 Ladestunden 3 Wh. Ein sonniger Wintertag bringt 20–30 Wh, das reicht.
- Der Luftspalt kostet im Winter die passive Erwärmung durch das Modul (+3,4 → −2,7 °C bei Sonne). Das ist der
  Preis für die Sommerlösung und mit 1 W Heizung abgedeckt.
- Größter Einzelverlust ist der Akku, der direkt auf dem Wannenboden steht (3 mm ASA nach außen). Eine
  Schaumunterlage von 3–5 mm würde die Heizleistung vermutlich deutlich senken; im Sommer schadet sie bei der
  hinterlüfteten Wanne wenig. Nicht gerechnet, als nächster Schritt sinnvoll.

## 4. Empfehlungen für den Entwurf

1. **Wanne mit eigenem Deckel, 20 mm unter der Platte, Spalt rundum offen.** Deckeloberseite reflektierend
   (aufgeklebte Alufolie, 0,1 €, oder metallisierte Folie unter einem Insektengitter). Gehalten über 4 Stege
   oder Schraubdome; die Dichtung sitzt dann zwischen Wanne und eigenem Deckel, nicht mehr an der Platte.
   Das löst auch ein Montageproblem: Die Wanne ist eine eigene, dichte, prüfbare Einheit.
2. **7–10 mm geschlossenzelliger PE-Schaum unter dem Deckel.** Bringt hinterlüftet im Sommer nur 0,6 K, hält im
   Winter aber Kondensat vom Deckel fern und halbiert den Wärmeverlust nach oben. Kosten ca. 0,2 €.
3. **Heizfolie am Akkupaket, 1–2 W**, gespeist nur aus Solarüberschuss, mit Ladefreigabe ab +2 °C an der
   kältesten Zelle und Ladesperre über 45 °C. Beides kann der Laderegler (z. B. mit NTC-Eingang) oder der
   Mikrocontroller schalten. Kosten 1–2 € (Folie, MOSFET, zweiter NTC).
4. **Akku auf eine Schaumunterlage, nicht direkt auf den Wannenboden** (Heizleistung, Kondensat).
5. **Das Nordschild nicht aus thermischen Gründen weglassen oder vorschreiben.** Im Sommer schadet es wenig,
   solange oben und unten Lüftungslücken bleiben; im Winter spart es etwa 20 % Heizleistung.
6. **Plattenfarbe:** Für die hinterlüftete Wanne nicht entscheidend. Eine helle Platte senkt aber die
   Plattentemperatur (Kunststoffalterung, Verzug) und ist deshalb trotzdem zu empfehlen.

Mehrkosten gegenüber `KOSTEN.md`: Wannendeckel und Stege ca. 0,5–1 € (Spritzguss), Folie und Schaum ca. 0,3 €,
Heizung war schon eingeplant. Das CAD-Modell ist noch nicht angepasst.

## 5. Prüfungen und Grenzen

- **Gültigkeit:** 46 stationäre Läufe (`rechnen.sh`). 34 sind nach allen Toolchain-Prüfungen gültig. 12 (mit ¹
  markiert, dazu `PW1_trueb`, `S1_hell_lade`, `U1_hell_lade` und die Netzstudie `U1_hell_N12/N5`) verfehlen nur
  die Prüfung „Energiebilanz“, mit 1,0–3,6 % bei 1 % Grenze. Ursache ist die Ausgabe der Randwärmeströme von
  CalculiX (*SECTION PRINT): Der Fehler ist netzunabhängig (h_max 12 / 8 / 5 mm: 1,49 / 1,55 / 1,56 %) und tritt
  bei Fällen mit kleinen Netto-Wärmeströmen auf. Eine unabhängige Bilanz aus Knotentemperaturen und
  Randbedingungen (`fem/thermik/bilanz.py`, Flächenintegral exakt für quadratische Elemente) geht bei allen
  diesen Läufen bis auf höchstens 0,003 W auf, also unter 0,01 % der umgesetzten Wärme (20–70 W). Die
  Temperaturen dieser Läufe sind deshalb verwendbar; die Prüfgrenze habe ich nicht geändert. Vorschlag für die
  Toolchain: die Energiebilanz zusätzlich aus dem Temperaturfeld bilden. Der transiente Versuchslauf
  (`T_U1_hell_daemm_lade`) ist abgebrochen und nicht verwendet.
- **Handrechnung Modul (Ausgangsentwurf, Sommer):** eindimensionale Bilanz Modul → oben (Konvektion 8 +
  Strahlung 8 W/m²K) und unten (durch Platte und Luft) ergibt 71 °C abseits der Wanne und höchstens 88 °C über
  der Wanne (ohne Wärmeabgabe nach unten). FEM: 81 °C Maximum. Plausibel.
- **Platzhalter:** ASA, Luft-Ersatzleitfähigkeit, Akkupaket und PE-Schaum (neu, `fem/materials/`) sowie FR4 und
  das Solarlaminat (Glas als Ersatz) sind nicht belegt. Am meisten Einfluss haben die Wärmeübergänge
  (Konvektion, Innenraum- und Spalttemperatur); sie sind Annahmen und gehören am Muster gemessen.
- **Nicht modelliert:** Konvektion in der Wanne (bei Heizung von unten setzt sie ein; ich habe sie über die
  Ersatzleitfähigkeit nur grob erfasst), Wärmekapazität im Tagesgang, Wärmebrücken über Kabel und Kapseln,
  Schnee auf der Platte (wirkt im Winter dämmend), Rippen der Platte.
- **Kein Tagesgang:** Die stationären Werte gelten für die heißeste bzw. kälteste Mittagsstunde. Ein
  transienter Tageslauf wäre ein sinnvoller nächster Schritt, braucht aber eine Anpassung der Zeitschrittsteuerung.

## 6. Messungen am Muster

- Je ein NTC an Akku (kälteste und wärmste Zelle), Platine, Wannenboden, Spaltluft und Innenraum unter der
  Platte; ein Pyranometer oder eine Referenzzelle in Modulebene. Ein Sommer- und ein Wintermonat, mit und ohne
  Nordschild.
- Heizversuch in der Kühltruhe (−20 °C): Leistung für +2 °C an der kältesten Zelle, mit und ohne Schaumunterlage.

## Dateien

| Datei | Inhalt |
|---|---|
| `fem/thermik/geometrie.py` | Halbmodell, Varianten `unten` und `spalt`, schreibt die STEP-Dateien |
| `fem/thermik/wanne.yaml` | Konfiguration (Grundfall Sommer, ohne Schild); Varianten über `--set` |
| `fem/thermik/rechnen.sh` | alle 46 Läufe mit Namen und `--set`-Parametern |
| `fem/thermik/auswertung.py`, `bilanz.py`, `bilder.py` | Bauteiltemperaturen, unabhängige Energiebilanz, Diagramm |
| `fem/materials/` | neue Platzhalter-Werkstoffe (auch in `sim-toolchain/materials/` eingetragen) |
| `ergebnisse/thermik_wanne.png` | Temperaturfeld im Schnitt und Akkutemperaturen aller Sommervarianten |
