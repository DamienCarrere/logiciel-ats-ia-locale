import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, UploadFile

from backend.config import UPLOADS_DIR
from backend.llm.local_llm import LocalLLMNotAvailableError, compare_cv_to_job_local
from backend.nlp.keyword_matcher import match_keywords
from backend.parsing.docx_parser import parse_docx
from backend.parsing.pdf_parser import parse_pdf

router = APIRouter()
logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".docx", ".pdf"}


@router.post("/api/compare")
async def compare_cv(file: UploadFile, job_text: str = Form(...)):
    if not job_text.strip():
        raise HTTPException(400, "Le texte de l'offre d'emploi est vide.")

    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "Format non supporté. Utilisez un fichier .docx ou .pdf.")

    temp_path = UPLOADS_DIR / f"{uuid.uuid4().hex}{suffix}"
    try:
        content = await file.read()
        temp_path.write_bytes(content)

        parsed = parse_docx(temp_path) if suffix == ".docx" else parse_pdf(temp_path)
        cv_text = parsed["full_text"]
        if not cv_text.strip():
            raise HTTPException(400, "Impossible d'extraire du texte de ce CV.")

        try:
            result = compare_cv_to_job_local(cv_text, job_text)
            result["engine"] = "llm_local"
        except LocalLLMNotAvailableError as exc:
            logger.info("LLM local indisponible, repli sur le dictionnaire : %s", exc)
            result = match_keywords(cv_text, job_text)
            result["engine"] = "dictionary"
        except Exception:
            logger.exception("Échec de l'inférence LLM local, repli sur le dictionnaire.")
            result = match_keywords(cv_text, job_text)
            result["engine"] = "dictionary"

        return result
    finally:
        temp_path.unlink(missing_ok=True)
