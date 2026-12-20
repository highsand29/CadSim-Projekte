"""SPICE-Modell der PDM-Mikrofonleitungen (ngspice): Takt und Daten eines Mikrofonpaars über die Kabel.

Topologie nach hauptplatine.py (Blatt Audio) und Kapselplatine:
  PSoC-Ausgang (1,8 V) -> 33 Ohm -> Leiterbahn 5 cm -> ESD-Array (0,5 pF) -> J4 -> Stern auf 2 Kabel
  -> je Kapsel: CLK-Eingang Mikrofon. Daten: Mikrofon A (LR=GND) treibt nach der steigenden Taktflanke,
  Mikrofon B (LR=VDD) nach der fallenden; der andere ist hochohmig. Beide Datenadern treffen sich an J4.
  Takt- und Datenader liegen im selben geschirmten Kabel (gekoppelte Leitung, ngspice CPL).
Der Prozessor tastet DATA_A an der fallenden und DATA_B an der steigenden Flanke seines eigenen Takts ab.

Alle Bauteilwerte, die nicht aus dem Schaltplan stammen, sind ANNAHMEN (siehe ANNAHMEN unten) und
müssen gegen Datenblätter und am Funktionsmuster geprüft werden.

Aufruf:  python3 pdm.py            -> Tabelle (pdm_ergebnis.md), Bilder (pdm_*.png), Netzlisten (netz/)
"""
import itertools
import os
import subprocess

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = os.path.dirname(os.path.abspath(__file__))
NETZ = os.path.join(D, "netz")
os.makedirs(NETZ, exist_ok=True)

VDD = 1.8
VIH, VIL = 0.7 * VDD, 0.3 * VDD          # CMOS-Schwellen 1,8 V
ANNAHMEN = {
    "R_mcu": 25.0,       # Ausgangswiderstand PSoC-Treiber, starke Stufe (Annahme)
    "tr_mcu": 2e-9,      # Flankenzeit Prozessor (Annahme)
    "C_mcu": 5e-12,      # Eingangskapazität Prozessor-Pin (Annahme)
    "C_esd": 0.5e-12,    # TPD4E05U06 je Kanal (Datenblatt ca. 0,5 pF)
    "C_micclk": 5e-12,   # CLK-Eingang Mikrofon inkl. Kapselplatine (Annahme)
    "R_mic": 100.0,      # Ausgangswiderstand DATA-Treiber Mikrofon (Annahme, variiert)
    "tr_mic": 3e-9,      # Flankenzeit DATA-Treiber (Annahme)
    "t_hz": 10e-9,       # Mikrofon gibt Leitung frei nach der Gegenflanke (Annahme)
    "t_su": 10e-9,       # Setup-Zeit PDM-Empfänger (Annahme, ELEKTRONIK.md 3.2)
    "v_kabel": 3e8 / np.sqrt(2.3),  # Ausbreitung im Kabel, PE/TPE-Isolation er ca. 2,3
    "C_s": 90e-12,       # Kapazität Ader gegen Schirm je m (Annahme, dünnes 4-adriges Kabel)
    "C_m": 15e-12,       # Koppelkapazität CLK-DATA je m (Annahme, Adern nebeneinander)
    "R_ader": 0.15,      # Widerstand je m, 0,14 mm² Cu
    "bahn_TD": 0.3e-9,   # 5 cm Leiterbahn
}


def kabelmodell(a):
    cs, cm, v = a["C_s"], a["C_m"], a["v_kabel"]
    C = np.array([[cs + cm, -cm], [-cm, cs + cm]])
    L = np.linalg.inv(C) / v ** 2
    r = a["R_ader"]
    return (f".model kab cpl R={r} 0 {r} L={L[0,0]:.4e} {L[0,1]:.4e} {L[1,1]:.4e} G=0 0 0 "
            f"C={C[0,0]:.4e} {C[0,1]:.4e} {C[1,1]:.4e} length=1")


def pwl(punkte):
    return "PWL(" + " ".join(f"{t:.4e} {v:.4g}" for t, v in punkte) + ")"


