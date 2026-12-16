"""Schlagregen auf die Elektronikwanne des Klapp-Knotens: geometrische Strahlverfolgung auf dem CAD-Modell.

Regen faellt geradlinig mit Neigung theta gegen die Senkrechte aus Himmelsrichtung 'von' (tan theta = Wind /
Fallgeschwindigkeit; Tropfen 1-2 mm fallen 4-6 m/s: 30 Grad ~ 3 m/s, 45 Grad ~ 5 m/s, 60 Grad ~ 8 m/s Wind).
Ziel: alle Aussenflaechen der Wanneneinheit (Wanne, Dichtung, Deckel, Reflexfolie, Haltedome, Druckausgleich).
Fuer jedes Flaechenstueck (<= 25 mm2) wird ein Strahl gegen die Regenrichtung verfolgt; trifft er kein Bauteil,
ist das Stueck nass. Kennzahl: Regenmenge auf die Wanneneinheit = Summe Flaeche x cos(Einfall) der nassen Stuecke,
bezogen auf die Variante ohne Platte (gleiche Regenrichtung), dazu der nasse Flaechenanteil.
Nicht modelliert: Spritzwasser, Wind-Umstroemung (Tropfen folgen der Stroemung nicht exakt), Ablaufwasser von der
Platte, Schnee. Die Rechnung zeigt also nur, welche Teile direkt beregnet werden.

Varianten der Nordplatte (in Buegelkoordinaten wie klappknoten.SCHILD: halbe Breite, Beginn/Ende entlang Buegel ab
Achse, Versatz nach innen, Dicke). Eingabe: cad/klappknoten.step (aufgeklappt). Ausgabe: ergebnisse/schlagregen.md/.png
Aufruf: python schlagregen.py
"""
import os, re, sys
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HIER = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HIER, "..", "cad")
OUT = os.path.join(HIER, "..", "ergebnisse")
S = np.sqrt(0.5)
H = 500 * S + 6 * S
BETA = np.degrees(np.arcsin((H - 10) / 520))
ZIEL = ("Elektronikwanne", "Wannendichtung", "Wannendeckel", "Reflexfolie", "Haltedom", "Druckausgleich")
INNEN = ("Akku", "Heizfolie", "NTC", "Hauptplatine", "Abstandsbolzen", "STM32", "SX1262", "ESP32", "MPPT",
         "Pruef_Lautsprecher", "Daemmung", "Akkuunterlage", "Rohreinsatz", "O_Ring", "Verguss", "Membran",
         "Dichtung", "Mikrofonplatine", "MEMS", "Nordschild", "Schildhalter", "Erdanker")
VARIANTEN = {  # name: (halbe Breite, s0, s1, Versatz, Dicke) oder None
    "ohne Platte": None,
    "innen versetzt: s 60-260": (240.0, 60.0, 260.0, 65.0, 3.0),
    "gross (bisher): s 90-430": (240.0, 90.0, 430.0, 65.0, 3.0),
    "Rohrebene: s 15-120": (240.0, 15.0, 120.0, 12.0, 3.0),
    "Rohrebene: s 15-180": (240.0, 15.0, 180.0, 12.0, 3.0),
    "Rohrebene: s 15-260": (240.0, 15.0, 260.0, 12.0, 3.0),
}
RICHTUNGEN = [("N", 30), ("N", 45), ("N", 60), ("NW", 45), ("NW", 60), ("W", 45), ("W", 60)]
AZ = {"N": 0.0, "NW": -45.0, "W": -90.0, "NO": 45.0, "O": 90.0}   # x = Ost, y = Nord


def lade():
    namen = [re.split(r"\s+", l.strip())[1] for l in open(os.path.join(CAD, "klappknoten_teile.txt"))]
    sol = cq.importers.importStep(os.path.join(CAD, "klappknoten.step")).val().Solids()
    assert len(sol) == len(namen)
    return list(zip(namen, sol))


def dreiecke(s, tol=1.0):
    v, t = s.tessellate(tol, 0.4)
    P = np.array([[p.x, p.y, p.z] for p in v])
    return P[np.array(t)]


def buegel_platte(par):
    """Nordplatte als Quader (Buegelkoordinaten -> Welt) wie klappknoten.buegel_lok."""
    hb, s0, s1, d, ts = par
    b = cq.Solid.makeBox(2 * hb, s1 - s0, ts, cq.Vector(-hb, s0, -d - ts))
    return b.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -BETA).translate(cq.Vector(0, 0, H))


def verfeinern(T, amax=25.0):
    out = [T]
    fertig = []
    while out:
        T = out.pop()
        a = 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
        fertig.append(T[a <= amax])
        G = T[a > amax]
        if len(G):
            m01, m12, m20 = (G[:, 0] + G[:, 1]) / 2, (G[:, 1] + G[:, 2]) / 2, (G[:, 2] + G[:, 0]) / 2
            out.append(np.concatenate([np.stack(x, 1) for x in ((G[:, 0], m01, m20), (m01, G[:, 1], m12),
                                                                  (m20, m12, G[:, 2]), (m01, m12, m20))]))
    return np.concatenate(fertig)


