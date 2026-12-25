"""Behörden-Dossier (EN, UK): dossier_<sprache>.html -> PDF. Diagramme vorher mit diagramme.py en|uk erzeugen."""
import os
from weasyprint import HTML
D = os.path.dirname(os.path.abspath(__file__))
for l, n in (("en", "Drone_Detector_Civil_Protection_EN.pdf"), ("uk", "Drone_Detector_Civil_Protection_UK.pdf")):
    h = os.path.join(D, f"dossier_{l}.html")
    if os.path.exists(h):
        HTML(h, base_url=D).write_pdf(os.path.join(D, n), optimize_images=True, jpeg_quality=85, dpi=220)
        print(n, os.path.getsize(os.path.join(D, n)) // 1024, "kB")
