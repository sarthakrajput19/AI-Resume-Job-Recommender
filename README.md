# 🤖 CareerMatch AI

## AI-Based Resume & Job Recommendation System

CareerMatch AI is a Python and Streamlit based application that analyzes a user's resume and recommends suitable job roles based on their skills.

The system uses Natural Language Processing techniques, TF-IDF vectorization, cosine similarity, skill matching, and rule-based analysis to compare resume skills with job requirements.

---

## 🚀 Features

- 📄 PDF Resume Upload
- 📝 Resume Text Extraction
- 🧠 Automatic Skill Detection
- 🎯 ATS-Style Resume Score
- 💼 Job Role Recommendations
- 📊 Job Match Percentage
- 🏆 Best Job Match
- 🧩 Skill Gap Analysis
- 💡 Career Insights
- 📚 Recommended Skills to Learn
- 📊 Skill Match Analytics
- 🔎 Job Search and Filtering
- 📥 Downloadable Resume Analysis Report
- 🎨 Professional Streamlit Interface

---

## 🧠 Technologies Used

### Programming Language

- Python

### Framework

- Streamlit

### Libraries

- Pandas
- Scikit-learn
- PyPDF

### AI / NLP Techniques

- TF-IDF Vectorization
- Cosine Similarity
- Rule-Based Skill Extraction
- Skill Matching
- Weighted Recommendation Scoring

---

## 🏗️ Project Structure

```text
AI-Resume-Job-Recommender
│
├── backend
│   ├── __init__.py
│   ├── analytics.py
│   ├── ats_scorer.py
│   ├── career_insights.py
│   ├── job_filter.py
│   ├── learning_recommendations.py
│   ├── recommender.py
│   ├── resume_parser.py
│   ├── scoring.py
│   └── skill_extractor.py
│
├── data
│   └── jobs.csv
│
├── frontend
│
├── utils
│   └── report_generator.py
│
├── app.py
├── requirements.txt
├── README.md
└── venv