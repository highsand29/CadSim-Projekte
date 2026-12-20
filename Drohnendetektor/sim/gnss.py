"""GNSS-Option fuer den Rahmen-Knoten: mittlere Zusatzleistung je Betriebsart und Folgen fuer Akku-Autonomie.
Annahmen (Datenblatt/Hersteller, gerundet): u-blox MAX-M10S 25 mW Dauerortung (3 V, 2-3 Systeme),
Backup-Strom ca. 50 uW (V_BCKP, haelt Ephemeriden/Uhr -> Heissstart 1-2 s), Warmstart (Ephemeriden alt) ca. 30 s,
Kaltstart ca. 30-60 s; Quectel LC76G(AB) 36 mA * 3,3 V = 119 mW Dauerortung (PA-Variante ca. 33 mW).
Knoten: Wache 10-15 mW (ELEKTRONIK.md 9), Akku 3 x 18650 LiFePO4 (ca. 14 Wh nutzbar angenommen).
Ausgabe: ergebnisse/gnss.md. Aufruf: python gnss.py"""
import os

P_TRACK = 25.0      # mW
P_BACKUP = 0.05     # mW
E_AKKU = 14.0       # Wh nutzbar (Annahme)
P_KNOTEN = (10.0, 15.0)
EREIGNIS_H = 0.5    # h Verdacht/Ereignis je Tag (Annahme, viel bei Flugplatznaehe)

def mittel(an_s_pro_tag):
    return P_TRACK * an_s_pro_tag / 86400 + P_BACKUP

modi = [
    ("A Position bei Einrichtung + 1 Fix/Tag (Diebstahl-/Verschiebeerkennung)", mittel(30)),
    ("B wie A + Zeitabgleich alle 15 min (Heissstart 5 s)", mittel(30 + 96 * 5)),
    ("C wie B + Dauerortung bei Verdacht/Ereignis (0,5 h/Tag)", mittel(30 + 96 * 5 + EREIGNIS_H * 3600)),
    ("D Dauerbetrieb (PPS dauernd, Stoererkennung dauernd)", P_TRACK + 0.0),
]
L = ["# GNSS-Option: Zusatzleistung (sim/gnss.py)", "",
     f"Annahmen: Dauerortung {P_TRACK:.0f} mW (u-blox MAX-M10S), Backup {P_BACKUP*1000:.0f} µW, Knoten in Wache "
     f"{P_KNOTEN[0]:.0f}–{P_KNOTEN[1]:.0f} mW, Akku {E_AKKU:.0f} Wh nutzbar, Ereignisdauer {EREIGNIS_H} h/Tag.", "",
     "| Betriebsart | GNSS im Mittel [mW] | Mehrverbrauch | Autonomie ohne Sonne [Tage] |", "|---|---|---|---|"]
for n, p in modi:
    aut = [E_AKKU * 1000 / (pk + p) / 24 for pk in P_KNOTEN]
    aut0 = [E_AKKU * 1000 / pk / 24 for pk in P_KNOTEN]
    L.append(f"| {n} | {p:.2f} | +{100*p/P_KNOTEN[1]:.0f} … +{100*p/P_KNOTEN[0]:.0f} % | "
             f"{aut[1]:.0f}–{aut[0]:.0f} (ohne GNSS {aut0[1]:.0f}–{aut0[0]:.0f}) |")
txt = "\n".join(L) + "\n"
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ergebnisse", "gnss.md"), "w").write(txt)
print(txt)
