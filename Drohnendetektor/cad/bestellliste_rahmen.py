"""Bestellliste Funktionsmuster Rahmen-Knoten -> ../fertigung/BESTELLLISTE.md und bestellliste.csv (eine Quelle).
Preise: grobe Nettopreise bzw. Schätzungen, Stand 21.12.2026; vor der Bestellung prüfen."""
import csv
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fertigung")

A = [  # Pos, Anzahl, Teil, Bestellnummer/Ausführung, Bezug, Preis, Bemerkung
    ("A1", "1", "PSoC-Edge-E84-Evaluierungskit", "KITPSE84EVALTOBO1 (Infineon, KIT_PSE84_EVAL)", "DigiKey, Farnell, RS",
     "240–320 €", "E84 ist die größere Schwester des geplanten E83; gleiche Kerne und PDM-Schnittstelle. Debugger auf dem Kit"),
    ("A2", "2", "Flex-Kit Mikrofon IM72D128VV01 (je 5 Flex-Platinen + 1 Adapter)", "KITIM72D128VV01FLEXTOBO1 (Infineon)",
     "Farnell, RS, DigiKey", "ca. 50–80 € je Kit (Schätzung)",
     "6 Mikrofone + Reserve; Flex gefaltet in der Tasche des Rohreinsatzes. Lieferzeit prüfen; Alternative: eigene Kapselplatine"),
    ("A3", "6", "ZIF-Buchse 6-pol., 0,5 mm (für Flex)", "Molex 0527450697", "DigiKey, Mouser", "ca. 1 €",
     "nur falls nicht direkt gelötet"),
    ("A4", "1", "LoRa-Modul SX1262, 868 MHz, 22 dBm", "Ebyte E22-900M22S (LCSC C411293)", "LCSC, Ebyte-Shop", "6–10 €",
     "SPI; Adapterplatine 1,27 → 2,54 mm"),
    ("A5", "1", "LoRa-Antenne 868 MHz, λ/4, SMA-Schottbuchse + Pigtail u.FL–SMA", "Typ nach Verfügbarkeit (Taoglas, Linx)",
     "Distributor", "10–20 €", "Buchse in der Firstkappe (Bohrung D6,5); Kabel durch die Kabelbohrung im Firstrohr"),
    ("A6", "1", "ESP32-C3-Entwicklungsboard", "ESP32-C3-DevKitM-1 (Espressif)", "DigiKey, Mouser", "ca. 10 €",
     "Remote-ID-Empfang (WLAN-Beacon, BLE)"),
    ("A7", "1", "Lage-Sensor LSM303AGR (Beschleunigung + Magnetometer)", "Adafruit 4413 (Nummer prüfen)", "Distributor",
     "10–20 €", "Neigung und Nordrichtung"),
    ("A8", "1", "H-Brücke für den Prüflautsprecher", "DRV8837EVM (TI)", "DigiKey, TI", "20–40 €", "dazu 2 × 22 Ω"),
    ("A9", "1", "Piezo-Schallgeber Prüfton", "Murata 7BB-27-4L0 (27 mm)", "DigiKey, Mouser", "1–2 €",
     "unter der Bohrung im Wannenboden (D6 mit ePTFE-Membran)"),
    ("A10", "1", "Solar-Laderegler mit MPPT (Evaluierungsmodul)", "BQ24650EVM-639 (TI)", "TI, DigiKey", "50–100 €",
     "auf 3,6 V (1S LiFePO4) und ca. 3 A Ladestrom umbauen (Spannungsteiler, Sense-Widerstand)"),
    ("A11", "3 (+3)", "LiFePO4-Zelle 26650, 3,2 V, ca. 3,3 Ah", "IFR26650 3300 mAh, Markenzelle (Typ nach Verfügbarkeit)",
     "nkon.nl u. a.", "3–6 € je Zelle", "Standard 3 Zellen parallel (32 Wh); +3 für den Test der Wald-Variante (63 Wh). Ohne Lötfahnen: Halter mit Federkontakten"),
    ("A12", "1", "Schutzschaltung 1S LiFePO4 (BMS, ≥ 5 A) + Sicherung", "Typ nach Verfügbarkeit", "Distributor", "5–15 €",
     "Unter-/Überspannung, Überstrom; Zellen im gedruckten Akkuhalter"),
    ("A13", "1", "Solarmodul ca. 30 Wp, 12 V, gerahmt, ca. 465 × 400 × 25 mm", "z. B. Enjoy Solar 30 W mono; Alternativen "
     "Seeit 30 W (510 × 455), Phaesun SPR 40 (510 × 415)", "Fachhandel, Online", "35–60 €",
     "Muster-Ersatz für das Laminat 470 × 440 (Serie). Rahmen steht ca. 2 cm über die Rohre; Schutzgitter entfällt im Muster"),
    ("A14", "1", "Heizfolie 3,3–5 V, 1–2 W, ca. 80 × 66 mm + 3 NTC 10 k", "Typ nach Verfügbarkeit", "Distributor",
     "10–15 €", "unter den Zellen auf 5 mm Schaum; für den Wintertest"),
    ("A15", "15 m", "Mikrofonkabel 4 Adern geschirmt, 0,14 mm², paarig", "LAPP UNITRONIC LiYCY (TP) 2 × 2 × 0,14 (Nummer prüfen)",
     "Bürklin, Conrad", "20–35 €", "im Rohr bis zur Kabelbohrung am First; Nordrahmen über eine Schlaufe am Scharnier"),
    ("A16", "1", "Kleinteile: Lochraster, Litze, Schrumpfschlauch, Stiftleisten, 22-/33-Ω-Widerstände, 1 µF/100 nF", "–",
     "–", "20–30 €", ""),
    ("A17", "1", "GNSS-Option: u-blox MAX-M10S Breakout + Patchantenne 25 × 25", "z. B. SparkFun GPS-18037 (Nummer prüfen)",
     "Distributor", "40–60 €", "optional, in der Firstkappe (GNSS.md)"),
]
O = [
    ("O1", "1", "LoRaWAN-Gateway 868 MHz für innen", "z. B. The Things Indoor Gateway, RAK7268", "", "80–200 €",
     "eigener Server-Test"),
    ("O2", "1", "Messmikrofon USB, kalibriert", "z. B. miniDSP UMIK-1", "", "ca. 100 €", "Referenz für Prüfstand"),
    ("O3", "1", "SDR-Empfänger 1 MHz–6 GHz", "z. B. HackRF One", "", "ca. 300 €", "Funksignale aufzeichnen (FUNKPEILUNG.md)"),
    ("O4", "1", "Temperatur-Datenlogger (2–4 Kanäle)", "z. B. mit NTC-Fühlern", "", "30–80 €",
     "Akku- und Wannentemperatur im Sommer-/Wintertest (Abgleich mit der FEM-Thermik)"),
]
B = [
    ("B1", "2", "Rahmen, Biege-Schweißteil Aluminium (baugleich)", "Rohr 20 × 1,5 EN AW-6060 T66, 2 Bögen R40, Querstrebe "
     "eingeschweißt, 2 Laschen Al 8 mm (EN AW-6082) angeschweißt, Bohrungen nach massblaetter.pdf Blatt 1",
     "Metallbauer (WIG-Alu), Online-Rohrbiegedienst", "150–400 € für 2 Stück (Schätzung)",
     "Laschen nach rahmen_laschen.dxf; beide Laschen eines Rahmens fluchtend bohren. Rohstoff ca. 2 × 2,3 m Rohr"),
    ("B2", "1", "Scharnierachse D10 h9, Edelstahl 1.4305, 430 mm", "Enden M5 × 12 axial, 2 Scheiben D20, 2 × M5 × 10",
     "Metallhandel/Zuschnitt", "10–20 €", ""),
    ("B3", "1", "Platte 500 × 500 × 6", "Alu-Verbund 6 mm oder PP, Bohrungen und Eckenradien nach platte.dxf",
     "Online-Plattenzuschnitt", "20–40 €", ""),
    ("B4", "1", "Firstkappe Alu 1,5 mm, 430 × 89", "Laserzuschnitt nach firstkappe.dxf", "Online-Laserzuschnitt", "10–20 €", ""),
    ("B5", "1", "Regenhaube Z-Kantteil Alu 1,5 mm, 370 mm", "Flansch 15, Steg 73, Schenkel 12,5 (massblaetter.pdf)",
     "Metallbauer / Online-Kantdienst", "15–30 €", "an die Plattenunterseite mit 3 Blindnieten"),
    ("B6", "1", "Schutzgitter (nur mit Laminat; im Muster mit gerahmtem Modul entfallen)", "Edelstahl-Schweißgitter "
     "50 × 50 mm, Draht 2 mm, ca. 520 × 520", "Baumarkt, Metallhandel", "15–30 €", "optional"),
    ("B7", "30 Teile (19 Typen)", "Druckteile nach stl/", "Wanne und Deckel PA12 MJF (Bauraum ≥ 345 × 225 mm), Rest ASA/PA12, "
     "Fußkappen TPU", "Druckdienst (z. B. JLC3DP, Craftcloud) oder eigener Drucker", "150–350 € (MJF, Schätzung)",
     "teile_fertigung.csv"),
    ("B8", "6 + Muster", "Sinterstopfen D10, PE schwarz, ca. 150 µm", "Muster bei Porex bzw. Porvair (Vyon) anfragen",
     "Hersteller", "Muster meist kostenlos", "für den ersten Test: Scheiben D10 aus Sinter-PE-Platte"),
    ("B9", "6", "ePTFE-Akustikmembran D7, IP67", "Muster z. B. GORE Acoustic Vents, Donaldson Tetratex", "Hersteller",
     "Muster", ""),
    ("B10", "je 15", "O-Ringe ca. 14,5 × 1,5 (Rohreinsatz) und ca. 9 × 1 (Stopfen), NBR/EPDM", "Nutmaß an Normmaß anpassen",
     "O-Ring-Sortiment", "15–25 €", ""),
    ("B11", "1", "Verguss 2K-PU (elektronikgeeignet), 2K-Epoxid", "z. B. Electrolube, UHU Endfest", "Fachhandel", "20–30 €", ""),
    ("B12", "1", "Verbindungsteile Edelstahl A2", "M4 × 20 mit Mutter (8: Plattenclips, Haltedome), M4 × 25 mit Mutter (4: "
     "Seilösen), Gewindeeinsätze M3 (4) + M3 × 8 (4), Blechschrauben 3,5 × 9,5 (2), Alu-Blindniete 4 × 10 (3), "
     "UV-feste Kabelbinder 3,6 mm (20)", "Baumarkt, Online", "15–25 €", ""),
    ("B13", "4", "Erdanker D6, ca. 300 mm mit Kopf", "Erdnägel Stahl", "Baumarkt", "5–10 €", "senkrecht durch die Fußbohrungen"),
    ("B14", "1", "Spreizseile", f"Edelstahlseil D4, 2 m, 4 Pressösen bzw. Kauschen + Seilklemmen, 2 Karabiner", "Online",
     "15–25 €", "Ösenabstand 803 mm (massblaetter.pdf Blatt 2)"),
    ("B15", "1", "Druckausgleichselement M12, IP68", "z. B. GORE PolyVent, Typ nach Verfügbarkeit", "Distributor", "5–10 €", ""),
    ("B16", "1", "Dichtschnur EPDM/Moosgummi 2 mm, selbstklebend (Wannendeckel)", "", "Baumarkt", "5 €", ""),
    ("B17", "1", "PE-Schaum 5 mm und 7 mm (Akkuunterlage, Deckeldämmung), Reflexfolie", "", "Baumarkt", "10 €", ""),
]

