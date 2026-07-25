import re

from backend.config import ATS_SAFE_BULLETS, ATS_SAFE_FONTS, DATE_PATTERNS, SECTION_KEYWORDS

DATE_REGEXES = [re.compile(pattern, re.IGNORECASE) for pattern in DATE_PATTERNS]


def _check_sections(full_text: str) -> list[dict]:
    text_lower = full_text.lower()
    issues = []
    missing = []
    for section_key, keywords in SECTION_KEYWORDS.items():
        if not any(keyword in text_lower for keyword in keywords):
            missing.append(section_key)
    if missing:
        issues.append(
            {
                "id": "missing_sections",
                "severity": "high",
                "category": "structure",
                "message": f"Sections standard non détectées : {', '.join(missing)}. "
                           "Utilisez des titres explicites (ex: 'Expérience', 'Formation', 'Compétences').",
                "points_lost": 25 * len(missing) / len(SECTION_KEYWORDS),
            }
        )
    return issues


def _check_layout(parsed: dict) -> list[dict]:
    issues = []
    if parsed.get("columns_detected"):
        issues.append(
            {
                "id": "multi_column",
                "severity": "high",
                "category": "layout",
                "message": "Mise en page en plusieurs colonnes détectée. Les ATS lisent souvent le texte "
                            "dans le désordre avec ce type de mise en page. Privilégiez une seule colonne.",
                "points_lost": 20,
            }
        )
    if parsed.get("tables_count", 0) > 0:
        issues.append(
            {
                "id": "tables_present",
                "severity": "high",
                "category": "layout",
                "message": f"{parsed['tables_count']} tableau(x) détecté(s). Les tableaux sont souvent mal "
                            "interprétés par les ATS. Utilisez des paragraphes simples.",
                "points_lost": 20,
            }
        )
    return issues


def _check_images(parsed: dict) -> list[dict]:
    issues = []
    if parsed.get("images_count", 0) > 0:
        text_len = len(parsed.get("full_text", "").strip())
        if text_len < 200:
            issues.append(
                {
                    "id": "scanned_cv",
                    "severity": "high",
                    "category": "images",
                    "message": "Très peu de texte détecté malgré la présence d'image(s) : le CV est peut-être "
                                "un scan/une image, illisible par un ATS.",
                    "points_lost": 15,
                }
            )
        else:
            issues.append(
                {
                    "id": "images_present",
                    "severity": "medium",
                    "category": "images",
                    "message": f"{parsed['images_count']} image(s) détectée(s) (logo, photo...). Les ATS "
                                "ignorent les images ; évitez d'y placer des informations importantes.",
                    "points_lost": 15,
                }
            )
    return issues


def _check_fonts(parsed: dict) -> list[dict]:
    issues = []
    fonts = parsed.get("fonts_used") or set()
    non_standard = {f for f in fonts if f and f not in ATS_SAFE_FONTS}
    if non_standard:
        issues.append(
            {
                "id": "non_standard_fonts",
                "severity": "low",
                "category": "typography",
                "message": f"Police(s) non standard détectée(s) : {', '.join(sorted(non_standard))}. "
                            "Préférez Arial, Calibri, Times New Roman, Georgia ou Verdana.",
                "points_lost": 10,
            }
        )
    return issues


def _check_header_footer(parsed: dict) -> list[dict]:
    issues = []
    header_footer = parsed.get("header_footer_text", "")
    if header_footer and re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+|\b\d[\d ().-]{7,}\d\b", header_footer):
        issues.append(
            {
                "id": "contact_in_header_footer",
                "severity": "medium",
                "category": "structure",
                "message": "Coordonnées (email/téléphone) détectées dans l'en-tête ou le pied de page : "
                            "beaucoup d'ATS ignorent ce contenu. Placez-les dans le corps du document.",
                "points_lost": 10,
            }
        )
    if parsed.get("has_textboxes"):
        issues.append(
            {
                "id": "textboxes_present",
                "severity": "high",
                "category": "structure",
                "message": "Zone(s) de texte flottante(s) détectée(s). Leur contenu est souvent invisible "
                            "pour les ATS. Utilisez uniquement des paragraphes normaux.",
                "points_lost": 10,
            }
        )
    return issues


def _check_bullets(parsed: dict) -> list[dict]:
    issues = []
    bullet_chars = {
        p["bullet_char"] for p in parsed.get("paragraphs", [])
        if p.get("is_bullet") and p.get("bullet_char")
    }
    non_standard = bullet_chars - ATS_SAFE_BULLETS
    if non_standard:
        issues.append(
            {
                "id": "non_standard_bullets",
                "severity": "low",
                "category": "typography",
                "message": f"Symboles de puce non standard détectés : {' '.join(sorted(non_standard))}. "
                            "Préférez des puces simples (•, -, *).",
                "points_lost": 5,
            }
        )
    return issues


def _check_dates(parsed: dict) -> list[dict]:
    full_text = parsed.get("full_text", "")
    if not full_text.strip():
        return []
    has_recognizable_date = any(regex.search(full_text) for regex in DATE_REGEXES)
    if not has_recognizable_date:
        return [
            {
                "id": "non_standard_dates",
                "severity": "low",
                "category": "structure",
                "message": "Aucun format de date standard détecté (ex: 01/2022, Janvier 2022, 2020-2023). "
                            "Vérifiez que vos dates sont écrites de façon explicite.",
                "points_lost": 10,
            }
        ]
    return []


def _check_filename(parsed: dict) -> list[dict]:
    filename = parsed.get("filename", "")
    stem = filename.rsplit(".", 1)[0] if "." in filename else filename
    if re.search(r"\s", stem) or re.search(r"[^A-Za-z0-9_\-]", stem):
        return [
            {
                "id": "filename_not_clean",
                "severity": "info",
                "category": "metadata",
                "message": f"Nom de fichier '{filename}' : évitez les espaces et caractères spéciaux, "
                            "préférez un format du type 'Prenom_Nom_CV.docx'.",
                "points_lost": 5,
            }
        ]
    return []


def analyze_ats_issues(parsed: dict) -> list[dict]:
    issues: list[dict] = []
    issues += _check_sections(parsed.get("full_text", ""))
    issues += _check_layout(parsed)
    issues += _check_images(parsed)
    issues += _check_fonts(parsed)
    issues += _check_header_footer(parsed)
    issues += _check_bullets(parsed)
    issues += _check_dates(parsed)
    issues += _check_filename(parsed)
    return issues
