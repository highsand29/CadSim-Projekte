"""Diagramme des Behörden-Dossiers auf Englisch und Ukrainisch: laesst abbildungen.py und peilung_skizze.py laufen und
uebersetzt dabei jeden Text im Bild. Nicht uebersetzte deutsche Texte werden gemeldet (Fehler).
Aufruf: python diagramme.py en|uk  ->  kunden/bilder_en/, kunden/bilder_uk/"""
import os
import re
import runpy
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.figure
import matplotlib.text

L = sys.argv[1]
K = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(K)
OUT = os.path.join(K, f"bilder_{L}")
os.makedirs(OUT, exist_ok=True)

T = {  # deutsch: (en, uk)
    "Sehr ruhig (25 dB(A))": ("Very quiet (25 dB(A))", "Дуже тихо (25 дБ(А))"),
    "Ländlich, nachts (30 dB(A))": ("Rural, night (30 dB(A))", "Сільська місцевість, ніч (30 дБ(А))"),
    "Ländlich, tagsüber (40 dB(A))": ("Rural, daytime (40 dB(A))", "Сільська місцевість, день (40 дБ(А))"),
    "Stadtrand": ("Edge of town (48 dB(A))", "Околиця міста (48 дБ(А))"),
    "Erkennungsreichweite je Knoten [m]": ("Detection range per detector [m]", "Дальність виявлення одного детектора [м]"),
    "Simulation: Drohne 0,76 kg (Empa-Messung), Schwebeflug in 50 m Höhe, 6 Mikrofone dauerhaft aktiv.":
        ("Simulation: 0.76 kg drone (Empa measurement), hovering at 50 m height, no wind, 6 microphones permanently active.",
         "Моделювання: дрон 0,76 кг (вимірювання Empa), зависання на висоті 50 м, без вітру, 6 мікрофонів постійно активні."),
    "Drohne (Flugweg)": ("Drone (flight path)", "Дрон (траєкторія)"),
    "Peilung je Knoten": ("Bearing from each detector", "Пеленг від кожного детектора"),
    "Sensorknoten (380 m Raster)": ("Detector (380 m grid)", "Детектор (сітка 380 м)"),
    "Position aus Kreuzpeilung": ("Position from crossed bearings", "Положення за перетином пеленгів"),
    "500 m": ("500 m", "500 м"),
    "Schema. Jeder Punkt ist von mindestens zwei Knoten erfasst (Reichweite tagsüber 310 m); die Position folgt aus dem Schnitt der Peilstrahlen.":
        ("Schematic. Circles: daytime range of 310 m. The position follows from the intersection of the bearings.",
         "Схема. Кола: дальність удень 310 м. Положення визначається за перетином пеленгів."),
    "N": ("N", "Пн"),
    "529 mm": ("529 mm", "529 мм"), "677 mm": ("677 mm", "677 мм"), "370 mm": ("370 mm", "370 мм"),
    "Solarmodul\n(Süden)": ("Solar module\n(south)", "Сонячний модуль\n(південь)"),
    "Draufsicht": ("Top view", "Вигляд зверху"),
    "(M4 dahinter)": ("(M4 behind)", "(M4 позаду)"), "(M6 dahinter)": ("(M6 behind)", "(M6 позаду)"),
    "Süden": ("South", "Південь"), "Norden": ("North", "Північ"),
    "Seitenansicht von Osten": ("Side view from the east", "Вигляд збоку зі сходу"),
    "Blau: 4 Mikrofone unten in den Schenkeln (12 cm über Boden). Orange: 2 Mikrofone oben unter dem Bogen (37 cm), diagonal gegenüber. Größter Abstand 86 cm (M3–M6, M4–M5), Höhenunterschied 25 cm.":
        ("Blue: 4 microphones low in the frame legs (12 cm above ground). Orange: 2 microphones near the top (37 cm), diagonally opposite. Largest spacing 86 cm (M3–M6, M4–M5), height difference 25 cm.",
         "Сині: 4 мікрофони внизу в стійках рами (12 см над землею). Помаранчеві: 2 мікрофони вгорі (37 см), по діагоналі. Найбільша відстань 86 см (M3–M6, M4–M5), різниця висот 25 см."),
    "Schall von\nder Drohne": ("Sound from\nthe drone", "Звук\nвід дрона"),
    "Umweg\nd · cos θ": ("Extra path\nd · cos θ", "Різниця ходу\nd · cos θ"),
    "c ≈ 343 m/s; bei d = 0,5 m\nhöchstens 1,5 ms": ("c ≈ 343 m/s; for d = 0.5 m\nat most 1.5 ms", "c ≈ 343 м/с; за d = 0,5 м\nне більше 1,5 мс"),
    "① Laufzeitunterschied": ("① Difference in arrival time", "① Різниця часу приходу"),
    "Zeit [ms]": ("Time [ms]", "Час [мс]"),
    "② Dasselbe Geräusch, versetzt": ("② Same sound, shifted", "② Той самий звук зі зсувом"),
    "Verzögerung M3 gegen M6 [ms]": ("Delay M3 versus M6 [ms]", "Затримка M3 відносно M6 [мс]"),
    "③ Kreuzkorrelation findet Δt": ("③ Cross-correlation finds Δt", "③ Взаємна кореляція дає Δt"),
    "Azimut [°] (0 = Nord, 90 = Ost)": ("Azimuth [°] (0 = north, 90 = east)", "Азимут [°] (0 = північ, 90 = схід)"),
    "Höhenwinkel [°]": ("Elevation angle [°]", "Кут місця [°]"),
    "Übereinstimmung (normiert)": ("Match (normalised)", "Збіг (нормований)"),
    "④ Alle 15 Paare zusammen ergeben Richtung und Höhenwinkel (Simulation)":
        ("④ All 15 pairs together give azimuth and elevation (simulation)", "④ Усі 15 пар разом дають азимут і кут місця (моделювання)"),
    "Drohne": ("Drone", "Дрон"),
    "⑤ Netz: Peilstrahlen schneiden sich": ("⑤ Network: bearings intersect", "⑤ Мережа: перетин пеленгів"),
    "Server: Schnittpunkt, Höhe aus\nden Höhenwinkeln, Spur (Kalman)":
        ("Server: intersection, height from\nelevation angles, track (Kalman)", "Сервер: точка перетину, висота за\nкутами місця, траєкторія (Калман)"),
}
RE = [(r"Knoten (\d)", r"Detector \1", r"Детектор \1"),
      (r"Maximum bei\n(.*) ms", r"Peak at\n\1 ms", r"Максимум:\n\1 мс"),
      (r"Peilung (.*°)\n\(wahr (.*)\)", r"Bearing \1\n(true \2)", r"Пеленг \1\n(істинний \2)"),
      (r"([+-][\d.]+) ms", r"\1 ms", r"\1 мс"), (r"(\d+) m", r"\1 m", r"\1 м")]