kopf = ["Pos", "Anzahl", "Teil", "Bestellnummer/Ausführung", "Bezug", "Preis ca.", "Bemerkung"]
with open(os.path.join(OUT, "bestellliste.csv"), "w", newline="") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(kopf)
    for z in A + O + B:
        w.writerow(z)


def tab(rows):
    s = "| " + " | ".join(kopf) + " |\n|" + "---|" * len(kopf) + "\n"
    return s + "".join("| " + " | ".join(r) + " |\n" for r in rows)


md = f"""# Bestellliste Funktionsmuster Rahmen-Knoten (Stufe 1, BAUEN.md), Stand 21.12.2026

Ein Funktionsmuster des Rahmen-Knotens (`RAHMENKNOTEN.md`, `PUFFER.md`) ohne eigene Platine: Evaluierungskits statt
Hauptplatine, Mikrofone auf Flex-Platinen in den gedruckten Rohreinsätzen, zwei Aluminiumrahmen vom Metallbauer,
Druckteile, eine zugeschnittene Platte und ein gerahmtes 30-W-Standardmodul statt des Laminats.
Preise sind grobe Nettopreise oder Schätzungen; Verfügbarkeit und Teilenummern vor der Bestellung prüfen.
Maschinenlesbar: `bestellliste.csv` (erzeugt mit `../cad/bestellliste_rahmen.py`).

## A. Elektronik

{tab(A)}
Optional für Labor und Feldtest:

{tab(O)}
## B. Mechanik (Zeichnungen: `massblaetter.pdf`, Teile: `teile_fertigung.csv`)

{tab(B)}
## C. Summe (grob)

| Block | ca. |
|---|---|
| Elektronik A1–A17 | 550–900 € |
| Mechanik B1–B17 | 500–1000 € (Rahmen vom Metallbauer, Druck im MJF-Dienst) |
| Optional O1–O4 | 200–700 € |
| **Funktionsmuster gesamt** | **ca. 1,1–1,9 k€** ohne Messgeräte und Arbeitszeit |

## D. Hinweise

- **Laschen aus Aluminium:** Im CAD und in der Windlastrechnung waren die Laschen aus Stahl. Stahl lässt sich nicht an
  das Aluminiumrohr schweißen; die Laschen sind deshalb aus EN AW-6082 T6 (8 mm). Die Rechnung ergab höchstens
  31 MPa in den Laschen; Aluminium 6082 hält etwa 250 MPa. Die Wärmeeinflusszone der Schweißnaht ist schwächer
  (ca. 50 % der Festigkeit) und bleibt mit Reserve über der Last. Am Muster prüfen, ob die Achse spielfrei sitzt.
- **Gerahmtes Modul im Muster:** Der Alurahmen des Standardmoduls steht etwa 2 cm über die Rohre; das Schutzgitter
  entfällt, und der Knoten ist zugeklappt dicker und nicht stapelbar. Für Energie-, Akustik- und Funktests reicht das.
  Für die Serie Angebote für ein Glas-Glas-Laminat 470 × 440 mm einholen.
- **Kabel:** Die Mikrofonkabel laufen im Rohr zum First und treten an der Kabelbohrung D8 (Blatt 1) aus; vom
  Nordrahmen über eine Schlaufe am Scharnier zur Wanne, dann durch die Kabelbohrung D12 in Platte und Deckel.
  Die Kabelbohrung ist im CAD-Modell nicht enthalten.
- **Firmware** ist weiterhin der größte Aufwand (PDM-Aufnahme 6 Kanäle, Wecker, Peilung, LoRa).
- Druckteile aus PA12 (MJF) sind porös; Wanne und Kapselteile lackieren oder tauchimprägnieren.
"""
with open(os.path.join(OUT, "BESTELLLISTE.md"), "w") as fh:
    fh.write(md)
print("ok", len(A), len(O), len(B))
