"""Titelbild des Investoren-Dossiers: Knoten im Vordergrund, Drohne am Himmel mit Schallwellen, weitere Knoten des
Netzes im Hintergrund mit Peilstrahlen und Funkverbindungen. Illustration (Drohne und Abstände nicht maßstäblich).
Mikrofone des Vordergrundknotens hervorgehoben; Ringe am Boden zeigen, wie die Schallwellen über die Knoten laufen.
Aufruf (CadQuery-Umgebung): python titelbild.py [--klein]  ->  bilder/r_titel.png"""
import os
import sys
import numpy as np
import pyvista as pv

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
sys.argv_ = list(sys.argv)
import render_dossier as R  # noqa: E402

KLEIN = "--klein" in sys.argv_
SIZE = (1200, 1000) if KLEIN else (2480, 2066)

kn = [(n, m) for n, m in R.lade("rahmenknoten") if any(k in n for k in R.SICHTBAR)]


MIC = np.array([(264.6, -91.6, 370.2), (-264.6, 91.6, 370.2), (264.6, -338.7, 123.0),
                (-264.6, -338.7, 123.0), (264.6, 338.7, 123.0), (-264.6, 338.7, 123.0)])   # wie peilung_skizze.py
MIC_FARBE = "#ff8a2a"


def gestrichelt(a, b, n=40, anteil=0.55):
    """Gestrichelte Linie von a nach b als Liste kurzer Linien."""
    t = np.linspace(0, 1, n + 1)
    return [pv.Line(a + (b - a) * t[i], a + (b - a) * (t[i] + (t[i + 1] - t[i]) * anteil)) for i in range(n)]


def knoten(p, dreh, s=1.0):
    out = []
    for n, m in kn:
        mm = m.rotate_z(dreh, point=(0, 0, 0), inplace=False).scale(s, inplace=False).translate(p, inplace=False)
        out.append((n, mm))
    return out


def drohne(c, s):
    """Quadcopter (Illustration): Rumpf, 4 Arme, Motoren, Rotorkreise, Kufen."""
    c = np.array(c, float)
    teile = [pv.Box(bounds=(-110, 110, -70, 70, -35, 35)).translate(c / s, inplace=False)]
    rot = []
    for a in (45, 135, 225, 315):
        r = np.radians(a)
        e = np.array([np.cos(r), np.sin(r), 0.0])
        arm = pv.Cylinder(center=c / s + e * 150, direction=e, radius=12, height=300)
        mot = pv.Cylinder(center=c / s + e * 290 + np.array([0, 0, 25]), direction=(0, 0, 1), radius=26, height=45)
        teile += [arm, mot]
        rot.append(pv.Disc(center=c / s + e * 290 + np.array([0, 0, 52]), inner=0, outer=170, normal=(0, 0, 1), c_res=60))
    for sy in (-1, 1):
        teile.append(pv.Cylinder(center=c / s + np.array([0, sy * 60, -80]), direction=(1, 0, 0), radius=7, height=260))
        for sx in (-1, 1):
            teile.append(pv.Cylinder(center=c / s + np.array([sx * 70, sy * 55, -55]), direction=(0, 0.2 * sy, 1),
                                     radius=6, height=55))
    sc = lambda m: m.scale(s, inplace=False)  # noqa: E731
    return [sc(t) for t in teile], [sc(r) for r in rot]


