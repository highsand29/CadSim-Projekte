"""Uebersichtsbild Messaufbau: Lattenrahmen mit Mikrofonen und Signalweg -> aufbau.png"""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch
B = os.path.dirname(os.path.abspath(__file__))
M = np.array(json.load(open(f"{B}/pi/mikrofone.json"))["positionen_mm"])
fig = plt.figure(figsize=(13, 5.6), facecolor="white")
ax = fig.add_axes([0.0, 0.0, 0.5, 0.93], projection="3d")
z = 123.0
latte = lambda a, b, c="#b98a4e", w=7: ax.plot(*np.array([a, b]).T, color=c, lw=w, solid_capstyle="round", zorder=1)
for x in (-264.6, 264.6):
    latte((x, -338.7, z - 20), (x, 338.7, z - 20))
    for y in (-338.7, 338.7):
        latte((x, y, 0), (x, y, z - 20), w=5)
for y in (-338.7, 338.7):
    latte((-264.6, y, z - 20), (264.6, y, z - 20))
latte((-264.6, 0, z - 20), (264.6, 0, z - 20))
for k in (0, 1):
    latte((M[k, 0], M[k, 1], z - 20), M[k] - [0, 0, 15], w=5)
hub = np.array([0, 0, z])
for i, m in enumerate(M):
    f = [m, [m[0], m[1], z], [m[0], 0, z], hub]
    ax.plot(*np.array(f).T, color="#3b6ea5", lw=1.6, zorder=5)
    ax.scatter(*m, s=90, color="#ff8a2a", edgecolor="white", zorder=10, depthshade=False)
    ax.text(m[0], m[1], m[2] + 38, f"M{i + 1}", fontsize=12, weight="bold", ha="center", color="#12233d", zorder=11)
ax.scatter(*hub, s=230, marker="s", color="#2e7d4f", zorder=10, depthshade=False)
ax.text(0, 0, z + 45, "Sammelplatine\nmit Pico", fontsize=10, ha="center", color="#12233d", zorder=11)
ax.text(0, -338.7, z - 95, "529 mm", ha="center", fontsize=10)
ax.text(330, 0, z - 95, "677 mm", ha="center", fontsize=10)
ax.quiver(-520, 60, 0, 0, 200, 0, color="#12233d", lw=1.5)
ax.text(-520, 330, 0, "Nord", fontsize=10, ha="center")
ax.set_box_aspect((700, 800, 420))
ax.set_xlim(-350, 350); ax.set_ylim(-400, 400); ax.set_zlim(0, 420)
ax.view_init(24, -58); ax.set_axis_off()
fig.text(0.25, 0.94, "Lattenrahmen mit den Mikrofonpositionen des Rahmen-Knotens", ha="center", fontsize=12, weight="bold")
b = fig.add_axes([0.51, 0.03, 0.48, 0.88]); b.set_xlim(0, 10); b.set_ylim(0, 10); b.axis("off")
fig.text(0.75, 0.94, "Signalweg", ha="center", fontsize=12, weight="bold")


def kasten(y, h, t, u, f):
    b.add_patch(FancyBboxPatch((0.6, y), 8.8, h, boxstyle="round,pad=0.05,rounding_size=0.15", fc=f, ec="#12233d", lw=1.2))
    b.text(5, y + h - 0.42, t, ha="center", va="center", fontsize=11.5, weight="bold", color="#12233d")
    b.text(5, y + (h - 0.65) / 2, u, ha="center", va="center", fontsize=10, color="#12233d")


kasten(7.95, 1.85, "6 × I2S-Mikrofon", "ICS-43434, 24 Bit, SEL an GND\nje Mikrofon ein eigenes Kabel", "#ffe7d3")
kasten(4.95, 1.95, "Raspberry Pi Pico", "gibt den gemeinsamen Takt aus: 2,08 MHz, 32 552 Hz\nliest alle 6 Datenleitungen im selben Augenblick ein", "#dcefe2")
kasten(1.0, 2.95, "Raspberry Pi 4", "Richtung aus 15 Laufzeitunterschieden (SRP-PHAT)\nObertonwert der Rotoren\nWAV-Aufnahme mit 6 Kanälen, Protokoll als CSV", "#dce9f7")
for y0, y1, t in ((7.85, 7.05, "Netzwerkkabel, höchstens 1 m: Takt hin, je eine Datenleitung zurück"),
                  (4.85, 4.05, "USB-Kabel 3–5 m: 0,59 MB/s und Strom für den Pico")):
    b.annotate("", (0.95, y1), (0.95, y0), arrowprops=dict(arrowstyle="-|>", color="#3b6ea5", lw=2))
    b.text(1.25, (y0 + y1) / 2, t, va="center", fontsize=9.5, color="#3b4a5e")
fig.savefig(f"{B}/aufbau.png", dpi=170)
