MAX_SCORE = 100


def compute_score(issues: list[dict]) -> dict:
    total_points_lost = sum(issue.get("points_lost", 0) for issue in issues)
    score = max(0, round(MAX_SCORE - total_points_lost))

    if score >= 85:
        verdict = "Excellent"
    elif score >= 65:
        verdict = "Correct"
    elif score >= 40:
        verdict = "À améliorer"
    else:
        verdict = "Problématique"

    return {
        "score": score,
        "verdict": verdict,
        "issues": sorted(issues, key=lambda i: i.get("points_lost", 0), reverse=True),
    }
