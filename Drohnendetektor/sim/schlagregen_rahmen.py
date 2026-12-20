"""Schlagregen auf die Wanneneinheit des Rahmen-Knotens (cad/rahmenknoten.step), Verfahren wie schlagregen.py:
geometrische Strahlverfolgung gegen die Regenrichtung. Varianten: ohne Regenhaube, mit Regenhaube (wie im Modell),
verlaengerte Haube. Bezug: 'ohne Haube' bei gleicher Regenrichtung; zum Vergleich der Klapp-Knoten aus
ergebnisse/schlagregen.md. Zusaetzlich Regen von Sueden und Osten (offene Seiten des Dreiecks).
Ausgabe: ergebnisse/schlagregen_rahmen.md/.png. Aufruf: python schlagregen_rahmen.py"""
import os, re
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from schlagregen import dreiecke, verfeinern, getroffen, ZIEL, INNEN, AZ

HIER = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HIER, "..", "cad")
OUT = os.path.join(HIER, "..", "ergebnisse")
RICHT = [("N", 30), ("N", 45), ("N", 60), ("NW", 45), ("NW", 60), ("W", 45), ("W", 60), ("O", 60)]
S = np.sqrt(0.5)


def lade():
    namen = [re.split(r"\s+", l.strip())[1] for l in open(os.path.join(CAD, "rahmenknoten_teile.txt"))]
    sol = cq.importers.importStep(os.path.join(CAD, "rahmenknoten.step")).val().Solids()
    assert len(sol) == len(namen)
    return list(zip(namen, sol))


def main():
    teile = lade()
    haube = next(s for n, s in teile if n == "Regenhaube")
    hind = [dreiecke(s, 1.5) for n, s in teile if not any(k in n for k in INNEN) and n != "Regenhaube"]
    SPALT_T = ("Reflexfolie", "Wannendeckel", "Haltedom", "Wannendichtung")
    zl = [(verfeinern(dreiecke(s, 0.5)), any(k in n for k in SPALT_T)) for n, s in teile if any(k in n for k in ZIEL)]
    ziel = np.concatenate([z for z, _ in zl])
    imspalt = np.concatenate([np.full(len(z), f) for z, f in zl])
    c = ziel.mean(1)
    nv = np.cross(ziel[:, 1] - ziel[:, 0], ziel[:, 2] - ziel[:, 0])
    A = 0.5 * np.linalg.norm(nv, axis=1); nv = nv / (2 * A[:, None])
    # verlaengerte Haube: 30 mm weiter in den Innenraum (Plattennormale nach innen = (0, S, -S))
    lang = haube.fuse(haube.translate(cq.Vector(0, 30 * S, -30 * S)))
    VAR = {"ohne Regenhaube": [], "Regenhaube (Modell)": [dreiecke(haube, 0.5)],
           "Haube 30 mm tiefer": [dreiecke(lang, 0.5)]}
    erg = {}
    for vn, extra in VAR.items():
        T = np.concatenate(hind + extra)
        for von, th in RICHT:
            az = np.radians(AZ[von]); t = np.radians(th)
            gegen = np.cos(t) * np.array([0, 0, 1.0]) + np.sin(t) * np.array([np.sin(az), np.cos(az), 0.0])
            cosi = nv @ gegen
            sel = cosi > 1e-6
            nass = ~getroffen(c[sel] + 0.05 * nv[sel], gegen, T)
            w = (A[sel] * cosi[sel]) * nass
            erg[(vn, von, th)] = (w.sum(), c[sel][nass], w[imspalt[sel]].sum())
            print(f"{vn:22s} {von:2s} {th}: {erg[(vn, von, th)][0]/100:7.1f} cm2")
    L = ["| Variante | " + " | ".join(f"{v} {t}°" for v, t in RICHT) + " |", "|---|" + "---|" * len(RICHT)]
    for vn in VAR:
        z = []
        for von, th in RICHT:
            q0, q, qs = erg[("ohne Regenhaube", von, th)][0], erg[(vn, von, th)][0], erg[(vn, von, th)][2]
            z.append((f"{q/100:.0f} cm² ({100*q/q0:.0f} %)" if q0 > 0 else f"{q/100:.0f} cm²") + f", Spalt {qs/100:.0f}")
        L.append(f"| {vn} | " + " | ".join(z) + " |")
    txt = "\n".join(L)
    open(os.path.join(OUT, "schlagregen_rahmen.md"), "w").write(
        "# Schlagregen auf die Wanneneinheit, Rahmen-Knoten (sim/schlagregen_rahmen.py)\n\n"
        "Projizierte beregnete Fläche der Wanneneinheit (Wanne, Dichtung, Deckel, Folie, Dome, Druckausgleich); "
        "in Klammern bezogen auf 'ohne Regenhaube' bei gleicher Richtung; 'Spalt' = davon im Lüftungsspalt (Deckel, Reflexfolie, Dome, Dichtung) in cm²; der Rest trifft die dichte Außenseite der Wanne. Winkel = Neigung des Regens gegen die "
        "Senkrechte (30° ca. 3 m/s, 45° ca. 5 m/s, 60° ca. 8 m/s Wind).\n\n" + txt + "\n")
    print(txt)
    fig, axs = plt.subplots(1, len(VAR), figsize=(16, 5.2), sharey=True)
    alle = np.concatenate(hind)
    for ax, vn in zip(axs, VAR):
        ax.scatter(alle.mean(1)[:, 1], alle.mean(1)[:, 2], s=0.2, c="#cccccc")
        for e in VAR[vn]:
            ax.scatter(e.mean(1)[:, 1], e.mean(1)[:, 2], s=1, c="#8c8c8c")
        ax.scatter(c[:, 1], c[:, 2], s=0.3, c="#2ca02c")
        for (von, th), col in ((("N", 45), "#1f77b4"), (("N", 60), "#d62728")):
            p = erg[(vn, von, th)][1]
            ax.scatter(p[:, 1], p[:, 2], s=1.5, c=col, label=f"nass bei {von} {th}°")
        ax.set_title(vn, fontsize=10); ax.set_aspect("equal"); ax.set_xlim(-480, 480); ax.set_ylim(-20, 470)
        ax.set_xlabel("y [mm] (Norden rechts)")
    axs[0].set_ylabel("z [mm]"); axs[0].legend(fontsize=8, loc="upper left")
    fig.suptitle("Rahmen-Knoten, Schlagregen von Norden: beregnete Stellen der Wanneneinheit (grün trocken), Seitenansicht")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "schlagregen_rahmen.png"), dpi=120)


if __name__ == "__main__":
    main()
