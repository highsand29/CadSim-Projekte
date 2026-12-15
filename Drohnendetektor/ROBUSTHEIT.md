# Robustheit gegen verdeckte Mikrofone (Schnee, Laub, Schmutz, Eis)

Stand 2026-12-15. Frage: Was passiert, wenn Mikrofone verdeckt werden, besonders die unten außen? Ziel des
Produkts: robust gegen Umwelteinflüsse, extrem wenig Wartung.

## Kurzfazit

1. **Ein einzelnes verdecktes Mikrofon ist harmlos**, selbst wenn das Gerät es nicht bemerkt: Beim Satteldach mit 10 Mikrofonen
   wird der Fehler um höchstens 0,1–0,3° größer. Das liegt an der Redundanz von 10 Mikrofonen.
2. **Gefährlich sind mehrere gleichzeitig verdeckte Mikrofone, die nicht erkannt werden.** Wenn Schnee alle 4 unteren
   Ecken bedeckt, verfälscht das die Elevation um etwa +6°, und bei schwachem Signal (−15 dB) gehen 30 % der Peilungen
   daneben. Erkennt das Gerät die verdeckten Mikrofone und lässt sie weg, bleibt es bei 1,5° (−15 dB) bzw. 0,6° (−10 dB).
   **Die Selbsterkennung ist deshalb wichtiger als die Platzierung.**
3. **Die Selbsterkennung kostet fast nichts.** Ein verdecktes Mikrofon misst im Band 1–4 kHz ein um 7–13 dB leiseres
   Grundgeräusch als die anderen (tagsüber). In ruhigen Nächten sind es nur 4–5 dB, weil dann das Eigenrauschen des
   Mikrofons überwiegt. Dafür gibt es einen kleinen Prüflautsprecher im Gehäuse. Energie für eine stündliche Prüfung: unter 0,05 mW.
4. **Beim Satteldach gehören alle Mikrofone in die beiden senkrechten Giebelwände**, nicht an die Traufe.
   Die 10-Mic-Variante (Giebelspitzen, Ortgangmitten, untere Ecken) liegt bereits vollständig in den Giebelwänden.
   Die Traufmitten der 8-Mic-Variante sitzen dagegen an der Tropfkante, wo Dachwasser, Schneeüberhang und Eiszapfen entstehen.
5. **Ausrichtung:** Die Giebelwände sollen nicht in die Hauptwindrichtung zeigen. Bei Westwind heißt das: First Nord–Süd,
   der Wind trifft die schräge Dachfläche, die Giebelwände mit den Mikrofonen liegen parallel zur Strömung (Abschnitt 4).
6. **Wecker (Schlafmodus):** die zwei Giebelspitzen-Mikrofone. Sie sind am besten geschützt und 28 cm voneinander entfernt.
   Fällt eines aus, übernimmt automatisch ein Ortgang-Mikrofon.

## 1. Was Mikrofone verdecken kann

| Ursache | Wo | Häufigkeit (Mitteleuropa, Mast 3–4 m) | Akustische Wirkung | Geht von selbst weg? |
|---|---|---|---|---|
| Schneeauflage | waagrechte und flache Flächen | jeden Winter | stark, steigt mit Frequenz und Dichte (0,05–3,5 dB/cm laut Literatur) | Tauwetter, Abrutschen ab 35° |
| Schneeanwehung, Schneeüberhang | Wetterseite, Traufkante | einige Tage pro Winter | wie oben | Tage |
| **Eiszapfen und Tropfwasser** | **Traufkante** (Dachwasser gefriert) | bei Schnee auf dem Dach + Sonne + Frost | Eis in der Öffnung: Mikrofon praktisch taub | Tauwetter |
| **Raureif / Raueis** | **Kanten und Ecken auf der Windseite**, bei Nebel und −2 bis −10 °C | Tiefland wenige Tage/Jahr, Mittelgebirge viele Tage, Kammlagen über 100 Tage | Eis auf der Membran: stark | Sonne, Tauwetter |
| Nasses Laub | angeklebt an Flächen und Wänden | Herbst, selten in 3–4 m Höhe | Massebelag: einige dB plus Phasenfehler | Wind, Trocknen |
| Wassertropfen, Wasserfilm | Membran | jeder Regen | wenige dB, solange nass | Abtropfen, wenn die Öffnung nach unten zeigt |
| Staub, Pollen, Ruß | Membran | stetig | ePTFE-Membran: wenige dB über Jahre (Herstellerangabe trocken < 1,5–2 dB) | teilweise durch Regen |
| Spinnweben | geschützte, nach unten offene Nischen | häufig | dünnes Netz akustisch vernachlässigbar; hält aber Tau und Reif | nein |
| Insekten (Lehmwespen, Ohrwürmer) | Löcher und Hohlräume ab ~3 mm | gelegentlich | Lehmpfropfen: Mikrofon taub | nein, **Wartungsfall** |
| Vögel | sitzen auf First und Spitze | häufig | Kratz- und Rufgeräusche direkt am Mikrofon, Kot auf den Zellen | Regen wäscht teilweise ab |

