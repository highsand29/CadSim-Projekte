"""Behörden-Dossier: dossier_civil_protection_<EN|UK>.html -> PDF. Diagramme vorher mit diagramme.py en|uk erzeugen."""
import os
from weasyprint import HTML
D = os.path.dirname(os.path.abspath(__file__))
for l in ("EN", "UK"):
    n = os.path.join(D, f"dossier_civil_protection_{l}")
    HTML(n + ".html", base_url=D).write_pdf(n + ".pdf", optimize_images=True, jpeg_quality=85, dpi=220)
    print(os.path.basename(n) + ".pdf", os.path.getsize(n + ".pdf") // 1024, "kB")
