"""Erzeugt Dossier_Drohnendetektor.pdf aus dossier.html (weasyprint)."""
import os
from weasyprint import HTML
D = os.path.dirname(os.path.abspath(__file__))
HTML(os.path.join(D, "dossier.html"), base_url=D).write_pdf(os.path.join(D, "Dossier_Drohnendetektor.pdf"))
print("ok")