Schnee- und Raureifhäufigkeit sind stark ortsabhängig; Werte für Kammlagen aus Studien zu Windkraftanlagen und Bergstationen.

## 2. Folgen für die Ortung (`sim/verdeckung.py`)

**A: Theoretische Untergrenze, wenn verdeckte Mikrofone erkannt und weggelassen werden**
(Cramér-Rao, SNR −10 dB, Median σ Azimut / σ Elevation in Grad, `ergebnisse/verdeckung_crb.md`)

| Geometrie | intakt | schlechtester Einzelausfall | schlechtester Doppelausfall | untere Reihe weg | obere weg | eine Seite weg |
|---|---|---|---|---|---|---|
| P5 Scheibe (bisher) | 0,16 / 0,22 | 0,17 / 0,30 | 0,28 / 0,47 | **keine Peilung** (4 von 5 weg) | 0,17 / 0,30 | 0,49 / 0,46 |
| Pyramide 9 | 0,10 / 0,15 | 0,12 / 0,18 | 0,17 / 0,24 | 0,25 / 0,38 | 0,10 / 0,16 | 0,30 / 0,36 |
| Satteldach 8 (Traufmitten) | 0,11 / 0,16 | 0,14 / 0,20 | 0,18 / 0,27 | 0,18 / 0,27 | 0,13 / 0,20 | 0,26 / 0,31 |
| **Satteldach 10 (Ecken)** | **0,08 / 0,12** | **0,10 / 0,14** | **0,12 / 0,17** | 0,18 / 0,27 | **0,09 / 0,14** | 0,20 / 0,24 |

- Das Satteldach mit 10 Mikrofonen verliert durch einen beliebigen Doppelausfall weniger Genauigkeit, als das
  bisherige P5 im intakten Zustand hat.
- Selbst wenn die ganze untere Reihe oder eine ganze Seite ausfällt, bleibt eine echte 3D-Peilung möglich,
  etwa so gut wie P5 intakt.
- **P5 ist am empfindlichsten:** Mit wenigen Mikrofonen ist jedes einzelne wichtig.

**B: Monte Carlo, Satteldach 10, verdeckt und unerkannt bzw. erkannt und weggelassen**
(Gesamtfehler Median / 90 %, mittlere Elevations-Verfälschung, Ausreißer > 10°; n = 60, `ergebnisse/verdeckung_mc.md`)

| Fall | −15 dB | Elevations-Verfälschung | Ausreißer | −10 dB |
|---|---|---|---|---|
| intakt | 0,80 / 2,0 | +0,1° | 0 % | 0,31 / 0,6 |
| 1 Ecke, nasses Blatt (−6 dB, kleiner Phasenfehler), unerkannt | 1,03 / 2,8 | +0,4° | 0 % | 0,60 / 1,1 |
| 1 Ecke, Schnee 5 cm, unerkannt | 1,01 / 2,7 | +0,2° | 0 % | 0,39 / 0,7 |
| 1 Ecke, verstopft (−40 dB), unerkannt | 1,04 / 2,5 | +0,1° | 0 % | 0,42 / 0,7 |
| 1 Ecke, beliebig, weggelassen | 0,98 / 2,5 | +0,1° | 0 % | 0,37 / 0,7 |
| **4 Ecken, Schnee 5 cm, unerkannt** | **3,45 / 77** | **+5,8°** | **30 %** | 1,18 / 2,7 |
| 4 Ecken, Schnee 5 cm, weggelassen | 1,55 / 4,5 | 0,0° | 0 % | 0,64 / 1,2 |

- **Am schlimmsten ist eine teilweise Verdeckung, die das Signal noch durchlässt, aber verzögert** (nasses Blatt):
  Das Mikrofon liefert weiterhin kräftige, aber falsch getimte Signale. Ein ganz verstopftes Mikrofon liefert
  nur Rauschen, das die Peilung mit Phasennormierung (PHAT) fast ignoriert.
