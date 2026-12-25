#!/usr/bin/env python3
"""Drohnendetektor, Messaufbau Stufe 0: 6 Mikrofone am Pico, Auswertung auf Raspberry Pi oder Laptop (Linux, Windows, macOS).

  ddmess.py pegel                         Funktionsprüfung: Pegel und Gleichanteil je Mikrofon
  ddmess.py aufnahme --minuten 10 --name wiese_wind
  ddmess.py live [--wav datei.wav]        Richtung und Obertonwert, zweimal je Sekunde; Protokoll als CSV
  ddmess.py abgleich --quelle 0 5000 1200 Laufzeitfehler je Mikrofon mit Lautsprecher an bekannter Stelle (mm)
"""
import argparse
import csv
import json
import os
import queue
import sys
import threading
import time
import wave

import numpy as np

FS = 125e6 / 15 / 4 / 64          # 32552,083 Hz
KAN, WERTE = 6, 64
PAKET = 16 + WERTE * 18
HIER = os.path.dirname(os.path.abspath(__file__))
C = 343.0
NFFT, HOP, UP = 1024, 512, 8
F_LO, F_HI = 300.0, 5000.0
PAARE = [(i, j) for i in range(KAN) for j in range(i + 1, KAN)]


# ---------- Datenquellen ----------
def entpacken(roh):
    """(n, 18) Byte -> (WERTE*n/.., 6) Ganzzahlen, 24 Bit mit Vorzeichen"""
    bit = np.unpackbits(np.frombuffer(roh, np.uint8).reshape(-1, 18), axis=1).reshape(-1, 24, KAN)
    b = np.packbits(bit[:, :, ::-1].transpose(0, 2, 1), axis=2)          # (N, 6, 3) Byte, MSB zuerst
    v = (b[..., 0].astype(np.int32) << 24) | (b[..., 1].astype(np.int32) << 16) | (b[..., 2].astype(np.int32) << 8)
    return v >> 8


def packen(x):
    """Umkehrung (für Tests): (WERTE, 6) Ganzzahlen -> 18 Byte je Abtastzeitpunkt"""
    v = (x.astype(np.int64) & 0xFFFFFF)[:, None, :] >> np.arange(23, -1, -1)[None, :, None]
    return np.packbits((v & 1).astype(np.uint8)[:, :, ::-1].reshape(len(x), -1), axis=1).tobytes()


class Pico:
    def __init__(self, port=None):
        import serial
        from serial.tools import list_ports
        if port is None:
            f = [p for p in list_ports.comports() if (p.vid, p.pid) == (0x2E8A, 0x000A)]
            genau = [p for p in f if "Mikrofon-Messaufbau" in (p.product or "")]     # Windows kennt den Namen nicht
            f = sorted(p.device for p in genau or f)
            if not f:
                sys.exit("Kein Pico gefunden. USB-Kabel prüfen; die LED am Pico muss blinken. Sonst Anschluss mit --port angeben.")
            if len(f) > 1:
                sys.exit(f"Mehrere Picos gefunden: {', '.join(f)}. Bitte einen mit --port wählen.")
            port = f[0]
        self.s = serial.Serial(port, timeout=1.0)
        if hasattr(self.s, "set_buffer_size"):           # Windows: Vorgabe 4 kB sind nur 7 ms
            self.s.set_buffer_size(rx_size=1 << 20)
        self.buf = bytearray()
        self.nr = None
        self.verloren = 0         # verlorene Blöcke zu 64 Werten (2 ms)
        # Eigener Lesefaden: der Pico puffert nur 63 ms, Rechnen und SD-Karte brauchen zeitweise länger
        self.q = queue.Queue()
        threading.Thread(target=self._holen, daemon=True).start()

    def _holen(self):
        try:
            while True:
                self.q.put(self.s.read(max(1, self.s.in_waiting)))
        except Exception:                                                # USB getrennt
            self.q.put(b"")

    def lesen(self, n):
        """mindestens n Abtastwerte: (N, 6) int32"""
        teile, da = [], 0
        while da < n:
            neu = self.q.get()
            while not self.q.empty():
                neu += self.q.get()
            if not neu:
                sys.exit("Der Pico liefert keine Daten mehr.")
            self.buf += neu
            roh = bytearray()
            while True:
                i = self.buf.find(b"DDM1")
                if i < 0:
                    del self.buf[:-3]
                    break
                if i:
                    del self.buf[:i]
                if len(self.buf) < PAKET:
                    break
                nr = int.from_bytes(self.buf[4:8], "little")
                if self.buf[12:16] != b"\x40\x00\x06\x00":               # Zufallstreffer in den Daten
                    del self.buf[:4]
                    continue
                if self.nr is not None and nr != (self.nr + 1) & 0xFFFFFFFF:
                    fehlt = (nr - self.nr - 1) & 0xFFFFFFFF
                    self.verloren += fehlt
                    roh += bytes(min(fehlt, 5000) * WERTE * 18)          # Lücke mit Null füllen, Zeitachse bleibt
                self.nr = nr
                roh += self.buf[16:PAKET]
                del self.buf[:PAKET]
            if roh:
                teile.append(entpacken(bytes(roh)))
                da += len(teile[-1])
        return np.concatenate(teile)


