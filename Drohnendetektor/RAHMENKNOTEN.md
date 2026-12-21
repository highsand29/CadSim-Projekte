# Rahmen-Knoten: kompaktere, robustere Bauform des Klapp-Knotens

Stand 20.12.2026. Vorgabe Alex: Rohrrahmen als U-Bügel um die Platte, die Rohrenden sind die Füße; Querstrebe an
der Plattenunterkante; ein möglichst baugleicher Nordrahmen, der beim Zuklappen am Südrahmen anliegt, ohne ihn zu
umschließen; alle Mikrofone innerhalb des Rahmens, auch die am First; die Solarseite mit einem Gitter schützen.

Modell: `cad/rahmenknoten.py` → `cad/rahmenknoten.step`, `cad/rahmenknoten_zu.step` (zugeklappt), Teilelisten
`*_teile.txt`; Ansichten: `cad/rahmen_ansichten.py` → `cad/rahmenknoten_ansichten.png`, Einzelbilder in
`cad/ansichten_rahmen/`. Das bisherige Modell `cad/klappknoten.py` bleibt unverändert. Fertigungsdaten für das
Funktionsmuster: `fertigung/` (`cad/fertigung_rahmen.py`, Stand 21.12.2026); die des Klapp-Knotens liegen in
`fertigung/klappknoten/`.

## 1. Aufbau

| Baugruppe | Umsetzung |
|---|---|
| Rahmen (2 ×, baugleich) | Aluminiumrohr Ø 20 × 1,5 (EN AW-6060), U-förmig gebogen (Biegeradius 40 mm), Schenkel 610 mm ab Firstrohr bis Boden, Breite 544 mm über alles. Querstrebe Ø 20 an der Plattenunterkante, angeschweißt. Der Nordrahmen ist dasselbe Teil, um 180° um die Hochachse gedreht: gleiche Bohrungen, gleiche Kapselplätze, gleiche Laschen. |
| Scharnier | **Abstandsscharnier (geändert 20.12.2026 für Stapelbarkeit):** Je Rahmen 2 Laschen (Aluminium 8 mm, EN AW-6082, angeschweißt; Stahl lässt sich nicht an das Alu-Rohr schweißen) am Firstrohr, gegeneinander versetzt (Süd x = +200/−180 mm, Nord gespiegelt), Achse Ø 10 Edelstahl, 430 mm. Die Achse liegt 46 mm senkrecht innen unter den Firstrohren. Zugeklappt liegen die Rahmen dadurch parallel mit 92 mm Rohrachsabstand und schließen die Wanne zwischen sich ein; beide Außenseiten des Pakets sind Rohrrahmen. Aufgeklappt bleibt zwischen den Firstrohren ein Spalt von 45 mm, den die Firstkappe abdeckt. |
| Distanzböcke | Je Rahmen 2 Kunststoff-Klemmböcke 20 × 20 × 41 mm innen an der Querstrebe (x = ±80 mm, baugleich). Zugeklappt steht Bock auf Bock: Das Paket ist unten abgestützt und klappert nicht; die Last eines Stapels geht über Rohre und Böcke, nicht über die Wanne. Aufgestellt ragen sie 25 mm nach innen und unten, mit 30 mm Bodenfreiheit. |
| Füße | Die Rohrenden sind waagerecht abgeschnitten und tragen eine 3 mm EPDM-Fußkappe. Der Erdanker (Ø 6) steckt senkrecht durch eine Bohrung im Rohrende, 25 mm über dem Boden; sein Kopf liegt auf dem Rohr. Nichts steht seitlich über. Wie bisher 4 Anker, jetzt alle an den Füßen statt 2 an der Traverse und 2 durch die Platte. |
| Spreizung | 2 Edelstahlseile Ø 4 zwischen den Querstreben (in Seilschellen) halten den Öffnungswinkel von 90°. Unter Last drücken die Rahmen nach außen, das Seil trägt auf Zug. Zum Zuklappen wird das Seil an einer Schelle ausgehängt. |
| Platte | 500 × 500 × 6 (ASA, real verrippt) im Südrahmen, 2 mm Luft zu den Schenkeln, Ecken am First an den Biegeradius angepasst. Befestigung: 4 Klemmstücke zwischen Plattenkante und Schenkel mit Blindnieten. Die Oberseite liegt 3 mm unter der Rohrmitte. |
| Schutzgitter | Edelstahldraht Ø 2 mm, Masche 50 mm, Kreuzungen und Enden verschweißt, in der Rahmenebene 3 mm über dem Modulglas. Oberkante 3 mm unter der Rohroberkante: Das Gitter liegt ganz innerhalb der Rohrhülle. |
| Solarmodul | **Seit 21.12.2026 über die ganze Platte:** Glas-Glas 470 × 440 mm, ca. 32 Wp (`PUFFER.md`). |
| Elektronikwanne | Hinterlüftet, 20 mm Spalt (`THERMIK.md`); **seit 21.12.2026 340 × 220 × 45 mm** mit Platine 220 × 90 mm und 3 oder 6 LiFePO4-26650-Zellen neben der Platine (`PUFFER.md`). Zugeklappt liegt sie zwischen den beiden Rahmen (3 mm Luft zum Nordrahmen). |
| Regenschutz | Die bisherige Regenblende oben am Bügel würde beim Zuklappen gegen die Wanne stoßen. Ersatz: eine **Regenhaube** (Blechwinkel 1,5 mm, 30 mm tiefer als im ersten Entwurf, siehe Abschnitt 5) vor dem oberen Ende des Lüftungsspalts an der Platte. Die warme Luft tritt seitlich aus. |
| Firstkappe und Antenne | Blechstreifen 430 × 89 × 1,5 mm über dem Spalt zwischen den Firstrohren, mit einem Steg auf die Achsmitte gesteckt; trägt die LoRa-Antenne und optional die GNSS-Patchantenne (`GNSS.md`). Kappe und Antenne sind die einzigen Teile über dem Rahmen und werden zum Transport zusammen abgenommen. |