def netzliste(f, la, lb, r_clk, r_dat, t_dd_a, t_dd_b, bits_a, bits_b, n_per, a, nur_takt=False):
    """Erzeugt die Netzliste. t_dd_x: Zeit von der Taktflanke AM MIKROFON bis zum Datenwechsel."""
    T = 1 / f
    t0 = 20e-9
    tr = a["tr_mcu"]
    zeilen = [f"* PDM-Paar f={f/1e6:.3f} MHz, Kabel A {la} m, B {lb} m, R_clk {r_clk}, R_dat {r_dat}",
              kabelmodell(a),
              f"Vclk ck0 0 PULSE(0 {VDD} {t0} {tr} {tr} {T/2-tr} {T})",
              f"Rmcu ck0 ck1 {a['R_mcu']}",
              f"Rs ck1 ck2 {r_clk}",
              f"Tbahn ck2 0 ckj 0 Z0=50 TD={a['bahn_TD']}",
              f"Cesdc ckj 0 {a['C_esd']}",
              f"Tbahnd dj 0 dmcu 0 Z0=50 TD={a['bahn_TD']}",
              f"Cmcu dmcu 0 {a['C_mcu']}",
              f"Cesdd dj 0 {a['C_esd']}",
              # Schirm an GND, Adern gekoppelt: Knoten (CLK, DATA) Hauptplatine -> Kapsel
              f"Pa ckj dj 0 cka dka 0 kab len={la}",
              f"Pb ckj dj 0 ckb dkb 0 kab len={lb}",
              f"Cca cka 0 {a['C_micclk']}", f"Ccb ckb 0 {a['C_micclk']}"]
    if nur_takt:
        zeilen += ["Rla dka 0 1e9", "Rlb dkb 0 1e9"]
    else:
        # Mikrofon-Treiber: Quelle -> R_mic -> Schalter (hochohmig) -> Serienwiderstand Kapsel -> Kabel
        for m, tdd, bits, flanke in (("a", t_dd_a, bits_a, 0.0), ("b", t_dd_b, bits_b, 0.5)):
            pv, ps = [(0, 0)], [(0, 0)]
            for k in range(n_per):
                te = t0 + (k + flanke) * T + tr / 2           # eigene Flanke am Prozessor
                tm = te + tdd["arr"]                          # ... am Mikrofon
                v = VDD * bits[k % len(bits)]
                ton, toff = tm + tdd["dd"], te + T / 2 + tdd["arr"] + a["t_hz"]
                vprev = pv[-1][1]
                pv += [(ton, vprev), (ton + a["tr_mic"], v)]
                ps += [(ton - 1e-12, 0), (ton, 1), (toff, 1), (toff + 1e-12, 0)]
            zeilen += [f"Vm{m} vm{m} 0 {pwl(pv)}",
                       f"Vs{m} sw{m} 0 {pwl(ps)}",
                       f"Rm{m} vm{m} x{m} {a['R_mic']}",
                       f"S{m} x{m} y{m} sw{m} 0 swm",
                       f"Rd{m} y{m} dk{m} {max(r_dat, 1e-3)}",
                       f"Cdo{m} dk{m} 0 2p"]
        zeilen += [".model swm sw vt=0.5 vh=0.1 ron=0.5 roff=1e9"]
    t_end = t0 + n_per * T
    zeilen += [".options method=gear reltol=1e-4",
               ".control", f"tran 0.05n {t_end:.4e}",
               "wrdata {out} v(ck1) v(cka) v(ckb) v(dmcu) v(dka) v(dkb)",
               ".endc", ".end"]
    return "\n".join(zeilen) + "\n", t0, T


def lauf(name, txt):
    cir = os.path.join(NETZ, name + ".cir")
    dat = os.path.join(NETZ, name + ".dat")
    open(cir, "w").write(txt.replace("{out}", dat))
    r = subprocess.run(["ngspice", "-b", cir], capture_output=True, text=True)
    if not os.path.exists(dat):
        raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
    d = np.loadtxt(dat)
    t = d[:, 0]
    sig = {k: d[:, 2 * i + 1] for i, k in enumerate(["ck_mcu", "cka", "ckb", "d_mcu", "dka", "dkb"])}
    return t, sig


def kreuzungen(t, v, lo=VIL, hi=VIH):
    """Zählt Schwellendurchgänge mit Hysterese (VIL/VIH) -> erkannte Flanken."""
    zust = v[0] > hi
    n, zeiten = 0, []
    for ti, vi in zip(t, v):
        if not zust and vi > hi:
            zust, n = True, n + 1; zeiten.append(ti)
        elif zust and vi < lo:
            zust, n = False, n + 1; zeiten.append(ti)
    return n, zeiten


