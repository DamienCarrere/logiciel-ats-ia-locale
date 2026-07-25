from backend.llm.local_llm import _normalize_present_dates, _reorder_skills


def test_reorder_skills_prioritizes_matching_ones():
    skills = ["Excel", "Python", "Communication", "SQL"]
    job_keywords = ["python", "sql"]

    reordered = _reorder_skills(skills, job_keywords)

    assert reordered[:2] == ["Python", "SQL"] or set(reordered[:2]) == {"Python", "SQL"}
    assert set(reordered) == set(skills)


def test_reorder_skills_does_not_add_or_remove():
    skills = ["Excel", "Communication"]
    job_keywords = ["python", "docker"]

    reordered = _reorder_skills(skills, job_keywords)

    assert set(reordered) == set(skills)
    assert len(reordered) == len(skills)


def test_normalize_present_dates():
    content = {
        "experiences": [{"end_date": "present"}, {"end_date": "2020"}],
        "educations": [{"end_date": "présent"}],
    }
    _normalize_present_dates(content)

    assert content["experiences"][0]["end_date"] == ""
    assert content["experiences"][1]["end_date"] == "2020"
    assert content["educations"][0]["end_date"] == ""
