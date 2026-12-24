# Stückliste Elektronik Rahmen-Knoten (Hauptplatine Rev. C, Kapselplatine, Zubehör)

Stand 24.12.2026. Grundlage: `hauptplatine/hauptplatine_stueckliste.csv` (173 Bauteile), `kapsel/kapsel_stueckliste.csv`,
`ELEKTRONIK.md` Version 3. Herstellerteilenummern sind **Vorschläge**: vor der Bestellung Datenblatt, Bauform
(Footprint im Layout), Verfügbarkeit und Lieferzeit prüfen. Mit „prüfen“ markierte Zeilen sind nicht gegen das
Datenblatt geprüft. Preise: Einzelstück bei DigiKey/Mouser, grob geschätzt, ohne MwSt.

Distributoren: DigiKey (digikey.de), Mouser (mouser.de), LCSC (lcsc.com, für chinesische ICs), Farnell.

## A. Hauptplatine: ICs und Module

| Pos | Ref | Menge | Beschreibung | Hersteller | Teilenummer | Bezug | € je Stück | Hinweis |
|---|---|---|---|---|---|---|---|---|
| A1 | U12 | 1 | Mikrocontroller PSoC Edge E83, BGA-220 | Infineon | PSE833GMS2DBZQ3 | DigiKey, Mouser, Infineon | 15–25 | Lieferzeit (DigiKey zeigte 35 Wochen bei einer Schwester-Variante); Variante GMS/GOS, 2/4 laut Datenblatt wählen |
| A2 | U1 | 1 | MPPT-Solarlader, sync. Buck | TI | BQ24650RVAR | DigiKey, Mouser | 3–4 | |
| A3 | U2 | 1 | Akkuschutz 1S LiFePO4, SOT-23-6 | HYCON | HY2112 (LiFePO4-Variante) | LCSC | 0,2 | prüfen: Variante mit LiFePO4-Schwellen (ca. 3,75–3,9 V / 2,0–2,5 V) |
| A4 | U3 | 1 | Fuel Gauge mit Coulomb-Zähler | Analog Devices | MAX17260SETD+T | DigiKey, Mouser | 3–4 | LiFePO4-Modell per EZ-Konfig prüfen |
| A5 | U4 | 1 | Buck 1V8, 60 nA Ruhestrom | TI | TPS62840DLCR | DigiKey, Mouser | 1,5 | Bauform VSON-8 (Schaltplan: WSON-6) im Layout anpassen |
| A6 | U5 | 1 | Buck-Boost 3V3, 75 nA | TI | TPS63900DSKR | DigiKey, Mouser | 2 | |
| A7 | U6–U11, U22 | 7 | Lastschalter | TI | TPS22917DBVR | DigiKey, Mouser | 0,4 | U22 nur mit GNSS |
| A8 | U13 | 1 | QSPI-NOR 128 Mbit, 1,8 V | Winbond | W25Q128JWSIQ | DigiKey, Mouser | 1,5 | |
| A9 | U14–U16, U21 | 4 | ESD-Schutz 4-fach | TI | TPD4E05U06DQAR | DigiKey, Mouser | 0,5 | |
| A10 | U17 | 1 | H-Brücke Piezo | TI | DRV8837DSGR | DigiKey, Mouser | 1 | |
| A11 | U18 | 1 | LoRa-Transceiver | Semtech | SX1262IMLTRT | DigiKey, Mouser | 5–6 | |
| A12 | U19 | 1 | WLAN/BLE-Modul (Remote ID) | Espressif | ESP32-C3-MINI-1-N4 | DigiKey, Mouser | 2,5 | |
| A13 | U20 | 1 | Beschleunigung + Magnetometer | ST | LSM303AGRTR | DigiKey, Mouser | 2,5 | |
| A14 | U23 | 1 | GNSS-Modul (Option) | u-blox | MAX-M10S-00B | DigiKey, Mouser | 10–13 | nur Variante Wald/Nord |

## B. Hauptplatine: Halbleiter, Quarze, Induktivitäten

