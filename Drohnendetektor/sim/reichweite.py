"""Detektionsreichweite: Schlafmodus (1 Mikrofon) vs. Aktivmodus (Array mit Beamforming).

Detektor: Spektrogramm mit df = 4 Hz (250-ms-Fenster), M = 4 Fenster gemittelt (1 s),
Rauschboden je Bin bekannt (Nachfuehrung), Kammfilter ueber die Harmonischen des Blattfolgetons.
Energiedetektor-Ablenkung d = sqrt(M) * sum(snr_k) / sqrt(N_bins); Detektion bei d >= D_SCHWELLE.
Die Linien der Harmonischen sind wegen 4 leicht verschiedener Rotordrehzahlen und Drehzahlregelung
auf BREITE_REL * f verschmiert (Annahme 2 %).
"""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import akustik as ak

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
DF, M, BREITE_REL = 4.0, 4, 0.02
D_SCHWELLE = 6.5  # ca. Pfa 1e-7 je Entscheidung (Suche ueber f0), Pd 90 %
LA_SELF_HP, LA_SELF_LP = 26.0, 29.0  # MEMS 68 dB SNR; Low-Power-Modus +3 dB (Annahme)
FBAND = (100.0, 6000.0)


def arraygewinn(pos, f, n_dir=200, anteil_diffus_lin=None, seed=1):
    """Mittlerer SNR-Gewinn (linear) eines Delay-and-Sum-Beamformers fuer Rauschen aus
    diffusem Umgebungsfeld (Kohaerenz sinc(kd)) + unkorreliertem Anteil."""
    rng = np.random.default_rng(seed)
    u = rng.normal(size=(n_dir, 3))
    u[:, 2] = np.abs(u[:, 2])
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    dij = np.linalg.norm(pos[:, None] - pos[None], axis=-1)
    N = len(pos)
    k = 2 * np.pi * f / ak.C
    G = np.sinc(k * dij / np.pi)
    a = anteil_diffus_lin
    R = a * G + (1 - a) * np.eye(N)
    w = np.exp(-1j * k * (u @ pos.T)) / N  # (n_dir, N), Phasen kuerzen sich in w^H R w nicht weg
    noise = np.real(np.einsum("di,ij,dj->d", w.conj(), R, w))
    return np.mean(1.0 / noise)


def ablenkung(r, drohne, LA_bg, LA_self, pos=None):
    fk, Lk = ak.harmonische(**drohne)
    sel = (fk >= FBAND[0]) & (fk <= FBAND[1])
    fk, Lk = fk[sel], Lk[sel]
    S = Lk - ak.daempfung(fk, r)  # dB je Linie
    nb = 10 ** (ak.psd_hintergrund(fk, LA_bg) / 10)
    ns = 10 ** (ak.psd_eigenrauschen(fk, LA_self) / 10)
    if pos is None:
        N0 = nb + ns
    else:
        g = np.array([arraygewinn_cached(pos, f, nb_i / (nb_i + ns_i))
                      for f, nb_i, ns_i in zip(fk, nb, ns)])
        N0 = (nb + ns) / g
    snr = 10 ** (S / 10) / (N0 * DF)  # Signal / Rauschen in einem Bin
    nbins = np.maximum(1.0, BREITE_REL * fk / DF)
    # Bester Kamm: Linien nach snr/nbins sortieren, optimale Teilmenge waehlen
    order = np.argsort(-snr / nbins)
    cs, cn = np.cumsum(snr[order]), np.cumsum(nbins[order])
    return np.max(np.sqrt(M) * cs / np.sqrt(cn))


_cache = {}


def arraygewinn_cached(pos, f, a):
    key = (pos.tobytes(), round(f, 1), round(a, 3))
    if key not in _cache:
        _cache[key] = arraygewinn(pos, f, anteil_diffus_lin=a)
    return _cache[key]


def reichweite(drohne, LA_bg, LA_self, pos=None, schwelle=D_SCHWELLE):
    rr = np.geomspace(5, 5000, 400)
    d = np.array([ablenkung(r, drohne, LA_bg, LA_self, pos) for r in rr])
    ok = np.where(d >= schwelle)[0]
    return rr[ok.max()] if len(ok) else np.nan


