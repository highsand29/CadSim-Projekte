"""Kurzauswertung der Eigenformen aus job.frd (ccx-ASCII): Anteil Rand/Nabe/Platte, Art der Bewegung."""
import sys, re
import numpy as np

def lies(frd):
    X, modes, cur, mode_disp = {}, [], None, False
    for line in open(frd):
        if line.startswith("    2C"):
            cur = "nodes"; continue
        if line.startswith(" -4  DISP"):
            cur = "disp"; modes.append({}); continue
        if line.startswith(" -4"):
            cur = None; continue
        if line.startswith(" -3"):
            cur = None if cur != "nodes" else None; continue
        if line.startswith(" -1") and cur:
            nid = int(line[3:13]); v = [float(line[13+12*i:25+12*i]) for i in range(3)]
            if cur == "nodes": X[nid] = v
            else: modes[-1][nid] = v
    ids = np.array(sorted(X)); P = np.array([X[i] for i in ids])
    U = [np.array([m.get(i, [0, 0, 0]) for i in ids]) for m in modes]
    return P, U

P, U = lies(sys.argv[1])
r = np.hypot(P[:, 0], P[:, 1])
rand = (r > 155) & (P[:, 2] > -1)            # Plattenrand (Mikrofone)
mitte = (r > 95) & (r < 105) & (P[:, 2] > -1)
for k, u in enumerate(U[:6]):
    a = np.linalg.norm(u, axis=1)
    uz_r, uz_m = np.abs(u[rand, 2]).mean(), np.abs(u[mitte, 2]).mean()
    # Starrkoerper-Kippen: uz am Rand ~ linear in r -> uz(rand)/uz(mitte) ~ 1,6; Plattenbiegung > 1,6
    ang = np.degrees(np.arctan2(P[rand, 1], P[rand, 0]))
    n = np.argmax(np.abs(np.fft.rfft(u[rand, 2][np.argsort(ang)]))[:6])
    inplane = np.linalg.norm(u[rand, :2], axis=1).mean() / max(uz_r, 1e-12)
    print(f"Mode {k+1}: uz Rand/Mitte {uz_r/max(uz_m,1e-12):.2f}, Umfangsordnung n={n}, Radial-/Axialanteil Rand {inplane:.2f}")