def takt_auswerten(t, sig, t0, T, n_per):
    """Ankunftszeit (50 %) am Mikrofon, Doppelflanken, Über-/Unterschwingen."""
    res = {}
    for m in ("cka", "ckb"):
        v = sig[m]
        n, _ = kreuzungen(t, v)
        i = np.argmax((t > t0) & (v > VDD / 2))
        res[m] = dict(arr=t[i] - (t0 + ANNAHMEN["tr_mcu"] / 2), flanken=n, soll=2 * n_per,
                      vmax=v.max(), vmin=v.min())
    return res


def daten_auswerten(t, sig, t0, T, n_per, bits_a, bits_b, a):
    """Reserve: Zeit, um die die Daten vor (Abtastzeitpunkt - Setup) stabil jenseits VIH/VIL liegen."""
    v = sig["d_mcu"]
    tr = a["tr_mcu"]
    reserven, fehler = [], 0
    for k in range(1, n_per):
        for flanke, bits in ((0.0, bits_a), (0.5, bits_b)):
            # Daten von Mikrofon A (gestartet bei Flanke k) werden an der Gegenflanke abgetastet
            te = t0 + (k + flanke) * T + tr / 2
            ts = te + T / 2
            if ts > t[-1]:
                continue
            soll = bits[k % len(bits)]
            ok = (v > VIH) if soll else (v < VIL)
            # letzter Zeitpunkt im Fenster [te, ts], an dem das Signal noch NICHT gültig war
            fen = (t >= te) & (t <= ts)
            schlecht = np.where(fen & ~ok)[0]
            t_gueltig = t[schlecht[-1]] if len(schlecht) else te
            if not ok[np.searchsorted(t, ts)]:
                fehler += 1
                reserven.append(-(T / 2))
            else:
                reserven.append(ts - a["t_su"] - t_gueltig)
    return min(reserven), fehler


def fall(f, la, lb, r_clk=33.0, r_dat=0.0, dd=100e-9, a=None, tag=None, bilder=False):
    a = dict(ANNAHMEN if a is None else a)
    bits_a = [1, 1, 0, 1, 0, 0, 1, 0]
    bits_b = [0, 1, 1, 0, 0, 1, 1, 0]
    n_per = 8
    name = tag or f"f{f/1e6:.3f}_a{la}_b{lb}_rc{r_clk:g}_rd{r_dat:g}_dd{dd*1e9:.0f}_rm{a['R_mic']:g}"
    txt, t0, T = netzliste(f, la, lb, r_clk, r_dat, None, None, bits_a, bits_b, 4, a, nur_takt=True)
    t, s = lauf(name + "_takt", txt)
    tk = takt_auswerten(t, s, t0, T, 4)
    tdd_a = dict(arr=tk["cka"]["arr"], dd=dd)
    tdd_b = dict(arr=tk["ckb"]["arr"], dd=dd)
    txt, t0, T = netzliste(f, la, lb, r_clk, r_dat, tdd_a, tdd_b, bits_a, bits_b, n_per, a)
    t, s = lauf(name, txt)
    res_takt = takt_auswerten(t, s, t0, T, n_per)
    reserve, fehler = daten_auswerten(t, s, t0, T, n_per, bits_a, bits_b, a)
    if bilder:
        bild(t, s, t0, T, f, la, lb, r_clk, r_dat, name)
    return dict(f=f, la=la, lb=lb, r_clk=r_clk, r_dat=r_dat, dd=dd, R_mic=a["R_mic"],
                arr=max(tk["cka"]["arr"], tk["ckb"]["arr"]),
                doppel=any(r["flanken"] != r["soll"] for r in res_takt.values()),
                ck_max=max(r["vmax"] for r in res_takt.values()),
                ck_min=min(r["vmin"] for r in res_takt.values()),
                d_max=s["d_mcu"].max(), d_min=s["d_mcu"].min(),
                reserve=reserve, fehler=fehler)


