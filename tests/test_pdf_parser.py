from pathlib import Path

from backend.parsing.pdf_parser import parse_pdf

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_parse_clean_pdf():
    parsed = parse_pdf(FIXTURES_DIR / "cv_propre.pdf")
    assert "Jean Dupont" in parsed["full_text"]
    assert parsed["source_format"] == "pdf"
    assert not parsed["columns_detected"]
