from pathlib import Path

import fitz  # PyMuPDF
import pdfplumber

LINE_TOLERANCE = 3.0


def _group_words_into_lines(words: list[dict]) -> list[list[dict]]:
    lines: list[list[dict]] = []
    for word in sorted(words, key=lambda w: w["top"]):
        placed = False
        for line in lines:
            if abs(line[0]["top"] - word["top"]) <= LINE_TOLERANCE:
                line.append(word)
                placed = True
                break
        if not placed:
            lines.append([word])
    return lines


def _estimate_gutter(lines: list[list[dict]], width: float) -> float | None:
    """Détecte une mise en page multi-colonnes et renvoie la position x du "couloir"
    vertical qui sépare les colonnes, ou None si la page semble être en une seule colonne."""
    gutter_low, gutter_high = width * 0.3, width * 0.7

    gap_lines = 0
    multiword_lines = 0
    gap_mids = []
    for line in lines:
        sorted_words = sorted(line, key=lambda w: w["x0"])
        if len(sorted_words) < 2:
            continue
        multiword_lines += 1
        for i in range(len(sorted_words) - 1):
            gap_start = sorted_words[i]["x1"]
            gap_end = sorted_words[i + 1]["x0"]
            gap = gap_end - gap_start
            gap_mid = (gap_start + gap_end) / 2
            if gap > width * 0.06 and gutter_low <= gap_mid <= gutter_high:
                gap_lines += 1
                gap_mids.append(gap_mid)
                break

    if multiword_lines == 0 or (gap_lines / multiword_lines) <= 0.25:
        return None

    gap_mids.sort()
    return gap_mids[len(gap_mids) // 2]


def _lines_to_text(lines: list[list[dict]]) -> str:
    out = []
    for line in sorted(lines, key=lambda line: line[0]["top"]):
        words_sorted = sorted(line, key=lambda w: w["x0"])
        out.append(" ".join(w["text"] for w in words_sorted))
    return "\n".join(out)


def _extract_page_text(page, lines: list[list[dict]], gutter: float | None) -> str:
    """Extrait le texte d'une page. Si une mise en page en colonnes est détectée, le
    texte de la colonne de gauche est renvoyé en entier avant celui de la colonne de
    droite (au lieu de les entrelacer ligne par ligne comme le ferait une extraction
    naïve), pour obtenir un ordre de lecture cohérent — important pour que l'IA locale
    comprenne correctement la structure du CV lors de la restructuration/comparaison."""
    if gutter is None:
        return page.extract_text() or ""

    words = [word for line in lines for word in line]
    left_words = [w for w in words if (w["x0"] + w["x1"]) / 2 < gutter]
    right_words = [w for w in words if (w["x0"] + w["x1"]) / 2 >= gutter]

    left_text = _lines_to_text(_group_words_into_lines(left_words)) if left_words else ""
    right_text = _lines_to_text(_group_words_into_lines(right_words)) if right_words else ""
    return "\n".join(t for t in (left_text, right_text) if t)


def parse_pdf(file_path: Path) -> dict:
    full_text_chunks = []
    columns_detected = False
    tables_count = 0

    with pdfplumber.open(str(file_path)) as pdf:
        for page in pdf.pages:
            words = page.extract_words()
            lines = _group_words_into_lines(words) if words else []
            gutter = _estimate_gutter(lines, page.width) if lines else None
            if gutter is not None:
                columns_detected = True

            full_text_chunks.append(_extract_page_text(page, lines, gutter))
            tables_count += len(page.find_tables())

    full_text = "\n".join(full_text_chunks)

    paragraphs = []
    for line in full_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        first_char = stripped[0]
        is_bullet = not first_char.isalnum()
        paragraphs.append(
            {
                "text": stripped,
                "style": "",
                "is_bullet": is_bullet,
                "bullet_char": first_char if is_bullet else None,
            }
        )

    fonts_used: set[str] = set()
    images_count = 0
    with fitz.open(str(file_path)) as doc:
        for page in doc:
            for font in page.get_fonts(full=True):
                font_name = font[3] if len(font) > 3 else ""
                cleaned = font_name.split("+")[-1].strip().lower() if font_name else ""
                if cleaned:
                    fonts_used.add(cleaned)
            images_count += len(page.get_images(full=True))

    return {
        "filename": file_path.name,
        "full_text": full_text,
        "paragraphs": paragraphs,
        "tables_count": tables_count,
        "images_count": images_count,
        "fonts_used": fonts_used,
        "header_footer_text": "",
        "has_textboxes": False,
        "columns_detected": columns_detected,
        "source_format": "pdf",
    }
