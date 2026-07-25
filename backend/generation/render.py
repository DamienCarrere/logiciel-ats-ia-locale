import re
import uuid

from backend.config import GENERATED_DIR
from backend.generation.docx_builder import build_cv_docx
from backend.generation.pdf_converter import build_cv_pdf_fallback, convert_docx_to_pdf_via_libreoffice
from backend.models.schemas import CVData


def _clean_filename_stem(full_name: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9]+", "_", full_name.strip()).strip("_")
    return stem or "CV"


def render_cv_files(cv_data: CVData) -> dict:
    stem = f"{_clean_filename_stem(cv_data.personal_info.full_name)}_CV_{uuid.uuid4().hex[:8]}"
    docx_path = GENERATED_DIR / f"{stem}.docx"

    build_cv_docx(cv_data, docx_path)

    pdf_path = convert_docx_to_pdf_via_libreoffice(docx_path, GENERATED_DIR)
    if pdf_path is None:
        pdf_path = GENERATED_DIR / f"{stem}.pdf"
        build_cv_pdf_fallback(cv_data, pdf_path)

    return {
        "docx_url": f"/downloads/{docx_path.name}",
        "pdf_url": f"/downloads/{pdf_path.name}",
    }
