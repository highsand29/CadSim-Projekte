# Akustischer Drohnendetektor

Konzept, Simulationen und CAD-Modell für einen netzautarken akustischen Drohnendetektor mit
MEMS-Mikrofonarray und Richtungsbestimmung (Laufzeitdifferenzen, SRP-PHAT), ausgelegt als günstiger Knoten für
ein flächendeckendes, redundantes Sensornetz. Stand 16.12.2026.

## Dokumente (in dieser Reihenfolge entstanden)

| Datei | Inhalt |
|---|---|
| `KONZEPT.md` | Grundkonzept: Mikrofonarray, Mikrocontroller, Schlafmodus mit akustischem Wecker, Reichweiten, Empa-Messdaten |
| `PRODUKT.md` | Produktkonzept: Marktsegmente, Anforderungen, Hardware-Entwurf, Stückliste der ersten Version |
| `OPTIMIERUNG.md` | Trichter und Parabolspiegel, Aperturgröße, Eigenfrequenzen des Sensorkopfs (FEM), Elektronik für mehr Kanäle |
| `ENERGIEBILANZ.md` | Solar und Akku mit stündlichen PVGIS-Daten (Hamburg, München), Frost-Ladesperre |
| `GEHAEUSE.md` | Pyramide, Kuppel, Satteldach: Schnee, Solar, 3D-Mikrofonanordnung, Beugung am Gehäuse, Eigenfrequenzen |
| `ROBUSTHEIT.md` | Verdeckte Mikrofone (Schnee, Laub, Eis), Selbsterkennung, wartungsarme Gestaltung |
| `KOSTEN.md` | Kostentreiber, Stückliste für ≤ 200 € Verkaufspreis, Klapp-Knoten, Netzkosten pro km² |
| `KLAPPKNOTEN.md` | **Aktueller Entwurf:** Mikrofonplätze und -anzahl, Bodenreflexion, CAD-Modell |
| `RAHMENKNOTEN.md` | **Neue Bauform (Vorschlag 20.12.2026):** zwei baugleiche Rohrrahmen, Mikrofone im Rahmen, Schutzgitter; Vergleich mit dem Klapp-Knoten; Schlagregen, Thermik, Windlast (Abschnitt 5) |
| `viewer/rahmenknoten_3d.html` | Interaktiver 3D-Viewer des Rahmen-Knotens (offline, Browser/Handy), aufgestellt und zugeklappt |
| `GNSS.md` | GNSS-Option: Kosten, Leistung, Nutzen (`sim/gnss.py`) |
| `WALD.md` | Knoten im Wald: Akustik, Energie, Funk, Mechanik (`sim/wald.py`) |
| `PUFFER.md` | Volles 32-Wp-Modul, 26650-Akku, Varianten Standard und Wald, Thermik mit großer Wanne, Standardmodule (`sim/puffer.py`, `fem/thermik/rechnen_gross.sh`) |
| `bericht/Designbericht_Rahmenknoten.pdf` | Designbericht Rahmen-Knoten (Stand 20.12.2026), Quelle `bericht/bericht.html` |
| `KAPSELN.md` | Mikrofonkapseln: Konzepte A–C (Lochkappe, Schaum, Sinterkuppel) und **D, die Rohrkapsel im Rahmen (aktuell)**, mit CAD, Schnitten, Akustikmodell und Bewertung |
| `MIKROFON.md` | Mikrofonwahl: MEMS statt Elektret, Infineon IM72D128VV01 (Zweitquelle TDK T5838), Reichweite gegen Eigenrauschen |
| `THERMIK.md` | Thermik der Elektronikwanne (FEM): Sommer/Winter, Nordschild, Dämmung, Hinterlüftung, Akkuheizung |
| `FIRMWARE.md` | **Firmware-Konzept:** Aufbau (C-Kern für PC und Knoten), dreistufige Erkennung, Selbsttest, Datensammlung, Tests, Fahrplan, offene Entscheidungen |
| `MESSAUFBAU.md` | **Messaufbau Stufe 0:** 6 I2S-Mikrofone, Raspberry Pi Pico und Pi 4; Schaltplan, Firmware, Auswertung, Einkaufsliste, Messprogramm |
| `ELEKTRONIK.md` | **Elektronikkonzept V3 (Rahmen-Knoten, 32 Wp, 26650, GNSS-Option):** Platinen, Energie, Mikrofone, PSoC Edge E83, Funkkopf (2,4/5,8 GHz), Steckverbinder, Lagenaufbau, Firmware-Zustände, Energiebudget, Peilung und Ortung, LoRaWAN-Protokoll, Server, Funk-Peilstation, Stücklisten, Fertigungsprüfung, Zulassung |
| `BAUEN.md` | Mikrofonabstand und Kabellänge; was bis zum Funktionsmuster, Prototyp und Verkauf noch fehlt |
| `fertigung/` | Funktionsmuster Rahmen-Knoten: Bestellliste, Druckteile (STL/STEP), Zuschnitt (DXF), Maßblätter (`cad/fertigung_rahmen.py`); Klapp-Knoten in `fertigung/klappknoten/` |
| `dossier/` | Investorendossier `dossier_investor_DE.pdf`, erzeugt aus `dossier_investor_DE.html` mit `bauen_pdf.py`; Bilder: `render_dossier.py`, `abbildungen.py` |
| `dossier/kunden/` | Dossier für Zivilschutzbehörden `dossier_civil_protection_EN.pdf` und `_UK.pdf` (Ukrainisch), erzeugt mit `diagramme.py en\|uk` und `bauen.py` |
| `OPTIK.md` | Feinortung per Kamera, Wärmebild, Lidar: Reichweiten, Energie, Präzisionsstation mit akustischer Einweisung, Alarmkamera im Knoten |
| `FUNKPEILUNG.md` | Funkpeilung 2,4/5,8 GHz: Reichweite, Funkkopf im Knoten (6+1 Sektoren), Peilstation am Gateway-Mast, Pilotenortung, Recht (§ 5 TDDDG) |

