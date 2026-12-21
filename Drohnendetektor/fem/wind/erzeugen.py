"""Balkenmodell des Rahmen-Knotens fuer die Windlast (Toolchain, builder beamshell). Erzeugt wind_<fall>.yaml.
Geometrie aus cad/rahmenknoten.py (Mittellinien): 2 U-Rahmen Rohr D20 x 1,5 (Bogen R40 in 4 Abschnitten),
Querstreben, Scharnierlaschen 8 x 16 (Abstandsscharnier, Achse 46 mm innen), Achse D10, Spreizseile D4 (als Balken; Vorzeichen der Seilkraft pruefen).
Lagerung: 4 Fuesse (Rohrenden, z = 3) unverschieblich (Erdanker + Boden), Drehungen frei.
Vereinfachung: Scharnier biegesteif (CalculiX-Balken ohne Gelenk); Platte nicht als Tragwerk, ihre Last wirkt
ueber die 4 Plattenhalter auf die Schenkel.
Lasten (Annahmen, s. RAHMENKNOTEN.md): Boeengeschwindigkeitsdruck q_p = 0,65 kN/m2 (Windzone 2 Binnenland,
h <= 10 m, DIN EN 1991-1-4/NA vereinfacht), Platte c = 1,2 normal zur Platte (0,25 m2), Rohre c = 1,2.
Eigengewicht Rahmen ueber Dichte, Platte + Modul + Wanne + Gitter 3,6 kg (volle Platte, 6 x 26650) an den Plattenhaltern."""
import json, os
import numpy as np

S = np.sqrt(0.5)
L_F, C_ACH, X_L, R_B, S_Q = 610.0, 0.0, 262.0, 40.0, 12.0 + 500.0 + 10.0
A_ACH = 46.0
H_A = S * (L_F + C_ACH - A_ACH)
P_S = np.array([0.0, -C_ACH * S - A_ACH * S, S * L_F])
Q_P, C_F = 0.65e-3, 1.2                       # N/mm2, -
S_FUSS = L_F - 3.0 / S


def welt(x, yl, zl=0.0, nord=False):
    p = P_S + np.array([x, yl * S - zl * S, yl * S + zl * S])
    return [float(-p[0]), float(-p[1]), float(p[2])] if nord else [float(p[0]), float(p[1]), float(p[2])]


def u_rahmen(nord):
    pts = [(X_L, -S_FUSS), (X_L, -R_B)]
    for th in np.linspace(0, 90, 5)[1:]:
        pts.append((X_L - R_B + R_B * np.cos(np.radians(th)), -R_B + R_B * np.sin(np.radians(th))))
    pts += [(200.0, 0.0), (-180.0, 0.0)]          # Laschenanschluesse als Stuetzpunkte
    for th in np.linspace(90, 180, 5)[1:]:
        pts.append((-(X_L - R_B) + R_B * np.cos(np.radians(th)), -R_B + R_B * np.sin(np.radians(th))))
    pts.append((-X_L, -S_FUSS))
    return [welt(x, y, nord=nord) for x, y in pts]


rahmen = [u_rahmen(False), u_rahmen(True),
          [welt(-X_L, -S_Q), welt(-150, -S_Q), welt(150, -S_Q), welt(X_L, -S_Q)],
          [welt(-X_L, -S_Q, nord=True), welt(-150, -S_Q, nord=True), welt(150, -S_Q, nord=True), welt(X_L, -S_Q, nord=True)]]
# Schenkel an den Querstreben und Lastpunkten teilen (gemeinsame Punkte fuer fragment)
laschen = [[welt(x, 0), welt(x, C_ACH, -A_ACH)] for x in (200.0, -180.0)] + \
          [[welt(x, 0, nord=True), welt(x, C_ACH, -A_ACH, nord=True)] for x in (200.0, -180.0)]
achse = [[-215.0, 0.0, float(H_A)]] + [[x, 0.0, float(H_A)] for x in (-200.0, -180.0, 180.0, 200.0)] + [[215.0, 0.0, float(H_A)]]
seile = [[welt(x, -S_Q), welt(-x, -S_Q, nord=True)] for x in (-150.0, 150.0)]
fuesse = [welt(sx * X_L, -S_FUSS, nord=n) for sx in (1, -1) for n in (False, True)]
halter = [welt(sx * X_L, yk) for sx in (1, -1) for yk in (-150.0, -400.0)]
n_s = np.array([0, -S, S])

