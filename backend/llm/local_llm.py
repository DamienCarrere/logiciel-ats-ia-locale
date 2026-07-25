import json
import os
import re
import threading

from backend.config import MODEL_DIR
from backend.llm.prompts import (
    EXTRACT_JSON_SCHEMA,
    EXTRACT_SYSTEM_PROMPT,
    RESTRUCTURE_SYSTEM_PROMPT,
    build_extract_user_message,
    build_restructure_user_message,
)
from backend.models.schemas import CVContent

MODEL_FILENAME = "qwen2.5-7b-instruct-q4_k_m.gguf"
MAX_INPUT_CHARS = 6000
CV_CONTENT_JSON_SCHEMA = CVContent.model_json_schema()

SUGGESTION_TEMPLATE = (
    "Si vous avez une expérience liée à '{keyword}', mentionnez-la explicitement dans vos expériences "
    "ou vos compétences, idéalement avec ce terme exact utilisé dans l'offre."
)

_llm_instance = None
_llm_lock = threading.Lock()


class LocalLLMNotAvailableError(Exception):
    pass


def get_model_path():
    path = MODEL_DIR / MODEL_FILENAME
    return path if path.exists() else None


def _get_llm():
    global _llm_instance
    if _llm_instance is not None:
        return _llm_instance

    with _llm_lock:
        if _llm_instance is not None:
            return _llm_instance

        model_path = get_model_path()
        if model_path is None:
            raise LocalLLMNotAvailableError(
                f"Modèle IA local introuvable ({MODEL_FILENAME}). "
                "La comparaison utilisera le dictionnaire de mots-clés."
            )

        from llama_cpp import Llama

        _llm_instance = Llama(
            model_path=str(model_path),
            n_ctx=8192,
            n_threads=max(1, (os.cpu_count() or 4) - 1),
            verbose=False,
        )
        return _llm_instance


def _extract_keywords(job_text: str) -> list[str]:
    from llama_cpp import LlamaGrammar

    llm = _get_llm()
    grammar = LlamaGrammar.from_json_schema(json.dumps(EXTRACT_JSON_SCHEMA))

    output = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": EXTRACT_SYSTEM_PROMPT},
            {"role": "user", "content": build_extract_user_message(job_text[:MAX_INPUT_CHARS])},
        ],
        grammar=grammar,
        temperature=0.1,
        max_tokens=512,
    )

    content = output["choices"][0]["message"]["content"]
    keywords = json.loads(content).get("keywords", [])

    seen = set()
    cleaned = []
    for kw in keywords:
        kw = kw.strip(" .-—")
        if kw and kw.lower() not in seen:
            seen.add(kw.lower())
            cleaned.append(kw)
    return cleaned


def _contains(text_lower: str, term: str) -> bool:
    # \d* en fin de motif : autorise un numéro de version collé au mot-clé (CSS3, HTML5, Python3...)
    # sans quoi "css" ne matchait pas "css3" à cause de la frontière de mot stricte.
    pattern = r"(?<!\w)" + re.escape(term.lower().strip()) + r"\d*(?!\w)"
    return re.search(pattern, text_lower) is not None


def compare_cv_to_job_local(cv_text: str, job_text: str) -> dict:
    keywords = _extract_keywords(job_text)
    cv_lower = cv_text.lower()

    found = [kw for kw in keywords if _contains(cv_lower, kw)]
    missing = [kw for kw in keywords if kw not in found]
    match_score = round(100 * len(found) / len(keywords)) if keywords else 100

    suggestions = [
        {"missing_keyword": kw, "suggestion": SUGGESTION_TEMPLATE.format(keyword=kw)}
        for kw in missing
    ]

    return {
        "keywords_required": keywords,
        "keywords_found_in_cv": found,
        "keywords_missing": missing,
        "match_score": match_score,
        "suggestions": suggestions,
    }


def _reorder_skills(skills: list[str], job_keywords: list[str]) -> list[str]:
    keywords_lower = [kw.lower() for kw in job_keywords]

    def matches_job(skill: str) -> bool:
        return any(_contains(skill.lower(), kw) or _contains(kw, skill.lower()) for kw in keywords_lower)

    matching = [s for s in skills if matches_job(s)]
    rest = [s for s in skills if not matches_job(s)]
    return matching + rest


PRESENT_MARKERS = {"present", "présent", "current", "ongoing", "aujourd'hui", "actuel", "en cours", "now"}


def _normalize_present_dates(content: dict) -> None:
    for exp in content.get("experiences", []):
        if exp.get("end_date", "").strip().lower() in PRESENT_MARKERS:
            exp["end_date"] = ""
    for edu in content.get("educations", []):
        if edu.get("end_date", "").strip().lower() in PRESENT_MARKERS:
            edu["end_date"] = ""


def restructure_cv_local(cv_text: str, job_text: str = "") -> dict:
    from llama_cpp import LlamaGrammar

    llm = _get_llm()
    grammar = LlamaGrammar.from_json_schema(json.dumps(CV_CONTENT_JSON_SCHEMA))

    # Les mots-clés de l'offre sont extraits séparément et ne sont jamais montrés au modèle pendant
    # la restructuration : lui donner cette liste l'incitait à "inventer" des compétences absentes
    # du CV pour coller à l'offre. La mise en avant se fait ensuite de façon déterministe (_reorder_skills).
    job_keywords = _extract_keywords(job_text) if job_text.strip() else []

    output = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": RESTRUCTURE_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": build_restructure_user_message(cv_text[:MAX_INPUT_CHARS]),
            },
        ],
        grammar=grammar,
        temperature=0.0,
        max_tokens=4000,
    )

    content = json.loads(output["choices"][0]["message"]["content"])
    _normalize_present_dates(content)

    if job_keywords:
        content["skills"] = _reorder_skills(content.get("skills", []), job_keywords)
        cv_lower = cv_text.lower()
        found = [kw for kw in job_keywords if _contains(cv_lower, kw)]
        missing = [kw for kw in job_keywords if kw not in found]
    else:
        found, missing = [], []

    return {
        "cv_content": content,
        "job_keywords_found": found,
        "job_keywords_missing": missing,
    }
