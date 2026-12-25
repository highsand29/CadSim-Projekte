"""Diagramme für das Investoren-Dossier (statisch, PNG). Werte aus MIKROFON.md, KOSTEN.md, netzkosten.py."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "bilder")
os.makedirs(OUT, exist_ok=True)
S1, S2, S3 = "#257de0", "#f47230", "#00b894"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "Inter", "font.size": 10, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2, "text.color": TXT})


def stil(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


# 1) Reichweite nach Umgebung (MIKROFON.md: IM72D128VV01, Array 6 Mikrofone; KOSTEN.md: Stadtrand)
lab = ["Sehr ruhig (25 dB(A))", "Ländlich, nachts (30 dB(A))", "Ländlich, tagsüber (40 dB(A))", "Stadtrand"]
wert = [862, 645, 310, 160]
fig, ax = plt.subplots(figsize=(7.5, 2.9))
y = np.arange(len(lab))[::-1]
ax.barh(y, wert, height=0.55, color=S1)
for yi, w in zip(y, wert):
    ax.text(w + 12, yi, f"{w} m", va="center", fontsize=10, color=TXT)
ax.set_yticks(y, lab)
ax.tick_params(axis="y", length=0)
ax.set_xlim(0, 1000)
ax.set_xlabel("Erkennungsreichweite je Knoten [m]")
stil(ax)
fig.text(0.01, 0.01, "Simulation: Drohne 0,76 kg (Empa-Messung), Schwebeflug in 50 m Höhe, 6 Mikrofone dauerhaft aktiv.",
         fontsize=7.5, color=TXT2)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(os.path.join(OUT, "a_reichweite.png"), dpi=220)
plt.close(fig)

# 2) Netzschema: Dreiecksgitter 310 m (1200 Knoten je 100 km²; Behörden-Dossier zeigt 380 m ueber RASTER_M), Reichweite 310 m, Drohnenspur und Peilstrahlen (Schema)
a = float(os.environ.get("RASTER_M", 310))
pts = []
for j in range(-5, 6):
    for i in range(-6, 7):
        pts.append((i * a + (j % 2) * a / 2, j * a * np.sqrt(3) / 2))
pts = np.array(pts)
fig, ax = plt.subplots(figsize=(7.5, 5.2))
for x, yv in pts:
    ax.add_patch(plt.Circle((x, yv), 310, color=S1, alpha=0.07, lw=0))
t = np.linspace(0, 1, 200)
spur = np.c_[-1300 + 2500 * t, -700 + 900 * t + 250 * np.sin(5 * t)]
ax.plot(spur[:, 0], spur[:, 1], color=S2, lw=2, label="Drohne (Flugweg)")
d = spur[120]
nah = pts[np.argsort(np.hypot(*(pts - d).T))[:3]]
for k, (x, yv) in enumerate(nah):
    ax.plot([x, d[0]], [yv, d[1]], color=TXT2, lw=1, ls="--", label="Peilung je Knoten" if k == 0 else None)
ax.scatter(pts[:, 0], pts[:, 1], s=26, color=S1, zorder=3, label=f"Sensorknoten ({a:.0f} m Raster)")
ax.scatter([d[0]], [d[1]], s=90, facecolor="white", edgecolor=S2, lw=2, zorder=4, label="Position aus Kreuzpeilung")
ax.set_aspect("equal")
ax.set_xlim(-1500, 1500); ax.set_ylim(-1000, 1000)
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
ax.plot([900, 1400], [-930, -930], color=TXT, lw=2)
ax.text(1150, -900, "500 m", ha="center", fontsize=9)
ax.legend(loc="upper left", fontsize=8.5, frameon=True, facecolor="white", edgecolor="none", framealpha=0.9, ncol=2)
fig.text(0.01, 0.01, ("Schema. Jeder Punkt ist von mindestens drei Knoten erfasst (Reichweite tagsüber 310 m); " if a <= 310 else
                      "Schema. Kreise: Reichweite tagsüber 310 m; ") +
         "die Position folgt aus dem Schnitt der Peilstrahlen.", fontsize=7.5, color=TXT2)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(os.path.join(OUT, "a_netz.png"), dpi=220)
plt.close(fig)

# 3) Herstellkosten je Knoten bei 5000 Stück (KOSTEN.md Abschnitt 3, Mittelwerte der Spannen)
k = [("Mikrofone (6 ×)", 8), ("Platte und Wanne (Spritzguss)", 8.5), ("Solarmodul 32 Wp (Platte voll)", 20),
     ("Akku 3 × LiFePO4 26650 + Heizfolie", 9), ("Prozessor (PSoC Edge)", 9), ("Funk LoRa", 4), ("Bestückung", 4),
     ("Rahmen, Gitter, Achse", 12), ("Leiterplatte", 3), ("Energie (MPPT, Regler)", 5.5), ("Remote-ID-Empfänger", 2),
     ("Akustik (Membranen, Piezo)", 2), ("Endprüfung", 2), ("Lage-Sensor", 1.5), ("Verpackung", 1.5)]
k = sorted(k, key=lambda x: x[1])
fig, ax = plt.subplots(figsize=(7.5, 4.6))
y = np.arange(len(k))
ax.barh(y, [v for _, v in k], height=0.6, color=S1)
for yi, (_, v) in zip(y, k):
    ax.text(v + 0.12, yi, f"{v:g} €".replace(".", ","), va="center", fontsize=8.5)
ax.set_yticks(y, [n for n, _ in k]); ax.tick_params(axis="y", length=0)
ax.set_xlabel("€ je Knoten")
ax.set_xlim(0, 23)
stil(ax)
fig.text(0.01, 0.01, "Standardknoten, Schätzung bei 5000 Stück: Summe ca. 92 €, mit Reserve 100–115 €. Wald-Variante (6 Zellen, GNSS) +15–20 €.",
         fontsize=7.5, color=TXT2)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(os.path.join(OUT, "a_kosten.png"), dpi=220)
plt.close(fig)
print("ok")
