# Beispiel: Sensorgehäuse (Vorlage)

Beispielprojekt, das zeigt, wie ein Konstruktionsprojekt aufgebaut ist. Kein echter Auftrag.

## Aufgabe
Gehäuse für eine Platine 100 × 60 mm (1,6 mm, vier Bohrungen M3 im Raster 92 × 52 mm), Bauteilhöhe
oben max. 15 mm. Ein USB-C-Ausschnitt an der Stirnseite, eine Kabelverschraubung M12 an der Gegenseite.
Gedruckt (FDM), Deckel mit vier Schrauben M3 in Gewindeeinsätzen.

## Anforderungen
| Nr. | Anforderung | Prüfung |
| --- | --- | --- |
| A1 | Wandstärke ≥ 1,6 mm (FDM, 4 Bahnen à 0,4 mm) | `min_wandstaerke_mm: 1.6` |
| A2 | Bauraum max. 120 × 80 × 40 mm | `huelle_max_mm` |
| A3 | Masse ≤ 150 g | `max_masse_kg: 0.15` |
| A4 | Deckel und Unterschale ohne Durchdringung | Prüfung Baugruppe |

## Annahmen
- Werkstoff in der Rechnung PA6-GF30 (Dichte 1360 kg/m³) als Platzhalter für das Druckmaterial.
- Platine liegt auf vier Domen 5 mm über dem Boden (Unterseite frei für Bauteile ≤ 4 mm).

## Offene Punkte
- Druckmaterial (PETG, ASA, PA) und Dichtung (Schutzart).

## Revisionen
| Rev. | Datum | Änderung |
| --- | --- | --- |
| 1 | 2026-12-15 | erster Entwurf aus der Bibliothek `gehaeuse`; Prüfung: Zentrierfalz 1,5 mm verletzt A1 |
| 2 | 2026-12-15 | Zentrierfalz 2,0 mm; Platine und Bauteilhöhe als Einbauteile geprüft (Eckdome 0,24 mm frei zur Platinenecke) |

## Varianten
- `wand25` (Wand 2,5 mm statt 2,0 mm): Schraubdome rücken nach innen und berühren die Platine (Durchdringung 0,08 mm³) - verworfen.
