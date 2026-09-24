def generate_career_insights(
    detected_skills,
    ats_score,
    top_job,
    missing_skills
):
    """
    Generate simple career insights from resume analysis.
    """

    skill_count = len(detected_skills)

    # Resume strength
    if ats_score >= 80:
        resume_strength = "Excellent"
    elif ats_score >= 60:
        resume_strength = "Good"
    elif ats_score >= 40:
        resume_strength = "Average"
    else:
        resume_strength = "Needs Improvement"

    # Career readiness
    if skill_count >= 8 and not missing_skills:
        career_readiness = "Highly Ready"
    elif skill_count >= 5:
        career_readiness = "Moderately Ready"
    else:
        career_readiness = "Beginner Level"

    return {
        "skill_count": skill_count,
        "resume_strength": resume_strength,
        "career_readiness": career_readiness,
        "top_job": top_job,
        "skills_to_improve": missing_skills
    }