from pathlib import Path

from backend.generation.docx_builder import build_cv_docx
from backend.models.schemas import CVData, Experience, PersonalInfo
from backend.parsing.ats_rules import analyze_ats_issues
from backend.parsing.docx_parser import parse_docx
from backend.scoring.ats_scorer import compute_score


def test_generated_docx_scores_high(tmp_path: Path):
    cv_data = CVData(
        personal_info=PersonalInfo(full_name="Marie Curie", email="marie@example.com"),
        summary="Chercheuse en physique.",
        experiences=[
            Experience(
                title="Chercheuse", company="Sorbonne", start_date="2015",
                end_date="", bullets=["Découverte du radium"],
            )
        ],
        skills=["Physique", "Chimie"],
    )
    output_path = tmp_path / "cv_test.docx"
    build_cv_docx(cv_data, output_path)

    assert output_path.exists()

    parsed = parse_docx(output_path)
    result = compute_score(analyze_ats_issues(parsed))
    assert result["score"] >= 90
