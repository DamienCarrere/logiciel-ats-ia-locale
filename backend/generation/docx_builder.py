from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor

from backend.generation.templates_config import LABELS, TEMPLATES
from backend.models.schemas import CVData


def _set_run_font(run, font_name: str, size: float, bold: bool = False,
                   italic: bool = False, color: tuple[int, int, int] | None = None):
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)


def _add_bottom_border(paragraph, color: tuple[int, int, int], size: int = 6):
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    p_pr = paragraph._p.get_or_add_pPr()
    p_borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "%02X%02X%02X" % color)
    p_borders.append(bottom)
    p_pr.append(p_borders)


def _add_heading(document: Document, text: str, config: dict):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(18)
    paragraph.paragraph_format.space_after = Pt(8)
    run = paragraph.add_run(text.upper())
    _set_run_font(run, config["font_name"], config["heading_size"], bold=True, color=config["heading_color"])
    _add_bottom_border(paragraph, config["rule_color"])
    return paragraph


def _date_range(start: str, end: str, present_label: str) -> str:
    end_display = end.strip() or present_label
    if not start.strip():
        return end_display
    return f"{start.strip()} - {end_display}"


def build_cv_docx(cv_data: CVData, output_path: Path) -> None:
    config = TEMPLATES[cv_data.template]
    labels = LABELS[cv_data.cv_language]

    document = Document()
    style = document.styles["Normal"]
    style.font.name = config["font_name"]
    style.font.size = Pt(config["body_size"])
    style.paragraph_format.space_after = Pt(3)
    style.paragraph_format.line_spacing = 1.12

    for section in document.sections:
        section.left_margin = Pt(54)
        section.right_margin = Pt(54)
        section.top_margin = Pt(40)
        section.bottom_margin = Pt(40)

    name_paragraph = document.add_paragraph()
    name_paragraph.paragraph_format.space_after = Pt(2)
    name_run = name_paragraph.add_run(cv_data.personal_info.full_name)
    _set_run_font(name_run, config["font_name"], config["name_size"], bold=True, color=config["accent_color"])

    contact_parts = [
        cv_data.personal_info.email,
        cv_data.personal_info.phone,
        cv_data.personal_info.city,
        cv_data.personal_info.linkedin,
    ]
    contact_line = "   ·   ".join(p for p in contact_parts if p.strip())
    if contact_line:
        contact_paragraph = document.add_paragraph()
        contact_paragraph.paragraph_format.space_after = Pt(10)
        contact_run = contact_paragraph.add_run(contact_line)
        _set_run_font(contact_run, config["font_name"], config["body_size"] - 0.5, color=config["contact_color"])
        _add_bottom_border(contact_paragraph, config["rule_color"], size=10)

    if cv_data.summary.strip():
        _add_heading(document, labels["summary"], config)
        summary_paragraph = document.add_paragraph()
        summary_run = summary_paragraph.add_run(cv_data.summary.strip())
        _set_run_font(summary_run, config["font_name"], config["body_size"])

    if cv_data.experiences:
        _add_heading(document, labels["experience"], config)
        for i, exp in enumerate(cv_data.experiences):
            title_paragraph = document.add_paragraph()
            title_paragraph.paragraph_format.space_after = Pt(0)
            title_run = title_paragraph.add_run(exp.title)
            _set_run_font(title_run, config["font_name"], config["body_size"] + 0.5, bold=True,
                          color=config["accent_color"])
            company_run = title_paragraph.add_run(f"  —  {exp.company}")
            _set_run_font(company_run, config["font_name"], config["body_size"], bold=True)

            meta_parts = [_date_range(exp.start_date, exp.end_date, labels["present"])]
            if exp.location.strip():
                meta_parts.append(exp.location.strip())
            meta_paragraph = document.add_paragraph()
            meta_paragraph.paragraph_format.space_after = Pt(4)
            meta_run = meta_paragraph.add_run(" · ".join(meta_parts))
            _set_run_font(meta_run, config["font_name"], config["body_size"] - 0.5, italic=True,
                          color=config["meta_color"])

            for bullet in exp.bullets:
                if not bullet.strip():
                    continue
                bullet_paragraph = document.add_paragraph(style="List Bullet")
                bullet_paragraph.paragraph_format.space_after = Pt(2)
                bullet_run = bullet_paragraph.add_run(bullet.strip())
                _set_run_font(bullet_run, config["font_name"], config["body_size"])

            if i < len(cv_data.experiences) - 1:
                document.add_paragraph().paragraph_format.space_after = Pt(4)

    if cv_data.educations:
        _add_heading(document, labels["education"], config)
        for edu in cv_data.educations:
            title_paragraph = document.add_paragraph()
            title_paragraph.paragraph_format.space_after = Pt(0)
            title_run = title_paragraph.add_run(edu.degree)
            _set_run_font(title_run, config["font_name"], config["body_size"] + 0.5, bold=True,
                          color=config["accent_color"])
            school_run = title_paragraph.add_run(f"  —  {edu.school}")
            _set_run_font(school_run, config["font_name"], config["body_size"], bold=True)

            meta_parts = [_date_range(edu.start_date, edu.end_date, labels["present"])]
            if edu.location.strip():
                meta_parts.append(edu.location.strip())
            meta_paragraph = document.add_paragraph()
            meta_paragraph.paragraph_format.space_after = Pt(6)
            meta_run = meta_paragraph.add_run(" · ".join(meta_parts))
            _set_run_font(meta_run, config["font_name"], config["body_size"] - 0.5, italic=True,
                          color=config["meta_color"])

    if cv_data.skills:
        _add_heading(document, labels["skills"], config)
        skills_paragraph = document.add_paragraph()
        skills_run = skills_paragraph.add_run("   ·   ".join(cv_data.skills))
        _set_run_font(skills_run, config["font_name"], config["body_size"])

    if cv_data.languages:
        _add_heading(document, labels["languages"], config)
        for lang in cv_data.languages:
            lang_paragraph = document.add_paragraph(style="List Bullet")
            lang_paragraph.paragraph_format.space_after = Pt(2)
            text = f"{lang.name} — {lang.level}" if lang.level.strip() else lang.name
            lang_run = lang_paragraph.add_run(text)
            _set_run_font(lang_run, config["font_name"], config["body_size"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(output_path))
