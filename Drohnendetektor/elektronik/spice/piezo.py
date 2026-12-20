"""SPICE-Modell Prüflautsprecher (ngspice): H-Brücke DRV8837 an VBAT_PIEZO treibt einen 12-mm-Piezo.

Schaltung nach hauptplatine.py (Blatt Audio): VBAT -> Lastschalter -> VBAT_PIEZO (1 µF) -> DRV8837
(Gegentakt, IN1/IN2 aus 2 TCPWM, 4 kHz) -> J9 -> Zuleitung -> Piezo.
Piezo als Butterworth-Van-Dyke-Modell: C0 parallel zur Bewegungsreihe Rm-Lm-Cm (Resonanz 4 kHz).
Der Strom durch die Bewegungsreihe ist proportional zur Membranschnelle, also zum Schalldruck.

Frage: Was passiert an den Schaltflanken (Strom in die Kapazität C0), und hilft ein Serienwiderstand,
ohne Schall zu kosten? Alle Werte außer dem Schaltplan sind ANNAHMEN.

Aufruf: python3 piezo.py  -> piezo_ergebnis.md, piezo_*.png, Netzlisten in netz/
"""
import os
import subprocess

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = os.path.dirname(os.path.abspath(__file__))
NETZ = os.path.join(D, "netz")
os.makedirs(NETZ, exist_ok=True)

F0 = 4000.0
ANNAHMEN = {
    "VBAT": 3.3,          # LiFePO4 Mitte
    "R_quelle": 0.10,     # Lastschalter TPS22917 + Leitungen
    "L_quelle": 20e-9,
    "C_vm": 1e-6, "ESR_vm": 0.01, "ESL_vm": 0.5e-9,
    "Ron": 0.15,          # je Schalter, DRV8837 HS+LS ca. 0,3 Ohm (Datenblatt typ. bei 5 V; bei 3,3 V höher)
    "t_tot": 100e-9,      # Totzeit (Annahme)
    "L_zul": 100e-9,      # Zuleitung J9 -> Piezo, ca. 10-15 cm Litze hin und zurück
    "C0": 10e-9,          # Piezo 12 mm (Annahme, typ. 8-15 nF)
    "k2": 0.1,            # Cm/C0
    "Q": 30.0,            # mechanische Güte im eingebauten Zustand (Annahme)
}


def netz(rs, a, f=F0, n_per=40):
    T = 1 / f
    Cm = a["C0"] * a["k2"]
    Lm = 1 / ((2 * np.pi * f) ** 2 * Cm)
    Rm = np.sqrt(Lm / Cm) / a["Q"]
    tt = a["t_tot"]
    tr = 100e-9  # Gate-Rampe; mit Leitwert ~ g^3 ergibt das Schaltflanken von einigen 10 ns (DRV8837 begrenzt die Flankensteilheit, Annahme)
    z = [f"* Piezo H-Bruecke Rs={rs}",
         f"Vbat vb 0 {a['VBAT']}",
         f"Rq vb vq {a['R_quelle']}", f"Lq vq vm {a['L_quelle']}",
         f"Cvm vm cvm1 {a['C_vm']}", f"Resr cvm1 cvm2 {a['ESR_vm']}", f"Lesl cvm2 0 {a['ESL_vm']}",
         # Ansteuerung: Halbbrücke A: hoch in 1. Halbperiode, B: hoch in 2. Halbperiode (mit Totzeit)
         f"Vah gah 0 PULSE(0 1 {tt} {tr} {tr} {T/2-tt-2*tr} {T})",
         f"Val gal 0 PULSE(0 1 {T/2+tt} {tr} {tr} {T/2-tt-2*tr} {T})",
         f"Vbh gbh 0 PULSE(0 1 {T/2+tt} {tr} {tr} {T/2-tt-2*tr} {T})",
         f"Vbl gbl 0 PULSE(0 1 {tt} {tr} {tr} {T/2-tt-2*tr} {T})",
         # Schalter als glatt gesteuerte Leitwerte (ideale Schalter brechen in ngspice an der Totzeit ab)
         f"Bah vm oa I=V(vm,oa)*(1e-8+V(gah)**3/{a['Ron']})", f"Bal oa 0 I=V(oa)*(1e-8+V(gal)**3/{a['Ron']})",
         f"Bbh vm ob I=V(vm,ob)*(1e-8+V(gbh)**3/{a['Ron']})", f"Bbl ob 0 I=V(ob)*(1e-8+V(gbl)**3/{a['Ron']})",
         "Dah oa vm dk", "Dal 0 oa dk", "Dbh ob vm dk", "Dbl 0 ob dk",
         ".model dk d is=1e-9 n=1.2 rs=0.1 cjo=50p",
         "Coa oa 0 20p", "Cob ob 0 20p",
         f"Ra oa pa {max(rs/2, 1e-3)}", f"La pa p1 {a['L_zul']/2}",
         f"Rb ob pb {max(rs/2, 1e-3)}", f"Lb pb p2 {a['L_zul']/2}",
         f"C0 p1 p2 {a['C0']}",
         f"Rm p1 m1 {Rm:.4g}", f"Lm m1 m2 {Lm:.4g}", f"Cm m2 m3 {Cm:.4g}", "Vmess m3 p2 0",
         ".options method=gear reltol=1e-4 abstol=1e-9",
         ".control", f"tran 2n {n_per*T:.6e}",
         "wrdata {out} v(vm) i(Lq) i(La) v(p1,p2) i(Vmess)",
         ".endc", ".end"]
    return "\n".join(z) + "\n", T, (Rm, Lm, Cm)


