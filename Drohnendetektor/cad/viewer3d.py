"""Interaktiver 3D-Viewer (eine HTML-Datei, offline, auch Handy) für den Rahmen-Knoten.
Aufruf: python viewer3d.py  (nach rahmenknoten.py und rahmenknoten.py --zu)
Ausgabe: ../viewer/rahmenknoten_3d.html. three.js (MIT) aus sim-toolchain/post/vendor/three wird eingebettet."""
import base64, gzip, json, os, re
import numpy as np
from ansichten_basis import lade, farbe

D = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(D, "../../../sim-toolchain/post/vendor/three")
OUT = os.path.join(D, "../viewer/rahmenknoten_3d.html")


def b64gz(b):
    return base64.b64encode(gzip.compress(b, 9)).decode()


def gruppe(n):
    n = re.sub(r"^(KS|KN)_[uo]_[lr]_", "Kapsel ", n)
    return n.replace("_", " ")


def zustand(name):
    teile = []
    for n, s in lade(name):
        m = s.triangulate()
        p = np.asarray(m.points, np.float32)
        i = m.faces.reshape(-1, 4)[:, 1:].astype(np.uint32).ravel()
        teile.append({"name": n, "gruppe": gruppe(n), "farbe": farbe(n),
                      "p": base64.b64encode(p.tobytes()).decode(), "i": base64.b64encode(i.tobytes()).decode()})
    return teile


daten = {"auf": zustand("rahmenknoten"), "zu": zustand("rahmenknoten_zu")}
html = open(os.path.join(D, "viewer3d_vorlage.html")).read()
html = html.replace("__DATEN__", b64gz(json.dumps(daten).encode()))
html = html.replace("__THREE__", b64gz(open(os.path.join(VENDOR, "three.module.min.js"), "rb").read()))
html = html.replace("__ORBIT__", b64gz(open(os.path.join(VENDOR, "OrbitControls.js"), "rb").read()))
open(OUT, "w").write(html)
print(OUT, round(os.path.getsize(OUT) / 1e6, 1), "MB")