Schlagregen auf die Wanne und Regenblende Nord: `KLAPPKNOTEN.md`, Abschnitt 3 (`sim/schlagregen.py`).
Elektronik-Rechnungen: `sim/doa_pipeline.py` (Peilung SRP-PHAT), `sim/fusion.py` (Triangulation, LoRa-Funkzeit), `sim/blockschaltbild.py`.
Funkpeilung: `sim/funkpeilung.py`; Optik: `sim/optik.py`.

## Ordner

- `sim/` – Python-Simulationen (numpy, scipy, matplotlib). Aufruf aus `sim/`, z. B. `python mikrofone_klapp.py 60`.
  Ergebnisse landen in `ergebnisse/`. Kernmodule: `akustik.py` (Ausbreitung, Hintergrund, Empa-Quellmodelle),
  `doa.py` / `gehaeuse_doa.py` (Monte-Carlo-Peilung), `geometrien_aufloesung.py` (Cramér-Rao-Schranke).
- `ergebnisse/` – Tabellen und Diagramme der Simulationen.
- `elektronik/` – Schaltpläne (KiCad 9) der Hauptplatine, des Funkkopfs und der Kapselplatine, erzeugt aus
  Python-Netzlisten (`python hauptplatine.py`, `python funkkopf_schaltplan.py`; braucht `kicad-cli` ≥ 8).
  PDF, ERC-Bericht, Netzliste und Stückliste liegen im jeweiligen Unterordner.
  Fassung mit gezeichneten Leitungen: `python hauptplatine_linien.py`, `python funkkopf_linien.py`
  (Ordner `*_linien/`, mit automatischem Netzlistenvergleich). `elektronik/spice/`: ngspice-Modelle der
  PDM-Leitungen (`pdm.py`) und des Piezo-Treibers (`piezo.py`). KiCad 9 und ngspice sind nicht
  vorinstalliert und müssen je Sitzung nachinstalliert werden (KiCad 9 aus dem PPA kicad-9.0-releases).
- `daten/pvgis/` – stündliche Einstrahlung und Temperatur 2015–2020 von PVGIS (EU JRC), gzip-komprimiert.
- `fem/` – Schalenmodelle des Sensorkopfs (Scheibe V1–V4, Pyramide p35/p50) und das Thermik-Modell der
  Elektronikwanne (`fem/thermik/`, Startbefehle in `rechnen.sh`) für die FEM-Toolchain
  (CalculiX/Gmsh) aus dem Repository `highsand29/Simulations` (`sim-toolchain/`). Rechnen dort mit
  `python run_case.py <yaml> --set mesh.h_shell=3 --tag <name>`. Der Platzhalter-Werkstoff `SolarlaminatErsatz` liegt
  in `fem/materials/` und muss in `sim-toolchain/materials/` vorhanden sein.
- `cad/` – CadQuery-Modell des Klapp-Knotens: `klappknoten.py` erzeugt `klappknoten.step` (aufgeklappt) und mit
  `--zu` `klappknoten_zu.step` (Transportzustand); `render.py` erzeugt `klappknoten.png`; Teilelisten in `*_teile.txt`.
  `kapseln.py` erzeugt die Kapselkonzepte `kapsel_A/B/C/D.step` und `kapseln_kennwerte.json` (für
  `sim/kapsel_akustik.py`), `kapseln_render.py` die Bilder `kapseln_3d.png` und `kapseln_schnitt.png`,
  `rohrkapsel_render.py` das Bild `rohrkapsel.png` (Konzept D), `funkkopf.py` den Funkkopf (`funkkopf.step`),
  `funkkopf_ansichten.py` dessen Bilder (`funkkopf_ansichten.png`), `ansichten.py` 3D-Ansichten aus 12 Blickwinkeln
  (`ansichten.png`, Einzelbilder in `ansichten/`, pyvista). Optionen von `klappknoten.py`: `--zu`,
  `--ohne-schild`, `--grosses-schild`.

## Voraussetzungen

Python ≥ 3.11 mit numpy, scipy, matplotlib; für `cad/` zusätzlich cadquery. Für `fem/` die Toolchain aus
`highsand29/Simulations`.

## Hinweise

- Viele Eingangsgrößen sind Annahmen oder aus Diagrammen abgelesen (Drohnenspektren ±3 dB, Hintergrundpegel,
  Stromaufnahmen, Preise). Die Dokumente nennen jeweils Quelle und Grenzen. Vor Entscheidungen durch Messungen am
  Funktionsmuster ersetzen.
- Werkstoffwerte in `fem/` sind Platzhalter, nicht für Kundenberichte.
- Ursprünglich entstanden in `highsand29/Simulations`, Ordner `konzepte/drohnendetektor/` (dort seit 20.12.2026 entfernt; dieser Ordner ist die einzige Fassung)
  (Branch `claude/intelligent-edison-bx9ui4`).