| Pos | Ref | Menge | Beschreibung | Hersteller | Teilenummer | Bezug | € je Stück | Hinweis |
|---|---|---|---|---|---|---|---|---|
| B1 | Q1 | 1 | P-MOSFET −40 V, SOT-23 (Verpolschutz) | Vishay | SI2319CDS-T1-GE3 | DigiKey, Mouser | 0,4 | |
| B2 | Q3, Q4 | 2 | N-MOSFET 40 V, 6,3 mΩ, logic level | Infineon | BSZ063N04LS6ATMA1 | DigiKey, Mouser | 0,8 | prüfen; Bauform TSDSON-8 statt PowerPAK SO-8 |
| B3 | Q2, Q7 | 2 | N-MOSFET 20 V, SOT-23 (Ladesperre, Heizung) | Vishay | SI2302CDS-T1-GE3 | DigiKey, Mouser | 0,3 | prüfen: R_DS(on) bei 1,8 V Gate für Q7 (Heizung, 0,5 A) |
| B4 | Q5, Q6 | 1 | Dual-N-MOSFET 20 V, gemeinsamer Drain (Akkuschutz) | Alpha & Omega | AO8810 | DigiKey, LCSC | 0,4 | prüfen; ein Gehäuse für Q5 und Q6 |
| B5 | D1 | 1 | Zener 10 V, SOD-323 | Nexperia | BZX384-C10,115 | DigiKey, Mouser | 0,1 | |
| B6 | D2 | 1 | TVS 26 V, SMB | Littelfuse | SMBJ26A | DigiKey, Mouser | 0,3 | |
| B7 | D3 | 1 | Schottky (Bootstrap), SOD-323F | Nexperia | BAT54J,115 | DigiKey, Mouser | 0,1 | |
| B8 | Y1 | 1 | Quarz 24 MHz, 2016 | Abracon | ABM11W-24.0000MHZ-6-D1X-T3 | DigiKey, Mouser | 0,6 | prüfen: Lastkapazität nach Kit-Schaltplan |
| B9 | Y2 | 1 | Uhrenquarz 32,768 kHz, 2012 | Epson | FC-12M 32.7680KA-AC | DigiKey, Mouser | 0,6 | |
| B10 | Y3 | 1 | TCXO 32 MHz, 1,8 V | Taitien | TXKTPCSANF-32.000000 | DigiKey | 2 | prüfen: Bauform; Alternative NDK NT2016SA (Semtech-Kit) |
| B11 | L1 | 1 | Speicherdrossel 10 µH, I_sat ≥ 5 A | Coilcraft | XAL6060-103MEC | DigiKey, Coilcraft | 2,5 | prüfen |
| B12 | L2, L4 | 2 | 2,2 µH, 2016 | Murata | DFE201610E-2R2M=P2 | DigiKey, Mouser | 0,3 | L4: Wert nach Kit-Schaltplan |
| B13 | L3 | 1 | 2,2 µH, 2520 | Murata | DFE252012F-2R2M=P2 | DigiKey, Mouser | 0,3 | |
| B14 | L5 | 1 | 15 µH (DC-DC SX1262) | Murata | LQH2MCN150K02L | DigiKey, Mouser | 0,2 | prüfen gegen Semtech-Referenz |
| B15 | F1 | 1 | Sicherung 3 A träge, 1206 | Bourns | SF-1206S300-2 | DigiKey, Mouser | 0,4 | |
| B16 | RT1 | 1 | NTC 10 k, 0402 | Murata | NCP15XH103F03RC | DigiKey, Mouser | 0,1 | B = 3380 K (in der Firmware) |

## C. Hauptplatine: passive Bauteile (Standardteile, gleichwertige Teile zulässig)