**Maße und Masse**

| | Rahmen-Knoten | Klapp-Knoten (bisher) |
|---|---|---|
| Aufgestellt (B × T × H, ohne Antenne) | 54 × 96 × 44 cm | 63 × 75 × 36 cm |
| Zugeklappt (ohne Antenne und Firstkappe) | **65 × 54 × 11,2 cm, stapelbar** | 71 × 54 × 10,5 cm |
| Rahmen/Bügel | 2 × 0,53 kg Alu + Achse Ø10 0,27 kg | 0,48 kg Alu + Achse 0,25 kg |
| Gitter | 0,25 kg | – |
| Gesamt (Schätzung) | ca. 3,7–4,4 kg mit 10-Wp-Modul; mit vollem Modul und 3–6 Zellen ca. 5–6 kg | ca. 2,8–3,3 kg |

Aufgestellt braucht der Rahmen-Knoten mehr Grundfläche und steht höher: Die Schenkel reichen bis zum Boden, und
die Plattenunterkante liegt etwa 6 cm über dem Boden statt darauf (gut gegen Schnee, Gras und Spritzwasser). Zugeklappt ist er
kleiner, und vor allem steht nichts mehr über: Die bisherigen Firstkappen und Kapselstutzen ragten seitlich heraus.

Die Kollisionsprüfung findet aufgeklappt und zugeklappt keine Überschneidungen; die Toolchain-Prüfung
(`toolchain.step_check`) meldet in beiden Zuständen einen zusammenhängenden Aufbau.

## 2. Mikrofone

Alle 6 Rohrkapseln (Konzept D aus `KAPSELN.md`) sitzen in den Rahmenschenkeln. Der Sinterstopfen ist außen der
Rohrkontur angepasst und steht nur 0,3 mm über die Rohrwand; über die Außenkontur des Rahmens (x = ±272 mm) ragt
nichts hinaus.

| Mikrofon | Ort | Höhe über Boden |
|---|---|---|
| M1 | Südrahmen, rechter Schenkel (Osten), 85 mm unter dem Firstrohr | 37 cm |
| M2 | Nordrahmen, linker Schenkel (Westen), 85 mm unter dem Firstrohr | 37 cm |
| M3, M4 | Südrahmen, beide Schenkel unten | 12 cm |
| M5, M6 | Nordrahmen, beide Schenkel unten | 12 cm |

Jeder Rahmen trägt also 3 Kapseln an denselben Stellen; da der Nordrahmen gedreht eingebaut ist, liegen die beiden
oberen Kapseln diagonal gegenüber. Die Öffnung ist um 60° aus der untersten Rohrlinie nach außen gedreht (bisher
40°): Bei 40° würde der Stopfen zugeklappt gegen das Rohr des anderen Rahmens drücken.

**Peilgenauigkeit** (Cramer-Rao-Schranke, gleiche Bedingungen wie `sim/mikrofone_klapp.py`,
Ergebnis `ergebnisse/rahmen_vergleich.md`):

