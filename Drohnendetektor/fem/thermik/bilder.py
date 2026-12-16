"""Diagramme zur Wannen-Thermik: Temperaturfeld in der Symmetrieebene x = 0 und Akkutemperaturen je Variante."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
sys.path.insert(0, "/home/user/Simulations/sim-toolchain")
from toolchain import ccx
from auswertung import zeile

H = Path(__file__).parent
RUNS = H / "runs"
OUT = H.parents[1] / "ergebnisse"


def feld(tag):
    nodes = ccx.read_nodes(RUNS / tag / "mesh.inp")
    T = {}
    inb = False
    for l in open(RUNS / tag / "job.frd"):
        if l.startswith(" -4  NDTEMP"):
            inb, T = True, {}
            continue
        if inb:
            if l.startswith(" -3"):
                inb = False
            elif l.startswith(" -1"):
                T[int(l[3:13])] = float(l[13:25])
    ids = [i for i, p in nodes.items() if abs(p[0]) < 1e-6 and i in T]
    P = np.array([nodes[i] for i in ids])
    return P[:, 1], P[:, 2], np.array([T[i] for i in ids])


LADE = {"S1_daemm": "S1_lade_daemm", "U1_hell_daemm": "U1_hell_daemm_lade", "P1": "P1_lade", "P1_daemm": "P1_daemm_lade"}


def main():
    OUT.mkdir(exist_ok=True)
    fig = plt.figure(figsize=(15, 9.5))
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 1.5])
    for k, (tag, titel) in enumerate([
            ("S1", "Ausgangsentwurf: Wanne unter dem Modul, dunkle Platte, keine Dämmung (Sommer, Akku voll)"),
            ("P1_daemm_lade", "Empfehlung: Wanne hinterlüftet (20 mm Spalt, Deckel reflektierend), 7 mm PE-Schaum, mit Nordschild (Sommer, lädt)")]):
        ax = fig.add_subplot(gs[k, :])
        y, z, T = feld(tag)
        tri = mtri.Triangulation(y, z)
        # Dreiecke über Lücken (Luft unter der Platte außerhalb des Modells) verwerfen
        e = np.max(np.stack([np.hypot(y[tri.triangles[:, i]] - y[tri.triangles[:, j]],
                                      z[tri.triangles[:, i]] - z[tri.triangles[:, j]])
                             for i, j in ((0, 1), (1, 2), (2, 0))]), axis=0)
        tri.set_mask(e > 12)
        c = ax.tricontourf(tri, T, levels=np.arange(34, 84, 2), cmap="inferno")
        ax.set_aspect("equal")
        ax.set_xlim(-505, 5)
        ax.set_title(titel, fontsize=10)
        ax.set_xlabel("y plattenlokal [mm] (0 = First, -500 = Unterkante)")
        ax.set_ylabel("z [mm]")
        fig.colorbar(c, ax=ax, label="T [°C]", shrink=0.8)
    ax = fig.add_subplot(gs[2, :])
    varianten = [
        ("S0", "Ausgang, ohne Schild"), ("S1", "Ausgang, mit Schild"), ("S1_still", "Ausgang, Schild, windstill"),
        ("S1_daemm", "Ausgang, Schild + Dämmung"), ("U1", "Wanne versetzt"), ("U1_hell", "versetzt + helle Platte"),
        ("U1_hell_daemm", "versetzt + hell + Dämmung"), ("P1", "hinterlüftet"),
        ("P1_daemm", "hinterlüftet + Dämmung"), ("P1_heiss_daemm_lade", "hinterl. + Dämm.,\nSpalt heiß, Deckel schwarz"),
        ("P0_daemm_lade", "hinterl. + Dämm.,\nohne Schild")]
    xs = np.arange(len(varianten))
    for dx, suffix, farbe, lab in [(-0.2, "", "#c0392b", "Akku voll (kein Strom entnommen)"),
                                   (0.2, "_lade", "#2e86c1", "Akku lädt (18 % entnommen)")]:
        for i, (tag, _) in enumerate(varianten):
            t = tag if suffix == "" or tag.endswith("_lade") else LADE.get(tag, tag + suffix)
            if tag.endswith("_lade") and suffix == "":
                continue
            if not (RUNS / t / "results.json").exists():
                continue
            z = zeile(t)
            ax.bar(i + dx, z["Akku_mean"] - 35, bottom=35, width=0.38, color=farbe,
                   label=lab)
            ax.plot([i + dx] * 2, [z["Akku_min"], z["Akku_max"]], color="k", lw=1)
    ax.axhline(45, color="#2e86c1", ls="--", lw=1)
    ax.text(2.55, 45.3, "Ladegrenze LiFePO4 45 °C", ha="left", fontsize=8, color="#2e86c1", bbox=dict(fc="white", ec="none", pad=1), zorder=5)
    ax.axhline(60, color="#c0392b", ls="--", lw=1)
    ax.text(2.55, 60.3, "Betrieb/Lagerung 60 °C", ha="left", fontsize=8, color="#c0392b", bbox=dict(fc="white", ec="none", pad=1), zorder=5)
    ax.set_xticks(xs, [v[1] for v in varianten], rotation=20, fontsize=8, ha="right")
    ax.set_ylim(35, 72)
    ax.set_ylabel("Akkutemperatur [°C] (Mittel, Strich = min..max)")
    ax.set_title("Sommer: 35 °C Luft, 1000 W/m² auf Modulebene, stationär", fontsize=10)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(dict(zip(labels, handles)).values(), dict(zip(labels, handles)).keys(), fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT / "thermik_wanne.png", dpi=130)


if __name__ == "__main__":
    main()
