"""Titelbild des Investoren-Dossiers: Knoten im Vordergrund, Drohne am Himmel mit Schallwellen, weitere Knoten des
Netzes mit Peillinien, Bäume, Büsche und Industriegebäude im Hintergrund. Illustration (Drohne und Abstände nicht maßstäblich).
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


def landschaft(p):
    """Bäume, Büsche und Industriegebäude (Illustration, feste Zufallsfolge)."""
    rng = np.random.default_rng(7)
    om = dict(smooth_shading=True, ambient=0.35, diffuse=0.7, specular=0.05)

    def baum(x, y, h, laub=True):
        p.add_mesh(pv.Cylinder(center=(x, y, 0.3 * h), direction=(0, 0, 1), radius=0.035 * h, height=0.6 * h),
                   color="#6b5440", **om)
        if laub:
            for _ in range(3):
                c = np.array([x, y, 0.72 * h]) + rng.normal(0, 0.09 * h, 3)
                p.add_mesh(pv.Sphere(radius=rng.uniform(0.22, 0.3) * h, center=c), color=rng.choice(
                    ["#4f7a3a", "#5c8a43", "#47703a"]), **om)
        else:
            p.add_mesh(pv.Cone(center=(x, y, 0.62 * h), direction=(0, 0, 1), height=0.85 * h, radius=0.22 * h,
                               resolution=40), color="#3e6235", **om)

    def busch(x, y, r):
        for _ in range(4):
            c = np.array([x, y, 0.45 * r]) + rng.normal(0, [0.5 * r, 0.5 * r, 0.12 * r])
            p.add_mesh(pv.Sphere(radius=rng.uniform(0.5, 0.75) * r, center=c), color=rng.choice(
                ["#5f8f45", "#6b9a4c", "#557f3f"]), **om)

    def halle(x, y, b, t, h, wand="#d4d7dc", dach="#8d949c", shed=False):
        p.add_mesh(pv.Box(bounds=(x - b / 2, x + b / 2, y - t / 2, y + t / 2, 0, h)), color=wand, **om)
        for z in (0.35 * h, 0.7 * h):           # Fensterbänder
            p.add_mesh(pv.Box(bounds=(x - 0.45 * b, x + 0.45 * b, y - t / 2 - 15, y - t / 2, z, z + 0.1 * h)),
                       color="#6f8297", **om)
        if shed:                                # Sheddach
            n = 5
            for i in range(n):
                x0 = x - b / 2 + i * b / n
                pts = np.array([[x0, y - t / 2, h], [x0 + b / n, y - t / 2, h], [x0 + b / n, y - t / 2, h + 0.25 * h]])
                prof = pv.PolyData(pts, faces=[3, 0, 1, 2]).extrude((0, t, 0), capping=True)
                p.add_mesh(prof, color=dach, **om)
        else:
            p.add_mesh(pv.Box(bounds=(x - b / 2 - 80, x + b / 2 + 80, y - t / 2 - 80, y + t / 2 + 80, h, h + 0.05 * h)),
                       color=dach, **om)

    # Industriegebiet am Horizont
    halle(-42000, 80000, 22000, 12000, 4200, shed=True)
    halle(-16000, 86000, 16000, 10000, 5200)
    halle(12000, 82000, 26000, 12000, 3800, wand="#c9cfd6", shed=True)
    halle(42000, 90000, 20000, 12000, 5800, wand="#d9d3c8")
    for x in (27000, 30200):                    # Silos
        p.add_mesh(pv.Cylinder(center=(x, 78000, 3600), direction=(0, 0, 1), radius=1400, height=7200,
                               resolution=60), color="#c3c8ce", **om)
        p.add_mesh(pv.Cone(center=(x, 78000, 7600), direction=(0, 0, 1), height=800, radius=1400, resolution=60),
                   color="#9aa1a9", **om)
    p.add_mesh(pv.Cylinder(center=(-3000, 92000, 6000), direction=(0, 0, 1), radius=450, height=12000,
                           resolution=40), color="#a5594a", **om)        # Schornstein
    # lockere Baumreihe vor dem Industriegebiet und einzelne Bäume
    for x in np.arange(-60000, 70000, 3200):
        if rng.random() < 0.55:
            baum(x + rng.uniform(-800, 800), 60000 + rng.uniform(-3000, 3000), rng.uniform(2600, 3800),
                 laub=rng.random() < 0.7)
    for x, y, h in ((-16000, 22000, 2600), (-19000, 27000, 3000), (26000, 26000, 2800), (30000, 32000, 3200),
                    (-8000, 38000, 2400)):
        baum(x, y, h)
    for x, y, r in ((-4200, 6000, 380), (-11000, 12000, 520), (16000, 6000, 420),
                    (21000, 17000, 500), (3500, 26000, 500)):
        busch(x, y, r)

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

    # Drei Detektoren: Vordergrundknoten bei (0, 0) und zwei weitere (Abstände im Bild verkürzt)
    orte = [(0.0, 0.0), (1000.0, 13500.0), (11500.0, 8500.0)]
    for k, (x, y) in enumerate(orte):
        netze = kn if k == 0 else knoten((x, y, 0), (-15.0, 20.0)[k - 1])
        for n, m in netze:
            p.add_mesh(m, color=R.farbe(n), smooth_shading=True, specular=0.35 if "Solarmodul" in n else 0.2,
                       specular_power=30, ambient=0.18, diffuse=0.85)

    landschaft(p)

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
