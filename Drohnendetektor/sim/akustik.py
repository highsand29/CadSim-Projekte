"""Gemeinsame Akustik-Modelle fuer das Drohnendetektor-Konzept.

Alle Pegel in dB re 20 uPa. Quellen-, Hintergrund- und Mikrofonmodelle sind ANNAHMEN
fuer die Konzeptphase und muessen mit Messungen (eigene Aufnahmen) ersetzt werden.
"""
import numpy as np

C = 343.0  # Schallgeschwindigkeit m/s (20 degC)


# ---------------------------------------------------------------- Ausbreitung
def alpha_iso9613(f, T_C=20.0, RH=70.0, p_kPa=101.325):
    """Luftabsorption nach ISO 9613-1 in dB/m."""
    f = np.asarray(f, float)
    T = T_C + 273.15
    T0, T01 = 293.15, 273.16
    pr = 101.325
    pa = p_kPa / pr
    psat = 10 ** (-6.8346 * (T01 / T) ** 1.261 + 4.6151)
    h = RH * psat / pa
    frO = pa * (24 + 4.04e4 * h * (0.02 + h) / (0.391 + h))
    frN = pa * (T / T0) ** -0.5 * (9 + 280 * h * np.exp(-4.170 * ((T / T0) ** (-1 / 3) - 1)))
    return 8.686 * f**2 * (
        1.84e-11 / pa * (T / T0) ** 0.5
        + (T / T0) ** -2.5
        * (0.01275 * np.exp(-2239.1 / T) / (frO + f**2 / frO)
           + 0.1068 * np.exp(-3352.0 / T) / (frN + f**2 / frN)))


def daempfung(f, r):
    """Kugelwelle + Luftabsorption, bezogen auf 1 m (dB)."""
    return 20 * np.log10(r) + alpha_iso9613(f) * (r - 1.0)


def a_bewertung(f):
    f = np.asarray(f, float)
    ra = (12194**2 * f**4) / ((f**2 + 20.6**2) * np.sqrt((f**2 + 107.7**2) * (f**2 + 737.9**2))
                             * (f**2 + 12194**2))
    return 20 * np.log10(ra) + 2.0


# ---------------------------------------------------------------- Hintergrund
def psd_hintergrund(f, LA, steigung_dB_okt=4.5, fmin=20.0, fmax=10000.0):
    """Leistungsdichte (dB/Hz) eines rosa-artigen Umgebungsgeraeuschs, so skaliert, dass der
    A-bewertete Gesamtpegel (fmin..fmax) LA ergibt. Gestalt ist eine Annahme."""
    ff = np.linspace(fmin, fmax, 20000)
    shape = lambda x: -steigung_dB_okt * np.log2(np.asarray(x) / 1000.0)
    df = ff[1] - ff[0]
    LA0 = 10 * np.log10(np.sum(10 ** ((shape(ff) + a_bewertung(ff)) / 10)) * df)
    return shape(f) + (LA - LA0)


def psd_eigenrauschen(f, LA_self):
    """Mikrofon-Eigenrauschen als weiss angenommen; LA_self = 94 dB - SNR (dB(A))."""
    ff = np.linspace(20, 20000, 20000)
    df = ff[1] - ff[0]
    LA0 = 10 * np.log10(np.sum(10 ** (a_bewertung(ff) / 10)) * df)
    return np.zeros_like(np.asarray(f, float)) + (LA_self - LA0)


HINTERGRUND = {  # dB(A), Annahmen
    "laendlich_nacht": 30.0,
    "laendlich_tag": 40.0,
    "stadtrand": 48.0,
    "strasse": 60.0,
}

# ---------------------------------------------------------------- Drohnenquelle
DROHNEN = {  # Annahmen, gegen Messung/Literatur pruefen: tonaler Gesamtpegel @1 m, BPF
    "mini_250g": dict(L1m=72.0, f0=330.0),
    "mittel_1kg": dict(L1m=80.0, f0=200.0),
    "gross_5kg": dict(L1m=88.0, f0=110.0),
}


