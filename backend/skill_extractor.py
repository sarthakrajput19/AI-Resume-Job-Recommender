import re


SKILL_ALIASES = {
    "Python": ["python", "python3"],
    "Java": ["java"],
    "C++": ["c++", "cpp"],
    "C": ["programming in c", "c language"],
    "SQL": ["sql", "structured query language"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "Artificial Intelligence": [
        "artificial intelligence",
        "ai"
    ],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Scikit-Learn": ["scikit-learn", "sklearn"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Flask": ["flask"],
    "Django": ["django"],
    "HTML": ["html"],
    "CSS": ["css"],
    "JavaScript": ["javascript", "js"],
    "React": ["react", "reactjs"],
    "Node.js": ["node.js", "nodejs"],
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker"],
    "AWS": ["aws", "amazon web services"],
    "Linux": ["linux"],
    "Excel": ["excel", "microsoft excel"],
    "Power BI": ["power bi"],
    "Tableau": ["tableau"],
    "MongoDB": ["mongodb", "mongo db"],
    "MySQL": ["mysql"],
    "Statistics": ["statistics"],
"Spring": ["spring", "spring boot"],
"Jenkins": ["jenkins"],
"Networking": ["networking", "computer networks"],
"Security": ["security", "cybersecurity"],
"Oracle": ["oracle"],
"Communication": ["communication", "communication skills"]
}


def contains_skill(text, keyword):
    """
    Check whether a skill appears as a complete term.
    """
    pattern = r"(?<![a-zA-Z0-9])" + re.escape(keyword) + r"(?![a-zA-Z0-9])"
    return re.search(pattern, text, re.IGNORECASE) is not None


def extract_skills(resume_text):

    if not resume_text:
        return []

    resume_text = resume_text.lower()

    detected_skills = []

    for skill_name, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            if contains_skill(resume_text, alias.lower()):
                detected_skills.append(skill_name)
                break

    return detected_skills