- **Verdeckte Mikrofone in der unteren Reihe** verfälschen systematisch die Elevation nach oben: Der Schall kommt dort
  scheinbar später an, also scheint die Quelle höher zu stehen. Für einen Detektor, der eine Höhe meldet, ist das gefährlich.
- Modellannahmen: Schnee 5 cm mit 5 dB × f/1 kHz und 0,19 ms Zusatzlaufzeit (langsame Welle im porösen Schnee,
  c ≈ 150 m/s angenommen), nasses Blatt 6 dB und 0,02 ms. Beides sind grobe Schätzungen und müssen gemessen werden.

## 3. Selbsterkennung

**a) Ohne Hilfsmittel, aus dem Grundgeräusch.** Über Minuten gemittelt messen alle Mikrofone im diffusen
Umgebungsgeräusch fast denselben Pegel (Toleranz der Mikrofone ±1 dB, Gehäuseabschattung mittelt sich heraus).
Ein verdecktes Mikrofon fällt ab, aber nur so weit, bis das Eigenrauschen erreicht ist
(T5838: 26 dB(A); `ergebnisse/verdeckung_erkennung.md`):

| Umgebung | Abstand Grundgeräusch zu Eigenrauschen, 2–4 kHz | messbarer Abfall bei Schnee 5 cm | bei verstopftem Mikrofon |
|---|---|---|---|
| ländlich, Nacht (30 dB(A)) | 4 dB | 5 dB | 5–9 dB |
| ländlich, Tag (40 dB(A)) | 14 dB | 7–11 dB | 14–18 dB |
| Stadtrand (48 dB(A)) | 22 dB | 7–13 dB | 22–26 dB |

Tagsüber ist ein verdecktes Mikrofon also sicher erkennbar (Schwelle etwa 4 dB unter dem Median der anderen).
Nachts auf dem Land nur knapp, dann zusätzlich b).
Zweites Merkmal: Die **Kohärenz** des verdeckten Mikrofons zu seinen Nachbarn fällt bei hohen Frequenzen ab, und die
gemessene Laufzeitdifferenz für einen bekannten Peilvorgang passt nicht mehr ins Modell (Residuum je Mikrofon).
Das funktioniert auch während einer Peilung, zum Beispiel bei Flugzeugen oder Fahrzeugen als Testquellen.

**b) Mit Prüflautsprecher.** Ein kleiner Piezo- oder MEMS-Lautsprecher in der Gehäusemitte sendet einen kurzen
Gleitton (Chirp, 0,5–6 kHz, 50 ms). Jedes Mikrofon muss ihn mit bekanntem Pegel und bekannter Laufzeit empfangen.
Das erkennt Verdeckung, Feuchte auf der Membran, Alterung und Totalausfall, unabhängig von der Tageszeit.
Ein kurzer Chirp ist in 3–4 m Höhe kaum hörbar; Energie pro Test im Millijoule-Bereich.

**c) Was das Gerät daraus macht**
- Mikrofon mit Abfall > 4 dB oder auffälligem Laufzeit-Residuum → aus der Peilung nehmen, Genauigkeitsangabe anpassen.
- Status in der Funkmeldung: zum Beispiel „Mic 7 −18 dB seit 2 Tagen“. **Eine Wartungsmeldung nur, wenn ein Mikrofon
  länger als etwa 14 Tage ausfällt oder bei Plusgraden ausfällt** (Schnee und Eis verschwinden von selbst, Lehmpfropfen und
  Insekten nicht).
- Wecker: nutzt die beiden Giebelspitzen; ist eine verdeckt, übernimmt ein Ortgang-Mikrofon.
- Energie: Alle Mikrofone 10 s pro Stunde einschalten (Grundgeräusch-Vergleich) und einmal pro Tag ein Chirp-Test,
  zusammen unter 0,05 mW, gegen ein Budget von 23–35 mW.

## 4. Gestaltungsregeln für ein wartungsarmes Gehäuse

1. **Alle Mikrofone in senkrechte, überdachte Flächen**, beim Satteldach also in die beiden Giebelwände unter dem
   Ortgangüberstand. Keine Mikrofone an der Traufe (Tropfkante, Schneeüberhang, Eiszapfen).
2. **Öffnungen nicht direkt an scharfen Kanten.** Raureif wächst an Kanten und Ecken zur Windseite hin; 1–2 cm
   eingerückt in die Fläche ist deutlich besser.
