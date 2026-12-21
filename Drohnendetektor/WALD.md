# Rahmen-Knoten im Wald

Stand 2026-12-21. Rechnung: `sim/wald.py` → `ergebnisse/wald.md`. Alle Werte sind Überschläge mit Literatur-Faustwerten
(ISO 9613-2 Anhang A, Weissberger-Modell, Lichtanteile unter Kronendach); gemessen ist nichts.

## Kurzfassung

| Thema | Laubwald | Nadelwald (dicht) | Bewertung |
|---|---|---|---|
| Akustische Erkennung | 70–100 % der Freiland-Reichweite bei Windstille; bei Wind im Laub stark schwankend | ähnlich, Nadeln rauschen weniger hochtonig | **geht**, aber Peilung schlechter |
| Peilgenauigkeit | Streuung an Stämmen und Kronen, vor allem über 1 kHz | gleich | **schlechter**, nicht gerechnet |
| Energie | Sommer 5 % Licht reicht (6-fach), Winter unbelaubt gut | Dezember 3–6 % Licht: **reicht nicht oder knapp** | **Standortfrage** |
| LoRa zum Gateway | 10–30 dB Zusatzdämpfung | gleich, ganzjährig | **Reichweite stark verkürzt** |
| Funkpeilung 2,4/5,8 GHz | 13–50 dB Zusatzdämpfung, Streuung | gleich | **kaum brauchbar** |
| Mechanik, Wartung | Laub, Äste, Tiere | Nadeln, Harz, Schnee von Bäumen | Rahmen und Gitter helfen |

**Empfehlung:** Knoten an Waldrändern, Lichtungen, Schneisen und Wegen aufstellen, nicht unter geschlossenem
Nadelwald. Im Wald nur dort, wo ein Objekt im Wald geschützt werden muss; dann mit Gateway auf einem Mast über
dem Kronendach und gegebenenfalls einem abgesetzten Solarmodul in einer Lücke.

## 1. Akustik

Drohne SSE (0,76 kg, Empa-Messung) 50 m über Grund, Kronendach 25 m hoch, Laubdämpfung nach ISO 9613-2
(Kronendicke 12 m, Weg durch das Laub = 12 m / sin(Elevation), höchstens 200 m):

| Fall | Blattfolgeton | Breitband 0,8–5 kHz | Richtung ~1,5° | Richtung ~2,5° |
|---|---|---|---|---|
| offen, ländlich nachts (30 dB(A)) | 791 m | 216 m | 553 m | 862 m |
| offen, ländlich Tag (40 dB(A)) | 299 m | 104 m | 232 m | 367 m |
| Wald belaubt, windstill nachts (28 dB(A)) | 534 m | 179 m | 400 m | 544 m |
| Wald unbelaubt, windstill nachts | 939 m | 236 m | 645 m | 988 m |
| Wald belaubt, leichter Wind (Blattrauschen 42 dB(A)) | 458 m | 78 m | 205 m | 299 m |
| Wald belaubt, starker Wind (52 dB(A)) | 220 m | 0 m | 91 m | 141 m |

- **Laub dämpft vor allem hohe Töne** (bei flachem Einfall 3–6 dB bei 2–8 kHz, unter 1 dB bei 63–125 Hz). Der
  Blattfolgeton (100–200 Hz) kommt fast ungedämpft durch; das Breitbandgeräusch und die hohen Anteile für die
  Peilung verlieren. Bei Windstille bleiben etwa 70 % der Freiland-Reichweite, unbelaubt etwa alles.
- **Der Wald ist nachts sehr leise**, am Boden ist es fast windstill: Das Windgeräusch an den Kapseln ist kleiner
  als auf dem freien Feld. Das ist ein Vorteil.
- **Blattrauschen bei Wind** liegt im selben Band wie das Breitbandgeräusch der Drohne (1–5 kHz). Bei starkem Wind
  fällt das Breitbandmerkmal ganz aus; die Erkennung hängt dann am Blattfolgeton. Dass dieser bei leichtem Wind im
  Wald weiter reicht als im offenen Gelände am Tag, liegt an der angenommenen Spektralform (Blattrauschen hochtonig,
  Verkehr und Landwirtschaft tieftonig) und ist unsicher.
- **Nicht gerechnet, aber wichtig:** Stämme und Kronen streuen den Schall. Das Feld an den Mikrofonen wird diffuser,
  die Laufzeitdifferenzen streuen, vor allem über 1 kHz und bei flachem Einfall. Die Peilung (bisher 0,05–0,5° im
  Freifeld) wird schlechter, die Elevation am stärksten. Die ISO-Werte gelten für dichtes Laub; bei sehr flachem
  Einfall durch den Stammraum über Hunderte Meter kann die Dämpfung deutlich höher sein. Beides am Muster messen.
- **Fehlalarme:** Vögel (Morgenchor), Spechte, Motorsägen, Forstmaschinen. Der Klassifikator braucht Trainingsdaten
  aus dem Wald.