def bild(t, s, t0, T, f, la, lb, r_clk, r_dat, name):
    fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
    m = (t > t0 + 2 * T) & (t < t0 + 4 * T)
    tn = (t[m] - t0) * 1e9
    ax[0].plot(tn, s["ck_mcu"][m], label="Takt am Prozessor (vor 33 Ω)", color="#888")
    ax[0].plot(tn, s["cka"][m], label=f"Takt am Mikrofon A ({la} m)")
    ax[0].plot(tn, s["ckb"][m], label=f"Takt am Mikrofon B ({lb} m)", ls="--")
    ax[1].plot(tn, s["d_mcu"][m], label="Daten am Prozessor", color="k")
    ax[1].plot(tn, s["dka"][m], label="Daten an Kapsel A", alpha=0.6)
    ax[1].plot(tn, s["dkb"][m], label="Daten an Kapsel B", alpha=0.6, ls="--")
    for k in range(2, 5):
        for fl, txt in ((0.0, "B"), (0.5, "A")):
            ts = (k + fl) * T * 1e9
            if tn[0] <= ts <= tn[-1]:
                for x in ax:
                    x.axvline(ts, color="r", lw=0.6)
                ax[1].axvspan(ts - ANNAHMEN["t_su"] * 1e9, ts, color="r", alpha=0.12)
                ax[1].text(ts, 2.05, f"Abtastung {txt}", fontsize=7, ha="right", color="r")
    for x in ax:
        x.axhline(VIH, color="#bbb", lw=0.6, ls=":")
        x.axhline(VIL, color="#bbb", lw=0.6, ls=":")
        x.set_ylabel("Spannung [V]")
        x.legend(fontsize=7, loc="lower right")
        x.set_ylim(-0.5, 2.3)
    ax[1].set_xlabel("Zeit [ns]")
    ax[0].set_title(f"PDM-Paar, Takt {f/1e6:.3f} MHz, 33 Ω im Takt" if r_clk == 33 else
                    f"PDM-Paar, Takt {f/1e6:.3f} MHz, {r_clk:g} Ω im Takt", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(D, f"pdm_{name}.png"), dpi=110)
    plt.close(fig)


def main():
    zeilen = []
    def zeile(r, bem=""):
        zeilen.append(f"| {r['f']/1e6:.3f} | {r['la']}/{r['lb']} | {r['r_clk']:g} | {r['r_dat']:g} | "
                      f"{r['R_mic']:g} | {r['dd']*1e9:.0f} | {r['arr']*1e9:.1f} | "
                      f"{'ja' if r['doppel'] else 'nein'} | {r['ck_max']:.2f} / {r['ck_min']:.2f} | "
                      f"{r['d_max']:.2f} / {r['d_min']:.2f} | {r['reserve']*1e9:.0f} | {r['fehler']} | {bem} |")
        print(zeilen[-1], flush=True)

    kopf = ("| Takt MHz | Kabel A/B m | R Takt Ω | R Daten Ω | R_mic Ω | t_dd ns | Takt-Ankunft ns | "
            "Doppelflanke | Takt max/min V | Daten max/min V | Reserve ns | Bitfehler | Bemerkung |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    # 1) Grundfall wie im Schaltplan
    for f in (1.536e6, 3.072e6):
        for la, lb in ((0.3, 0.3), (0.8, 0.8), (0.3, 0.8)):
            zeile(fall(f, la, lb, bilder=(la, lb) == (0.8, 0.8)), "Schaltplan Rev B")
    # 2) Empfindlichkeit: schwacher/starker Mikrofontreiber, kürzere Datenverzögerung
    for rm in (50.0, 200.0):
        a = dict(ANNAHMEN, R_mic=rm)
        zeile(fall(3.072e6, 0.8, 0.8, a=a), "Treiber variiert")
    zeile(fall(3.072e6, 0.8, 0.8, dd=40e-9), "schnelles Mikrofon")
    # 3) Varianten: ohne Serienwiderstand, 47/68 Ω, Serienwiderstand in der Datenader an der Kapsel
    for rc in (0.0, 47.0, 68.0):
        zeile(fall(3.072e6, 0.8, 0.8, r_clk=rc), "Variante Takt")
    for rd in (33.0, 68.0):
        zeile(fall(3.072e6, 0.8, 0.8, r_dat=rd, bilder=(rd == 33.0)), "Variante Daten an Kapsel")
    zeile(fall(3.072e6, 1.5, 1.5), "Kabel 1,5 m (Grenze)")
    zeile(fall(3.072e6, 1.5, 1.5, a=dict(ANNAHMEN, C_m=30e-12)), "1,5 m, starke Kopplung")
    zeile(fall(3.072e6, 0.8, 0.8, a=dict(ANNAHMEN, C_m=30e-12)), "starke Kopplung CLK-DATA")
    txt = "# PDM-Leitungen, Ergebnis ngspice\n\n" + kopf + "\n" + "\n".join(zeilen) + "\n\nAnnahmen: " + \
        ", ".join(f"{k}={v:.3g}" for k, v in ANNAHMEN.items()) + "\n"
    open(os.path.join(D, "pdm_ergebnis.md"), "w").write(txt)


if __name__ == "__main__":
    main()
