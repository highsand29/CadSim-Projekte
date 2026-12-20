# Feinortung per Kamera oder Lidar: Überlegungen

Stand 20.12.2026. Überschlagsrechnung `sim/optik.py` → `ergebnisse/optik.md`. Faustregeln
(Annahmen): Eine bewegte Drohne vor Himmel ist ab etwa 3 Pixeln zu entdecken, für Typ und Beweisfoto
braucht es etwa 15 Pixel über die Spannweite. Dunst, Fokus und Bewegungsunschärfe sind nicht gerechnet.

## Kurzfazit

1. **Kamera und Lidar gehören nicht in jeden Knoten.** Eine Kamera, die eine Drohne in 300 m Entfernung
   erkennt, braucht ein Teleobjektiv und eine Schwenk-Neige-Einheit, also 300–1500 € und etwa 15 W.
   Ein Lidar mit 9 W braucht schon bei zehn kurzen Ereignissen am Tag das Achtfache des Energiebudgets eines Knotens.
2. **Sinnvoll ist eine zweite Ebene:** wenige **Präzisionsstationen** an Schutzobjekten (Gefängnis,
   Kraftwerk, Flugplatz) mit Netzstrom. Das akustische Netz meldet Spur und Position auf 5–10 m genau
   und richtet die Kamera der Station darauf aus. Die Station misst dann auf etwa 1 m genau, liefert
   ein Beweisfoto und erkennt den Typ, tagsüber bis etwa 1 km.
3. **Günstige Option im Knoten:** eine kleine Kamera ohne Mechanik, die nur bei Alarm einschaltet.
   Sie ersetzt keine Ortung, bestätigt aber im Nahbereich (bis etwa 100–150 m, tagsüber) und liefert Fotos.
   Kosten etwa 10–15 €, etwa 9 % mehr Energie.
4. **Lidar** lohnt sich nur zusammen mit der Kamera als Entfernungsmesser auf der Präzisionsstation.
   Allein als Suchsensor reicht es zu wenig weit.

## 1. Was Kameras leisten

| Kamera | mrad/Pixel | Entdecken (3 px), Mavic 0,35 m | Erkennen (15 px), Mavic | Erkennen, Mini 0,25 m | Leistung | Preis |
|---|---|---|---|---|---|---|
| Knoten: OV5640 5 MP, 120° | 0,81 | 144 m | 29 m | 21 m | 0,6 W | 8–15 € |
| Knoten: Fischauge 180° nach oben | 1,62 | 72 m | 14 m | 10 m | 0,6 W | 10–15 € |
| Knoten: 12 MP, 120° (braucht Linux-Prozessor) | 0,45 | 257 m | 51 m | 37 m | 2,5 W | 40–70 € |
| Wärmebild 160 × 120, 57° | 6,2 | 19 m | 4 m | 3 m | 0,16 W | 150–250 € |
| Wärmebild 640 × 512, 18° | 0,48 | 244 m | 49 m | 35 m | 1,5 W | 1500–4000 € |
| Schwenk-Neige-Kamera, Weitwinkel 60° | 0,41 | 285 m | 57 m | 41 m | 15 W | 300–1500 € |
| Schwenk-Neige-Kamera, Tele 2,5° (25×) | 0,02 | rechnerisch 6,8 km, praktisch 1–2 km | 1,4 km | 1,0 km | 15 W | 300–1500 € |

- **Eine feste Kamera im Knoten sieht zu wenig weit.** Bei 120° Sichtfeld ist eine Drohne in 300 m
  nur 1–2 Pixel groß. Weit sieht nur ein schmales Sichtfeld, und das muss man ausrichten.
- **Eine Kamera misst nur Winkel, keine Entfernung.** Die Winkel sind aber 100-mal genauer als die
  akustische Peilung (0,02 mrad je Pixel, in 1 km etwa 2 cm). Die Entfernung kommt aus dem
  akustischen Netz (±5–10 m), aus einer zweiten Kamera oder aus einem Laser-Entfernungsmesser.
