# Energiebilanz: Wie kritisch ist die Solarfläche? (Stand 13.12.2026)

Rechnung: `sim/energiebilanz.py`, Ergebnisse in `ergebnisse/energiebilanz.{md,png}`.

**Daten:** Stündliche Einstrahlung und Lufttemperatur aus PVGIS (SARAH3/ERA5, 2015–2020, Abruf
13.12.2026, gespeichert in `daten/pvgis/`) für Hamburg (ungünstig, Norden) und München (mehr
Sonne, aber längere Frostperioden). Ausrichtungen: horizontal (Scheibe), 60° Süd, 90° Süd
(senkrecht).

**Modell:**
- Ertrag je Stunde = Wp · G/1000 · 0,75 (MPPT, Temperatur, Schwachlicht, Verschmutzung,
  Ladeverluste).
- Akku zu 80 % nutzbar, Start voll.
- Ausfall = Akku leer.
- Optional **Frost-Ladesperre**: Unter 0 °C Lufttemperatur wird nicht geladen. LiFePO4 und Li-Ion
  dürfen unter 0 °C nicht geladen werden. Die Lufttemperatur als Gehäusetemperatur anzusetzen ist
  konservativ.
- **Nicht** enthalten: Schnee auf dem Modul, Verschattung am Standort und die Selbstentladung des
  Akkus.

## Kurzantwort

**Die Fläche ist nicht der Engpass. Kritisch sind Frost, Schnee und der Verbrauch.**

| | |
|---|---|
| Scheibe 32 cm voll mit Zellen belegt | ca. **11 Wp** (776 cm², 70 % Zellbelegung, 21 % Wirkungsgrad). In `PRODUKT.md` hatte ich 5–6 Wp angesetzt, das war zu vorsichtig. |
| Nötig für 0 Ausfälle in 6 Jahren, Hamburg, horizontal, Akku 20 Wh, mit Frostsperre | Produkt P5 (23 mW): **1,1 Wp**. Pro N9 (35 mW): **2,1 Wp** |
| Reserve der Scheibe | Faktor 5–10 |

Bei der Scheibe sind also 10–20 % der Fläche Pflicht, der Rest ist Reserve für Verschmutzung,
Teilschatten und Schnee. Theoretisch würde eine Scheibe mit 15 cm reichen. Für die Akustik
braucht sie aber 30 cm Apertur, und dann ist die Fläche einfach da.

## Erträge (Wh je Wp und Tag)

Angegeben sind Dezember-Mittel / schlechteste 7 Tage / schlechteste 14 Tage aus 2015–2020:

| Ort | horizontal | 60° Süd | 90° Süd |
|---|---|---|---|
| Hamburg | 0,34 / 0,17 / 0,24 | 0,81 / 0,22 / 0,36 | 0,80 / 0,18 / 0,34 |
| München | 0,75 / 0,33 / 0,49 | 1,77 / 0,42 / 0,66 | 1,72 / 0,37 / 0,58 |

- Im Dezember-Mittel liefert ein geneigtes Modul das 2,3-fache des horizontalen. In den
  schlechtesten Wochen (Dauergrau, nur diffuses Licht) schrumpft der Vorteil auf das 1,2- bis
  1,4-fache.
- Mein früherer Ansatz (0,3 Wh/Wp/Tag) passt für Hamburg horizontal im Dezember. Für die
  schlechteste Woche ist er zu optimistisch (0,17).

## Was wirklich kritisch ist

### 1. Frost-Ladesperre und lange Kälteperioden

Längste Frostperiode am Stück 2015–2020: **Hamburg 7,8 Tage, München 13,0 Tage** (Februar 2018).
In dieser Zeit lädt der Akku nicht, egal wie groß das Modul ist. Er muss die Periode allein
überbrücken.

Nötiger Akku (Nennenergie) für 0 Ausfälle mit der 32-cm-Scheibe horizontal. Die zweite Spalte
nimmt an, dass das Modul nur zu 30 % wirkt (Schmutz, Teilschatten, Teilschnee). Je Feld: ohne
Frostsperre | mit Frostsperre.

| Verbrauch | Ort | 11,4 Wp | 3,4 Wp (30 %) |
|---|---|---|---|
| 23 mW (Produkt P5) | Hamburg | 1,4 \| 5,3 Wh | 1,4 \| 5,3 Wh |
| 23 mW | München | 1,4 \| 8,9 Wh | 1,4 \| 9,9 Wh |
| 35 mW (Pro N9) | Hamburg | 2,1 \| 8,1 Wh | 3,1 \| 8,1 Wh |
| 35 mW | München | 2,1 \| 13,6 Wh | 2,1 \| 18,5 Wh |
| 60 mW (z. B. LTE-M statt LoRa, mehr Rechnen) | Hamburg | 3,6 \| 14,0 Wh | 26 \| 41 Wh |
| 60 mW | München | 3,6 \| 23,3 Wh | 5,0 \| 37 Wh |

