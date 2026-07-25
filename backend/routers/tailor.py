import uuid
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Form, HTTPException, UploadFile
from pydantic import ValidationError

from backend.config import UPLOADS_DIR
from backend.generation.render import render_cv_files
from backend.llm.local_llm import LocalLLMNotAvailableError, restructure_cv_local
from backend.models.schemas import CVData
from backend.parsing.docx_parser import parse_docx
from backend.parsing.pdf_parser import parse_pdf

router = APIRouter()

ALLOWED_EXTENSIONS = {".docx", ".pdf"}


@router.post("/api/tailor-cv")
async def tailor_cv(
    file: UploadFile,
    job_text: str = Form(""),
    template: Literal["classique", "moderne"] = Form("classique"),
    cv_language: Literal["fr", "en"] = Form("fr"),
):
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
            result = restructure_cv_local(cv_text, job_text)
        except LocalLLMNotAvailableError as exc:
            raise HTTPException(
                503,
                "Cette fonctionnalité nécessite le modèle IA local, absent pour le moment. "
                "Lancez download_model.bat puis réessayez.",
            ) from exc

        try:
            cv_data = CVData(**result["cv_content"], template=template, cv_language=cv_language)
        except ValidationError as exc:
            raise HTTPException(
                500,
                "L'IA locale n'a pas réussi à restructurer ce CV correctement. Réessayez, ou générez "
                "votre CV depuis le formulaire manuel.",
            ) from exc

        files = render_cv_files(cv_data)
        files["job_keywords_found"] = result["job_keywords_found"]
        files["job_keywords_missing"] = result["job_keywords_missing"]
        return files
    finally:
        temp_path.unlink(missing_ok=True)
