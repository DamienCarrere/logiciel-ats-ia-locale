import re

from backend.nlp.skills_dictionary import SKILLS_DICTIONARY

SUGGESTION_TEMPLATE = (
    "Si vous avez une expérience liée à '{keyword}', mentionnez-la explicitement dans vos expériences "
    "ou vos compétences, idéalement avec ce terme exact utilisé dans l'offre."
)


def _contains_any(text_lower: str, variants: list[str]) -> bool:
    for variant in variants:
        # \d* en fin de motif : autorise un numéro de version collé au mot-clé (CSS3, HTML5...)
        pattern = r"(?<!\w)" + re.escape(variant.lower().strip()) + r"\d*(?!\w)"
        if re.search(pattern, text_lower):
            return True
    return False


def match_keywords(cv_text: str, job_text: str) -> dict:
    job_lower = job_text.lower()
    cv_lower = cv_text.lower()

    required = []
    found = []
    for entry in SKILLS_DICTIONARY:
        if _contains_any(job_lower, entry["variants"]):
            required.append(entry["canonical"])
            if _contains_any(cv_lower, entry["variants"]):
                found.append(entry["canonical"])

    missing = [kw for kw in required if kw not in found]
    match_score = round(100 * len(found) / len(required)) if required else 100

    suggestions = [
        {"missing_keyword": kw, "suggestion": SUGGESTION_TEMPLATE.format(keyword=kw)}
        for kw in missing
    ]

    return {
        "keywords_required": required,
        "keywords_found_in_cv": found,
        "keywords_missing": missing,
        "match_score": match_score,
        "suggestions": suggestions,
    }