3. **Öffnungen leicht nach unten geneigt**, damit Wasser abtropft; Membran bündig mit der Oberfläche, ohne Hohlraum
   davor. Öffnungen unter 2 mm oder mit Gitter, damit Insekten nicht einziehen können.
4. **Giebelwände nicht in die Hauptwindrichtung.** In Deutschland kommt der Wind meist aus West bis Südwest.
   Ein First West–Ost würde eine Giebelwand direkt in den Wind stellen. Besser ist **First Nord–Süd**: Der Westwind trifft die schräge Dachfläche, die Giebelwände liegen parallel zur Strömung und bekommen am wenigsten
   Schnee, Regen und Raureif ab. Die Dachflächen zeigen dann nach Ost und West; im Winter etwas weniger Ertrag
   (Hamburg 3,2 statt 3,6 Wh/Tag in den schlechtesten 14 Tagen), aber weiterhin weit über Bedarf. Die beste Azimutgenauigkeit
   liegt dann in Richtung Ost–West. Am konkreten Standort kann man das an die Lage der Grenze anpassen.
5. **Glatte, rahmenlose Dachflächen, 35–40°**, Glasüberstand an der Traufe, damit Schnee und Wasser von den Wänden
   wegfallen.
6. **Abweiser gegen Vögel** auf dem First (dünne Edelstahl-Spikes oder ein gespannter Draht), wartungsfrei.
7. **Mikrofone vom Gehäuse entkoppelt**, damit Regentropfen auf dem Dach nicht als Körperschall ankommen.
8. **Membran tauschbar von außen** (kleine geschraubte Kappe je Mikrofon), falls doch ein Lehmpfropfen auftritt.
   Keine Heizung der Mikrofone: Bei 0,1–0,5 W je Öffnung sprengt das jedes Solarbudget; das Gerät arbeitet stattdessen
   mit weniger Mikrofonen weiter und meldet das.

## 5. Was am Muster geprüft werden muss

1. **Klimakammer oder Winterstandort:** Raureif und Schnee auf Membran und Gehäuse; Dämpfung und Laufzeit
   messen statt der hier angenommenen Werte.
2. **Beregnung:** Pegelverlust durch nasse Membran und Erholzeit; Regengeräusch auf dem Dach.
3. **Freiluftbetrieb über einen Winter und einen Sommer** an mindestens 2 Standorten (Tiefland und Mittelgebirge),
   mit Kamera auf das Gehäuse: Häufigkeit und Dauer von Verdeckungen, Insekten, Vögel.
4. Selbsterkennung im Feld überprüfen: Wie oft meldet das Gerät eine Verdeckung, die es nicht gibt, und wie oft übersieht es eine?

## Dateien

- `sim/verdeckung.py` → `ergebnisse/verdeckung_crb.md`, `verdeckung_mc.md`, `verdeckung_erkennung.md`

## Quellen

- [Capelli et al. 2016, Akustische Wellen in Schnee (SLF)](https://www.slf.ch/fileadmin/user_upload/WSL/Mitarbeitende/schweizj/Capelli_etal_Acoustics_waves_snow_CRST_2016.pdf): Dämpfung 0,05–3,5 dB/cm, steigt mit Frequenz und Dichte
- [Journal of Glaciology: Acoustic properties of hard-pack snow](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/004022445D968A6F4A7A1E06F59204DF/S0022143000013587a.pdf/measurements-of-acoustic-properties-of-hard-pack-snow.pdf)
- [ISSW 1984: dünne Schneeschichten dämpfen stark](https://arc.lib.montana.edu/snow-science/objects/ISSW-1984-042-047.pdf)
- [Gore GAW342 Acoustic Vent](https://www.gore.com/system/files/2019-12/GORE-Acoustic-Vents-Product-Model-GAW342-Flyer-EN.pdf), [Gore GAW334](https://www.gore.com/sites/g/files/ypyipe116/files/2017-01/GORE-Acoustic-Vent-GAW334-Datasheet-en.pdf)
- [Arnold, Raabe, Tetzlaff: Vereisungstage in deutschen Mittelgebirgen](https://core.ac.uk/download/226118993.pdf)
- [Raueis im Riesengebirge (Journal of Glaciology)](https://www.cambridge.org/core/product/5D725DFC994C542A73F7D8011E9F3D98/core-reader), [WMO Wolkenatlas: Raueis](https://cloudatlas.wmo.int/en/imgviewer-4710.txt)