| Pos | Wert | Menge | Bauform | Hersteller | Teilenummer | Ref |
|---|---|---|---|---|---|---|
| C1 | 100 nF 16 V X7R | 27 | 0402 | Murata | GRM155R71C104KA88D | C5, C6, C9, C11, C16, C17, C26, C28–C31, C33, C34, C39, C41, C43, C45, C47, C50, C54–C59, C62, C63 |
| C2 | 1 µF 10 V X5R | 14 | 0402 | Murata | GRM155R61A105KE15D | C3, C4, C10, C18–C23, C40, C42, C44, C46, C52 |
| C3 | 470 nF 16 V | 1 | 0402 | Murata | GRM155R61C474KE01D | C48 |
| C4 | 4,7 µF 10 V | 3 | 0603 | Murata | GRM188R61A475KE15D | C12, C24, C32 |
| C5 | 10 µF 10 V | 8 | 0603 | Murata | GRM188R61A106KE69D | C13, C14, C25, C27, C49, C53, C60, C61 |
| C6 | 10 µF 10 V | 2 | 0805 | Murata | GRM21BR61A106KE19L | C7, C8 |
| C7 | 22 µF 10 V | 1 | 0805 | Murata | GRM21BR61A226ME44L | C15 |
| C8 | 10 µF 50 V X7R | 2 | 1210 | Murata | GRM32ER71H106KA12L | C1, C2 |
| C9 | 12 pF C0G | 2 | 0402 | Murata | GRM1555C1H120JA01D | C35, C36 |
| C10 | 6,8 pF C0G | 2 | 0402 | Murata | GRM1555C1H6R8CA01D | C37, C38 |
| C11 | 10 pF C0G | 1 | 0402 | Murata | GRM1555C1H100JA01D | C51 |
| R1 | Dickschicht 1 %, 0402 | 47 | 0402 | Yageo | RC0402FR-07xxxL (xxx = Wert, z. B. 10KL, 100KL) | 100k ×10, 10k ×12, 1M ×3, 140k, 71k5, 75k, 820k, 330, 2k2, 100, 220, 33 ×3, 47 ×4, 4k7 ×2, 1k, VSET/CFG1–3 nach Datenblatt |
| R2 | 10 kΩ 0,1 % (NTC-Teiler) | 3 | 0402 | Panasonic | ERA-2AEB103X | R42–R44 |
| R3 | 22 Ω 1 % | 2 | 0603 | Yageo | RC0603FR-0722RL | R50, R51 |
| R4 | 13 mΩ 1 % (Ladestrom) | 1 | 1206 | Vishay | WSL1206R0130FEA | R9, prüfen: Wert lieferbar, sonst 12 oder 15 mΩ |
| R5 | 10 mΩ 1 % (Fuel Gauge) | 1 | 0805 | Vishay | WSL0805R0100FEA | R14 |
| N1 | HF-Anpassung 868 MHz | 1 | Satz | – | nach Semtech-Referenzdesign SX1262 (14 dBm), HF-Schalter z. B. pSemi PE4259 | N1 |
| N2 | Antennenspeisung GNSS | 1 | Satz | – | 10 Ω, 27 nH, 47 pF, ESD-Diode nach Integrationshandbuch MAX-M10S | N2, nur mit GNSS |

## D. Steckverbinder auf der Hauptplatine und Gegenstecker

| Pos | Ref | Menge | Beschreibung | Hersteller | Teilenummer (Platine) | Gegenstecker / Kontakte | € ca. |
|---|---|---|---|---|---|---|---|
| D1 | J1 | 1 | Solar, Federklemme 2-pol. | Würth | 691137710002 | – | 0,8 |
| D2 | J2 | 1 | Akku, JST XH 5-pol., SMD | JST | S5B-XH-SM4-TB | XHP-5 + SXH-001T-P0.6 | 0,4 |
| D3 | J3 | 1 | Heizfolie, JST PH 2-pol., SMD | JST | S2B-PH-SM4-TB | PHR-2 + SPH-002T-P0.5S | 0,3 |
| D4 | J4–J6 | 3 | Mikrofonpaare, JST GH 8-pol., SMD | JST | SM08B-GHS-TB | GHR-08V-S + SSHL-002T-P0.2 | 0,6 |
| D5 | J7 | 1 | Funkkopf, JST GH 6-pol., SMD | JST | SM06B-GHS-TB | GHR-06V-S + SSHL-002T-P0.2 | 0,5 |
| D6 | J8, J11 | 2 | U.FL-Buchse | Hirose | U.FL-R-SMT-1(10) | Kabel U.FL auf SMA bzw. Antenne | 0,5 |
| D7 | J10 | 1 | SWD-Pads (nur Footprint) | Tag-Connect | TC2050-IDC-NL (Kabel, einmal je Arbeitsplatz) | Adapter TC2050-ARM2010 auf 10-pol. Cortex-Debug | 40 (Kabel) |

Hinweis: Im Schaltplan steht für J4–J6 „JST GH 2×4“. JST GH ist einreihig; vorgesehen ist ein 8-poliger GH-Stecker
(2 Kabel mit je 4 Adern). Im nächsten Schaltplanstand angleichen.

## E. Kapselplatine (6 Stück je Knoten)

