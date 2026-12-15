"""Richtungsbestimmung mit Mikrofonen auf einem gewoelbten, schallharten Gehaeuse.

Ersatzmodell: starre Kugel, Radius A (analytische Rayleigh-Reihe aus pegeldifferenz.p_kugel).
Kegel/Pyramide beugen anders (Kanten, flache Unterseite) - die Kugel zeigt die Groessenordnung.

Mikrofonanordnung K9 (entspricht Pyramide/Kegel): 4 am Rand (Elevation 0), 4 auf halber Hoehe
(Elevation 45 Grad, um 45 Grad gedreht), 1 an der Spitze.

Faelle:
  frei      - dieselben 9 Positionen ohne Gehaeuse (Freifeld), SRP-PHAT
  naiv      - auf der Kugel, Schaetzer rechnet mit Freifeld-Laufzeiten (Gehaeuse ignoriert)
  modell    - auf der Kugel, Schaetzer rechnet mit Phase der Kugel-Uebertragungsfunktion (Kalibriertabelle)
  modell+A  - auf der Kugel, Bartlett mit voller komplexer Uebertragungsfunktion (Phase + Pegelabschattung)
  P5 frei   - bisheriges Scheibendesign P5 30 cm (Referenz), Freifeld

Signal: Empa-Spektrum (Classic 2,85 kg), 4 Fenster a 256 ms (1 s), fs 16 kHz.
Stoerung: diffuses Feld (64 ebene Wellen, ebenfalls an der Kugel gebeugt) + unkorreliertes Rauschen,
je 50 %. SNR je Mikrofon bezogen auf das ungestoerte Schallfeld (ohne Gehaeuse) - fairer Vergleich,
gleiche Drohne in gleicher Entfernung.
Konvention wie doa.py: X = S * H, Freifeld H = exp(+j 2 pi f r.u / c); Kugel H = conj(p_kugel)."""
import os, sys
import numpy as np
from scipy.special import spherical_jn, spherical_yn, eval_legendre
import akustik as ak
import doa_empa

OUT = os.path.join(os.path.dirname(__file__), "..", "ergebnisse")
C = ak.C
FS, NFFT, NFR, GRP = 16000, 4096, 4, 4
BAND = (150.0, 6000.0)
NCOS = 2001
COSG = np.linspace(-1, 1, NCOS)


def k9(R):
    a = np.radians([0, 90, 180, 270]); b = np.radians([45, 135, 225, 315]); e = np.radians(45)
    n = np.vstack([np.c_[np.cos(a), np.sin(a), np.zeros(4)],
                   np.c_[np.cos(e) * np.cos(b), np.cos(e) * np.sin(b), np.full(4, np.sin(e))],
                   [[0, 0, 1]]])
    return n * R, n


def kugel_tabelle(f, a, nmax=60):
    """H[f, cos] fuer Mikrofon auf der Kugel, cos = n_mic . u_quelle (1 = Quelle gegenueber)."""
    Pn = np.array([eval_legendre(n, -COSG) for n in range(nmax + 1)])  # (n, cos)
    H = np.zeros((len(f), NCOS), complex)
    for k, fk in enumerate(f):
        ka = 2 * np.pi * fk / C * a
        nn = np.arange(min(nmax, int(ka + 12)) + 1)
        with np.errstate(all="ignore"):
            dh = spherical_jn(nn, ka, derivative=True) + 1j * spherical_yn(nn, ka, derivative=True)
            c = (2 * nn + 1) * 1j ** nn / dh
        c[~np.isfinite(c)] = 0
        H[k] = np.conj(1j / ka ** 2 * (c @ Pn[: len(nn)]))
    return H


def uebertragung(H, nrm, U):
    """H (f, cos), Mikrofon-Normalen nrm (M,3), Richtungen U (D,3) -> (D, f, M)."""
    idx = np.rint((U @ nrm.T + 1) / 2 * (NCOS - 1)).astype(int)  # (D, M)
    return np.transpose(H[:, idx], (1, 0, 2))


def frei(f, pos, U):
    return np.exp(2j * np.pi * f[None, :, None] * (U @ pos.T)[:, None, :] / C)


def gitter(step, el_min=-9):
    az = np.arange(0, 360, step); el = np.arange(el_min, 90 + step / 2, step)
    A, E = np.meshgrid(az, el, indexing="ij")
    return A.ravel(), E.ravel()