def lauf(name, txt):
    cir, dat = os.path.join(NETZ, name + ".cir"), os.path.join(NETZ, name + ".dat")
    open(cir, "w").write(txt.replace("{out}", dat))
    r = subprocess.run(["ngspice", "-b", cir], capture_output=True, text=True)
    if not os.path.exists(dat):
        raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
    d = np.loadtxt(dat)
    os.remove(dat)
    return d[:, 0], dict(vm=d[:, 1], iq=d[:, 3], ip=d[:, 5], up=d[:, 7], im=d[:, 9])


def grundwelle(t, x, f, t_von):
    m = t >= t_von
    tt = np.linspace(t[m][0], t[m][-1], 200000)
    xx = np.interp(tt, t[m], x[m])
    n = int((tt[-1] - tt[0]) * f)
    tt, xx = tt[tt <= tt[0] + n / f], xx[tt <= tt[0] + n / f]
    c = 2 * np.mean(xx * np.exp(-2j * np.pi * f * tt))
    return abs(c)


def ring(t, i, t_kante, fenster=2e-6):
    """Frequenz des Nachschwingens nach der Flanke aus Nulldurchgängen."""
    m = (t > t_kante) & (t < t_kante + fenster)
    tt = np.linspace(t[m][0], t[m][-1], 20000)
    ii = np.interp(tt, t[m], i[m])
    ii -= ii[-2000:].mean()
    nd = np.where(np.diff(np.sign(ii)) != 0)[0]
    if len(nd) < 4:
        return 0.0
    return 1 / (2 * np.mean(np.diff(tt[nd[:6]])))


def main():
    a = ANNAHMEN
    zeilen = ["| Serienwiderstand gesamt Ω | Zuleitung nH | Spitzenstrom A | Nachschwingen MHz | "
              "Störung VBAT_PIEZO Vss | Schall (Grundwelle Bewegungsstrom) | Verlust im R mW | Mittelstrom aus VBAT mA |",
              "|---|---|---|---|---|---|---|---|"]
    ref = None
    kurven = {}
    for lz in (100e-9, 30e-9):
        for rs in (0, 10, 22, 47, 100, 220):
            aa = dict(a, L_zul=lz)
            txt, T, (Rm, Lm, Cm) = netz(rs, aa)
            t, s = lauf(f"piezo_rs{rs}_l{lz*1e9:.0f}", txt)
            tv = t[-1] - 10 * T
            g = grundwelle(t, s["im"], F0, tv)
            if rs == 0 and lz == 100e-9:
                ref = g
            m = t > tv
            ipk = np.abs(s["ip"][m]).max()
            vss = s["vm"][m].max() - s["vm"][m].min()
            # Verlust im Serienwiderstand
            tt = np.linspace(t[m][0], t[m][-1], 400000)
            ii = np.interp(tt, t[m], s["ip"][m])
            p_r = rs * np.mean(ii ** 2)
            i_mittel = np.mean(np.interp(tt, t[m], s["iq"][m]))
            # Flanke: Halbbrücke A schaltet bei k*T + t_tot hoch
            k = int(tv / T) + 1
            # Nachschwingen nur, wenn der Kreis L_zul-C0 unterdämpft ist (sonst liefert die Nulldurchgangszählung Unsinn)
            fr = ring(t, s["ip"], k * T + a["t_tot"]) if rs < 2 * np.sqrt(lz / a["C0"]) else 0.0
            zeilen.append(f"| {rs} | {lz*1e9:.0f} | {ipk:.2f} | {(f'{fr/1e6:.1f}' if fr else '–')} | {vss:.3f} | "
                          f"{20*np.log10(g/ref):+.2f} dB | {p_r*1e3:.2f} | {i_mittel*1e3:.2f} |")
            print(zeilen[-1], flush=True)
            if lz == 100e-9 and rs in (0, 47):
                kurven[rs] = (t, s, k * T + a["t_tot"])
    txt = ("# Piezo-Treiber, Ergebnis ngspice\n\n" + "\n".join(zeilen) +
           f"\n\nBVD-Modell: C0={a['C0']*1e9:.0f} nF, Rm={Rm:.0f} Ω, Lm={Lm:.3g} H, Cm={Cm*1e9:.2f} nF, "
           f"f0={F0:.0f} Hz, Q={a['Q']:.0f}. Schall relativ zum Fall ohne Widerstand, 100 nH Zuleitung.\n"
           "Annahmen: " + ", ".join(f"{k}={v:.3g}" for k, v in a.items()) + "\n")
    open(os.path.join(D, "piezo_ergebnis.md"), "w").write(txt)

    fig, ax = plt.subplots(1, 3, figsize=(14, 4))
    for rs, (t, s, tk) in kurven.items():
        lab = "ohne Widerstand" if rs == 0 else f"{rs} Ω in Reihe"
        m = (t > tk - 0.2e-6) & (t < tk + 1.5e-6)
        ax[0].plot((t[m] - tk) * 1e9, s["ip"][m], label=lab)
        ax[1].plot((t[m] - tk) * 1e9, s["vm"][m], label=lab)
        m2 = t > t[-1] - 3 / F0
        ax[2].plot((t[m2] - t[m2][0]) * 1e3, s["im"][m2] * 1e3, label=lab)
    ax[0].set(xlabel="Zeit nach der Flanke [ns]", ylabel="Strom Piezo-Zuleitung [A]", title="Umladestrom an der Flanke")
    ax[1].set(xlabel="Zeit nach der Flanke [ns]", ylabel="VBAT_PIEZO [V]", title="Störung auf der Versorgung")
    ax[2].set(xlabel="Zeit [ms]", ylabel="Bewegungsstrom [mA]", title="Schall (Bewegungsstrom), 3 Perioden")
    for x in ax:
        x.legend(fontsize=8)
        x.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(D, "piezo.png"), dpi=110)


if __name__ == "__main__":
    main()
