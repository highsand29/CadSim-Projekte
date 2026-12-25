"""Prüft ddmess.py ohne Hardware: simulierte Drohne -> Pico-Pakete über eine Pseudo-Schnittstelle -> Auswertung.

python3 test_ddmess.py"""
import json
import os
import tempfile
import threading
import time
from types import SimpleNamespace as NS

import numpy as np

import ddmess as dd

CFG = json.load(open(os.path.join(dd.HIER, "mikrofone.json")))
MIC = np.array(CFG["positionen_mm"]) / 1000


def drohne(sek, az, el, snr_db, seed=1, versatz=None, quelle=None, ton=True, bpf=180.0):
    """Quadrokopter (4 Obertonreihen + Breitband) in unkorreliertem Rauschen; SNR im Band 300-5000 Hz. 24-Bit-Werte."""
    rng = np.random.default_rng(seed)
    n = int(sek * dd.FS)
    f = np.fft.rfftfreq(n, 1 / dd.FS)
    b = (f > 300) & (f < 5000)
    S = np.zeros(len(f), complex)
    S[b] = (rng.standard_normal(b.sum()) + 1j * rng.standard_normal(b.sum())) / np.sqrt(f[b] / 1000)
    if ton:
        t = np.arange(n) / dd.FS
        s = np.zeros(n)
        for _ in range(4):
            f0 = bpf * (1 + 0.03 * rng.uniform(-1, 1))
            ph = 2 * np.pi * f0 * t + 1.5 * np.sin(2 * np.pi * 0.3 * t + rng.uniform(0, 6))
            s += sum(np.sin(h * ph + rng.uniform(0, 6)) / h ** 0.7 for h in range(1, 15))
        T = np.fft.rfft(s)
        S = S * np.sqrt(np.sum(abs(T[b]) ** 2) / np.sum(abs(S[b]) ** 2)) + T          # Töne : Breitband = 1 : 1
    tau = (-(MIC @ dd.richtung(az, el)) if quelle is None else np.linalg.norm(MIC - quelle, axis=1)) / dd.C
    tau = tau + (0 if versatz is None else versatz)
    x = np.fft.irfft(S[:, None] * np.exp(-2j * np.pi * f[:, None] * tau), n, axis=0)
    w = rng.standard_normal((n, 6))
    W = np.fft.rfft(w, axis=0)
    p = lambda X: np.sum(np.abs(X[b]) ** 2)
    w *= np.sqrt(p(np.fft.rfft(x, axis=0)) / p(W) / 10 ** (snr_db / 10))
    y = x + w
    return np.round(y / np.sqrt(np.mean(y ** 2)) * 2 ** 23 * 1e-3).astype(np.int32)


class Feld:
    def __init__(self, x):
        self.x, self.i, self.verloren = x, 0, 0

    def lesen(self, n):
        if self.i + n > len(self.x):
            raise EOFError
        self.i += n
        return self.x[self.i - n:self.i]


def test_schnittstelle():
    """Pakete durch ein Pseudo-Terminal, mit Datenmüll am Anfang und einem fehlenden Paket"""
    if os.name == "nt":
        print("Schnittstelle: übersprungen (Prüfung braucht Linux oder macOS)")
        return
    import pty
    import tty
    x = drohne(1.0, 40, 30, 0)
    n = len(x) // 64
    strom = bytearray(b"MuellDDM1xyz")
    for k in range(n):
        if k == 200:
            continue
        strom += b"DDM1" + int(k + 5).to_bytes(4, "little") + bytes(4) + b"\x40\x00\x06\x00" + dd.packen(x[k * 64:k * 64 + 64])
    m, s = pty.openpty()
    tty.setraw(m)
    tty.setraw(s)
    q = dd.Pico(os.ttyname(s))

    def senden():
        d = memoryview(bytes(strom))
        while d:
            d = d[os.write(m, d[:1024]):]
    t = threading.Thread(target=senden, daemon=True)
    t.start()
    y = q.lesen((n - 2) * 64)
    soll = x[:len(y)].copy()
    soll[200 * 64:201 * 64] = 0
    assert np.array_equal(y, soll), "Daten falsch"
    assert q.verloren == 1
    print(f"Schnittstelle: {len(y)} x 6 Werte bitgenau, Lücke erkannt")


