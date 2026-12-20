# Optische Feinortung, Überschlag (`sim/optik.py`)

| Kamera | mrad/Pixel | Entdecken (3 px), Mavic | Erkennen (15 px), Mavic | Erkennen, Mini | Leistung | Preis |
|---|---|---|---|---|---|---|
| Knoten: OV5640 5 MP, 120° (ESP32-S3) | 0.81 | 144 m | 29 m | 21 m | 0.6 W | 8–15 € |
| Knoten: Fischauge 180° nach oben, 5 MP | 1.62 | 72 m | 14 m | 10 m | 0.6 W | 10–15 € |
| Knoten: IMX708 12 MP, 120° (braucht Linux-SoC) | 0.45 | 257 m | 51 m | 37 m | 2.5 W | 40–70 € |
| Wärmebild 160×120, 57° (Lepton-Klasse) | 6.22 | 19 m | 4 m | 3 m | 0.16 W | 150–250 € |
| Wärmebild 640×512, 25 mm (≈ 18°) | 0.48 | 244 m | 49 m | 35 m | 1.5 W | 1500–4000 € |
| Schwenk-Neige-Kamera 4 MP, Weitwinkel 60° | 0.41 | 285 m | 57 m | 41 m | 15 W | 300–1500 € |
| Schwenk-Neige-Kamera 4 MP, Tele 2,5° (25×) | 0.02 | 6845 m | 1369 m | 978 m | 15 W | 300–1500 € |

Tagesbudget Knoten (23 mW): 0.55 Wh
- Knotenkamera 0,6 W, 30 s je Ereignis, 10 Ereignisse: 0.05 Wh/Tag = 9 % des Knotenbudgets
- Schwenk-Neige-Kamera 15 W dauernd: 360.00 Wh/Tag = 65217 % des Knotenbudgets
- Lidar 9 W, 3 min je Ereignis, 10 Ereignisse: 4.50 Wh/Tag = 815 % des Knotenbudgets
- Lidar 9 W dauernd: 216.00 Wh/Tag = 39130 % des Knotenbudgets