def getroffen(O, d, T, chunk=400):
    """Moeller-Trumbore: welche Strahlen O + t d (t > 0) treffen eines der Dreiecke T."""
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    p = np.cross(d, e2)
    det = np.einsum("ij,ij->i", e1, p)
    ok = np.abs(det) > 1e-12
    e1, e2, T0, p, det = e1[ok], e2[ok], T[ok, 0], p[ok], det[ok]
    inv = 1 / det
    hit = np.zeros(len(O), bool)
    for i in range(0, len(O), chunk):
        s = O[i:i + chunk, None, :] - T0[None]
        u = np.einsum("ijk,jk->ij", s, p) * inv
        q = np.cross(s, e1[None])
        v = (q @ d) * inv
        t = np.einsum("ijk,jk->ij", q, e2) * inv
        hit[i:i + chunk] = ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)).any(1)
    return hit


def main():
    teile = lade()
    hind = [dreiecke(s, 1.5) for n, s in teile if not any(k in n for k in INNEN)]
    ziel = np.concatenate([verfeinern(dreiecke(s, 0.5)) for n, s in teile if any(k in n for k in ZIEL)])
    c = ziel.mean(1)
    nv = np.cross(ziel[:, 1] - ziel[:, 0], ziel[:, 2] - ziel[:, 0])
    A = 0.5 * np.linalg.norm(nv, axis=1); nv = nv / (2 * A[:, None])
    print(f"{len(ziel)} Zielstuecke ({A.sum() / 100:.0f} cm2), {sum(len(h) for h in hind)} Hindernis-Dreiecke")
    erg = {}
    for vname, par in VARIANTEN.items():
        T = np.concatenate(hind + ([dreiecke(buegel_platte(par), 1.0)] if par else []))
        for von, th in RICHTUNGEN:
            az = np.radians(AZ[von]); t = np.radians(th)
            hor = np.array([np.sin(az), np.cos(az), 0.0])            # Herkunft (horizontal)
            gegen = np.cos(t) * np.array([0, 0, 1.0]) + np.sin(t) * hor  # vom Ziel zum Himmel
            cosi = nv @ gegen
            sel = cosi > 1e-6
            O = c[sel] + 0.05 * nv[sel]
            nass = ~getroffen(O, gegen, T)
            q = (A[sel] * cosi[sel])[nass].sum()
            erg[(vname, von, th)] = (q, A[sel][nass].sum() / A.sum(), c[sel][nass])
            print(f"{vname:26s} {von:2s} {th:2d} Grad: Regen {q / 100:8.1f} cm2 (projiziert), nass {erg[(vname, von, th)][1]*100:5.1f} %")
    # Tabelle
    L = ["| Nordplatte | " + " | ".join(f"{v} {t} Grad" for v, t in RICHTUNGEN) + " |", "|---|" + "---|" * len(RICHTUNGEN)]
    for vname in VARIANTEN:
        z = []
        for von, th in RICHTUNGEN:
            q0 = erg[("ohne Platte", von, th)][0]
            q, f, _ = erg[(vname, von, th)]
            z.append(f"{q / 100:.0f} cm² ({100 * q / q0:.0f} %)" if q0 > 0 else "0")
        L.append(f"| {vname} | " + " | ".join(z) + " |")
    txt = "\n".join(L)
    open(os.path.join(OUT, "schlagregen.md"), "w").write(
        "# Schlagregen auf die Wanneneinheit (sim/schlagregen.py)\n\nProjizierte beregnete Flaeche, in Klammern bezogen "
        "auf 'ohne Platte' bei gleicher Regenrichtung.\n\n" + txt + "\n")
    print(txt)
    # Bild: nasse Stuecke in der Seitenansicht fuer N 45 Grad
    fig, axs = plt.subplots(2, (len(VARIANTEN) + 1) // 2, figsize=(15, 8.5), sharey=True)
    axs = axs.ravel()
    alle = np.concatenate([h for h in hind])
    for ax, vname in zip(axs, VARIANTEN):
        ax.scatter(alle.mean(1)[:, 1], alle.mean(1)[:, 2], s=0.2, c="#cccccc")
        if VARIANTEN[vname]:
            P = dreiecke(buegel_platte(VARIANTEN[vname]), 2.0).reshape(-1, 3)
            i0, i1 = np.argmin(P[:, 1]), np.argmax(P[:, 1])
            ax.plot(P[[i0, i1], 1], P[[i0, i1], 2], "-", color="#9467bd", lw=3, label="Nordplatte")
        ax.scatter(c[:, 1], c[:, 2], s=0.3, c="#2ca02c")
        for (von, th), col in ((("N", 45), "#1f77b4"), (("N", 60), "#d62728")):
            pts = erg[(vname, von, th)][2]
            ax.scatter(pts[:, 1], pts[:, 2], s=1.5, c=col, label=f"nass bei {von} {th} Grad")
        ax.set_title(vname, fontsize=9); ax.set_aspect("equal"); ax.set_xlim(-380, 420); ax.set_ylim(-20, 420)
        ax.set_xlabel("y [mm] (Norden rechts)")
    axs[0].set_ylabel("z [mm]"); axs[3].legend(fontsize=7, loc="upper left")
    fig.suptitle("Schlagregen von Norden: beregnete Stellen der Wanneneinheit (gruen trocken, blau/rot nass), Seitenansicht")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "schlagregen.png"), dpi=120)


if __name__ == "__main__":
    main()
