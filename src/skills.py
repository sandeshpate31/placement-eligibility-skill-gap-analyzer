"""Skill helpers: normalise names and compute the transparent skill-match score.

SCORING FORMULA (visible and simple):

    skill_match % = (number of required skills the student has
                     / number of required skills for the role) * 100

Limit: this is only a KEYWORD match. Having the word "python" in a list is
not proof that the student is competent in Python.
"""
import re

# Different spellings of the same skill -> one standard (canonical) name.
# Only text that is literally in the data is changed. Nothing is guessed.
ALIASES = {
    "py": "python",
    "python3": "python",
    "python 3": "python",
    "js": "javascript",
    "fast api": "fastapi",
    "ml": "machine learning",
    "llms": "llm",
    "large language models": "llm",
    "ms excel": "excel",
    "microsoft excel": "excel",
    "postgres": "postgresql",
    "node js": "nodejs",
    "node.js": "nodejs",
    "prompt engg": "prompt engineering",
}


def normalise_skill(raw):
    """Lower-case, trim, collapse extra spaces and apply the alias table."""
    if not isinstance(raw, str):
        return ""
    text = re.sub(r"\s+", " ", raw.strip().lower())
    return ALIASES.get(text, text)


def parse_skill_list(text):
    """Turn 'Python; SQL | git' into ['python', 'sql', 'git'] (no duplicates)."""
    skills = []
    for part in re.split(r"[;|]", text or ""):
        skill = normalise_skill(part)
        if skill and skill not in skills:
            skills.append(skill)
    return skills


def calculate_skill_match(student_skills, required_skills):
    """Return (score_percent, matched_skills, missing_skills).

    If a role lists no required skills, the score is 100.0 (nothing is missing).
    """
    required = []
    for skill in required_skills:
        skill = normalise_skill(skill)
        if skill and skill not in required:
            required.append(skill)

    if not required:
        return 100.0, [], []

    student_set = {normalise_skill(s) for s in student_skills}
    matched = [s for s in required if s in student_set]
    missing = [s for s in required if s not in student_set]
    score = round(len(matched) / len(required) * 100, 1)
    return score, matched, missing
