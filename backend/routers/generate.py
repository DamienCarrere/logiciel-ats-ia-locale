from fastapi import APIRouter

from backend.generation.render import render_cv_files
from backend.models.schemas import CVData

router = APIRouter()


@router.post("/api/generate")
async def generate_cv(cv_data: CVData):
    return render_cv_files(cv_data)
