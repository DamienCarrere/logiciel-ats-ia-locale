from pathlib import Path

import docx
from docx.shared import Pt

FIXTURES_DIR = Path(__file__).parent


def make_clean_cv():
    d = docx.Document()
    p = d.add_paragraph("Jean Dupont")
    p.runs[0].font.name = "Arial"
    d.add_paragraph("jean.dupont@email.com | 06 12 34 56 78 | Paris")

    d.add_heading("Expérience professionnelle", level=1)
    d.add_paragraph("Développeur — Entreprise X (01/2022 - présent)")
    d.add_paragraph("Développement d'applications web.", style="List Bullet")

    d.add_heading("Formation", level=1)
    d.add_paragraph("Master Informatique — Université Y (2018 - 2020)")

    d.add_heading("Compétences", level=1)
    d.add_paragraph("Python, SQL, gestion de projet", style="List Bullet")

    d.save(FIXTURES_DIR / "cv_propre.docx")


def make_messy_cv():
    d = docx.Document()
    p = d.add_paragraph("Jean Dupont")
    p.runs[0].font.name = "Comic Sans MS"

    table = d.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Colonne gauche"
    table.rows[0].cells[1].text = "Colonne droite"

    section = d.sections[0]
    section.header.paragraphs[0].text = "jean.dupont@email.com | 06 12 34 56 78"

    d.save(FIXTURES_DIR / "cv_avec_tableaux.docx")


if __name__ == "__main__":
    make_clean_cv()
    make_messy_cv()
    print("Fixtures générées.")
