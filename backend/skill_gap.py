def calculate_skill_gap(detected_skills, required_skills):
    """
    Compare resume skills with the skills required by a job.
    Returns matched skills and missing skills.
    """

    # Convert everything to lowercase for comparison
    resume_skills = {
        skill.strip().lower()
        for skill in detected_skills
    }

    job_skills = {
        skill.strip().lower()
        for skill in required_skills
    }

    # Skills already present in the resume
    matched_skills = sorted(
        resume_skills.intersection(job_skills)
    )

    # Skills missing from the resume
    missing_skills = sorted(
        job_skills.difference(resume_skills)
    )

    return matched_skills, missing_skills