- **Nachts** sieht eine normale Kamera die Drohne nur, wenn deren Lichter an sind. In der EU müssen
  Drohnen der Klassen C1–C3 nachts ein grünes Blinklicht einschalten; wer sich nicht an Regeln hält,
  tut das eher nicht. Eine Wärmebildkamera sieht warme Motoren und Akkus vor kaltem Himmel, ist aber
  mit genug Auflösung für 300 m teuer (1500–4000 €).
- **Vor Himmel** ist die Bildauswertung einfach, vor Bäumen und Gebäuden schwer. Hier hilft die
  akustische Elevation: Die Kamera weiß, wo sie suchen muss.

## 2. Lidar

- Lidars vom Typ Livox Avia (laut Hersteller etwa 190 m bei 10 % Reflexion, etwa 9 W, 1000–1500 €;
  Werte nicht neu geprüft) erreichen eine kleine, dunkle Drohne nur bis etwa 100–200 m, weil die
  Drohne den Laserfleck nur teilweise füllt. Das ist weniger als die akustische Reichweite eines Knotens.
- Vorteil: Am Himmel gibt es keinen Hintergrund. Jedes Echo ist ein Objekt (auch Vögel), und es kommt
  mit Entfernung auf wenige Zentimeter.
- **Sinnvoller ist ein Laser-Entfernungsmesser mit einem Strahl** auf der Schwenk-Neige-Kamera
  (Module ab etwa 100–300 €, augensicher Klasse 1). Die Kamera hält die Drohne im Bild, der Laser
  misst die Entfernung. Wie weit das bei einer 0,3-m-Drohne reicht (Schätzung 200–600 m), hängt vom
  Modul ab und muss gemessen werden.
- Regen, Nebel und Schnee verkürzen die Reichweite von Lidar und Kamera stark. Die Akustik leidet vor
  allem unter Wind. Beide ergänzen sich also.

## 3. Energie

| Betrieb | Wh/Tag | Anteil am Knotenbudget (23 mW = 0,55 Wh/Tag) |
|---|---|---|
| Kleine Knotenkamera, 0,6 W, 30 s je Ereignis, 10 Ereignisse | 0,05 | 9 % |
| Lidar 9 W, 3 min je Ereignis, 10 Ereignisse | 4,5 | 815 % |
| Schwenk-Neige-Kamera 15 W, dauernd (mit Heizung) | 360 | 650-fach |

Eine Präzisionsstation braucht deshalb Netzstrom oder eine eigene große Solaranlage (im deutschen
Winter mehrere hundert Wp). Damit sie nicht dauernd läuft, kann das akustische Netz sie wecken. Eine
übliche Netzwerkkamera startet aber erst nach 1–2 min. Das reicht, wenn um das Schutzobjekt Knoten
1–2 km weit hinaus stehen: Eine Drohne mit 15 m/s braucht für 1,5 km etwa 100 s.

## 4. Präzisionsstation mit akustischer Einweisung

Ablauf:
1. Das Netz meldet eine Spur. Die Station rechnet die Position zum Zeitpunkt der Ausrichtung voraus.
2. **Ausrichten:** Die Spur ist im Median auf 6 m, zu 90 % auf 11 m genau (`ELEKTRONIK.md`, 6.3).
   Aus 500 m Entfernung sind 11 m etwa 1,3°; aus 1 km 0,6°. Das passt in das Tele-Sichtfeld von 2,5°.
   Näher als etwa 300 m zoomt die Kamera auf.
3. **Optisch verfolgen:** Bildauswertung (Bewegung vor Himmel, Klassifikator), Nachführen des Kopfes.
4. **Entfernung** per Laser oder aus dem akustischen Netz. Mit Laser liegt der Fehler bei etwa 1 m;
   aus der Akustik bleibt nur in Blickrichtung ein Fehler von 5–10 m, quer dazu sind es Zentimeter.