**Die Frostsperre bestimmt die Akkugröße, nicht die Modulfläche.** Mit 2× LiFePO4-18650 (ca.
10 Wh) ist die Pro-Variante in München nicht ausfallsicher. Im Diagramm `energiebilanz.png` steigt
der Modulbedarf in München ab ca. 30 mW steil an: Dort reicht ein 20-Wh-Akku nicht mehr, um 13
Frosttage zu überbrücken, und mehr Fläche hilft dann nicht.

Gegenmaßnahmen, in der Reihenfolge der Kosten:

1. **Akku nach der Frostperiode auslegen:** E ≥ P · 24 h · 14 Tage / 0,8. Für 35 mW sind das
   ca. 15 Wh, mit Alterungsreserve 20–25 Wh (z. B. 4× LiFePO4 18650 oder 1× 26650 / Pouch).
2. **Akku mit Solarstrom vorheizen:** Mittags auf > 0 °C heizen und dann laden. Der Akku sitzt
   wärmegedämmt unter dem dunklen Modul. Das ist die Gegenrichtung zum Sommerproblem
   (Überhitzung) und sollte mit der Thermik-FEM gemeinsam ausgelegt werden.
   *Nachtrag:* gerechnet in `THERMIK.md` – hinterlüftete Wanne, 1–2 W Heizung aus Solarüberschuss.
3. **Zellchemie mit Laden unter 0 °C:** LTO (Lithiumtitanat) lädt bis ca. −20…−30 °C und ist sehr
   zyklenfest, hat aber eine geringere Energiedichte (ca. 2,4 V je Zelle). Alternativ ein
   Superkondensator als Puffer für die Mittagsstunden.
4. **Verbrauch bei langer Kälte drosseln:** Fernidentifikations-Scan seltener, Peil-Bursts
   seltener, notfalls in den Schlafmodus (1,7 mW). Das verlängert die Überbrückung um mehr als
   das Zehnfache.

### 2. Schnee auf der horizontalen Scheibe

PVGIS kennt keinen Schnee. Eine horizontale Scheibe ohne Neigung bleibt nach Schneefall tagelang
bedeckt, Ertrag ≈ 0. Schneefall und Frost treffen oft zusammen, der Fall „14 Tage ohne Ertrag“ ist
also realistisch und durch Maßnahme 1 abgedeckt.

Abhilfen:
- geneigte Oberfläche, mindestens 30–35° (korrigiert, 5–10° reicht nicht; siehe `GEHAEUSE.md`)
- glattes Glas
- dunkles Modul (taut schneller ab)
- optional ein kleines **senkrechtes Südmodul** am Mast (Zubehör): Es wirft Schnee ab und liefert im
  Winter-Mittel mehr als das 2-Fache pro Wp.

### 3. Verbrauch

Unter ca. 25 mW ist alles unkritisch. Bei 35–60 mW werden Akku und Frost bestimmend. Größte
Verbraucher-Risiken:

- Empfang der Fernidentifikation über WLAN (60–90 mA beim Empfang, deshalb zyklisch betreiben)
- LTE-M statt LoRa
- eine leistungsstarke Peil-CPU im Dauerbetrieb statt in Bursts

Der Verbrauch ist im Prototyp früh zu messen, bevor die Akkugröße festgelegt wird.

### 4. Standort

Nordseite eines Gebäudes, Bäume, Zaun mit Bewuchs: Teilschatten kann den Ertrag auf 10–30 %
drücken. Mit 30 % wirksamer Fläche bleibt die Scheibe bei 23–35 mW noch ausreichend (Tabelle
oben, rechte Spalte), wenn der Akku nach der Frostperiode ausgelegt ist. Die
Inbetriebnahme-App sollte trotzdem eine Verschattungsprüfung anbieten, z. B. Fotos nach Süden und
Ertragsprotokoll der ersten Wochen.

## Folgerungen für das Design

1. Die **Solarfläche ist nicht kritisch**. Die Scheibe von 32 cm liefert mit ca. 11 Wp eine
   5- bis 10-fache Reserve. Man kann teurere, kleinere Zellflächen verwenden oder die Mitte für
   Stab, Lautsprecher und Antennen freihalten.
2. **Der Akku wird nach der längsten Frostperiode ausgelegt**, nicht nach dem Dezember-Ertrag:
   20–25 Wh für die Pro-Variante, dazu Heizung bzw. Ladesperre mit Temperatursensor.
3. **Verbrauch unter 25–30 mW halten.** Darüber explodiert der Akkubedarf in kalten Regionen.
4. **Schnee:** Oberfläche leicht neigen. Optional ein senkrechtes Zusatzmodul für Alpen und
   Mittelgebirge.

## Grenzen

- Nur 2 Orte und 6 Jahre. Kältere Winter wie 2010 oder Lagen im Gebirge haben längere
  Frostperioden.
- Die Lufttemperatur dient als Akkutemperatur (konservativ, weil die Sonne das Gehäuse tagsüber
  erwärmt).
- Kein Schnee, keine Selbstentladung, keine Alterung (ca. 20 % Kapazitätsverlust über 5 Jahre
  einplanen).
- Konstante Leistungsaufnahme angenommen.