def main():
    p = pv.Plotter(off_screen=True, window_size=SIZE, lighting="none")
    p.set_background("#dbe9f5", top="#7fa9d6")
    p.add_light(pv.Light(position=(6000, -9000, 9000), focal_point=(0, 0, 0), intensity=1.0, color="#fff6e8"))
    p.add_light(pv.Light(position=(-8000, 4000, 3000), focal_point=(0, 0, 0), intensity=0.45, color="#dbe8ff"))
    p.add_light(pv.Light(light_type="headlight", intensity=0.3))

    # Boden: dunkle Wiese, leicht heller zum Horizont hin wirkt durch das Licht
    p.add_mesh(pv.Plane(center=(0, 30000, -0.5), direction=(0, 0, 1), i_size=200000, j_size=200000),
               color="#7d9a64", ambient=0.45, diffuse=0.6)

    # Netz: Knoten auf einem Dreiecksraster (Abstand im Bild verkürzt), Vordergrundknoten bei (0, 0)
    A = 9000.0
    orte = []
    for j in range(0, 6):
        for i in range(-4, 5):
            x = i * A + (j % 2) * A / 2
            y = j * A * np.sqrt(3) / 2
            if (x, y) != (0.0, 0.0) and -14000 < x - 0.35 * y < 30000:
                orte.append((x, y))
    orte = [(0.0, 0.0)] + orte
    rng = np.random.default_rng(3)
    for k, (x, y) in enumerate(orte):
        if k == 0:
            netze = kn
        else:
            netze = knoten((x, y, 0), float(rng.uniform(-25, 25)))
        for n, m in netze:
            p.add_mesh(m, color=R.farbe(n), smooth_shading=True, specular=0.35 if "Solarmodul" in n else 0.2,
                       specular_power=30, ambient=0.18, diffuse=0.85)
        # Erfassungsbereich je Knoten als schwacher Kreis am Boden
        p.add_mesh(pv.Polygon(center=(x, y, 3), radius=0.55 * A, n_sides=120, fill=False),
                   color="#2f78c4", opacity=0.22, line_width=2, ambient=1.0, diffuse=0.0)
    for k, (x, y) in enumerate(orte):        # Funkverbindungen zwischen Nachbarn (Netz andeuten)
        for (x2, y2) in orte[k + 1:]:
            if abs(np.hypot(x - x2, y - y2) - A) < 10:
                p.add_mesh(pv.Line((x, y, 40), (x2, y2, 40)), color="#2f78c4", opacity=0.45, line_width=2)

    # Drohne
    DR = np.array([4500.0, 8500.0, 5200.0])
    koerper, rotoren = drohne(DR, 4.5)
    for t in koerper:
        p.add_mesh(t, color="#2b3038", smooth_shading=True, specular=0.5, ambient=0.3)
    for r in rotoren:
        p.add_mesh(r, color="#4a5866", opacity=0.28, ambient=0.8, diffuse=0.2)

    # Schallwellen: Kugelschalen um die Drohne, nach unten offen gezeigt, Deckkraft nimmt mit dem Radius ab
    for k, rad in enumerate((1600, 2800, 4000, 5200, 6400)):
        sh = pv.Sphere(radius=rad, center=DR, theta_resolution=120, phi_resolution=60, start_phi=95, end_phi=175)
        p.add_mesh(sh, color="#f59a3c", opacity=0.07 - 0.009 * k, ambient=1.0, diffuse=0.0, specular=0.0)
        rim = pv.Polygon(center=DR - np.array([0, 0, rad * np.cos(np.radians(40))]),
                         radius=rad * np.sin(np.radians(40)), n_sides=160, fill=False)
        p.add_mesh(rim, color="#e8781e", opacity=0.7 - 0.11 * k, line_width=3, ambient=1.0, diffuse=0.0)

    # Peilrichtungen: nur feine, gestrichelte Linien (Richtung, kein Strahl)
    d = sorted(orte, key=lambda o: np.hypot(o[0] - DR[0], o[1] - DR[1]))[:3]
    for o in [(0.0, 0.0)] + [q for q in d if q != (0.0, 0.0)][:2]:
        a = np.array([o[0], o[1], 300.0])
        for seg in gestrichelt(a, DR, n=60 if o == (0.0, 0.0) else 45):
            p.add_mesh(seg, color="#c2601c", opacity=0.45, line_width=2, ambient=1.0, diffuse=0.0)

    # Wellenfronten am Boden: wo die Schallkugeln den Boden schneiden, laufen Ringe über die Knoten hinweg
    for k, rad in enumerate(np.arange(6000.0, 15000.0, 1200.0)):
        rb = np.sqrt(rad ** 2 - DR[2] ** 2)
        op = 0.8 * np.exp(-k / 5.0)
        p.add_mesh(pv.Polygon(center=(DR[0], DR[1], 8), radius=rb, n_sides=400, fill=False), color="#e8781e",
                   opacity=op, line_width=4, ambient=1.0, diffuse=0.0)

    # Mikrofone des Vordergrundknotens: gleiche Farbe, Kern + Lichthof + Empfangsringe zur Kamera hin
    pos_kam = np.array([-1700.0, -2500.0, 520.0])
    for m in MIC:
        p.add_mesh(pv.Sphere(radius=26, center=m), color=MIC_FARBE, ambient=0.9, diffuse=0.3, specular=0.3)
        p.add_mesh(pv.Sphere(radius=55, center=m), color=MIC_FARBE, opacity=0.35, ambient=1.0, diffuse=0.0)
        nrm = pos_kam - m
        for rr, op in ((80, 0.7), (110, 0.35)):
            p.add_mesh(pv.Polygon(center=m, radius=rr, normal=nrm, n_sides=80, fill=False), color=MIC_FARBE,
                       opacity=op, line_width=3, ambient=1.0, diffuse=0.0)

    ziel = np.array([2600.0, 5200.0, 2300.0])
    pos = pos_kam
    p.camera_position = [tuple(pos), tuple(ziel), (0, 0, 1)]
    p.camera.view_angle = 50
    p.enable_depth_peeling(number_of_peels=8)
    p.enable_anti_aliasing("ssaa")
    p.screenshot(os.path.join(R.OUT, "r_titel.png"))
    p.close()
    print("r_titel.png")


if __name__ == "__main__":
    main()
