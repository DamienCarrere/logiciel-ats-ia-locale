from backend.nlp.keyword_matcher import match_keywords


def test_match_keywords_basic():
    job_text = "Recherche développeur Python avec expérience en gestion de projet agile et Docker."
    cv_text = "Développeur Python depuis 3 ans, maîtrise de Docker et du travail d'équipe."

    result = match_keywords(cv_text, job_text)

    assert "Python" in result["keywords_required"]
    assert "Python" in result["keywords_found_in_cv"]
    assert "Docker" in result["keywords_found_in_cv"]
    assert "Gestion de projet" in result["keywords_missing"]
    assert "Agile" in result["keywords_missing"]
    assert 0 < result["match_score"] < 100
    assert any(s["missing_keyword"] == "Gestion de projet" for s in result["suggestions"])


def test_match_keywords_no_required_keywords():
    result = match_keywords("CV sans rapport", "Offre sans aucun mot-clé du dictionnaire")
    assert result["keywords_required"] == []
    assert result["match_score"] == 100
