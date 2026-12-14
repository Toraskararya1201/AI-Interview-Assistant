
SKILL_KEYWORDS = [
    "Python",
    "C++",
    "Java",
    "JavaScript",
    "SQL",
    "MongoDB",
    "MySQL",
    "React",
    "Node.js",
    "Streamlit",
    "Machine Learning",
    "Deep Learning",
    "Artificial Intelligence",
    "Data Structures",
    "Algorithms",
    "OOP",
    "DBMS",
    "Operating Systems",
    "Computer Networks",
    "Git",
    "GitHub",
    "HTML",
    "CSS",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "TensorFlow",
    "PyTorch",
    "Flask",
    "Django",
    "REST API",
    "Generative AI",
    "LLM",
    "RAG",
    "Prompt Engineering"
]


def extract_skills(resume_text):
    if not resume_text:
        return []

    resume_lower = resume_text.lower()

    found_skills = []

    for skill in SKILL_KEYWORDS:
        if skill.lower() in resume_lower:
            found_skills.append(skill)

    return found_skills