class Modell:
    """Liefert Uebertragung (D, f, M) fuer Richtungen U, bei Frequenzen f."""
    def __init__(self, pos, nrm=None, H=None, fH=None):
        self.pos, self.nrm, self.H, self.fH = pos, nrm, H, fH

    def __call__(self, f, U):
        if self.H is None:
            return frei(f, self.pos, U)
        return uebertragung(self.H[np.searchsorted(self.fH, f)], self.nrm, U)


def schaetzer(R, Rraw, fg, modell, art, az0, el0, schritt):
    def leistung(U):
        a = modell(fg, U).astype(np.complex64)
        if art == "phat":
            a = a / (np.abs(a) + 1e-12)
            Y = np.einsum("fij,dfj->dfi", R, a)
            return np.real(np.sum(np.conj(a) * Y, axis=(1, 2)))
        Y = np.einsum("fij,dfj->dfi", Rraw, a)
        return np.sum(np.real(np.sum(np.conj(a) * Y, axis=2)) / np.sum(np.abs(a) ** 2, axis=2), axis=1)

    U0 = ak.richtung(az0, el0)
    k = np.argmax(leistung(U0))
    # Verfeinerung
    d = np.arange(-schritt, schritt + 0.01, 0.5)
    A, E = np.meshgrid(az0[k] + d, np.clip(el0[k] + d, -89.9, 89.9), indexing="ij")
    U1 = ak.richtung(A.ravel(), E.ravel())
    return U1[np.argmax(leistung(U1))]


def simuliere(rng, quelle, u, snr, fband, drohne):
    """Mikrofonspektren (Frames, M, f) im Band. quelle: Modell fuer Signal- und Stoerausbreitung."""
    M = len(quelle.pos)
    X = np.zeros((NFR, M, len(fband)), complex)
    Hs = quelle(fband, u[None])[0].T  # (M, f)
    nd = rng.normal(size=(64, 3)); nd /= np.linalg.norm(nd, axis=1, keepdims=True)
    Hd = quelle(fband, nd)  # (64, f, M)
    pink = 1 / np.sqrt(np.maximum(fband, 50.0))
    for fr in range(NFR):
        f, S = doa_empa.drohnensignal_empa(rng, NFFT, FS, drohne)
        S = S[(f >= BAND[0]) & (f <= BAND[1])]
        src = (rng.normal(size=(64, len(fband))) + 1j * rng.normal(size=(64, len(fband)))) * pink
        Nd = np.einsum("vf,vfm->mf", src, Hd)
        Nu = (rng.normal(size=(M, len(fband))) + 1j * rng.normal(size=(M, len(fband)))) * pink
        # Normierung auf das ungestoerte Feld: Signal |S|^2, diffus sum|src|^2 (Freifeldleistung)
        ps = np.sum(np.abs(S) ** 2); pd = np.sum(np.abs(src) ** 2); pu = np.mean(np.sum(np.abs(Nu) ** 2, 1))
        X[fr] = (Hs * S[None]) * np.sqrt(10 ** (snr / 10) / ps) + Nd * np.sqrt(0.5 / pd) + Nu * np.sqrt(0.5 / pu)
    return X


def kovarianzen(X):
    """PHAT-normierte und rohe Kreuzspektren, ueber Frames und GRP Nachbarbins gemittelt."""
    G = np.einsum("tif,tjf->fij", X, np.conj(X)) / X.shape[0]
    P = np.einsum("tif,tjf->tfij", X, np.conj(X)); P = P / (np.abs(P) + 1e-12)
    P = P.mean(0)
    M = X.shape[1]
    P[:, np.arange(M), np.arange(M)] = 0
    nf = G.shape[0] // GRP * GRP
    R = P[:nf].reshape(-1, GRP, M, M).mean(1)
    Rr = G[:nf].reshape(-1, GRP, M, M).mean(1)
    Rr = Rr / np.real(np.trace(Rr, axis1=1, axis2=2))[:, None, None]  # Frequenz-Weissung
    return R.astype(np.complex64), Rr.astype(np.complex64), nf


