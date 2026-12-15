Schlafmodus (Detektion ohne Richtung):
  1x PDM-MEMS (T5838 Low-Power 130 uA @1,8 V): 0.234 mW (TDK Datenblatt/PR)
  MCU Stop 2 Grundlast (STM32U5): 0.017 mW (Datenblatt ~5 uA)
  ADF/MDF + Taktquelle + LPDMA in Stop (Annahme 150 uA): 0.495 mW (Annahme, messen)
  Merkmalsauswertung 1x/250 ms: FFT 1024 + Harmonischenkamm, ~0,3 Mzyklen/s: 0.019 mW (19 uA/MHz)
  Klassifikator klein (CNN ~2 MMAC/s, ~6 Mzyklen/s), nur bei Vorverdacht 10 %: 0.038 mW (Annahme)
  Spannungsregler, Laderegler, RTC, Leckstrom (30 uA): 0.108 mW (Annahme)
  SUMME: 0.91 mW
Aktivmodus (Richtungsbestimmung, 5 Mikrofone):
  5x PDM-MEMS High-Performance (330 uA @1,8 V): 2.97 mW (TDK Datenblatt/PR)
  MCU Run 160 MHz, SRP-PHAT + Klassifikator (19 uA/MHz @3,3 V): 10.03 mW (Datenblatt-Groessenordnung)
  Regler/Leckstrom: 0.11 mW (Annahme)
  SUMME: 13.1 mW
Funk (Mittelwert):
  LoRa: Heartbeat alle 15 min + 20 Alarme/Tag (je 100 ms @ 45 mA, 3,3 V): 0.02 mW
  LTE-M/NB-IoT mit PSM: ~0,5 mW Mittel (Annahme): 0.50 mW

| Betriebsart | mittlere Leistung | Energie/Tag | 18650 (3 Ah, 10,8 Wh, 80 % nutzbar) |
|---|---|---|---|
| Schlaf + 1 h/Tag aktiv (+LoRa) | 1.4 mW | 35 mWh | 250 Tage |
| Schlaf + 4 h/Tag aktiv (+LoRa) | 3.0 mW | 71 mWh | 121 Tage |
| immer aktiv (+LoRa) | 13.1 mW | 315 mWh | 27 Tage |

Solar Deutschland, Dezember, ungünstig: ~0,3 Wh je Wp und Tag (Annahme, schräg montiert,
bedeckt; Sommer ~3-4 Wh/Wp/Tag). Benötigte Modulleistung mit Faktor 2 Reserve:
  Schlaf + 1 h/Tag aktiv: 0.23 Wp
  immer aktiv: 2.10 Wp
