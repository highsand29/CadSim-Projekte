"""Auswertung der Windlast-Laeufe (runs/<fall>): Fusskraefte je Fuss (job.dat), Spannungen je Bauteil (results.json),
groesste Verschiebung (job.vtu). Ausgabe: ../../ergebnisse/windlast_rahmen.md. Aufruf: python auswertung.py"""
import json, os, re
import numpy as np
import pyvista as pv

H = os.path.dirname(os.path.abspath(__file__))
FUSS = {"FUSS0": "Süd-Ost", "FUSS2": "Süd-West", "FUSS3": "Nord-Ost", "FUSS1": "Nord-West"}
FAELLE = [("G", "Eigengewicht"), ("WS", "Wind aus Süden + G"), ("WN", "Wind aus Norden + G"), ("WO", "Wind aus Osten + G")]
K_KUESTE = 0.95 / 0.65   # Windzone 4 Binnenland bzw. Kueste: q_p ca. 0,95 kN/m2 statt 0,65


def fusskraefte(run):
    t = open(os.path.join(H, "runs", run, "job.dat")).read()
    out = {}
    for m in re.finditer(r"forces \(fx,fy,fz\) for set (FUSS\d) and time.*?\n\s*\n((?:\s+\d+.*\n)+)", t):
        out[m.group(1)] = np.sum([[float(x) for x in l.split()[1:4]] for l in m.group(2).strip().splitlines()], axis=0)
    return out


def umax(run):
    m = pv.read(os.path.join(H, "runs", run, "job.vtu"))
    k = next(k for k in m.point_data if k.upper().startswith("U") or "DISP" in k.upper())
    return float(np.linalg.norm(m.point_data[k][:, :3], axis=1).max())


L = ["| Lastfall | " + " | ".join(f"Fuß {v}: Fx / Fy / Fz [N]" for v in FUSS.values()) + " | größte Zugkraft im Anker [N] | Spreizkraft je Seite [N] |",
     "|---|" + "---|" * (len(FUSS) + 2)]
S = ["| Lastfall | Rahmen Süd σ_v p99 / max [MPa] | Rahmen Nord | Querstreben | Laschen | Achse | größte Verschiebung [mm] |",
     "|---|---|---|---|---|---|---|"]
for run, titel in FAELLE:
    F = fusskraefte(run)
    zug = max(0.0, -min(F[k][2] for k in F))
    spreiz = 0.5 * ((F["FUSS3"][1] + F["FUSS1"][1]) - (F["FUSS0"][1] + F["FUSS2"][1])) / 2
    L.append(f"| {titel} | " + " | ".join(f"{F[k][0]:.0f} / {F[k][1]:.0f} / {F[k][2]:.0f}" for k in FUSS) +
             f" | {zug:.0f} | {abs(spreiz):.0f} |")
    r = json.load(open(os.path.join(H, "runs", run, "results.json")))
    st = r["results"]["stress_by_layer"]
    f = lambda ks: (max(st[k]["vm_p99_MPa"] for k in ks), max(st[k]["vm_max_MPa"] for k in ks))  # noqa: E731
    z = [f(["Rahmen0"]), f(["Rahmen1"]), f(["Rahmen2", "Rahmen3"]), f([f"Lasche{i}" for i in range(4)]), f(["Achse"])]
    S.append(f"| {titel} | " + " | ".join(f"{a:.0f} / {b:.0f}" for a, b in z) + f" | {umax(run):.2f} |")
N = ["| Netz h_beam [mm] | Rahmen Süd σ_v max [MPa] | größte Verschiebung [mm] |", "|---|---|---|"]
for run, h in (("WN_h30", 30), ("WN", 15), ("WN_h7.5", 7.5)):
    st = json.load(open(os.path.join(H, "runs", run, "results.json")))["results"]["stress_by_layer"]
    N.append(f"| {h} | {st['Rahmen0']['vm_max_MPa']:.1f} | {umax(run):.3f} |")
txt = ("# Windlast Rahmen-Knoten (fem/wind, Toolchain beamshell)\n\nBöengeschwindigkeitsdruck q_p = 0,65 kN/m² "
       "(Windzone 2 Binnenland, h ≤ 10 m), Platte c = 1,2 (195 N normal), Rohre c = 1,2. Lagerung: 4 Füße "
       "unverschieblich (Erdanker), ohne Spreizseil, Scharnier biegesteif. Reaktionen = Kraft des Bodens auf den Fuß "
       "(Fz < 0: Anker auf Zug). Für Windzone 4 bzw. Küste (q_p ≈ 0,95 kN/m²) Windanteile × "
       f"{K_KUESTE:.2f}.\n\n## Fußkräfte\n\n" + "\n".join(L) + "\n\n## Spannungen und Verformung\n\n" + "\n".join(S) +
       "\n\n## Netzstudie (Wind aus Norden)\n\n" + "\n".join(N) + "\n")
open(os.path.join(H, "..", "..", "ergebnisse", "windlast_rahmen.md"), "w").write(txt)
print(txt)
