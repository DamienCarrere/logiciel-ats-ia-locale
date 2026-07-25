from pathlib import Path

from backend.parsing.docx_parser import parse_docx

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_parse_clean_cv():
    parsed = parse_docx(FIXTURES_DIR / "cv_propre.docx")
    assert "Jean Dupont" in parsed["full_text"]
    assert parsed["tables_count"] == 0
    assert parsed["images_count"] == 0
    assert not parsed["has_textboxes"]


def test_parse_messy_cv():
    parsed = parse_docx(FIXTURES_DIR / "cv_avec_tableaux.docx")
    assert parsed["tables_count"] == 1
    assert "comic sans ms" in parsed["fonts_used"]
    assert "email" in parsed["header_footer_text"].lower() or "@" in parsed["header_footer_text"]
