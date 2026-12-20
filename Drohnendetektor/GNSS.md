# GNSS (GPS) im Rahmen-Knoten – Kosten, Leistung, Nutzen

Stand 2026-12-20. Rechnung: `sim/gnss.py` → `ergebnisse/gnss.md`. Bisher war GNSS bewusst weggelassen
(`KOSTEN.md`: Position vom Smartphone bei der Einrichtung, Uhrzeit über LoRa auf Millisekunden).

## Kurzfassung

- **Geld:** etwa **+5–12 € Material** je Knoten (Empfänger, Patchantenne, Kleinteile). Bei der Kalkulation aus
  `KOSTEN.md` (Herstellkosten 70–85 € bei 200 € Verkaufspreis) entspricht das bei gleicher Marge etwa
  +12–30 € Verkaufspreis, oder es geht von der Marge ab.
- **Leistung:** im Dauerbetrieb 25 mW, also mehr als der ganze Knoten (10–15 mW). Getaktet betrieben nur
  **0,1–0,7 mW (+1–7 %)**. Das reicht für Position, Diebstahlerkennung und Zeitabgleich.
- **Empfehlung:** Footprint und Antennenplatz auf der Hauptplatine vorsehen (Bestückungsoption). Getakteter
  Betrieb (Betriebsart B/C unten). Ob GNSS in die Grundversion kommt, hängt davon ab, wie wichtig den ersten
  Kunden Diebstahlerkennung und GNSS-Störungserkennung sind.

## Kosten (Material, Schätzung für 1000er-Stückzahlen; Angebote einholen)

| Teil | Variante | Preis |
|---|---|---|
| Empfänger | einfach (z. B. Quectel L76K, AT6558R-Chip) | ca. 3–5 € |
| | u-blox MAX-M10S (LNA und SAW-Filter eingebaut, Stör- und Spoofing-Erkennung, gut dokumentierter Stromsparbetrieb) | ca. 6–10 € |
| Antenne | Keramik-Patch 18 × 18 oder 25 × 25 mm mit Kabel | ca. 1–2 € |
| Kleinteile | Lastschalter, Backup-Versorgung aus dem Akku, ESD-Schutz, Stecker | ca. 0,5–1 € |
| **Summe** | | **ca. 5–12 €** |

Mechanik: Die Patchantenne sitzt unter einem Kunststoffdeckel auf dem freien unteren Streifen der Platte
(unter dem Modul, unter dem Gitter), Kabel durch die Platte in die Wanne. Durch die 45°-Neigung nach Süden sieht sie
nur etwa den halben Himmel; das verlängert die Zeit bis zur ersten Position und verschlechtert die Genauigkeit
etwas (wenige Meter), für die Zwecke unten reicht es. Am Muster prüfen. Alternative: in der Firstkappe neben der
LoRa-Antenne (freie Sicht, aber Steckverbindung, weil die Kappe zum Transport abgenommen wird).

## Leistung

Annahmen: Dauerortung 25 mW (u-blox MAX-M10S, Datenblattangabe), Backup 50 µW (hält Bahndaten und Uhr, dann
Heißstart in 1–2 s), Knoten in Wache 10–15 mW, Akku 14 Wh nutzbar.

| Betriebsart | GNSS im Mittel | Mehrverbrauch | Autonomie ohne Sonne |
|---|---|---|---|
| A Position bei Einrichtung + 1 Positionsprüfung je Tag | 0,06 mW | +0–1 % | 39–58 Tage (unverändert) |
| B wie A + Zeitabgleich alle 15 min | 0,2 mW | +1–2 % | 38–57 Tage |
| C wie B + Dauerbetrieb bei Verdacht/Ereignis (0,5 h/Tag angenommen) | 0,7 mW | +5–7 % | 37–54 Tage |
| D Dauerbetrieb | 25 mW | +170–250 % | 15–17 Tage |

Energetisch ginge sogar D: Der Knoten ist auf 23 mW ausgelegt, das 10-Wp-Modul liefert ein Vielfaches
(`ENERGIEBILANZ.md`: 35 mW brauchen in Hamburg etwa 2–3 Wp). Die Reserve für dunkle Wochen schrumpft aber auf etwa ein
Drittel. B oder C ist der sinnvolle Betrieb. Ein Empfänger ohne guten Stromsparbetrieb (manche
Billigmodule brauchen 35–120 mW) sollte nur mit Lastschalter und Backup-Versorgung betrieben werden.

## Nutzen

| Nutzen | ohne GNSS | mit GNSS |
|---|---|---|
| Position des Knotens | Smartphone bei der Einrichtung (App, BLE), Fehler 3–10 m möglich; Bedienfehler (falscher Knoten) | selbst, gemittelt 1–3 m; keine App nötig |
| Knoten versetzt, umgefallen oder gestohlen | Beschleunigungssensor merkt Bewegung, Ort danach unbekannt | Positionsprüfung täglich oder bei Bewegung; gestohlener Knoten meldet seinen Ort, solange er LoRa-Empfang hat |
| Uhrzeit | über LoRa, ca. 1 ms, braucht Downlink | 1 µs mit PPS; unabhängig vom Gateway |
| Zeitstempel als Beweis | Serverzeit | eigene, nachvollziehbare Zeit |
| GNSS-Störsender und Spoofing erkennen | nein | ja (Empfänger mit Störerkennung, z. B. M10): ein Netz, das GPS-Störer in der Fläche meldet, ist für Flughäfen und KRITIS ein eigener Mehrwert |
| Nordrichtung | Magnetometer 2–3°, Einmessflug | **kein Gewinn**: ein einzelner Empfänger liefert keine Richtung |
| Laufzeitmessung zwischen Knoten | nicht möglich | Zeitbasis wäre da, aber der Schall einer Drohne ist an 300 m entfernten Knoten kaum kohärent; Gewinn für die Ortung gering |

Die Peilgenauigkeit und die Ortung am Server (`ELEKTRONIK.md`, Abschnitt 11) verbessern sich durch GNSS kaum: Dort
zählen die Nordrichtung (0,5–3°) und die Peilung, nicht 3 m Positionsfehler des Knotens oder 1 ms Zeitfehler.
Der eigentliche Wert liegt im Betrieb eines großen, unbewachten Netzes (Einrichtung ohne Fehlerquelle,
Diebstahl, Versetzen) und in der Störsender-Erkennung.

**Wichtig:** Der Knoten darf von GNSS nicht abhängen. Gerade bei Drohnenabwehr in der Nähe werden GNSS-Störer
eingesetzt; Position und Uhrzeit müssen dann aus dem gespeicherten Wert bzw. über LoRa weiterlaufen.

## Quellen

- u-blox MAX-M10S Datenblatt (25 mW Dauerortung): https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf
- u-blox MAX-M10 Produktübersicht: https://content.u-blox.com/sites/default/files/MAX-M10_ProductSummary_UBX-20017987.pdf
- Quectel LC76G Spezifikation (Stromaufnahme je Variante): https://quectel.com/content/uploads/2024/03/Quectel_LC76G_Series_GNSS_Specification_V1.1-1-1.pdf
- Preise sind Schätzungen, nicht durch Angebote belegt.
