import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from backend.scoring import calculate_match_score
from backend.skill_gap import calculate_skill_gap


def load_jobs():
    return pd.read_csv("data/jobs.csv")


def recommend_jobs(resume_text, detected_skills, top_n=5):

    jobs = load_jobs()

    # Convert detected skills to lowercase
    resume_skills = [skill.lower() for skill in detected_skills]

    results = []

    for _, job in jobs.iterrows():

        # Get required skills for this job
        job_skills = [
            skill.strip().lower()
            for skill in job["skills"].split(",")
        ]

        # Calculate matching and missing skills
        # Calculate matching and missing skills
        matched_skills, missing_skills = calculate_skill_gap(
            resume_skills,
            job_skills
   )
        



        # Calculate skill match percentage
        if len(job_skills) > 0:
            skill_score = (
                len(matched_skills) / len(job_skills)
            ) * 100
        else:
            skill_score = 0

        # TF-IDF similarity
        resume_skill_text = " ".join(resume_skills)
        job_skill_text = " ".join(job_skills)

        vectorizer = TfidfVectorizer()

        tfidf_matrix = vectorizer.fit_transform(
            [resume_skill_text, job_skill_text]
        )

        similarity = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:2]
        )[0][0]

        tfidf_score = similarity * 100

        # Final score
        final_score = calculate_match_score(
            skill_score,
            tfidf_score
        )

        results.append({
            "job_title": job["job_title"],
            "skills": job["skills"],
            "description": job["description"],
            "match_percentage": final_score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills
        })

    recommendations = pd.DataFrame(results)

    # Sort from highest match to lowest
    recommendations = recommendations.sort_values(
        by="match_percentage",
        ascending=False
    )

    return recommendations.head(top_n)