| Pos | Ref | Menge je Knoten | Beschreibung | Hersteller | Teilenummer | Bezug | € je Stück | Hinweis |
|---|---|---|---|---|---|---|---|---|
| E1 | U1 | 6 | MEMS-Mikrofon PDM, 71,5 dB SNR | Infineon | IM72D128VV01 | DigiKey, Mouser | 1,5–2,5 | Schallöffnung unten, Platinenloch |
| E2 | C1 | 6 | 100 nF 0402 | Murata | GRM155R71C104KA88D | | | |
| E3 | C2 | 6 | 1 µF 0402 | Murata | GRM155R61A105KE15D | | | |
| E4 | – | 6 | Kapselplatine Ø 12 mm, 2 Lagen | Leiterplattenfertiger | eigene Gerber | z. B. JLCPCB, Aisler | 0,5 | im Muster: Flex-Platine im Rohreinsatz (`fertigung/BESTELLLISTE.md`) |
| E5 | – | 6 × 0,5–1,5 m | Kabel 4 × 0,14 mm², geschirmt | LAPP | UNITRONIC LiYCY 4 × 0,14 | Conrad, Reichelt | 1 €/m | im Muster; Serie: dünneres PUR-Kabel |

## F. Zubehör außerhalb der Platine

| Pos | Menge | Beschreibung | Hersteller | Teilenummer | Bezug | € ca. | Hinweis |
|---|---|---|---|---|---|---|---|
| F1 | 3 (Wald: 6) | LiFePO4-Zelle 26650, 3,2 V, ca. 3,3 Ah | Markenzelle | IFR26650 3300 mAh (Typ nach Verfügbarkeit) | nkon.nl u. a. | 3–6 | Zellen gleicher Charge, parallel |
| F2 | 2 | NTC 10 k mit Litze (an kältester und wärmster Zelle) | TDK/EPCOS | B57861S0103F040 | DigiKey, Mouser | 1 | |
| F3 | 1 | Heizfolie Polyimid, ca. 6 Ω (ca. 1,7 W an 3,2 V) | – | Sondermaß nach Akkupaket | Online | 5–10 | prüfen: Widerstand an Zellenzahl anpassen |
| F4 | 1 | Piezo-Schallgeber 4 kHz, ca. 13 mm | Murata | PKM13EPYH4000-A0 | DigiKey, Mouser | 1 | LS1 |
| F5 | 1 | LoRa-Antenne λ/4 868 MHz | eigene Fertigung | Stab 86 mm an RG178 mit U.FL | – | 3 | oder fertige 868-MHz-Stabantenne mit Kabel |
| F6 | 1 | Aktive GNSS-Patchantenne 25 mm mit U.FL-Kabel (Option) | z. B. Taoglas | AGGP.25F.07.0060A | DigiKey, Mouser | 10–15 | prüfen: Typ, Kabellänge ca. 0,6 m |
| F7 | 1 | Solarmodul 30–32 Wp, 12 V | z. B. Enjoy Solar | 30 W mono, ca. 465 × 400 mm | Fachhandel | 40–60 | Muster; Serie Glas-Glas-Laminat 470 × 440 mm |

## G. Leiterplatte und Bestückung

| Pos | Beschreibung | Menge | € ca. (5 Stück Muster) | Hinweis |
|---|---|---|---|---|
| G1 | Hauptplatine ca. 90 × 70 mm, 6 Lagen, HDI wegen BGA 0,5 mm (Microvias) | 5 | 150–400 gesamt | z. B. Würth, Multi-CB, JLCPCB (HDI) |
| G2 | Bestückung mit Röntgenprüfung des BGA | 5 | 300–800 gesamt | Bestücker mit BGA-Erfahrung |

## Summen (Schätzung)

| Umfang | Muster (Einzelstück, ohne Leiterplatte/Bestückung) | Serie (5000 Stück, `ELEKTRONIK.md` 15.1) |
|---|---|---|
| Hauptplatine Grundknoten (A–D ohne GNSS) | ca. 80–110 € | ca. 43–49 € inkl. Platine und Bestückung |
| 6 Kapselplatinen mit Kabel (E) | ca. 25–35 € | in 43–49 € enthalten |
| GNSS-Option (A14, N2, F6) | ca. 25–30 € | +5–12 € |
| Akku 3 Zellen, NTC, Heizfolie (F1–F3) | ca. 20–30 € | Mechanik/Energie, `KOSTEN.md` |

**Für den Messaufbau Stufe 0 (ohne Hauptplatine)** werden nur Teil E (6 Kapselplatinen mit Kabel) und ein
USB-Interface mit PDM-Eingängen gebraucht, z. B. miniDSP MCHStreamer (laut Hersteller bis 16 PDM-Kanäle,
USB Audio Class 2.0; Firmware für PDM laden), dazu Raspberry Pi 5 oder Laptop.
