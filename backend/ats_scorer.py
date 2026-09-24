def calculate_ats_score(resume_text, detected_skills):
    """
    Calculate an ATS-style resume score based on
    resume completeness and detected technical skills.
    """

    score = 0

    text = resume_text.lower()

    # 1. Resume length
    word_count = len(resume_text.split())

    if word_count >= 300:
        score += 20
    elif word_count >= 150:
        score += 15
    elif word_count >= 75:
        score += 10
    else:
        score += 5

    # 2. Technical skills
    skill_count = len(detected_skills)

    if skill_count >= 10:
        score += 30
    elif skill_count >= 7:
        score += 25
    elif skill_count >= 4:
        score += 20
    elif skill_count >= 2:
        score += 10
    else:
        score += 5

    # 3. Important resume sections
    sections = {
        "education": 10,
        "experience": 10,
        "project": 10,
        "skill": 10,
        "contact": 10
    }

    for section, points in sections.items():
        if section in text:
            score += points

    return min(score, 100)