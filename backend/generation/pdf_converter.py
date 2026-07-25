import shutil
import subprocess
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer
from reportlab.lib.styles import ParagraphStyle

from backend.generation.templates_config import LABELS, TEMPLATES
from backend.models.schemas import CVData

LIBREOFFICE_CANDIDATES = ["soffice", "soffice.exe", "libreoffice"]


def _find_libreoffice() -> str | None:
    for candidate in LIBREOFFICE_CANDIDATES:
        path = shutil.which(candidate)
        if path:
            return path
    return None


def convert_docx_to_pdf_via_libreoffice(docx_path: Path, output_dir: Path) -> Path | None:
    soffice = _find_libreoffice()
    if not soffice:
        return None
    try:
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(output_dir), str(docx_path)],
            check=True,
            timeout=60,
            capture_output=True,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None
    expected = output_dir / f"{docx_path.stem}.pdf"
    return expected if expected.exists() else None


def _hex(color: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % color


def build_cv_pdf_fallback(cv_data: CVData, output_path: Path) -> None:
    config = TEMPLATES[cv_data.template]
    labels = LABELS[cv_data.cv_language]
    accent_hex = _hex(config["accent_color"])
    rule_hex = _hex(config["rule_color"])
    meta_hex = _hex(config["meta_color"])
    contact_hex = _hex(config["contact_color"])

    styles = {
        "name": ParagraphStyle("name", fontName="Helvetica-Bold", fontSize=config["name_size"],
                                textColor=accent_hex, spaceAfter=3, leading=config["name_size"] * 1.1),
        "contact": ParagraphStyle("contact", fontName="Helvetica", fontSize=config["body_size"] - 0.5,
                                   textColor=contact_hex, spaceAfter=8),
        "heading": ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=config["heading_size"],
                                   textColor=accent_hex, spaceBefore=14, spaceAfter=2),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=config["body_size"], spaceAfter=3,
                                leading=config["body_size"] * 1.3),
        "job_company": ParagraphStyle("job_company", fontName="Helvetica-Bold", fontSize=config["body_size"],
                                       spaceAfter=1),
        "italic": ParagraphStyle("italic", fontName="Helvetica-Oblique", fontSize=config["body_size"] - 0.5,
                                  textColor=meta_hex, spaceAfter=4),
        "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=config["body_size"],
                                  leftIndent=12, bulletIndent=0, spaceAfter=2, leading=config["body_size"] * 1.25),
    }

    def heading(text: str):
        story.append(Paragraph(text.upper(), styles["heading"]))
        story.append(HRFlowable(width="100%", thickness=0.75, color=rule_hex, spaceAfter=7))

    def job_header(title: str, org: str):
        story.append(Paragraph(f'<font color="{accent_hex}">{title}</font>  —  {org}',
                                styles["job_company"]))

    story = []
    story.append(Paragraph(cv_data.personal_info.full_name, styles["name"]))

    contact_parts = [
        cv_data.personal_info.email, cv_data.personal_info.phone,
        cv_data.personal_info.city, cv_data.personal_info.linkedin,
    ]
    contact_line = "   ·   ".join(p for p in contact_parts if p.strip())
    if contact_line:
        story.append(Paragraph(contact_line, styles["contact"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=rule_hex, spaceAfter=10))

    if cv_data.summary.strip():
        heading(labels["summary"])
        story.append(Paragraph(cv_data.summary.strip(), styles["body"]))

    if cv_data.experiences:
        heading(labels["experience"])
        for i, exp in enumerate(cv_data.experiences):
            job_header(exp.title, exp.company)
            end_display = exp.end_date.strip() or labels["present"]
            meta = f"{exp.start_date} - {end_display}"
            if exp.location.strip():
                meta += f"  ·  {exp.location.strip()}"
            story.append(Paragraph(meta, styles["italic"]))
            for bullet in exp.bullets:
                if bullet.strip():
                    story.append(Paragraph(f"- {bullet.strip()}", styles["bullet"]))
            if i < len(cv_data.experiences) - 1:
                story.append(Spacer(1, 6))

    if cv_data.educations:
        heading(labels["education"])
        for edu in cv_data.educations:
            job_header(edu.degree, edu.school)
            end_display = edu.end_date.strip() or labels["present"]
            meta = f"{edu.start_date} - {end_display}"
            if edu.location.strip():
                meta += f"  ·  {edu.location.strip()}"
            story.append(Paragraph(meta, styles["italic"]))

    if cv_data.skills:
        heading(labels["skills"])
        story.append(Paragraph("   ·   ".join(cv_data.skills), styles["body"]))

    if cv_data.languages:
        heading(labels["languages"])
        for lang in cv_data.languages:
            text = f"{lang.name} — {lang.level}" if lang.level.strip() else lang.name
            story.append(Paragraph(f"- {text}", styles["bullet"]))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path), pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm, topMargin=15 * mm, bottomMargin=15 * mm,
    )
    doc.build(story)
