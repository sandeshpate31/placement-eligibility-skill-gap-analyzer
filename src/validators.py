"""Validation functions for student rows and job-role records."""
import math

from .exceptions import InvalidRecordError
from .skills import normalise_skill, parse_skill_list


def parse_number(text, label, low, high):
    """Convert text to a float between low and high.

    Returns None if the text is blank (value not given).
    Raises InvalidRecordError for non-numbers (including 'nan'/'inf') or
    values outside the allowed range.
    """
    text = str(text).strip()
    if text == "":
        return None
    try:
        value = float(text)
    except ValueError:
        raise InvalidRecordError(f"{label} '{text}' is not a number")
    if not math.isfinite(value):
        raise InvalidRecordError(f"{label} '{text}' is not a valid number")
    if not low <= value <= high:
        raise InvalidRecordError(f"{label} {value:g} must be between {low} and {high}")
    return value


def validate_student_row(row):
    """Check one CSV row (a dict) and return a clean student dict."""
    # DictReader puts extra values under the key None and missing ones as None.
    if None in row or any(value is None for value in row.values()):
        raise InvalidRecordError("wrong number of columns in this row")

    student_id = row["student_id"].strip()
    name = row["name"].strip()
    if not student_id:
        raise InvalidRecordError("student_id is empty")
    if not name:
        raise InvalidRecordError(f"name is empty for student {student_id}")

    percentage = parse_number(row["percentage"], "percentage", 0, 100)
    cgpa = parse_number(row["cgpa"], "cgpa", 0, 10)
    if percentage is None and cgpa is None:
        raise InvalidRecordError(f"student {student_id} has neither percentage nor cgpa")

    return {
        "student_id": student_id,
        "name": name,
        "programme": row["programme"].strip(),  # shown only; never used to decide
        "percentage": percentage,
        "cgpa": cgpa,
        "skills": parse_skill_list(row["skills"]),
    }


def validate_job(item):
    """Check one job-role record (a dict from JSON) and return a clean dict."""
    if not isinstance(item, dict):
        raise InvalidRecordError("role must be a JSON object")

    role_name = item.get("role_name")
    if not isinstance(role_name, str) or not role_name.strip():
        raise InvalidRecordError("role_name is missing or empty")

    def required_number(key, low, high):
        if key not in item:
            raise InvalidRecordError(f"'{key}' is missing for role {role_name}")
        value = parse_number(item[key], key, low, high)
        if value is None:
            raise InvalidRecordError(f"'{key}' is empty for role {role_name}")
        return value

    min_percentage = required_number("min_percentage", 0, 100)
    min_cgpa = required_number("min_cgpa", 0, 10)
    min_skill_match = (
        parse_number(item["min_skill_match"], "min_skill_match", 0, 100)
        if "min_skill_match" in item
        else 60.0
    )
    if min_skill_match is None:
        min_skill_match = 60.0

    skills = item.get("required_skills")
    if not isinstance(skills, list) or not skills:
        raise InvalidRecordError(f"required_skills must be a non-empty list for role {role_name}")
    required_skills = []
    for skill in skills:
        skill = normalise_skill(skill)
        if skill and skill not in required_skills:
            required_skills.append(skill)
    if not required_skills:
        raise InvalidRecordError(f"required_skills has no usable names for role {role_name}")

    return {
        "role_name": role_name.strip(),
        "min_percentage": min_percentage,
        "min_cgpa": min_cgpa,
        "min_skill_match": min_skill_match,
        "required_skills": required_skills,
    }
