"""SPICE (ngspice): Taktflanke am Mikrofon hinter Serienwiderstand und Cat5e-Kabel (100 Ohm, 5 ns/m).
Ein GP-Ausgang (Ri 25..50 Ohm angenommen, 2 ns Flanke) speist zwei Kabel, am Ende je 15 pF. ICS-43434: Flanke 10-90 % <= 25 ns."""
import os
import subprocess
import tempfile
import numpy as np


def lauf(rs, ri, l):
    n = f"""takt
V1 a 0 PULSE(0 3.3 20n 2n 2n 238n 480n)
Ri a g {ri}
Cg g 0 10p
R1 g b {rs}
R2 g c {rs}
T1 b 0 m1 0 Z0=100 TD={5 * l}n
T2 c 0 m2 0 Z0=100 TD={3 * l}n
C1 m1 0 15p
C2 m2 0 15p
.tran 0.1n 520n
.control
run
wrdata o.txt v(m1) v(m2)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "a.cir"), "w").write(n)
        subprocess.run(["ngspice", "-b", "a.cir"], cwd=d, capture_output=True)
        o = np.loadtxt(os.path.join(d, "o.txt"))
    t, erg = o[:, 0] * 1e9, []
    for v in (o[:, 1], o[:, 3]):
        a = t < 250
        erg.append((t[a][np.argmax(v[a] > 2.97)] - t[a][np.argmax(v[a] > 0.33)], v.max(), v.min()))
    e = np.array(erg)
    return e[:, 0].max(), e[:, 1].max(), e[:, 2].min()


if __name__ == "__main__":
    print("| Kabel m | Rs Ω | Ri Ω | Flanke ns | Spitze V | Minimum V |\n|---|---|---|---|---|---|")
    for l in (1.0, 1.5):
        for rs in (0.1, 33, 68, 100):
            for ri in (25, 50):
                f, hi, lo = lauf(rs, ri, l)
                print(f"| {l} | {rs:.0f} | {ri} | {f:.1f} | {hi:.2f} | {lo:.2f} |")