def main(n=60, a=0.16, drohne="Classic_2850g"):
    f = np.fft.rfftfreq(NFFT, 1 / FS)
    fband = f[(f >= BAND[0]) & (f <= BAND[1])]
    H = kugel_tabelle(fband, a)
    pos, nrm = k9(a)
    kugel = Modell(pos, nrm, H, fband)
    freifeld = Modell(pos)
    p5 = Modell(ak.geometrie("P5", 0.30))
    faelle = {"frei (K9 ohne Koerper)": (freifeld, freifeld, "phat"),
              "naiv (Kugel, Freifeld-Modell)": (kugel, freifeld, "phat"),
              "modell (Kugel, Phasentabelle)": (kugel, kugel, "phat"),
              "modell+A (Kugel, Phase+Pegel)": (kugel, kugel, "bartlett"),
              "P5 30 cm frei (bisher)": (p5, p5, "phat")}
    schritt = 3.0
    az0, el0 = gitter(schritt)
    lines = [f"Gehaeuse-DOA, Kugel r = {a*100:.0f} cm, Drohne {drohne}, 1 s, n = {n} je Zeile. "
             "Median / 90-%-Quantil Winkelfehler [Grad], Ausreisser > 10 Grad [%], "
             "Median Elevationsfehler bei Elevation < 15 Grad",
             "| Fall | SNR je Mic | Median | 90 % | > 10 Grad | El.-Fehler (El < 15 Grad) | mittlere Elevations-Abweichung (Bias) |",
             "|---|---|---|---|---|---|---|"]
    for snr in [-20, -15, -10]:
        for name, (quelle, modell, art) in faelle.items():
            rng = np.random.default_rng(1000 + snr)
            err, eel, bias = [], [], []
            for _ in range(n):
                az, el = rng.uniform(0, 360), rng.uniform(0, 60)
                u = ak.richtung(az, el)
                X = simuliere(rng, quelle, u, snr, fband, drohne)
                R, Rr, nf = kovarianzen(X)
                fg = fband[:nf].reshape(-1, GRP).mean(1)
                v = schaetzer(R, Rr, fg, modell, art, az0, el0, schritt)
                err.append(np.degrees(np.arccos(np.clip(u @ v, -1, 1))))
                de = np.degrees(np.arcsin(np.clip(v[2], -1, 1))) - el
                eel.append((el, abs(de))); bias.append(de)
            err = np.array(err); eel = np.array(eel)
            lo = eel[eel[:, 0] < 15, 1]
            lines.append(f"| {name} | {snr} dB | {np.median(err):.1f} | {np.percentile(err, 90):.1f} | "
                         f"{np.mean(err > 10)*100:.0f} | {np.median(lo):.1f} | {np.median(bias):+.1f} |")
            print(lines[-1], flush=True)
    txt = "\n".join(lines)
    open(os.path.join(OUT, "gehaeuse_doa.md"), "w").write(txt + "\n")


def abschattung(a=0.16):
    """Pegel am Mikrofon relativ zum Freifeld: zugewandt / seitlich / abgewandt, je Terz."""
    fs = np.array([125, 250, 500, 1000, 2000, 4000])
    H = kugel_tabelle(fs, a)
    cs = {"zugewandt": 1.0, "seitlich (90 Grad)": 0.0, "Schattenzone (135 Grad)": -0.7071, "genau abgewandt (180 Grad, Hellfleck)": -1.0}
    lines = [f"Kugel r = {a*100:.0f} cm: Pegel am Mikrofon relativ zum ungestoerten Feld [dB]",
             "| Lage | " + " | ".join(f"{x} Hz" for x in fs) + " |", "|---" * (len(fs) + 1) + "|"]
    for k, c in cs.items():
        i = int(round((c + 1) / 2 * (NCOS - 1)))
        lines.append(f"| {k} | " + " | ".join(f"{20*np.log10(abs(H[j, i])):+.1f}" for j in range(len(fs))) + " |")
    # Laufzeitfaktor Kugel / Freifeld bei tiefen Frequenzen
    lines.append("\nGruppenlaufzeit-Faktor Kugel/Freifeld (zugewandtes Mikrofon) bei 100 / 200 / 300 Hz: " +
                 " / ".join(f"{np.angle(kugel_tabelle(np.array([x]), a)[0, -1]) / (2*np.pi*x*a/C):.2f}"
                            for x in (100, 200, 300)))
    txt = "\n".join(lines); print(txt)
    return txt


if __name__ == "__main__":
    t = abschattung()
    open(os.path.join(OUT, "gehaeuse_abschattung.md"), "w").write(t + "\n")
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 60)