OK = re.compile(r"^(M[1-6ij]|d|Δt = d · cos θ / c|[^A-Za-zÄÖÜäöüß]*|\$.*\$)$", re.S)
offen, k = set(), 0 if L == "en" else 1


def ueb(s):
    if not isinstance(s, str) or s in T:
        return T[s][k] if s in T else s
    if s in FERTIG:
        return s
    for r in RE:
        if re.fullmatch(r[0], s, re.S):
            z = re.sub(r[0], r[1 + k], s, flags=re.S)
            z = re.sub(r"(\d)\.(\d)", r"\1,\2", z) if k else z
            FERTIG.add(z)
            return z
    if not OK.match(s) and not s.startswith("_"):
        offen.add(s)
    return s


FERTIG = {v[k] for v in T.values()}
alt = matplotlib.text.Text.set_text
matplotlib.text.Text.set_text = lambda self, s: alt(self, ueb(s))
sav = matplotlib.figure.Figure.savefig
matplotlib.figure.Figure.savefig = lambda self, f, *a, **kw: sav(self, os.path.join(OUT, os.path.basename(f)), *a, **kw)
if __name__ == "__main__":
    sys.argv = ["peilung_skizze.py", "--ohne-render"]
    sys.path.insert(0, D)
    runpy.run_path(os.path.join(D, "peilung_skizze.py"), run_name="__main__")
    quelle = open(os.path.join(D, "abbildungen.py")).read().split("# 3) Herstellkosten")[0]   # Kosten sind intern
    exec(compile(quelle, "abbildungen.py", "exec"), {"__file__": os.path.join(D, "abbildungen.py"), "__name__": "x"})
    if offen:
        sys.exit(f"Nicht übersetzt: {offen}")
    print(L, sorted(os.listdir(OUT)))