## 2. Energie

10-Wp-Modul, Hamburg, Bedarf 0,36 Wh/Tag (15 mW). Lichtanteile unter dem Kronendach sind typische Literaturwerte,
der Standort kann stark abweichen:

| Standort | Licht Sommer / Winter | Juni | Dezember | Dezember / Bedarf |
|---|---|---|---|---|
| offen | 100 / 100 % | 45 Wh/Tag | 8,1 Wh/Tag | 22 |
| Laubwald, Rand oder Lücke | 30 / 60 % | 14 | 4,9 | 13 |
| Laubwald geschlossen | 5 / 40 % | 2,2 | 3,2 | 9 |
| Nadelwald geschlossen | 8 / 6 % | 3,6 | 0,49 | 1,4 |
| Fichte/Douglasie dicht | 3 / 3 % | 1,3 | 0,24 | 0,7 |

- **Laubwald ist energetisch unkritisch:** Im Sommer reicht wenig Licht, weil der Tag lang ist; im Winter sind die
  Bäume kahl.
- **Dichter Nadelwald reicht im Winter nicht.** In den schlechtesten Wochen liefert das Modul nur etwa ein Viertel des
  Dezember-Mittels. Abhilfen: Sparbetrieb (6 mW), größerer Akku, abgesetztes Modul in einer Lücke (Kabel 5–20 m),
  oder Standort am Rand.
- Pollen, Harz, Honigtau und Nadeln verschmutzen das Modul stärker als im Freiland; Regen wäscht unter Bäumen
  weniger ab.
- Im Sommer ist es im Schatten kühler: gut für den Akku. Im Winter friert die Wanne wie im Freien.

## 3. Funk

Zusatzdämpfung durch Bewuchs nach dem Weissberger-Modell (Weg durch Laub):

| Weg durch Laub | 868 MHz (LoRa) | 2,4 GHz | 5,8 GHz |
|---|---|---|---|
| 30 m | 9 dB | 13 dB | 16 dB |
| 100 m | 19 dB | 26 dB | 33 dB |
| 200 m | 29 dB | 39 dB | 49 dB |

- **LoRa:** Mit dem Gateway auf einem Mast über dem Kronendach geht der Weg nur in Knotennähe durch Laub (etwa
  10 dB); das ist mit SF10–12 auszugleichen. Mit einem Gateway am Boden oder hinter Hunderten Metern Wald schrumpft
  die Reichweite von Kilometern auf wenige Hundert Meter. Die Antenne sitzt nur 0,5 m über dem Boden.
- **Funkpeilung im Knoten** (2,4/5,8 GHz) wird durch Dämpfung und Streuung kaum brauchbar. Die Peilstationen auf
  Masten über dem Wald funktionieren weiter.
- **Remote ID** (Bluetooth/WLAN, 2,4 GHz) reicht im Wald deutlich weniger weit.
- **GNSS** (Option) arbeitet unter Bäumen, aber mit mehr Mehrwegfehlern (einige bis über 10 m); für Diebstahl- und
  Versetzungserkennung reicht das.

## 4. Mechanik und Wartung

- **Fallende Äste:** Gitter und Rohrrahmen schützen gegen kleine Äste. Gegen starke Äste oder umstürzende Bäume hilft
  nur die Standortwahl (kein Totholz über dem Knoten).
- **Laub und Nadeln:** gleiten von der 45°-Platte meist ab; das Gitter mit Längsstäben (Empfehlung in
  `RAHMENKNOTEN.md`) hält weniger fest. Die Rohrkapseln öffnen seitlich nach unten und sind weniger gefährdet.
- **Schnee von Bäumen:** fällt als nasse Klumpen; verdeckte Kapseln erkennt der Knoten selbst (`ROBUSTHEIT.md`).
- **Tiere:** Wildschweine wühlen, Rehböcke fegen an Stangen, Mäuse und Eichhörnchen nagen. Kabel laufen im Rohr
  (gut); Erdanker und Fußkappen sollten das Umwerfen verhindern. Insekten und Spinnen an den Sinterstopfen: am Muster
  beobachten.
- **Feuchte:** Moos und Algen auf Stopfen und Modul, Kondensat; Wanne ist dicht mit Druckausgleich.
- **Recht:** Aufstellen im Wald braucht die Zustimmung des Waldbesitzers; Landeswaldgesetze, Natur- und
  Brandschutz prüfen (Lithium-Akku, Elektronik).

## Quellen und Annahmen

- ISO 9613-2:1996, Anhang A (Dämpfung durch Bewuchs).
- Weissberger, M. A. (1982): An initial critical summary of models for predicting the attenuation of radio waves by
  trees. ESD-TR-81-101 (Modell für 14–400 m Bewuchs, 0,23–95 GHz).
- Lichtanteile unter dem Kronendach: typische Werte aus der Waldökologie, grob; am Standort messen.
- Spektralform und Pegel des Blattrauschens: Annahme.
