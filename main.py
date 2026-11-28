"""Placement Eligibility and Skill-Gap Analyzer - main program.

Run:  python main.py
Help: python main.py --help
"""
import argparse
import os
import sys

from src.eligibility import analyse_all, summarise_by_role
from src.exceptions import PlacementError
from src.loaders import load_jobs, load_students, load_taxonomy
from src.report import format_table, results_table, write_csv_report
from src.taxonomy import count_skills, tree_lines

BASE = os.path.dirname(os.path.abspath(__file__))


def build_parser():
    parser = argparse.ArgumentParser(description="Placement Eligibility and Skill-Gap Analyzer")
    parser.add_argument("--students", default=os.path.join(BASE, "data", "students.csv"))
    parser.add_argument("--jobs", default=os.path.join(BASE, "data", "jobs.json"))
    parser.add_argument("--taxonomy", default=os.path.join(BASE, "data", "skill_taxonomy.json"))
    parser.add_argument("--output", default=os.path.join(BASE, "output", "placement_report.csv"))
    return parser


def print_section(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def print_problems(title, problems):
    if problems:
        print_section(title)
        print(format_table(["#", "Problem"], [[i, p] for i, p in enumerate(problems, 1)]))


def run(args):
    students, student_errors = load_students(args.students)
    jobs, job_errors = load_jobs(args.jobs)
    taxonomy = load_taxonomy(args.taxonomy)

    print_problems("SKIPPED STUDENT ROWS (invalid data)", student_errors)
    print_problems("SKIPPED JOB ROLES (invalid data)", job_errors)

    print_section("SKILL CATEGORIES (recursive display)")
    print("\n".join(tree_lines(taxonomy)))
    print(f"\nTotal names in skill tree (counted recursively): {count_skills(taxonomy)}")

    if not students or not jobs:
        print("\nNothing to analyse: need at least one valid student and one valid role.")
        return 1

    results = analyse_all(students, jobs)

    for job in jobs:
        role_results = [r for r in results if r["role"] == job["role_name"]]
        print_section(
            f"ROLE: {job['role_name']}  |  min % {job['min_percentage']:g}, "
            f"min CGPA {job['min_cgpa']:g}, min skill match {job['min_skill_match']:g}%"
        )
        print("Required skills: " + ", ".join(job["required_skills"]))
        print(results_table(role_results))

    print_section("SUMMARY BY ROLE")
    print(format_table(["Role", "Students", "Meets", "Does not meet"], summarise_by_role(results)))

    write_csv_report(results, args.output)
    print(f"\nFull CSV report saved to: {args.output}")
    print(f"Students read: {len(students)} | Rows skipped: {len(student_errors)} | Roles: {len(jobs)}")
    return 0


def main():
    args = build_parser().parse_args()
    try:
        sys.exit(run(args))
    except PlacementError as problem:
        print(f"ERROR: {problem}")
        sys.exit(1)


if __name__ == "__main__":
    main()
