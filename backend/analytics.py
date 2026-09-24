def get_skill_statistics(detected_skills, required_skills):
    """
    Calculate basic skill statistics for visual analytics.
    """

    detected = {
        skill.strip().lower()
        for skill in detected_skills
    }

    required = {
        skill.strip().lower()
        for skill in required_skills
    }

    matched = detected.intersection(required)
    missing = required.difference(detected)

    return {
        "your_skills": len(detected),
        "required_skills": len(required),
        "matched_skills": len(matched),
        "missing_skills": len(missing)
    }