5. **Ergebnis an den Server:** genaue Position, Foto/Video als Beweis, Typ. Der Server übernimmt
   die optische Spur und stellt damit auch die Nordfehler der Knoten nach.

Zwei Stationen mit 300 m Abstand können ohne Laser triangulieren. Ihre Winkel sind so genau, dass
der Fehler in 500 m Entfernung unter 10 cm liegt.

Kosten einer Station grob: Schwenk-Neige-Kamera 300–1500 €, Laser-Entfernungsmesser 100–300 €,
Rechner mit Bildauswertung (z. B. Jetson-Klasse) 300–600 €, Mast, Gehäuse, Netzteil, LoRa-Gateway
(passt in dieselbe Station) 500–1500 €. Zusammen etwa 1,5–4 k€, mit Wärmebild 3–8 k€.

## 5. Kleine Kamera im Knoten (Option)

- **Hardware:** ESP32-S3 statt ESP32-C3. Der S3 hat eine Kameraschnittstelle und erledigt weiter den
  Remote-ID-Empfang. Dazu ein 5-MP-Sensor (OV5640) mit Weitwinkel, zusammen etwa 8–15 € mehr.
- **Einbau:** hinter einem Fenster unter dem First, Blick nach Süden und oben. Ein Fischauge nach oben
  sieht den ganzen Himmel, aber nur halb so weit. Fenster verschmutzen, beschlagen und schneien zu;
  das widerspricht dem Ziel „wartungsarm“ und muss im Feldtest bewertet werden.
- **Nutzen:** Bestätigung bei Überflug in der Nähe, Fotos für Beweis und Training des akustischen
  Klassifikators. Keine Feinortung über 150 m.
- **Datenschutz:** Kameras im Außenbereich fallen unter die DSGVO. Eine Kamera, die nur nach oben in
  den Himmel blickt und nur bei Alarm auslöst, ist viel leichter zu rechtfertigen als eine
  Rundumkamera. Bei Präzisionsstationen braucht es Ausblendung von Grundstücken und Wegen und klare
  Speicherfristen. Das ist rechtlich zu prüfen.
- **Funk:** Fotos gehen nicht über LoRa (wenige hundert Byte pro Meldung). Sie bleiben im Flash und
  werden bei Wartung, über eine Station mit WLAN/LTE oder gar nicht übertragen. Über LoRa geht nur „Foto vorhanden, Objekt bestätigt“.

## 6. Andere Sensoren für die zweite Ebene (nur genannt, nicht gerechnet)

- **Funkpeilung** der Steuer- und Videoverbindung (2,4/5,8 GHz) zeigt auch die Richtung zum Piloten.
  Das ist für Polizei und Betreiber oft wertvoller als eine genauere Drohnenposition. Remote ID
  liefert die Pilotenposition nur, wenn die Drohne regelkonform sendet.
- **Radar:** Kleine Drohnenradare finden Drohnen bei jedem Licht und Wetter, kosten aber deutlich
  mehr als eine Kamera. Kfz-Radare (77 GHz) sind billig, reichen auf kleine Drohnen aber nur
  etwa 100–200 m (Schätzung).

## Empfehlung

- **Knoten bleibt akustisch.** Die Option „kleine Alarmkamera“ (ESP32-S3) auf der Platine vorsehen und
  im Feldtest entscheiden.
- **Produktlinie ergänzen:** Präzisionsstation (Kamera mit Schwenk-Neige-Kopf und Zoom, Laser-Entfernungsmesser,
  Rechner, LoRa-Gateway) für Schutzobjekte, eingewiesen vom akustischen Netz.
- Als Nächstes lohnt eine kleine Simulation der Einweisung: Spur aus dem Netz, Ausrichtfehler,
  Fangwahrscheinlichkeit im Tele-Sichtfeld und Latenz bis zum ersten Bild.