class Wav:
    def __init__(self, datei):
        self.w = wave.open(datei, "rb")
        if self.w.getnchannels() != KAN or self.w.getsampwidth() != 3:
            sys.exit("Erwartet: WAV mit 6 Kanälen, 24 Bit (von 'ddmess.py aufnahme').")
        self.verloren = 0

    def lesen(self, n):
        b = np.frombuffer(self.w.readframes(n), np.uint8).reshape(-1, KAN, 3)
        if len(b) < n:
            raise EOFError
        return ((b[..., 2].astype(np.int32) << 24) | (b[..., 1].astype(np.int32) << 16) | (b[..., 0].astype(np.int32) << 8)) >> 8


def wav_bytes(x):
    return x.astype("<i4").view(np.uint8).reshape(len(x), KAN, 4)[..., :3].tobytes()


# ---------- Peilung (SRP-PHAT wie sim/doa_pipeline.py) ----------
def richtung(az, el):
    """Azimut von Nord über Ost, Elevation über Horizont, in Grad"""
    a, e = np.radians(az), np.radians(el)
    return np.stack([np.cos(e) * np.sin(a), np.cos(e) * np.cos(a), np.sin(e)], -1)


class Peiler:
    def __init__(self, cfg, aktiv=None):
        self.mic = np.array(cfg["positionen_mm"], float) / 1000
        self.versatz = np.array(cfg["versatz_us"], float) * 1e-6
        self.ok = np.ones(KAN, bool) if aktiv is None else np.array(aktiv, bool)
        self.paare = [(i, j) for i, j in PAARE if self.ok[i] and self.ok[j]]
        self.d = np.array([self.mic[j] - self.mic[i] for i, j in self.paare])
        self.dv = np.array([self.versatz[i] - self.versatz[j] for i, j in self.paare])
        self.win = np.hanning(NFFT)
        self.f = np.fft.rfftfreq(NFFT, 1 / FS)
        self.band = (self.f > F_LO) & (self.f < F_HI)
        self.AZ, self.EL = np.meshgrid(np.arange(0, 360, 2.0), np.arange(-10, 91, 2.0))
        self.GIT = self._index(self.AZ, self.EL)

    def _index(self, az, el):
        t = ((richtung(az, el) @ self.d.T) / C + self.dv) * FS * UP + NFFT * UP // 2
        return np.clip(t, 0, NFFT * UP - 2)

    def gcc(self, x):
        r = np.lib.stride_tricks.sliding_window_view(x, NFFT, axis=0)[::HOP]      # (T, 6, NFFT)
        X = np.fft.rfft(r * self.win, axis=2)
        i, j = np.array(self.paare).T
        g = X[:, i] * np.conj(X[:, j])
        g /= np.abs(g) + 1e-20
        G = g.mean(0) * self.band
        R = np.fft.fftshift(np.fft.irfft(G, NFFT * UP, axis=1), axes=1)
        return R * NFFT * UP / (2 * self.band.sum())                             # 1 = völlig kohärent

    def _summe(self, R, t):
        k = t.astype(int)
        a = t - k
        p = np.arange(R.shape[0])
        return (R[p, k] * (1 - a) + R[p, k + 1] * a).mean(-1)

    def peilen(self, x):
        """Azimut, Elevation in Grad, Kohärenz (0..1)"""
        R = self.gcc(x)
        s = self._summe(R, self.GIT)
        k = np.unravel_index(np.argmax(s), s.shape)
        a, e = np.meshgrid(self.AZ[k] + np.arange(-3, 3.01, 0.1),
                           np.clip(self.EL[k] + np.arange(-3, 3.01, 0.1), -10, 90))
        s = self._summe(R, self._index(a, e))
        k = np.unravel_index(np.argmax(s), s.shape)
        return a[k] % 360, e[k], s[k]

    def beam(self, x, az, el):
        """Mikrofone laufzeitrichtig addieren"""
        n = len(x)
        f = np.fft.rfftfreq(n, 1 / FS)
        tau = -(self.mic @ richtung(az, el)) / C + self.versatz
        X = np.fft.rfft(x[:, self.ok], axis=0) * np.exp(2j * np.pi * f[:, None] * tau[self.ok])
        return np.fft.irfft(X.mean(1), n)


