"""Erzeugt Designbericht_Rahmenknoten.pdf aus bericht.html (weasyprint)."""
import os
from weasyprint import HTML
D = os.path.dirname(os.path.abspath(__file__))
HTML(os.path.join(D, "bericht.html"), base_url=D).write_pdf(os.path.join(D, "Designbericht_Rahmenknoten.pdf"))
print("ok")
