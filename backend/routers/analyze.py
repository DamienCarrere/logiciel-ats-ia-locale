import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from backend.config import UPLOADS_DIR
from backend.parsing.ats_rules import analyze_ats_issues
from backend.parsing.docx_parser import parse_docx
from backend.parsing.pdf_parser import parse_pdf
from backend.scoring.ats_scorer import compute_score

router = APIRouter()

ALLOWED_EXTENSIONS = {".docx", ".pdf"}


@router.post("/api/analyze")
async def analyze_cv(file: UploadFile):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "Format non supporté. Utilisez un fichier .docx ou .pdf.")

    temp_path = UPLOADS_DIR / f"{uuid.uuid4().hex}{suffix}"
    try:
        content = await file.read()
        temp_path.write_bytes(content)

        parsed = parse_docx(temp_path) if suffix == ".docx" else parse_pdf(temp_path)
        parsed["filename"] = file.filename

        issues = analyze_ats_issues(parsed)
        result = compute_score(issues)
        result["filename"] = file.filename
        result["extracted_text_preview"] = parsed["full_text"][:500]
        return result
    finally:
        temp_path.unlink(missing_ok=True)