| Bauform | größter Mikrofonabstand | σ Azimut | σ Elevation | schlechtester Doppelausfall (Az / El) |
|---|---|---|---|---|
| Klapp-Knoten (bisher) | 73 cm | 0,060° | 0,080° | 0,134° / 0,141° |
| Rahmen-Knoten | 86 cm | 0,050° | 0,069° | 0,118° / 0,130° |

Die neue Anordnung ist etwas genauer, weil die unteren Mikrofone von Süd- und Nordrahmen weiter auseinanderliegen.
Die Firmware braucht die neuen Mikrofonkoordinaten (Ausgabe von `rahmenknoten.py`).

## 3. Schutzgitter für die Solarseite

Ja, ein Drahtgitter schützt die Solarseite gut, und es kostet wenig Energie:

- **Schutz:** gegen Steine (Mäher, Kinder), Äste, Werkzeug, Weidetiere und vor allem beim Transport. Zugeklappt
  liegt die Solarseite außen, das Gitter ist dann die Transportschutzplatte. Hagel stoppt eine Masche von 50 mm nicht;
  dagegen ist das Modulglas selbst ausgelegt (Prüfung nach IEC 61215 mit 25-mm-Hagelkörnern).
- **Verschattung:** Drähte 2 mm im Abstand 50 mm in beiden Richtungen decken etwa 8 % der Fläche ab. Die
  Solarleistung sinkt etwa im selben Maß. Das ist unkritisch: Das Modul hat laut `ENERGIEBILANZ.md` eine 5- bis
  10-fache Reserve. Die Schatten sind scharf (3 mm Abstand), die Zellen werden aber alle gleich verschattet;
  einzelne Zellen fallen also nicht aus.
- **Schnee und Laub:** Querdrähte können nassen Schnee und Blätter auf der Platte festhalten. Besser wäre ein
  Gitter aus Längsstäben in Fallrichtung (Abstand 40–50 mm) mit nur 2–3 Querdrähten. Dann rutscht der Schnee
  weiterhin ab, und die Verschattung sinkt auf etwa 5 %. Am Muster vergleichen.
- **Werkstoff:** Edelstahl 1.4301, an Rahmen geschweißt oder mit 4 Klammern geklemmt (tauschbar). Kosten etwa 3–6 €.
- **Alternativen:** Eine Kunststoffscheibe (Polycarbonat) vergilbt, verkratzt und kostet mehr Licht; Lochblech
  verschattet zu stark.

## 4. Bewertung gegenüber dem Klapp-Knoten

**Besser**
- Nichts steht über: Mikrofone, Achse und Kappen liegen in der Rohrhülle. Beim Tragen, Stapeln und Aufstellen
  stößt immer zuerst ein Rohr an.
- Zugeklappt kompakt (65 × 54 × 11,2 cm) und stapelbar: Beide Außenseiten sind Rohrrahmen, die Wanne liegt dazwischen;
  die Solarseite ist durch das Gitter geschützt. Stapelbild: `cad/ansichten_rahmen/09_stapel.png`, `10_stapel_seite.png`.
- Zwei gleiche Rahmen: ein Biegewerkzeug, eine Bohrvorrichtung, weniger Teilenummern. Die angespritzten
  Kapselstutzen und Scharnieraugen an der Platte entfallen; die Platte wird einfacher.
- Die Plattenunterkante liegt etwa 6 cm über dem Boden: weniger Schnee, Gras und Schmutz an der Unterkante.
- Etwas genauere Peilung (größerer Mikrofonabstand).

**Schlechter oder offen**
- Etwa 0,7 kg schwerer, aufgeklappt größere Grundfläche.
- Kosten: Rahmen und Gitter kosten mehr als der bisherige Bügel; die einfachere Platte spart etwas. Grob geschätzt
  5–12 € mehr je Knoten; genauer erst mit Angeboten für das Biegen.
- Schlagregen, Thermik und Windlast: siehe Abschnitt 5.
- Windgeräusch: Die unteren Kapseln sitzen jetzt in den Schenkeln nahe am Boden, wie bisher M5/M6; neu ist, dass
  auch die oberen Kapseln in einem Rohr direkt unter dem Bogen liegen. Am Muster messen.
- Das Spreizseil liegt 4–5 cm über dem Boden im Dreieck; Tiere oder Mäher können daran hängen bleiben. Alternative:
  gelenkige Spreizstrebe an den Schenkeln.

**Vereinfachungen im Modell:** Platte voll statt verrippt, Schellen und Niete vereinfacht, keine Kabel (sie laufen
im Rohr zum First und über die Achse in die Platte).

## 5. Schlagregen, Thermik und Windlast

