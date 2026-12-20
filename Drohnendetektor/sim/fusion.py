"""Server-Fusion: Triangulation aus Peilungen mehrerer Knoten, Spurverfolgung, LoRa-Funkzeit.

1. Monte-Carlo-Triangulation: Knoten im Quadratraster (Abstand A), Drohne in 50 m Höhe an zufälliger
   Stelle. Jeder Knoten im Erfassungsradius R liefert Azimut und Elevation. Fehler je Knoten:
     - Peilfehler aus sim/doa_pipeline.py: am Rand von R etwa 1,4° Az / 2,3° El (SNR -12 dB),
       näher dran ~ (r/R)^2 kleiner (Fehler ~ 1/SNR, SNR ~ 1/r^2), Untergrenze 0,1°.
     - Nordfehler des Knotens (Magnetometer oder Einmessung), konstant je Knoten.
     - Neigungsfehler (Beschleunigungssensor) 0,3°.
   Schätzung: gewichteter kleinster Abstand zu allen Peilstrahlen (lineares LS, 1 Iteration Gewichte).
2. Spur: Drohne fliegt 15 m/s geradeaus, Knoten melden alle 2 s, Kalman (konstante Geschwindigkeit).
3. LoRa: Funkzeit nach Semtech AN1200.13 für die Nachrichten des Protokolls, Duty-Cycle EU868.
Ausgabe: ergebnisse/fusion.md und fusion.png.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
R_ERF = 310.0
H_DROHNE = 50.0
H_KNOTEN = 0.25
SIG_AZ_RAND, SIG_EL_RAND = 1.4, 2.3


def richtung(az, el):
    az, el = np.radians(az), np.radians(el)
    return np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], -1)


def peilungen(knoten, p, nord, rng):
    d = p[None, :] - knoten
    r = np.linalg.norm(d[:, :2], axis=1)
    sicht = np.linalg.norm(d, axis=1) < R_ERF
    az = np.degrees(np.arctan2(d[:, 0], d[:, 1]))
    el = np.degrees(np.arctan2(d[:, 2], r))
    q = (np.linalg.norm(d, axis=1) / R_ERF) ** 2
    sa = np.maximum(0.1, SIG_AZ_RAND * q) / np.maximum(np.cos(np.radians(el)), 0.2)
    se = np.maximum(0.1, SIG_EL_RAND * q)
    az_m = az + rng.normal(0, 1, len(az)) * sa + nord
    el_m = el + rng.normal(0, 1, len(el)) * np.hypot(se, 0.3)
    return sicht, az_m, el_m, np.hypot(sa, 0.5), se


def trianguliere(k, az, el, s_ang, d_schaetz=None):
    """Punkt mit minimaler gewichteter Abstandsquadratsumme zu den Strahlen."""
    u = richtung(az, el)
    A = np.zeros((3, 3))
    b = np.zeros(3)
    for i in range(len(k)):
        dist = 150.0 if d_schaetz is None else max(d_schaetz[i], 5.0)
        w = 1.0 / (np.radians(s_ang[i]) * dist) ** 2
        P = np.eye(3) - np.outer(u[i], u[i])
        A += w * P
        b += w * P @ k[i]
    return np.linalg.solve(A, b)


def raster(a, n=11):
    g = (np.arange(n) - n // 2) * a
    X, Y = np.meshgrid(g, g)
    return np.c_[X.ravel(), Y.ravel(), np.full(X.size, H_KNOTEN)]


def mc_triangulation(a, sig_nord, n=3000, seed=2):
    rng = np.random.default_rng(seed)
    k = raster(a)
    nord = rng.normal(0, sig_nord, len(k))
    fehler, fehler_h, anz = [], [], []
    for _ in range(n):
        p = np.r_[rng.uniform(-a, a, 2), H_DROHNE]
        sicht, az, el, sa, se = peilungen(k, p, nord, rng)
        anz.append(sicht.sum())
        if sicht.sum() < 2:
            continue
        s = np.hypot(sa, se)[sicht]
        x = trianguliere(k[sicht], az[sicht], el[sicht], s)
        x = trianguliere(k[sicht], az[sicht], el[sicht], s, np.linalg.norm(x - k[sicht], axis=1))
        fehler.append(np.linalg.norm(x[:2] - p[:2]))
        fehler_h.append(abs(x[2] - p[2]))
    anz = np.array(anz)
    return dict(anz_mittel=anz.mean(), p2=(anz >= 2).mean(), p3=(anz >= 3).mean(),
                f50=np.median(fehler), f90=np.percentile(fehler, 90), h50=np.median(fehler_h),
                h90=np.percentile(fehler_h, 90))


def spur(a=350.0, sig_nord=1.0, dt=2.0, v=15.0, latenz=1.5, seed=3):
    """Gerader Überflug, Kalman mit konstanter Geschwindigkeit auf den Triangulationen."""
    rng = np.random.default_rng(seed)
    k = raster(a)
    nord = rng.normal(0, sig_nord, len(k))
    t = np.arange(0, 200, dt)
    wahr = np.c_[-1500 + v * t, -100 + 0.3 * v * t, np.full(len(t), H_DROHNE)]
    x = np.zeros(6)
    P = np.eye(6) * 1e6
    F = np.eye(6)
    F[:3, 3:] = np.eye(3) * dt
    q = 1.0  # m/s^2 Manöverrauschen
    G = np.r_[np.eye(3) * dt ** 2 / 2, np.eye(3) * dt]
    Q = G @ G.T * q ** 2
    roh, filt, praed = [], [], []
    init = False
    for i, p in enumerate(wahr):
        sicht, az, el, sa, se = peilungen(k, p, nord, rng)
        if init:
            x = F @ x
            P = F @ P @ F.T + Q
        if sicht.sum() >= 2:
            s = np.hypot(sa, se)[sicht]
            z = trianguliere(k[sicht], az[sicht], el[sicht], s)
            z = trianguliere(k[sicht], az[sicht], el[sicht], s, np.linalg.norm(z - k[sicht], axis=1))
            Rm = np.diag([8.0 ** 2, 8.0 ** 2, 15.0 ** 2])
            if not init:
                x[:3] = z
                P = np.diag([64, 64, 225, 400, 400, 25.0])
                init = True
            else:
                H = np.c_[np.eye(3), np.zeros((3, 3))]
                S = H @ P @ H.T + Rm
                K = P @ H.T @ np.linalg.inv(S)
                x = x + K @ (z - H @ x)
                P = (np.eye(6) - K @ H) @ P
            roh.append((t[i], np.linalg.norm(z[:2] - p[:2])))
        if init:
            filt.append((t[i], np.linalg.norm(x[:2] - p[:2])))
            # Lagebild beim Bediener: Schätzung um die Funklatenz vorausgerechnet
            praed.append((t[i], np.linalg.norm(x[:2] + x[3:5] * latenz - (p[:2] + np.r_[v, 0.3 * v] * latenz))))
    return np.array(roh), np.array(filt), np.array(praed)


# ---------- LoRa ----------
def funkzeit(nutz, sf, bw=125e3, cr=1, praeambel=8, header=True, ldro=None, lorawan=True):
    """Funkzeit in s. nutz = Anwendungsnutzlast in Byte; LoRaWAN-Rahmen + 13 Byte."""
    pl = nutz + (13 if lorawan else 0)
    if ldro is None:
        ldro = sf >= 11 and bw <= 125e3
    ts = 2 ** sf / bw
    n = 8 + max(np.ceil((8 * pl - 4 * sf + 28 + 16 - 20 * (0 if header else 1)) /
                        (4 * (sf - 2 * ldro))) * (cr + 4), 0)
    return (praeambel + 4.25) * ts + n * ts


NACHRICHTEN = {
    "Alarm/Peilung (1 Peilung)": 14,
    "Peilung, 3 Peilungen gebündelt": 34,
    "Lebenszeichen (Status)": 18,
    "Ereignis Remote ID (DJI/ASTM-Daten kurz)": 30,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    L = ["# Fusion am Server und LoRa-Funkzeit", "", "Erzeugt von `sim/fusion.py`.", "",
         "## 1. Triangulation aus Peilungen (Drohne in 50 m Höhe, Erfassungsradius 310 m)", "",
         "| Knotenabstand | Nordfehler σ | Knoten mit Sicht (Mittel) | ≥ 2 Knoten | ≥ 3 Knoten | Lage 50 % / 90 % | Höhe 50 % / 90 % |",
         "|---|---|---|---|---|---|---|"]
    tab = {}
    for a in [250, 350, 450]:
        for sn in [0.5, 1.5, 3.0]:
            r = mc_triangulation(a, sn, n=1500)
            tab[(a, sn)] = r
            L.append(f"| {a} m | {sn}° | {r['anz_mittel']:.1f} | {r['p2']*100:.0f} % | {r['p3']*100:.0f} % | "
                     f"{r['f50']:.1f} / {r['f90']:.1f} m | {r['h50']:.1f} / {r['h90']:.1f} m |")
    roh, filt, praed = spur()
    L += ["", "## 2. Spur (350 m Raster, Nordfehler 1°, Meldungen alle 2 s, 15 m/s)", "",
          f"- Einzelfix Lage: Median {np.median(roh[:,1]):.1f} m, 90 % {np.percentile(roh[:,1],90):.1f} m",
          f"- Kalman-Spur: Median {np.median(filt[5:,1]):.1f} m, 90 % {np.percentile(filt[5:,1],90):.1f} m (nach Einschwingen)",
          f"- Mit 1,5 s Funk- und Rechenlatenz vorausgerechnet: Median {np.median(praed[5:,1]):.1f} m", ""]
    L += ["## 3. LoRa-Funkzeit je Nachricht (EU868, 125 kHz, CR 4/5, LoRaWAN-Rahmen +13 Byte)", "",
          "| Nachricht | Nutzlast | SF7 | SF9 | SF10 | SF12 |", "|---|---|---|---|---|---|"]
    for name, n in NACHRICHTEN.items():
        L.append(f"| {name} | {n} B | " + " | ".join(f"{funkzeit(n, sf)*1000:.0f} ms" for sf in (7, 9, 10, 12)) + " |")
    t9 = funkzeit(14, 9)
    t7 = funkzeit(14, 7)
    L += ["", f"- Duty-Cycle 1 % (Teilband 868,0–868,6 MHz): 36 s Funkzeit je Stunde. Mit SF9 sind das "
          f"{36/t9:.0f} Peilungen je Stunde (alle {3600/(36/t9):.1f} s), mit SF7 {36/t7:.0f} (alle {3600/(36/t7):.1f} s).",
          f"- Lebenszeichen alle 15 min mit SF10: {4*funkzeit(18,10):.2f} s Funkzeit je Stunde (≈ {4*funkzeit(18,10)/36*100:.0f} % des Budgets).",
          "- Kanalbelegung bei einem Ereignis: 8 Knoten melden alle 2 s mit SF9 → "
          f"{8*t9/2*100:.0f} % Belegung eines Kanals, verteilt auf 8 Kanäle {8*t9/2/8*100:.0f} %.", ""]
    open(os.path.join(OUT, "fusion.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for sn in [0.5, 1.5, 3.0]:
        ax[0].plot([250, 350, 450], [tab[(a, sn)]["f50"] for a in (250, 350, 450)], "o-", label=f"Nord σ {sn}°, Median")
        ax[0].plot([250, 350, 450], [tab[(a, sn)]["f90"] for a in (250, 350, 450)], "o--", alpha=.6,
                   label=f"Nord σ {sn}°, 90 %")
    ax[0].set(xlabel="Knotenabstand [m]", ylabel="Lagefehler [m]", title="Triangulation, Drohne 50 m hoch")
    ax[0].legend(fontsize=7)
    ax[0].grid(alpha=.3)
    ax[1].plot(roh[:, 0], roh[:, 1], ".", label="Einzelfix")
    ax[1].plot(filt[:, 0], filt[:, 1], "-", label="Kalman-Spur")
    ax[1].set(xlabel="Zeit [s]", ylabel="Lagefehler [m]", title="Überflug 15 m/s, 350-m-Raster", ylim=(0, 40))
    ax[1].legend()
    ax[1].grid(alpha=.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fusion.png"), dpi=120)


if __name__ == "__main__":
    main()
