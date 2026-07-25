from pathlib import Path

import docx


def _iter_fonts(document: docx.Document) -> set[str]:
    fonts: set[str] = set()
    for paragraph in document.paragraphs:
        for run in paragraph.runs:
            if run.font.name:
                fonts.add(run.font.name.strip().lower())
    return fonts


def _has_bullet(paragraph) -> bool:
    style_name = (paragraph.style.name or "").lower()
    if "list" in style_name or "bullet" in style_name:
        return True
    return "<w:numpr>" in paragraph._p.xml.lower()


def _bullet_char(paragraph) -> str | None:
    text = paragraph.text.strip()
    if not text:
        return None
    first_char = text[0]
    if first_char.isalnum():
        return None
    return first_char


def _header_footer_text(document: docx.Document) -> str:
    chunks = []
    for section in document.sections:
        for part in (section.header, section.footer):
            for paragraph in part.paragraphs:
                if paragraph.text.strip():
                    chunks.append(paragraph.text.strip())
    return "\n".join(chunks)


def _has_textboxes(document: docx.Document) -> bool:
    return "txbxcontent" in document.element.body.xml.lower()


def _count_images(document: docx.Document) -> int:
    count = 0
    for rel in document.part.rels.values():
        if "image" in rel.reltype:
            count += 1
    return count


def parse_docx(file_path: Path) -> dict:
    document = docx.Document(str(file_path))

    paragraphs = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        paragraphs.append(
            {
                "text": text,
                "style": paragraph.style.name if paragraph.style else "",
                "is_bullet": _has_bullet(paragraph),
                "bullet_char": _bullet_char(paragraph) if _has_bullet(paragraph) else None,
            }
        )

    full_text = "\n".join(p["text"] for p in paragraphs)

    return {
        "filename": file_path.name,
        "full_text": full_text,
        "paragraphs": paragraphs,
        "tables_count": len(document.tables),
        "images_count": _count_images(document),
        "fonts_used": _iter_fonts(document),
        "header_footer_text": _header_footer_text(document),
        "has_textboxes": _has_textboxes(document),
        "columns_detected": False,
        "source_format": "docx",
    }