def test_wav():
    x = drohne(3, 75, 25, 0)
    with tempfile.TemporaryDirectory() as d:
        dd.aufnahme(Feld(x), CFG, NS(ordner=d, name="t", minuten=2 / 60, notiz=""))
        f = [os.path.join(d, n) for n in os.listdir(d) if n.endswith(".wav")][0]
        y = dd.Wav(f).lesen(40000)
    k = int(dd.FS * 0.5)
    assert np.array_equal(y, x[k:k + 40000])
    print("WAV-Aufnahme: bitgenau")


def test_peilung():
    for snr in (6, 0, -6, -9):
        fa, t0 = [], time.time()
        for i, (az, el) in enumerate([(10, 10), (95, 30), (200, 50), (310, 20)]):
            e = dd.live(Feld(drohne(3, az, el, snr, seed=i)), CFG, NS(csv=None))
            fa += [np.degrees(np.arccos(np.clip(dd.richtung(z[1], z[2]) @ dd.richtung(az, el), -1, 1))) for z in e]
        print(f"SNR {snr:+d} dB: Fehler Median {np.median(fa):.2f}°, größter {max(fa):.2f}°, "
              f"{(time.time() - t0) / 12 * 100:.0f} % Rechenlast hier (mit Erzeugung)")
        if snr >= -6:
            assert max(fa) < 3


def test_schwellen():
    """Obertonwert und Kohärenz: reines Rauschen, breitbandige Punktquelle (z. B. Blätter, Straße), Drohne"""
    p = dd.Peiler(CFG)
    werte = {}
    for name, kw in {"Rauschen, keine Quelle": dict(snr_db=-60), "Breitbandquelle 0 dB": dict(snr_db=0, ton=False),
                     "Drohne 0 dB": dict(snr_db=0), "Drohne -6 dB": dict(snr_db=-6), "Drohne -9 dB": dict(snr_db=-9)}.items():
        r = []
        for s in range(25):
            x = drohne(1.0, 14.4 * s, 10 + 2 * s, seed=100 + s, bpf=120 + 5 * s, **kw) / 2 ** 23
            az, el, k = p.peilen(x)
            r.append((dd.obertonwert(p.beam(x, az, el))[0], k))
        r = np.array(r)
        werte[name] = r
        print(f"{name:24s} Oberton {r[:, 0].min():4.1f}..{r[:, 0].max():4.1f} dB, Kohärenz {r[:, 1].min():.3f}..{r[:, 1].max():.3f}")
    o, k = CFG["schwelle_oberton_db"], CFG["schwelle_kohaerenz"]
    ja = lambda n: np.mean((werte[n][:, 0] > o) & (werte[n][:, 1] > k))
    print({n: float(ja(n)) for n in werte})
    assert ja("Rauschen, keine Quelle") == 0 and ja("Breitbandquelle 0 dB") == 0 and ja("Drohne -6 dB") >= 0.9


def test_abgleich():
    v = np.array([20, -35, 0, 50, -10, -25]) * 1e-6
    q = np.array([500.0, 5000.0, 1200.0])
    g = dd.abgleich(Feld(drohne(6, 0, 0, 10, versatz=v, quelle=q / 1000, ton=False)), CFG, NS(quelle=q))
    assert np.max(np.abs(g - v)) < 2e-6


if __name__ == "__main__":
    for t in (test_schnittstelle, test_wav, test_abgleich, test_schwellen, test_peilung):
        t()
    print("ALLE PRÜFUNGEN BESTANDEN")
