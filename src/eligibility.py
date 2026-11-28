"""Compare each student with each role and explain the result."""
from .skills import calculate_skill_match


def evaluate_student_for_role(student, job):
    """Return one result dict with status and reasons.

    Rules (same for every student, nothing hidden):
      1. If the student has a percentage, it must be >= the role's min_percentage.
      2. If the student has a CGPA, it must be >= the role's min_cgpa.
      3. The skill-match score must be >= the role's min_skill_match.
    Only fields present in the input data are used. Name, programme and
    college are NEVER used to decide.
    """
    unmet = []
    checked = []

    percentage = student["percentage"]
    if percentage is not None:
        checked.append(f"Percentage {percentage:g}")
        if percentage < job["min_percentage"]:
            unmet.append(f"Percentage {percentage:g} < required {job['min_percentage']:g}")

    cgpa = student["cgpa"]
    if cgpa is not None:
        checked.append(f"CGPA {cgpa:g}")
        if cgpa < job["min_cgpa"]:
            unmet.append(f"CGPA {cgpa:g} < required {job['min_cgpa']:g}")

    score, matched, missing = calculate_skill_match(student["skills"], job["required_skills"])
    if score < job["min_skill_match"]:
        unmet.append(f"Skill match {score:g}% < required {job['min_skill_match']:g}%")

    return {
        "student_id": student["student_id"],
        "name": student["name"],
        "programme": student["programme"],
        "role": job["role_name"],
        "academic_checked": ", ".join(checked),
        "skill_match": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "unmet_criteria": unmet,
        "status": "MEETS CRITERIA" if not unmet else "DOES NOT MEET",
    }


def analyse_all(students, jobs):
    """Evaluate every student against every role."""
    results = []
    for job in jobs:
        for student in students:
            results.append(evaluate_student_for_role(student, job))
    return results


def summarise_by_role(results):
    """Return rows of [role, total, meets, does not meet]."""
    counts = {}
    for result in results:
        entry = counts.setdefault(result["role"], [0, 0])
        entry[0] += 1
        if result["status"] == "MEETS CRITERIA":
            entry[1] += 1
    return [[role, total, meets, total - meets] for role, (total, meets) in counts.items()]
