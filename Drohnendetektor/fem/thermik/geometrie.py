"""Thermik-Halbmodell der Elektronikwanne des Klapp-Knotens (Symmetrieebene x = 0, adiabat).

Plattenlokale Koordinaten in mm: Platte flach, z = Normale (z = 0 Plattenoberseite), y = Hangrichtung
(y = 0 First, y = -500 Unterkante). Erzeugt je Körper eine STEP-Datei für geometry.builder: step_files.

  Platte     x 0..250, y -500..0,   z -6..0      ASA, Platte voll (Rippen nicht modelliert)
  Modul      x 0..170, y -290..-40, z 0..3.2     Solarlaminat (Glas als Ersatz)
  Wanne      außen x 0..120, y -260..-60, z -51..-6, Wand 3 mm, oben durch die Platte geschlossen
  Daemmung   Lage unter der Platte in der Wanne, z -16..-6 (Werkstoff per --set: Luft oder PE-Schaum)
  LuftWanne  Rest des Innenraums (Ersatzleitfähigkeit Leitung + Strahlung)
  PCB        x 0..110, y -250..-70, z -21.6..-20  FR4
  Variante: python geometrie.py unten -> Wanne y -480..-280 (unter dem modulfreien Plattenteil)
  Variante: python geometrie.py unterlage -> wie spalt, Akku auf 5 mm Schaumunterlage
  Variante: python geometrie.py spalt -> Wanne mit Deckel 20 mm unter der Platte, hinterlüftet
  Akku       x 0..33, y -200..-134, z -48..-29.6 auf dem Wannenboden (3 x 18650 im Halter, halber Block)
  Variante: python geometrie.py gross [6] -> Rahmen-Knoten mit voller Platte (Modul 470 x 440, a = 30) und flacher
            grosser Wanne 340 x 220 (hinterluftet, Schaumunterlage); Akku 3 x 26650 (bzw. 6 x 26650 mit "6") neben der
            Platine (Dateien *_g3.step / *_g6.step)
"""
import sys
from pathlib import Path
import cadquery as cq

OUT = Path(__file__).parent
# Variante "unten": Wanne um DY nach unten versetzt, aus dem Schatten des Moduls (Dateien *_u.step)
UNTEN = "unten" in sys.argv[1:]
DY = -220 if UNTEN else 0
# Variante "spalt": Wanne an der Ausgangsstelle, mit eigenem Deckel 20 mm unter der Platte (hinterlüftet,
# Spalt an den Seiten offen), gehalten von zwei Stegen im Halbmodell (Dateien *_s.step)
SPALT = "spalt" in sys.argv[1:] or "unterlage" in sys.argv[1:]
# Variante "unterlage": wie "spalt", Akku steht auf 5 mm Schaum statt auf dem Wannenboden (Dateien *_sp.step)
GROSS = "gross" in sys.argv[1:]
N_ZELL = 6 if "6" in sys.argv[1:] else 3
SPALT = SPALT or GROSS
UNTERLAGE = "unterlage" in sys.argv[1:] or GROSS
T_UL = 5.0 if UNTERLAGE else 0.0
G = 20.0 if SPALT else 0.0


def box(x0, y0, z0, x1, y1, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


W = dict(x1=170 if GROSS else 120, y0=(-280 if GROSS else -260) + DY, y1=-60 + DY, z0=-51 - G, z1=-6 - G, t=3)
ix1, iy0, iy1, iz0 = W["x1"] - W["t"], W["y0"] + W["t"], W["y1"] - W["t"], W["z0"] + W["t"]
Z_DAEMM = -16 - G
Z_IN = W["z1"] - W["t"] if SPALT else W["z1"]     # Innenraum oben (unter dem eigenen Deckel)

teile = {
    "platte": box(0, -500, -6, 250, 0, 0),
    "modul": box(0, -470, 0, 235, -30, 3.2) if GROSS else box(0, -290, 0, 170, -40, 3.2),
    "wanne": box(0, W["y0"], W["z0"], W["x1"], W["y1"], W["z1"]).cut(box(0, iy0, iz0, ix1, iy1, Z_IN)),
    "daemmung": box(0, iy0, Z_DAEMM, ix1, iy1, Z_IN),
    "pcb": box(0, -250 + DY, -21.6 - G, 110, -70 + DY, -20 - G),
    "akku": box(0, -200 + DY, iz0 + T_UL, 33, -134 + DY, -29.6 - G + T_UL),
}
if UNTERLAGE and not GROSS:   # Schaumunterlage, 3 mm größer als der Akkublock
    teile["unterlage"] = box(0, -203 + DY, iz0, 36, -131 + DY, iz0 + T_UL)
if GROSS:   # Platine 220 x 90 (oben), Akku 26650 liegend quer (je Zelle 27 mm breit, 66 mm lang, 26 mm hoch, mit Halter)
    teile["pcb"] = box(0, -160, -21.6 - G, 110, -70, -20 - G)
    xa = 13.5 * N_ZELL
    teile["akku"] = box(0, -246, iz0 + T_UL, xa, -180, iz0 + T_UL + 26.5)
    teile["unterlage"] = box(0, -249, iz0, xa + 3, -177, iz0 + T_UL)
teile["luftwanne"] = (box(0, iy0, iz0, ix1, iy1, Z_DAEMM)
                      .cut(teile["pcb"]).cut(teile["akku"]))
if UNTERLAGE:
    teile["luftwanne"] = teile["luftwanne"].cut(teile["unterlage"])

if SPALT:   # zwei Haltestege ASA 10 x 10 mm (Halbmodell) zwischen Platte und Wannendeckel
    teile["wanne"] = (teile["wanne"].union(box(90, -80, -6 - G, 100, -70, -6))
                      .union(box(90, -250, -6 - G, 100, -240, -6)))

if __name__ == "__main__":
    for n, w in teile.items():
        if (UNTEN or SPALT) and n in ("platte", "modul") and not (GROSS and n == "modul"):
            continue
        suffix = "_u" if UNTEN else (f"_g{N_ZELL}" if GROSS else ("_sp" if UNTERLAGE else ("_s" if SPALT else "")))
        cq.exporters.export(w, str(OUT / f"{n}{suffix}.step"))
        print(n, round(w.val().Volume()), "mm3")
