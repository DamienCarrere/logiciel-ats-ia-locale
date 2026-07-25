from pathlib import Path

from backend.parsing.ats_rules import analyze_ats_issues
from backend.parsing.docx_parser import parse_docx
from backend.scoring.ats_scorer import compute_score

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_clean_cv_scores_high():
    parsed = parse_docx(FIXTURES_DIR / "cv_propre.docx")
    result = compute_score(analyze_ats_issues(parsed))
    assert result["score"] == 100
    assert result["issues"] == []


def test_messy_cv_scores_low():
    parsed = parse_docx(FIXTURES_DIR / "cv_avec_tableaux.docx")
    result = compute_score(analyze_ats_issues(parsed))
    assert result["score"] < 50
    assert any(issue["id"] == "tables_present" for issue in result["issues"])
