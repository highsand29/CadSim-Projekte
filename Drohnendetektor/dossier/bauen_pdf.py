"""Erzeugt dossier_investor_DE.pdf aus dossier_investor_DE.html (weasyprint)."""
import os
from weasyprint import HTML
D = os.path.dirname(os.path.abspath(__file__))
HTML(os.path.join(D, "dossier_investor_DE.html"), base_url=D).write_pdf(os.path.join(D, "dossier_investor_DE.pdf"))
print("ok")
