# GNSS-Option: Zusatzleistung (sim/gnss.py)

Annahmen: Dauerortung 25 mW (u-blox MAX-M10S), Backup 50 µW, Knoten in Wache 10–15 mW, Akku 14 Wh nutzbar, Ereignisdauer 0.5 h/Tag.

| Betriebsart | GNSS im Mittel [mW] | Mehrverbrauch | Autonomie ohne Sonne [Tage] |
|---|---|---|---|
| A Position bei Einrichtung + 1 Fix/Tag (Diebstahl-/Verschiebeerkennung) | 0.06 | +0 … +1 % | 39–58 (ohne GNSS 39–58) |
| B wie A + Zeitabgleich alle 15 min (Heissstart 5 s) | 0.20 | +1 … +2 % | 38–57 (ohne GNSS 39–58) |
| C wie B + Dauerortung bei Verdacht/Ereignis (0,5 h/Tag) | 0.72 | +5 … +7 % | 37–54 (ohne GNSS 39–58) |
| D Dauerbetrieb (PPS dauernd, Stoererkennung dauernd) | 25.00 | +167 … +250 % | 15–17 (ohne GNSS 39–58) |
