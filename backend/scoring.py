def calculate_match_score(skill_score, tfidf_score):
    """
    Calculate the final job match score.

    70% weight is given to skill matching.
    30% weight is given to TF-IDF similarity.
    """

    final_score = (
        (skill_score * 0.70) +
        (tfidf_score * 0.30)
    )

    return round(final_score, 2)