**Schlagregen** (`sim/schlagregen_rahmen.py` → `ergebnisse/schlagregen_rahmen.md`, Strahlverfolgung wie
`sim/schlagregen.py`). Benetzte projizierte Fläche der Wanne in cm²:

| Variante | N30 | N45 | N60 | NW45 | NW60 | W60 / O60 |
|---|---|---|---|---|---|---|
| ohne Haube (Stand vor Abstandsscharnier) | 40 | 83 | 240 | 75 | 169 | 15 |
| Haube erster Entwurf | 6 | 59 | 183 | 50 | 135 | 15 |
| Haube 30 mm tiefer, altes Scharnier | 0 | 0 | 113 | 21 | 77 | 15 |
| **Haube 30 mm tiefer, Abstandsscharnier mit Firstkappe (aktuell)** | **0** | **0** | **113** | **21** | **74** | 15 |

Der Lüftungsspalt bleibt mit Haube trocken außer bei Regen aus NW unter 60° (7 cm² von der Seite). Die übrige
Benetzung trifft die dichte Wannenaußenseite: Regen steiler als 45° erreicht den 45° geneigten Wannenboden.
Der Klapp-Knoten mit Regenblende war bei N45/N60 fast trocken; dafür war er nicht so kompakt.

**Thermik mit vollem Modul und großer Wanne** (`fem/thermik/rechnen_gross.sh` → `ergebnisse/thermik_gross.md`,
Bild `ergebnisse/thermik_rahmen.png`, 9 gültige Läufe): Akku Sommer 39,0 °C, mit Luftstau 40,5 °C; Winter mit 1–2 W
Heizung +3,8/+5,8 °C. Damit gleich wie vorher.

**Thermik, erster Stand mit 10-Wp-Modul** (`fem/thermik/rechnen_rahmen.sh` → `ergebnisse/thermik_rahmen.md`, 8 gültige Läufe, Halbmodell):
- Sommer (35 °C, 1000 W/m²): Akku 38,4 °C ohne, 39,0 °C mit Regenhaube, 40,4 °C bei angenommenem Luftstau.
  Klapp-Knoten mit Nordschild: 42,9 °C. Das Gitter kühlt das Modul um 2,5 K, den Akku nicht messbar.
- Winter (−5 °C): wie Klapp-Knoten ohne Schild; 1 W Heizung hebt den Akku auf etwa +5,7 °C.
- Netzstudie (h_max 12 mm): Akku ±0,01 K. Spaltwärmeübergang mit Haube ist angenommen, nicht strömungstechnisch
  gerechnet.

**Windlast** (`fem/wind/` → `ergebnisse/windlast_rahmen.md`, Balkenmodell beamshell, 4 Lastfälle, alle gültig):
- Annahmen: Böengeschwindigkeitsdruck q_p = 0,65 kN/m² (Binnenland, ca. 32 m/s Böe), Kraftbeiwert Platte 1,2,
  Rohrwiderstand zusätzlich; Gelenk am First starr; Spreizseil nicht als Bauteil modelliert (die Spreizkraft folgt
  aus den Fußreaktionen); Füße gelenkig in x/y/z gehalten (Anker).
- Abheben nur bei Wind von Norden: 34 N Zug je Nordanker (mit vollem Modul; vorher 36 N) (Küste, q_p 0,95 kN/m²: ca. 53 N). Ein 30-cm-Erdanker
  hält in normalem Boden ein Mehrfaches (Schätzung, am Muster prüfen); Anker trotzdem Pflicht.
- Spreizkraft im Seil nur 4–16 N.
- Spannungen (Abstandsscharnier, Achse Ø10): Rahmen ≤ 27 MPa (Al 6060-T66 Rp0,2 150 MPa), Laschen ≤ 30 MPa,
  Achse ≤ 31 MPa (230 MPa Streckgrenze). Mit dem alten Scharnier und Achse Ø8 waren es an der Achse 94 MPa.
- Verformung ≤ 1,7 mm. Netzstudie h 30/15/7,5 mm: Spannung 23,9/24,0/24,2 MPa.
- Kraftbilanzfehler ≤ 7·10⁻⁴ (Toolchain-Grenze 10⁻²), aus dem Schwerkraftanteil an gelagerten Knoten.

**3D-Viewer:** `viewer/rahmenknoten_3d.html` (eine Datei, offline, auch Handy; erzeugt mit `cad/viewer3d.py`).
Für Onshape die STEP-Dateien `cad/rahmenknoten.step` und `cad/rahmenknoten_zu.step` importieren.
