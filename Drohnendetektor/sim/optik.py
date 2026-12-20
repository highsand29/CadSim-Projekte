"""Optische Feinortung: Pixel auf einer Drohne, Erkennungs- und Erkennbarkeitsreichweite, Energie.

Faustregeln (Annahmen): Entdecken einer bewegten Drohne vor Himmel ab ca. 3 Pixel, Erkennen
(Typ, Beweisfoto) ab ca. 15 Pixel über die Spannweite. Atmosphäre, Dunst und Fokus nicht berücksichtigt.
"""
import numpy as np

SPANN = {"klein (DJI Mini, 0,25 m)": 0.25, "mittel (Mavic, 0,35 m)": 0.35, "groß (Matrice, 0,9 m)": 0.9}
KAMERAS = [  # Name, horizontales Sichtfeld [°], Pixel horizontal, Leistung aktiv [W], Preis [€]
    ("Knoten: OV5640 5 MP, 120° (ESP32-S3)", 120, 2592, 0.6, "8–15"),
    ("Knoten: Fischauge 180° nach oben, 5 MP", 180, 1944, 0.6, "10–15"),
    ("Knoten: IMX708 12 MP, 120° (braucht Linux-SoC)", 120, 4608, 2.5, "40–70"),
    ("Wärmebild 160×120, 57° (Lepton-Klasse)", 57, 160, 0.16, "150–250"),
    ("Wärmebild 640×512, 25 mm (≈ 18°)", 17.5, 640, 1.5, "1500–4000"),
    ("Schwenk-Neige-Kamera 4 MP, Weitwinkel 60°", 60, 2560, 15, "300–1500"),
    ("Schwenk-Neige-Kamera 4 MP, Tele 2,5° (25×)", 2.5, 2560, 15, "300–1500"),
]


def main():
    L = ["| Kamera | mrad/Pixel | Entdecken (3 px), Mavic | Erkennen (15 px), Mavic | Erkennen, Mini | Leistung | Preis |",
         "|---|---|---|---|---|---|---|"]
    for n, fov, px, p, preis in KAMERAS:
        ifov = np.radians(fov) / px
        r = lambda s, k: s / (k * ifov)
        L.append(f"| {n} | {ifov*1e3:.2f} | {r(.35,3):.0f} m | {r(.35,15):.0f} m | {r(.25,15):.0f} m | {p} W | {preis} € |")
    # Energie: Knoten-Tagesbudget 23 mW
    tag = 0.023 * 24
    L += ["", f"Tagesbudget Knoten (23 mW): {tag:.2f} Wh"]
    for n, p, t in [("Knotenkamera 0,6 W, 30 s je Ereignis, 10 Ereignisse", 0.6, 300),
                    ("Schwenk-Neige-Kamera 15 W dauernd", 15, 86400),
                    ("Lidar 9 W, 3 min je Ereignis, 10 Ereignisse", 9, 1800),
                    ("Lidar 9 W dauernd", 9, 86400)]:
        L.append(f"- {n}: {p*t/3600:.2f} Wh/Tag = {p*t/3600/tag*100:.0f} % des Knotenbudgets")
    print("\n".join(L))
    open("../ergebnisse/optik.md", "w").write("# Optische Feinortung, Überschlag (`sim/optik.py`)\n\n" + "\n".join(L) + "\n")


if __name__ == "__main__":
    main()
