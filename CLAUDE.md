# CadSim-Projekte

- Projekte von Alex: Konstruktionen (`mechanik/`) und Schaltungen (`schaltungen/`). Kommunikation auf Deutsch.
- Werkzeuge liegen im Repository Simulations (`../simulations`, Regeln dort in `cad-toolchain/CLAUDE.md`,
  `circuit-toolchain/CLAUDE.md`). Werkzeuge nie hier kopieren oder ändern; fehlt etwas, in Simulations ergänzen.
- Skills: `cad-konstruktion` für Mechanik, `schaltung-auftrag` für Schaltungen, `fem-auftrag` für FEM-Nachweise.
- Je Projekt `anforderungen.md` aktuell halten (Aufgabe, Anforderungen, Annahmen, offene Punkte, Revisionen).
- `config.yaml` mit `revision` und `projekt`; jede inhaltliche Änderung erhöht die Revision.
- In Git: Konfigurationen, Skripte, `anforderungen.md` und `ergebnis/` freigegebener Stände (`--ergebnis`).
  Nicht in Git: `runs/`. Kundendaten unter Geheimhaltung (fremde STEP, Zeichnungen, Herstellermodelle unter
  NDA) gehören nicht in dieses Repository.
- Ein Stand gilt nur mit `"valid": true`; fehlgeschlagene Prüfungen melden, Anforderungen nicht stillschweigend lockern.
