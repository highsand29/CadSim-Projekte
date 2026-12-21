# Fertigung Funktionsmuster

- `BESTELLLISTE.md` / `bestellliste.csv`: Kaufteile für das Funktionsmuster (Stufe 1 in `../BAUEN.md`).
- `teile_fertigung.csv`: alle selbst gefertigten Teile (Druck, Zuschnitt) mit Stückzahl, Werkstoff, Datei.
- `stl/`, `step/`: Druckteile in Druckorientierung (mm). `platte.dxf`, `nordschild.dxf`: Zuschnitt.
- `massblaetter.pdf`: Zuschnitt Rohre und Achse, Bohrbild der Platte, Ansichten je Druckteil.
  Entwurf für das Muster, keine Fertigungszeichnungen mit Toleranzen.
- **Nicht mehr aktuell (Klapp-Knoten).** Erzeugt mit `python ../../cad/fertigung.py` aus `../../cad/klappknoten.py`. Für das Muster ersetzen Druckteile die in
  der Serie angeformten bzw. geschweißten Stellen: Scharnierlager (3), Bügelkopf (2), Fußecke (2).
  Kollisionsprüfung im Zusammenbau (Achse, Platte, Rohre, alle Druckteile): keine Überschneidungen.