# Lasten
F_PL = C_F * Q_P * 500 * 500                 # Platte, normal
G_PL = 3.6 * 9.81                            # Platte, Modul 32 Wp, Wanne mit 6 x 26650, Gitter (PUFFER.md)
A_R_Y = (2 * (2 * (X_L - R_B) + 2 * X_L) * 20 + 4 * 610 * S * 20)   # Rohre quer zum Wind aus N/S [mm2]
A_R_X = 4 * 610 * 20                                                 # Schenkel bei Seitenwind
F_RY, F_RX = C_F * Q_P * A_R_Y, C_F * Q_P * A_R_X
mitte_schenkel = [welt(sx * X_L, -300, nord=n) for sx in (1, -1) for n in (False, True)]


def items(pkte, F):
    return [p + [float(f) for f in F] for p in pkte]


FAELLE = {
    "G": [],
    "WS": items(halter, -n_s * F_PL / 4) + items(mitte_schenkel, [0, F_RY / 4, 0]),     # Wind aus Sueden (nach +y)
    "WN": items(halter, n_s * F_PL / 4) + items(mitte_schenkel, [0, -F_RY / 4, 0]),     # aus Norden, Sog/Abheben
    "WO": items(mitte_schenkel, [-F_RX / 4, 0, 0]),                                      # aus Osten (nach -x)
}
H = os.path.dirname(os.path.abspath(__file__))
for fall, wl in FAELLE.items():
    for seil in (True, False):
        cfg = {
            "case": f"rahmen_wind_{fall}{'' if seil else '_ohne_seil'}", "type": "step_static", "solver": "pardiso",
            "material_temperature_C": 20,
            "geometry": {"builder": "beamshell", "beams":
                [{"name": f"Rahmen{i}", "material": "Al6061", "section": {"type": "pipe", "D": 20.0, "t": 1.5},
                  "curves": {"polyline": pl}} for i, pl in enumerate(rahmen)] +
                [{"name": f"Lasche{i}", "material": "S355", "section": {"type": "rect", "a": 8.0, "b": 16.0},
                  "orientation": [1, 0, 0], "curves": {"polyline": pl}} for i, pl in enumerate(laschen)] +
                [{"name": "Achse", "material": "X5CrNi18-10", "section": {"type": "circ", "D": 10.0},
                  "curves": {"polyline": achse}}] +
                ([{"name": f"Seil{i}", "material": "X5CrNi18-10", "section": {"type": "circ", "D": 4.0},
                   "curves": {"polyline": pl}} for i, pl in enumerate(seile)] if seil else [])},
            "mesh": {"h_beam": 15.0},
            "node_sets": {**{f"Fuss{i}": {"point": p} for i, p in enumerate(fuesse)},
                          **{f"Last{i}": {"point": p} for i, p in enumerate(halter + mitte_schenkel)}},
            "mech": {"fixed": [{"faces": [f"Fuss{i}" for i in range(4)], "dofs": [1, 2, 3]}],
                     "loads": [{"type": "gravity", "g_mm_s2": 9810, "direction": [0, 0, -1]},
                               {"type": "point_forces", "radius_mm": 3,
                                "items": items(halter, [0, 0, -G_PL / 4]) + wl}],
                     "report_faces": [f"Fuss{i}" for i in range(4)]},
            "checks": {"safety_factor": 1.5, "min_scaled_jacobian": 0.3},
        }
        open(os.path.join(H, f"wind_{fall}{'' if seil else '_ohne_seil'}.yaml"), "w").write(json.dumps(cfg, indent=1).replace("1e-06", "1.0e-6"))
print(f"Platte {F_PL:.0f} N normal, Rohre N/S {F_RY:.0f} N, Seitenwind {F_RX:.0f} N, Gewicht Platte {G_PL:.0f} N")
print("Fuesse", fuesse)