def main():
    modi = {
        "Schlaf: 1 Mikrofon (LP)": dict(LA_self=LA_SELF_LP, pos=None),
        "Aktiv: P5, 20 cm": dict(LA_self=LA_SELF_HP, pos=ak.geometrie("P5", 0.20)),
        "Aktiv: O6, 30 cm": dict(LA_self=LA_SELF_HP, pos=ak.geometrie("O6", 0.30)),
    }
    tab = {}
    for dn, dr in ak.DROHNEN.items():
        for bn, LA in ak.HINTERGRUND.items():
            for mn, m in modi.items():
                tab[(dn, bn, mn)] = reichweite(dr, LA, **m)
    # Empfindlichkeit Schwelle +-6 dB (entspricht Faktor 4 in d) fuer mittlere Drohne, Stadtrand
    sens = {}
    for fak, lab in [(0.25, "Detektor 6 dB besser"), (1, "Basis"), (4, "Detektor 6 dB schlechter")]:
        sens[lab] = reichweite(ak.DROHNEN["mittel_1kg"], ak.HINTERGRUND["stadtrand"],
                               LA_SELF_LP, None, D_SCHWELLE * fak)

    # Arraygewinn ueber Frequenz
    f = np.geomspace(100, 6000, 60)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    for g, ap in [("Q4", 0.2), ("T4", 0.2), ("P5", 0.2), ("O6", 0.3), ("H6", 0.3)]:
        pos = ak.geometrie(g, ap)
        gd = [10 * np.log10(arraygewinn(pos, fi, anteil_diffus_lin=1.0)) for fi in f]
        ax[0].semilogx(f, gd, label=f"{g}, {int(ap*100)} cm (N={len(pos)})")
    ax[0].set(xlabel="Frequenz [Hz]", ylabel="Arraygewinn [dB]",
              title="Delay-and-Sum-Gewinn gegen diffuses Umgebungsgeraeusch")
    ax[0].grid(True, which="both", alpha=.3)
    ax[0].legend(fontsize=8)
    # Reichweitenbalken mittlere Drohne
    bgs = list(ak.HINTERGRUND)
    x = np.arange(len(bgs))
    for i, mn in enumerate(modi):
        ax[1].bar(x + (i - 1) * 0.27, [tab[("mittel_1kg", b, mn)] for b in bgs], 0.27, label=mn)
    ax[1].set_xticks(x, [f"{b}\n{int(ak.HINTERGRUND[b])} dB(A)" for b in bgs], fontsize=8)
    ax[1].set(ylabel="Detektionsreichweite [m]", title="Drohne ~1 kg (80 dB @1 m, BPF 200 Hz)")
    ax[1].legend(fontsize=8)
    ax[1].grid(True, axis="y", alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "reichweite.png"), dpi=130)

    # Ausgabe
    lines = ["| Drohne | Hintergrund | " + " | ".join(modi) + " |",
             "|---|---|" + "---|" * len(modi)]
    for dn in ak.DROHNEN:
        for bn in bgs:
            lines.append(f"| {dn} | {bn} ({int(ak.HINTERGRUND[bn])} dB(A)) | " + " | ".join(
                f"{tab[(dn, bn, mn)]:.0f} m" for mn in modi) + " |")
    txt = "\n".join(lines)
    txt += "\n\nEmpfindlichkeit (mittel_1kg, stadtrand, Schlafmodus): " + ", ".join(
        f"{k}: {v:.0f} m" for k, v in sens.items())
    txt += "\nLuftabsorption ISO 9613-1 (20 degC, 70 %): " + ", ".join(
        f"{f:.0f} Hz: {ak.alpha_iso9613(f)*1000:.1f} dB/km" for f in [200, 500, 1000, 2000, 4000])
    print(txt)
    with open(os.path.join(OUT, "reichweite.md"), "w") as fh:
        fh.write(txt + "\n")


if __name__ == "__main__":
    main()


# ---------------------------------------------------------------- Richtungs-Reichweite
def snr_band(r, drohne, LA_bg, LA_self, band=(150.0, 6000.0)):
    """Breitbandiges SNR je Mikrofon im Band (Mass der DOA-Simulation doa.py)."""
    fk, Lk = ak.harmonische(**drohne)
    sel = (fk >= band[0]) & (fk <= band[1])
    S = np.sum(10 ** ((Lk[sel] - ak.daempfung(fk[sel], r)) / 10)) * 1.1  # +10 % Breitband
    ff = np.linspace(*band, 3000)
    N = np.sum(10 ** (ak.psd_hintergrund(ff, LA_bg) / 10) + 10 ** (ak.psd_eigenrauschen(ff, LA_self) / 10)) * (ff[1] - ff[0])
    return 10 * np.log10(S / N)


def richtungsreichweite():
    rr = np.geomspace(5, 5000, 400)
    lines = ["\nRichtungsreichweite (SNR je Mikrofon im Band 150-6000 Hz, vgl. doa.md / doa_lang.md):",
             "| Drohne | Hintergrund | Detektion (Schlaf, 1 Mic) | SNR >= -5 dB (~1-2 Grad) | SNR >= -10 dB (1 s Mittelung, ~4 Grad) |",
             "|---|---|---|---|---|"]
    for dn, dr in ak.DROHNEN.items():
        for bn, LA in ak.HINTERGRUND.items():
            s = np.array([snr_band(r, dr, LA, LA_SELF_HP) for r in rr])
            r5 = rr[s >= -5].max() if np.any(s >= -5) else np.nan
            r10 = rr[s >= -10].max() if np.any(s >= -10) else np.nan
            rd = reichweite(dr, LA, LA_SELF_LP)
            lines.append(f"| {dn} | {bn} | {rd:.0f} m | {r5:.0f} m | {r10:.0f} m |")
    return "\n".join(lines)


if __name__ == "__main__":
    t = richtungsreichweite()
    print(t)
    with open(os.path.join(OUT, "reichweite.md"), "a") as fh:
        fh.write(t + "\n")