def harmonische(L1m, f0, abfall_dB=2.5, fmax=8000.0):
    """Harmonische Linien des Blattfolgetons: Frequenzen und Pegel @1 m (Summe = L1m)."""
    k = np.arange(1, int(fmax // f0) + 1)
    rel = -abfall_dB * (k - 1)
    norm = 10 * np.log10(np.sum(10 ** (rel / 10)))
    return k * f0, rel - norm + L1m


# ---------------------------------------------------------------- Mikrofonanordnungen
def geometrie(name, apertur):
    """Mikrofonpositionen (N x 3, m); apertur = groesster Mikrofonabstand."""
    if name == "Q4":  # Quadrat waagrecht
        s = apertur / np.sqrt(2)
        p = np.array([[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0]]) * s / 2
    elif name == "T4":  # Tetraeder
        p = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float)
        p *= apertur / (2 * np.sqrt(2))
    elif name == "P5":  # Quadrat + Mikrofon oben (Pyramide)
        s = apertur / np.sqrt(2)
        base = np.array([[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0]]) * s / 2
        p = np.vstack([base, [0, 0, s / 2]])
    elif name == "O6":  # je ein Mikrofon auf +-x, +-y, +-z (Wuerfel-/Kugelgehaeuse)
        R = apertur / 2
        p = np.vstack([np.eye(3), -np.eye(3)]) * R
    elif name == "H6":  # Sechseck waagrecht
        R = apertur / 2
        a = np.arange(6) * np.pi / 3
        p = np.c_[R * np.cos(a), R * np.sin(a), np.zeros(6)]
    elif name.startswith("N9"):  # verschachtelt: P5 mit 30 cm + 4 Aussenmikrofone (Apertur = aussen)
        inner = geometrie("P5", 0.30)
        R = apertur / 2
        a = np.radians([45, 135, 225, 315])
        p = np.vstack([inner, np.c_[R * np.cos(a), R * np.sin(a), np.zeros(4)]])
    else:
        raise ValueError(name)
    return p - p.mean(axis=0)


def richtung(az_deg, el_deg):
    az, el = np.radians(az_deg), np.radians(el_deg)
    return np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], axis=-1)


# ---------------------------------------------------------------- Empa-Quellmodell
# Wunderli, Meister, Boolakee, Heutschi: A Method to Measure and Model Acoustic Emissions of
# Multicopters. Int. J. Environ. Res. Public Health 2023, 20, 96. doi:10.3390/ijerph20010096
# Schallleistung je Terzband bei Abstrahlwinkel zeta = 60 Grad (Lw = Lp(1,5 m) + 14,51 dB), Schwebeflug
# bei Referenzdrehzahl. Aus den Diagrammen abgelesen (Classic/XL: Fig. 6, SSE: Fig. 3b, Mittel-
# spektrum) -> Ablesegenauigkeit ca. +-3 dB. SSE in Fig. 6 liegt ca. 5 dB hoeher als Fig. 3b.
TERZ_F = np.array([50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600,
                   2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000], float)
EMPA = {
    "Classic_2850g": dict(  # Quadrocopter, Rotor 254 mm, 2 Blaetter, RPMref 5400 -> BPF 180 Hz
        m_g=2850, bpf=5400 / 60 * 2,
        Lw=[57, 57, 63, 66, 70, 75, 83, 80, 79, 81, 82, 83, 84, 85, 86, 86, 87, 88, 88, 88, 87, 86, 85, 83]),
    "XL_3350g": dict(  # Quadrocopter, Rotor 345 mm, 2 Blaetter, RPMref 3800 -> BPF 127 Hz
        m_g=3350, bpf=3800 / 60 * 2,
        Lw=[63, 68, 70, 72, 83, 76, 75, 82, 77, 80, 82, 83, 83, 84, 85, 86, 86, 87, 87, 87, 86, 86, 85, 84]),
    "SSE_763g": dict(  # Hexacopter, Rotor 127 mm, 2 Blaetter, RPMref 12100 -> BPF 403 Hz
        m_g=763, bpf=12100 / 60 * 2,
        Lw=[49, 49, 48, 49, 51, 55, 62, 65, 78, 89, 81, 79, 83, 81, 83, 82, 83, 83, 83, 83, 82, 81, 80, 80]),
}


def richtwirkung_empa(f, theta_deg):
    """Richtcharakteristik D(f, theta) in dB nach Heutschi et al. (zitiert in Wunderli 2023), theta =
    90 Grad - zeta = Elevation der Drohne vom Empfaenger aus gesehen (Schwebeflug, Rumpf waagrecht).
    Bezug: zeta = 60 Grad (theta = 30 Grad) -> D ~ 0. Unterhalb ca. 450 Hz geht D gegen 0."""
    th = np.abs(theta_deg)
    G = -0.0011 * th**2 + 0.194 * th - 4.9
    return G / np.pi * (np.arctan(5.8 * (np.log10(f) - 2.66)) + np.pi / 2)


def terz_lp(name, r, theta_deg, korr_dB=0.0):
    """Terzpegel Lp am Empfaenger (Freifeld, ohne Bodenreflexion)."""
    d = EMPA[name]
    Lw = np.array(d["Lw"], float)
    D = richtwirkung_empa(TERZ_F, theta_deg) - richtwirkung_empa(TERZ_F, 30.0)
    return Lw + D + korr_dB - 10 * np.log10(4 * np.pi * r**2) - alpha_iso9613(TERZ_F) * r
