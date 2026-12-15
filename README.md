# CadSim-Projekte

Entwicklungsprojekte (Konstruktionen, Schaltungen) von Alex. Die Werkzeuge liegen im Repository
[Simulations](https://github.com/highsand29/simulations): `cad-toolchain/` (Konstruktion), `circuit-toolchain/`
(Schaltungen), `sim-toolchain/` (FEM). Beide Repositories nebeneinander auschecken:

```
<arbeitsordner>/
  simulations/        Werkzeuge (bash simulations/cad-toolchain/infra/setup.sh)
  cadsim-projekte/    dieses Repository
```

## Aufbau

```
mechanik/<projekt>/
  anforderungen.md    Aufgabe, Anforderungen, Annahmen, offene Punkte, Änderungshistorie
  config.yaml         Parameter, Werkstoff, Anforderungen (Prüfkriterien), Ausgaben
  teil.py             eigenes Skript (falls kein Bibliotheksbaustein passt)
  ergebnis/           freigegebene Stände: STEP, STL, Zeichnungen (PDF), viewer.html, results.json
  runs/               Arbeitsläufe (nicht in Git)
schaltungen/<projekt>/
  anforderungen.md, schaltung.cir, config.yaml, models/, ergebnis/
```

## Benutzung

```bash
source ../simulations/.venv/bin/activate
python ../simulations/cad-toolchain/run_cad.py mechanik/<projekt>/config.yaml --tag r1             # rechnen + prüfen
python ../simulations/cad-toolchain/run_cad.py mechanik/<projekt>/config.yaml --set params.H=50 --tag h50
python ../simulations/cad-toolchain/run_cad.py mechanik/<projekt>/config.yaml --ergebnis           # Stand einchecken
python ../simulations/cad-toolchain/bericht.py mechanik/<projekt>/config.yaml                   # Konstruktionsbericht (PDF)
python ../simulations/circuit-toolchain/run_circuit.py schaltungen/<projekt>/config.yaml
python ../simulations/circuit-toolchain/bericht.py schaltungen/<projekt>/config.yaml              # Schaltungsbericht (PDF)
```

`viewer.html` im Browser öffnen (offline, auch auf dem Tablet): drehen, Teile ein/aus, Explosion, Schnitt, messen.
