import os
import sys
from pathlib import Path

IS_FROZEN = getattr(sys, "frozen", False)

if IS_FROZEN:
    # Ressources bundlées en lecture seule par PyInstaller (frontend, modèle IA...)
    BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    # Répertoire inscriptible pour les fichiers générés/uploadés par l'utilisateur
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "LogicielATS"
else:
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = BASE_DIR / "data"

UPLOADS_DIR = DATA_DIR / "uploads"
GENERATED_DIR = DATA_DIR / "generated"
FRONTEND_DIR = BASE_DIR / "frontend"
MODEL_DIR = BASE_DIR / "models"

UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_DIR.mkdir(parents=True, exist_ok=True)

ATS_SAFE_FONTS = {
    "arial", "calibri", "times new roman", "georgia", "verdana",
    "helvetica", "cambria", "garamond", "tahoma", "trebuchet ms",
}

ATS_SAFE_BULLETS = {"•", "-", "*", "◦", "‣"}

SECTION_KEYWORDS = {
    "experience": [
        "expérience", "experience", "expériences professionnelles",
        "professional experience", "work experience", "parcours professionnel",
    ],
    "education": [
        "formation", "formations", "education", "études", "diplômes",
        "academic background",
    ],
    "skills": [
        "compétences", "competences", "skills", "compétences techniques",
        "technical skills",
    ],
}

DATE_PATTERNS = [
    r"\b(0[1-9]|1[0-2])/\d{4}\b",
    r"\b(19|20)\d{2}\s*[-–—]\s*(19|20)\d{2}\b",
    r"\b(19|20)\d{2}\s*[-–—]\s*(présent|present|aujourd'hui|current)\b",
    r"\b(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre"
    r"|january|february|march|april|may|june|july|august|september|october|november|december)"
    r"\s+(19|20)\d{2}\b",
]
