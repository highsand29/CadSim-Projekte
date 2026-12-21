# Fertigung Funktionsmuster Rahmen-Knoten (Stand 21.12.2026)

- `BESTELLLISTE.md` / `bestellliste.csv`: Kauf- und Metallbauteile für das Funktionsmuster (Stufe 1 in `../BAUEN.md`),
  erzeugt mit `python ../cad/bestellliste_rahmen.py`.
- `teile_fertigung.csv`: alle selbst gefertigten bzw. bestellten Fertigungsteile (Druck, Metallbau, Zuschnitt) mit
  Stückzahl, Werkstoff und Datei.
- `stl/`, `step/`: 19 Druckteile (30 Stück) in Druckorientierung (mm).
- `rahmen_laschen.dxf`, `firstkappe.dxf`, `platte.dxf`: Laser- bzw. Plattenzuschnitt.
- `massblaetter.pdf`: Blatt 1 Biegezeichnung Rahmen mit allen Bohrungen, Blatt 2 Lasche, Firstkappe, Achse, Spreizseil,
  Blatt 3 Bohrbild der Platte, danach je Druckteil ein Blatt. Entwurf für das Muster, keine Fertigungszeichnungen mit
  Toleranzen.
- Erzeugt mit `python ../cad/fertigung_rahmen.py` aus `../cad/rahmenknoten.py` (Standard, 3 Zellen).
  Kollisionsprüfung der neuen Befestigungsteile im Zusammenbau: keine Überschneidungen.
- Für das Muster neu gegenüber dem CAD-Modell: Plattenclips (Schnappring um den Schenkel, M4 durch die Platte) statt
  der Klemmstücke, Distanzböcke und Seilschellen mit Kabelbinder-Schlitz bzw. Bolzen für die Seilöse, Fußkappen mit
  Zapfen, Antennensattel zum Aufclipsen auf die Achse, Kabelbohrungen.
- `klappknoten/`: Fertigungsdaten des früheren Klapp-Knotens (nicht mehr aktuell), erzeugt mit `../cad/fertigung.py`.