def obertonwert(y):
    """Obertonreihe (Blattfolgefrequenz 70-400 Hz): mittlere Überhöhung der ersten 8 Linien über dem Rauschgrund, dB.

    Einfaches Startverfahren ohne Training; ersetzt keinen Klassifikator (FIRMWARE.md)."""
    N = 8192
    r = np.lib.stride_tricks.sliding_window_view(y, N)[::N // 4]
    P = np.mean(np.abs(np.fft.rfft(r * np.hanning(N), axis=1)) ** 2, axis=0)[:900] + 1e-30
    L = 10 * np.log10(P)
    w = 61
    grund = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(L, w // 2, mode="edge"), w), axis=1)
    U = np.maximum.reduce([np.r_[(L - grund)[1:], 0], L - grund, np.r_[0, (L - grund)[:-1]]])
    df = FS / N
    f0 = np.arange(70, 400, 0.5)
    h = np.arange(1, 9)
    ix = np.rint(f0[:, None] * h / df).astype(int)
    s = np.clip(U[ix], 0, 20).mean(1)
    k = int(np.argmax(s))
    return float(s[k]), float(f0[k])


# ---------- Befehle ----------
def pegel(q, cfg, a):
    q.lesen(int(FS * 0.5))                                                        # Einschwingen
    while True:
        x = q.lesen(int(FS)) / 2 ** 23
        dc = x.mean(0)
        rms = np.sqrt(np.mean((x - dc) ** 2, axis=0)) + 1e-12
        spl = 20 * np.log10(rms) + 3.01 + 94 - cfg["empfindlichkeit_dbfs"]
        print(" | ".join(f"M{i + 1} {spl[i]:5.1f} dB" + (" TOT " if rms[i] < 1e-6 else " LAUT" if abs(x[:, i]).max() > 0.9 else "     ")
                         for i in range(KAN)), f"| verloren {q.verloren}", flush=True)
        if a.einmal:
            return spl


def aufnahme(q, cfg, a):
    os.makedirs(a.ordner, exist_ok=True)
    stamm = os.path.join(a.ordner, time.strftime("%Y%m%d_%H%M%S_") + a.name)
    q.lesen(int(FS * 0.5))
    v0, n = q.verloren, 0
    start = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with wave.open(stamm + ".wav", "wb") as w:
        w.setnchannels(KAN)
        w.setsampwidth(3)
        w.setframerate(round(FS))
        try:
            while n < a.minuten * 60 * FS:
                x = q.lesen(int(FS / 2))
                w.writeframes(wav_bytes(x))
                n += len(x)
                print(f"\r{n / FS:7.1f} s, verlorene Blöcke {q.verloren - v0}", end="", flush=True)
        except KeyboardInterrupt:
            pass
    json.dump(dict(start=start, dauer_s=n / FS, abtastrate_hz=FS, verlorene_bloecke=q.verloren - v0, name=a.name,
                   notiz=a.notiz, konfiguration=cfg), open(stamm + ".json", "w"), indent=1, ensure_ascii=False)
    print(f"\n{stamm}.wav")


def live(q, cfg, a):
    p = Peiler(cfg)
    puffer = np.zeros((int(FS), KAN))
    schritt = int(FS / 2)
    treffer, t = [], 0.0
    f = open(a.csv, "w", newline="") if a.csv else None
    w = csv.writer(f) if f else None
    if w:
        w.writerow(["zeit_s", "azimut_grad", "elevation_grad", "kohaerenz", "oberton_db", "f0_hz", "verdacht"])
    erg = []
    try:
        while True:
            x = q.lesen(schritt) / 2 ** 23
            t += len(x) / FS
            puffer = np.concatenate([puffer, x])[-int(FS):]
            if t < 1.0:
                continue
            y = puffer - puffer.mean(0)
            az, el, k = p.peilen(y)
            s, f0 = obertonwert(p.beam(y, az, el))
            treffer = (treffer + [s > cfg["schwelle_oberton_db"] and k > cfg["schwelle_kohaerenz"] and el > 2])[-5:]
            alarm = sum(treffer) >= 3
            erg.append((t, az, el, k, s, f0, alarm))
            print(f"{t:7.1f} s  Azimut {az:5.1f}°  Elevation {el:5.1f}°  Kohärenz {k:4.2f}  Oberton {s:4.1f} dB bei {f0:3.0f} Hz"
                  + ("   DROHNE?" if alarm else ""), flush=True)
            if w:
                w.writerow([f"{t:.1f}", f"{az:.1f}", f"{el:.1f}", f"{k:.3f}", f"{s:.1f}", f"{f0:.0f}", int(alarm)])
                f.flush()
    except (EOFError, KeyboardInterrupt):
        pass
    return erg


def abgleich(q, cfg, a):
    """Laufzeiten gegen Mikrofon 1 messen und mit der Geometrie vergleichen (Rauschen oder Musik abspielen)."""
    p = Peiler(dict(cfg, versatz_us=[0] * KAN))
    q.lesen(int(FS * 0.5))
    x = q.lesen(int(FS * 5)) / 2 ** 23
    R = p.gcc(x - x.mean(0))
    r = np.linalg.norm(p.mic - np.array(a.quelle) / 1000, axis=1) / C
    A, b = [], []
    for k, (i, j) in enumerate(p.paare):
        soll = r[i] - r[j]
        m = int(round(soll * FS * UP)) + NFFT * UP // 2
        g = int(500e-6 * FS * UP)                                                 # Suche ±0,5 ms um den Sollwert
        n = m - g + int(np.argmax(R[k, m - g:m + g + 1]))
        y0, y1, y2 = R[k, n - 1:n + 2]
        n += 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
        z = np.zeros(KAN)
        z[i], z[j] = 1, -1
        A.append(z)
        b.append((n - NFFT * UP // 2) / (FS * UP) - soll)
    v, *_ = np.linalg.lstsq(np.array(A + [np.ones(KAN)]), np.array(b + [0]), rcond=None)
    for i in range(KAN):
        print(f"M{i + 1}: {v[i] * 1e6:+7.1f} µs  (= {v[i] * C * 1000:+6.1f} mm)" + ("  <- Position oder Kabel prüfen" if abs(v[i]) > 60e-6 else ""))
    print('Für mikrofone.json: "versatz_us":', [round(float(u) * 1e6, 1) for u in v])
    return v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("befehl", choices=["pegel", "aufnahme", "live", "abgleich"])
    ap.add_argument("--port", help="serieller Anschluss, sonst automatisch")
    ap.add_argument("--wav", help="Aufnahme statt Pico auswerten")
    ap.add_argument("--konfig", default=os.path.join(HIER, "mikrofone.json"))
    ap.add_argument("--einmal", action="store_true")
    ap.add_argument("--minuten", type=float, default=5)
    ap.add_argument("--name", default="aufnahme")
    ap.add_argument("--notiz", default="")
    ap.add_argument("--ordner", default=os.path.join(HIER, "aufnahmen"))
    ap.add_argument("--csv")
    ap.add_argument("--quelle", nargs=3, type=float, help="Lautsprecher x y z in mm")
    a = ap.parse_args()
    if a.befehl == "abgleich" and not a.quelle:
        ap.error("abgleich braucht --quelle x y z")
    cfg = json.load(open(a.konfig))
    q = Wav(a.wav) if a.wav else Pico(a.port)
    try:
        globals()[a.befehl](q, cfg, a)
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    main()
