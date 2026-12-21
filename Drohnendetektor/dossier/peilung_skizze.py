"""Dossier: Lage der Mikrofone (Draufsicht, Seitenansicht, 3D) und Skizze der akustischen Peilung.
Die Peilkarte ist eine echte Simulation mit der Firmware-Kette aus sim/doa_pipeline.py (GCC-PHAT / SRP-PHAT),
aber mit den Mikrofonpositionen des Rahmen-Knotens.
Aufruf (CadQuery-Umgebung): python peilung_skizze.py  ->  bilder/a_mikrofone.png, r_mikrofone.png, a_peilung.png"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, "..", "sim"))
import doa_pipeline as dp  # noqa: E402

OUT = os.path.join(D, "bilder")
S1, S2, S3 = "#257de0", "#f47230", "#00b894"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "Inter", "font.size": 9.5, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2, "text.color": TXT})

# Mikrofone Rahmen-Knoten (Schallöffnung des MEMS, rahmenknoten.py), mm; x Ost, y Nord, z oben
MIC_MM = {"M1": (264.6, -91.6, 370.2), "M2": (-264.6, 91.6, 370.2),
          "M3": (264.6, -338.7, 123.0), "M4": (-264.6, -338.7, 123.0),
          "M5": (264.6, 338.7, 123.0), "M6": (-264.6, 338.7, 123.0)}
ORT = {"M1": "Süd, oben (Ost)", "M2": "Nord, oben (West)", "M3": "Süd, unten Ost", "M4": "Süd, unten West",
       "M5": "Nord, unten Ost", "M6": "Nord, unten West"}
MIC = np.array(list(MIC_MM.values())) / 1000.0
dp.MIC = MIC                                        # Peilkette mit den Rahmen-Positionen

S = np.sqrt(0.5)
P_S = np.array([0.0, -46 * S, 610 * S])


def rahmen_linien():
    """Rohrachsen beider Rahmen in Weltkoordinaten (mm)."""
    th = np.linspace(0, np.pi / 2, 20)
    teile = [np.c_[np.linspace(-222, 222, 2), [0, 0]]]
    for sx in (1, -1):
        teile.append(np.c_[sx * (222 + 40 * np.sin(th)), -40 + 40 * np.cos(th)])
        teile.append(np.c_[[sx * 262] * 2, [-40, -606]])
    teile.append(np.c_[[-252, 252], [-522, -522]])
    out = []
    for t in teile:
        x, y = t[:, 0], t[:, 1]
        w = np.c_[x, y * S, y * S] + P_S                 # lokal z = 0: (x, y cos45, y sin45)
        out.append(w)
        out.append(np.c_[-w[:, 0], -w[:, 1], w[:, 2]])   # Nordrahmen
    return out


def bild_mikrofone():
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1, 1.15]})
    lin = rahmen_linien()
    # Draufsicht
    a = ax[0]
    a.add_patch(plt.Polygon([[-235, -30 * S - 32.5 - 470 * S], [235, -30 * S - 32.5 - 470 * S], [235, -30 * S - 32.5],
                             [-235, -30 * S - 32.5]], color="#16264d", alpha=0.15, lw=0))
    for w in lin:
        a.plot(w[:, 0], w[:, 1], color="#9aa3ad", lw=2.2, solid_capstyle="round")
    for n, (x, y, z) in MIC_MM.items():
        a.scatter(x, y, s=90, color=S2 if z > 300 else S1, zorder=3, edgecolor="white", lw=1.2)
        a.text(x + (22 if x > 0 else -22), y, n, ha="left" if x > 0 else "right", va="center", fontsize=10,
               fontweight="bold")
    a.annotate("", (-264.6, -420), (264.6, -420), arrowprops=dict(arrowstyle="<->", color=TXT2, lw=0.8))
    a.text(0, -445, "529 mm", ha="center", va="top", fontsize=8.5, color=TXT2)
    a.annotate("", (400, -338.7), (400, 338.7), arrowprops=dict(arrowstyle="<->", color=TXT2, lw=0.8))
    a.text(412, 0, "677 mm", rotation=90, va="center", fontsize=8.5, color=TXT2)
    a.text(0, -200, "Solarmodul\n(Süden)", ha="center", va="center", fontsize=8, color="#16264d")
    a.annotate("N", (-430, 60), (-430, -60), ha="center", fontsize=11, fontweight="bold",
               arrowprops=dict(arrowstyle="-|>", color=TXT, lw=1.2))
    a.set_aspect("equal"); a.set_xlim(-470, 470); a.set_ylim(-480, 450); a.axis("off")
    a.set_title("Draufsicht", fontsize=10, color=TXT)
    # Seitenansicht von Osten (y nach rechts = Norden)
    a = ax[1]
    a.fill_between([-700, 700], -40, 0, color="#c9d3c0", alpha=0.6, lw=0)
    for w in lin:
        a.plot(w[:, 1], w[:, 2], color="#9aa3ad", lw=2.2, solid_capstyle="round")
    for n, (x, y, z) in MIC_MM.items():
        hinten = x < 0
        a.scatter(y, z, s=90, color=S2 if z > 300 else S1, zorder=3 if not hinten else 2, edgecolor="white", lw=1.2,
                  alpha=0.45 if hinten else 1)
    for n, dy in (("M1", -28), ("M3", -28), ("M5", 28)):
        x, y, z = MIC_MM[n]
        a.text(y + dy, z, n if n != "M5" else "M5", ha="right" if dy < 0 else "left", va="center", fontsize=10,
               fontweight="bold")
    a.text(91.6 + 28, 370.2, "M2", ha="left", va="center", fontsize=10, fontweight="bold", alpha=0.6)
    a.text(-338.7 - 120, 123 - 30, "(M4 dahinter)", ha="right", va="top", fontsize=7.5, color=TXT2)
    a.text(338.7 - 60, 123 - 60, "(M6 dahinter)", ha="right", va="top", fontsize=7.5, color=TXT2)
    a.annotate("", (560, 0), (560, 370.2), arrowprops=dict(arrowstyle="<->", color=TXT2, lw=0.8))
    a.text(575, 185, "370 mm", rotation=90, va="center", fontsize=8.5, color=TXT2)
    a.annotate("", (480, 0), (480, 123), arrowprops=dict(arrowstyle="<->", color=TXT2, lw=0.8))
    a.text(495, 61, "123", rotation=90, va="center", fontsize=8.5, color=TXT2)
    a.text(-560, 420, "Süden", fontsize=9, color=TXT2); a.text(470, 420, "Norden", fontsize=9, color=TXT2)
    a.set_aspect("equal"); a.set_xlim(-620, 620); a.set_ylim(-45, 470); a.axis("off")
    a.set_title("Seitenansicht von Osten", fontsize=10, color=TXT)
    fig.text(0.01, 0.015, "Blau: 4 Mikrofone unten in den Schenkeln (12 cm über Boden). Orange: 2 Mikrofone oben unter "
             "dem Bogen (37 cm), diagonal gegenüber. Größter Abstand 86 cm (M3–M6, M4–M5), Höhenunterschied 25 cm.",
             fontsize=8, color=TXT2)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(os.path.join(OUT, "a_mikrofone.png"), dpi=220)
    plt.close(fig)


def render_mikrofone():
    import pyvista as pv
    import render_dossier as R
    kn = R.lade("rahmenknoten")
    p = pv.Plotter(off_screen=True, window_size=(2000, 1500), lighting="none")
    p.set_background("#f4f6f8", top="#dfe7ee")
    p.add_light(pv.Light(position=(1500, -2000, 2500), focal_point=(0, 0, 0), intensity=0.85))
    p.add_light(pv.Light(position=(-2000, 1500, 1200), focal_point=(0, 0, 0), intensity=0.35))
    p.add_light(pv.Light(light_type="headlight", intensity=0.25))
    for n, m in kn:
        if any(k in n for k in R.SICHTBAR):
            p.add_mesh(m, color=R.farbe(n), smooth_shading=True, opacity=0.55 if "Solarmodul" in n or "Platte" in n else 1,
                       specular=0.2, ambient=0.15, diffuse=0.85)
    p.add_mesh(pv.Plane(center=(0, 0, -0.5), direction=(0, 0, 1), i_size=8000, j_size=8000), color="#c9d3c0",
               ambient=0.4, diffuse=0.6)
    pts = np.array(list(MIC_MM.values()))
    for (n, q) in zip(MIC_MM, pts):
        col = S2 if q[2] > 300 else S1
        p.add_mesh(pv.Sphere(radius=24, center=q), color=col, ambient=0.6, diffuse=0.4)
        p.add_mesh(pv.Sphere(radius=48, center=q), color=col, opacity=0.25, ambient=1.0, diffuse=0.0)
    p.add_point_labels(pts + np.array([0, 0, 75]), list(MIC_MM), font_size=46, bold=True, text_color="#10233f",
                       shape=None, show_points=False, always_visible=True, font_family="arial")
    c = np.array([0, 0, 220.0])
    p.camera_position = [tuple(c + np.array([2100, -650, 1150])), tuple(c), (0, 0, 1)]
    p.camera.zoom(1.25)
    p.enable_anti_aliasing("ssaa")
    p.screenshot(os.path.join(OUT, "r_mikrofone.png"))
    p.close()


def pfeil(ax, a, b, **kw):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, **kw))


def bild_peilung():
    fig = plt.figure(figsize=(11, 7.6))
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.05], hspace=0.38, wspace=0.28)

    # (1) Wellenfront erreicht zwei Mikrofone nacheinander
    a = fig.add_subplot(gs[0, 0])
    th = np.radians(35)
    u = np.array([np.sin(th), np.cos(th)])            # Richtung zur Quelle (oben rechts)
    m1, m2 = np.array([-0.6, 0.0]), np.array([0.6, 0.0])
    for k, s in enumerate(np.arange(-0.6, 2.2, 0.35)):
        n = np.array([u[1], -u[0]])
        p0 = u * s
        a.plot(*np.c_[p0 - 2.5 * n, p0 + 2.5 * n], color=S2, lw=1.4 if k else 2.2, alpha=0.9 - 0.08 * k)
    pfeil(a, tuple(u * 2.0 + np.array([0.55, 0.0])), tuple(u * 1.3 + np.array([0.55, 0.0])), color=S2, lw=1.6)
    a.text(*(u * 2.0 + np.array([0.62, 0.12])), "Schall von\nder Drohne", fontsize=8, color=S2, ha="left")
    a.plot([m1[0], m2[0]], [0, 0], color="#9aa3ad", lw=3)
    for m, nm in ((m1, "Mi"), (m2, "Mj")):
        a.scatter(*m, s=80, color=S1, zorder=3, edgecolor="white")
        a.text(m[0], -0.22, nm, ha="center", va="top", fontsize=9.5, fontweight="bold")
    # Wegunterschied: Projektion von m1 auf die Front durch m2
    fuss = m1 + u * np.dot(m2 - m1, u)
    a.plot(*np.c_[m1, fuss], color=TXT, lw=1.2, ls="--")
    a.text(*(0.5 * (m1 + fuss) + np.array([-0.08, 0.18])), "Umweg\nd · cos θ", fontsize=8, ha="right", bbox=dict(fc="white", ec="none", pad=1))
    a.text(0, -0.55, "d", ha="center", fontsize=9)
    a.text(-1.6, 1.85, "Δt = d · cos θ / c", fontsize=10.5, fontweight="bold", color=TXT, bbox=dict(fc="white", ec="none", pad=1.5))
    a.text(-1.6, 1.58, "c ≈ 343 m/s; bei d = 0,5 m\nhöchstens 1,5 ms", fontsize=7.8, color=TXT2, va="top", bbox=dict(fc="white", ec="none", pad=1.5))
    a.set_aspect("equal"); a.set_xlim(-1.7, 2.6); a.set_ylim(-0.75, 2.3); a.axis("off")
    a.set_title("① Laufzeitunterschied", fontsize=10, loc="left")

    # (2) Signale an drei Mikrofonen (simuliert) und GCC-PHAT eines Paares
    rng = np.random.default_rng(7)
    AZ, EL = 60.0, 25.0
    x = dp.signal(AZ, EL, 6.0, 1.0, rng)
    u3 = dp.richtung(AZ, EL)
    tau = -(MIC @ u3) / dp.C * 1e3
    a = fig.add_subplot(gs[0, 1])
    t0, n = 4000, 160
    t = np.arange(n) / dp.FS * 1e3
    for k, (i, col) in enumerate(((0, S2), (2, S1), (5, S3))):
        y = x[i, t0:t0 + n]
        a.plot(t, y / np.abs(x[:, t0:t0 + n]).max() * 0.42 - k, color=col, lw=1.1)
        a.text(-0.3, -k, f"M{i + 1}", ha="right", va="center", fontsize=9.5, fontweight="bold")
        a.text(t[-1] + 0.15, -k, f"{tau[i]:+.2f} ms", va="center", fontsize=7.8, color=TXT2)
    a.set_xlim(-0.9, t[-1] + 1.6); a.set_yticks([]); a.set_xlabel("Zeit [ms]")
    for s_ in ("top", "right", "left"):
        a.spines[s_].set_visible(False)
    a.set_title("② Dasselbe Geräusch, versetzt", fontsize=10, loc="left")

    a = fig.add_subplot(gs[0, 2])
    R, lags = dp.gcc(x)
    p = dp.PAARE.index((2, 5))
    a.plot(lags * 1e3, R[p], color=S1, lw=1.2)
    k = np.argmax(R[p])
    a.axvline(lags[k] * 1e3, color=S2, lw=1, ls="--")
    a.text(lags[k] * 1e3 + 0.08, R[p, k] * 0.92, f"Maximum bei\n{lags[k] * 1e3:+.2f} ms", fontsize=8, color=S2)
    a.set_xlim(-2.2, 2.2); a.set_xlabel("Verzögerung M3 gegen M6 [ms]"); a.set_yticks([])
    for s_ in ("top", "right", "left"):
        a.spines[s_].set_visible(False)
    a.set_title("③ Kreuzkorrelation findet Δt", fontsize=10, loc="left")

    # (3) SRP-PHAT-Karte: alle 15 Paare zusammen -> Richtung
    a = fig.add_subplot(gs[1, :2])
    az, el = np.meshgrid(np.arange(0, 360, 1.0), np.arange(-10, 90.1, 1.0))
    sm = dp.srp(R, lags, az, el)
    im = a.pcolormesh(az, el, sm / sm.max(), cmap="Blues", shading="auto", vmin=0.0, vmax=1)
    a0, e0 = dp.schaetze(x)
    a.scatter([a0], [e0], s=140, facecolor="none", edgecolor=S2, lw=2.2)
    a.text(a0 + 6, e0 + 7, f"Peilung {a0:.1f}° / {e0:.1f}°\n(wahr {AZ:.0f}° / {EL:.0f}°)", fontsize=8.5, color=S2,
           fontweight="bold")
    a.set_xlabel("Azimut [°] (0 = Nord, 90 = Ost)"); a.set_ylabel("Höhenwinkel [°]")
    a.set_xticks(range(0, 361, 45))
    fig.colorbar(im, ax=a, fraction=0.025, pad=0.01, label="Übereinstimmung (normiert)")
    a.set_title("④ Alle 15 Paare zusammen ergeben Richtung und Höhenwinkel (Simulation)",
                fontsize=10, loc="left")

    # (4) Netz: zwei Knoten schneiden ihre Peilstrahlen
    a = fig.add_subplot(gs[1, 2])
    kn = np.array([[0, 0], [380, 0], [190, 330]])
    dr = np.array([250, 520])
    for k, q in enumerate(kn):
        a.scatter(*q, s=70, marker="^", color=S1, zorder=3, edgecolor="white")
        v = (dr - q) / np.linalg.norm(dr - q)
        a.plot(*np.c_[q, q + v * (np.linalg.norm(dr - q) + 70)], color=S2, lw=1.2, ls="--", alpha=0.9)
        a.text(q[0], q[1] - 45, f"Knoten {k + 1}", ha="center", va="top", fontsize=8)
    a.scatter(*dr, s=150, facecolor="white", edgecolor=S2, lw=2.2, zorder=4)
    a.text(dr[0] + 30, dr[1] + 10, "Drohne", fontsize=9, color=S2, fontweight="bold")
    a.set_aspect("equal"); a.set_xlim(-120, 560); a.set_ylim(-150, 680); a.axis("off")
    a.set_title("⑤ Netz: Peilstrahlen schneiden sich", fontsize=10, loc="left")
    a.text(-110, 670, "Server: Schnittpunkt, Höhe aus\nden Höhenwinkeln, Spur (Kalman)", fontsize=7.8, color=TXT2,
           va="top")
    fig.savefig(os.path.join(OUT, "a_peilung.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)
    return a0, e0


if __name__ == "__main__":
    bild_mikrofone()
    print("Peilung", bild_peilung())
    if "--ohne-render" not in sys.argv:
        render_mikrofone()
    print("ok")
