"""Automated tests. Run from the project folder:  python -m unittest discover tests -v"""
import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.eligibility import analyse_all, evaluate_student_for_role, summarise_by_role
from src.exceptions import DataFileError, InvalidRecordError, MissingColumnError
from src.loaders import load_jobs, load_students, load_taxonomy
from src.report import CSV_COLUMNS, format_table, write_csv_report
from src.skills import calculate_skill_match, normalise_skill, parse_skill_list
from src.taxonomy import count_skills, tree_lines, validate_taxonomy
from src.validators import parse_number, validate_job, validate_student_row

HEADER = "student_id,name,programme,percentage,cgpa,skills\n"


def write_temp(folder, name, text):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)
    return path


def make_student(**changes):
    student = {"student_id": "S1", "name": "Test", "programme": "MCA",
               "percentage": 70.0, "cgpa": None, "skills": ["python", "sql"]}
    student.update(changes)
    return student


def make_job(**changes):
    job = {"role_name": "Dev", "min_percentage": 60.0, "min_cgpa": 6.0,
           "min_skill_match": 50.0, "required_skills": ["python", "sql"]}
    job.update(changes)
    return job


class TestSkills(unittest.TestCase):
    def test_normalise_case_spaces_alias(self):
        self.assertEqual(normalise_skill("  PY "), "python")
        self.assertEqual(normalise_skill("Fast   API"), "fastapi")
        self.assertEqual(normalise_skill("Git"), "git")

    def test_parse_skill_list_removes_duplicates_and_blanks(self):
        self.assertEqual(parse_skill_list("Python; py ;; SQL | sql"), ["python", "sql"])

    def test_match_full_partial_none(self):
        self.assertEqual(calculate_skill_match(["python", "sql"], ["Python", "SQL"])[0], 100.0)
        score, matched, missing = calculate_skill_match(["python"], ["python", "sql"])
        self.assertEqual((score, matched, missing), (50.0, ["python"], ["sql"]))
        self.assertEqual(calculate_skill_match([], ["python"])[0], 0.0)

    def test_match_edge_no_required_skills(self):
        self.assertEqual(calculate_skill_match(["python"], []), (100.0, [], []))


class TestValidators(unittest.TestCase):
    def test_parse_number_valid_and_blank(self):
        self.assertEqual(parse_number("78.5", "percentage", 0, 100), 78.5)
        self.assertIsNone(parse_number("  ", "percentage", 0, 100))

    def test_parse_number_invalid(self):
        for bad in ("abc", "nan", "inf", "150", "-1"):
            with self.assertRaises(InvalidRecordError):
                parse_number(bad, "percentage", 0, 100)

    def test_student_row_needs_a_score(self):
        row = dict(student_id="S1", name="A", programme="MCA", percentage="", cgpa="", skills="python")
        with self.assertRaises(InvalidRecordError):
            validate_student_row(row)

    def test_student_row_wrong_column_count(self):
        row = dict(student_id="S1", name="A", programme="MCA", percentage="70", cgpa=None, skills="x")
        with self.assertRaises(InvalidRecordError):
            validate_student_row(row)

    def test_job_validation(self):
        good = validate_job({"role_name": "X", "min_percentage": 60, "min_cgpa": 6,
                             "required_skills": ["Py", "SQL"]})
        self.assertEqual(good["required_skills"], ["python", "sql"])
        self.assertEqual(good["min_skill_match"], 60.0)  # default
        with self.assertRaises(InvalidRecordError):
            validate_job({"role_name": "X", "min_percentage": 60, "min_cgpa": 6, "required_skills": []})
        with self.assertRaises(InvalidRecordError):
            validate_job({"role_name": "X", "min_cgpa": 6, "required_skills": ["a"]})


class TestLoaders(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_missing_students_file(self):
        with self.assertRaises(DataFileError):
            load_students(os.path.join(self.tmp.name, "nope.csv"))

    def test_empty_students_file(self):
        with self.assertRaises(DataFileError):
            load_students(write_temp(self.tmp.name, "empty.csv", ""))

    def test_missing_column(self):
        path = write_temp(self.tmp.name, "s.csv", "student_id,name\nS1,A\n")
        with self.assertRaises(MissingColumnError) as ctx:
            load_students(path)
        self.assertIn("cgpa", str(ctx.exception))

    def test_bad_rows_skipped_good_rows_kept(self):
        text = HEADER + (
            "S1,Asha,MCA,70,,Python\n"          # good
            "S2,Ben,MCA,abc,,Python\n"          # invalid number
            "S3,Cara,MCA,60\n"                  # malformed (too few columns)
            "S1,Dup,MCA,70,,Python\n"           # duplicate id
        )
        students, errors = load_students(write_temp(self.tmp.name, "s.csv", text))
        self.assertEqual([s["student_id"] for s in students], ["S1"])
        self.assertEqual(len(errors), 3)

    def test_jobs_bad_json_and_not_list(self):
        with self.assertRaises(DataFileError):
            load_jobs(write_temp(self.tmp.name, "j.json", "{not json"))
        with self.assertRaises(DataFileError):
            load_jobs(write_temp(self.tmp.name, "j2.json", '{"a": 1}'))

    def test_jobs_invalid_role_skipped(self):
        text = ('[{"role_name":"OK","min_percentage":60,"min_cgpa":6,"required_skills":["python"]},'
                '{"role_name":"Bad","min_percentage":"x","min_cgpa":6,"required_skills":["python"]}]')
        jobs, errors = load_jobs(write_temp(self.tmp.name, "j.json", text))
        self.assertEqual(len(jobs), 1)
        self.assertEqual(len(errors), 1)

    def test_sample_files_load(self):
        base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
        students, errors = load_students(os.path.join(base, "students.csv"))
        jobs, job_errors = load_jobs(os.path.join(base, "jobs.json"))
        self.assertEqual((len(students), len(errors)), (10, 0))
        self.assertEqual((len(jobs), len(job_errors)), (3, 0))
        self.assertGreater(count_skills(load_taxonomy(os.path.join(base, "skill_taxonomy.json"))), 0)

    def test_invalid_taxonomy_file(self):
        with self.assertRaises(DataFileError):
            load_taxonomy(write_temp(self.tmp.name, "t.json", '{"Programming": ["Python"]}'))


class TestEligibility(unittest.TestCase):
    def test_meets_all_criteria(self):
        result = evaluate_student_for_role(make_student(), make_job())
        self.assertEqual(result["status"], "MEETS CRITERIA")
        self.assertEqual(result["unmet_criteria"], [])

    def test_low_percentage_is_reported(self):
        result = evaluate_student_for_role(make_student(percentage=50.0), make_job())
        self.assertEqual(result["status"], "DOES NOT MEET")
        self.assertIn("Percentage 50 < required 60", result["unmet_criteria"])

    def test_cgpa_only_student(self):
        ok = evaluate_student_for_role(make_student(percentage=None, cgpa=7.0), make_job())
        low = evaluate_student_for_role(make_student(percentage=None, cgpa=5.0), make_job())
        self.assertEqual(ok["status"], "MEETS CRITERIA")
        self.assertIn("CGPA 5 < required 6", low["unmet_criteria"])

    def test_skill_gap_and_boundary(self):
        # exactly 50% with minimum 50% -> meets (boundary)
        result = evaluate_student_for_role(make_student(skills=["python"]), make_job())
        self.assertEqual(result["skill_match"], 50.0)
        self.assertEqual(result["status"], "MEETS CRITERIA")
        self.assertEqual(result["missing_skills"], ["sql"])

    def test_name_and_programme_do_not_change_result(self):
        a = evaluate_student_for_role(make_student(name="Aaa", programme="X College"), make_job())
        b = evaluate_student_for_role(make_student(name="Zzz", programme="Y University"), make_job())
        self.assertEqual((a["status"], a["skill_match"]), (b["status"], b["skill_match"]))

    def test_analyse_and_summary(self):
        students = [make_student(student_id="A"), make_student(student_id="B", skills=[])]
        results = analyse_all(students, [make_job()])
        self.assertEqual(len(results), 2)
        self.assertEqual(summarise_by_role(results), [["Dev", 2, 1, 1]])


class TestTaxonomyRecursion(unittest.TestCase):
    def test_empty_category(self):
        self.assertEqual(count_skills({}), 0)
        self.assertEqual(tree_lines({}), [])

    def test_single_child(self):
        self.assertEqual(count_skills({"Python": {}}), 1)
        self.assertEqual(tree_lines({"Python": {}}), ["- Python"])

    def test_several_nested_levels(self):
        tree = {"Programming": {"Python": {"FastAPI": {}, "NumPy": {}}, "Java": {}}}
        self.assertEqual(count_skills(tree), 5)
        self.assertEqual(tree_lines(tree), [
            "- Programming", "    - Python", "        - FastAPI", "        - NumPy", "    - Java"])

    def test_validate_taxonomy(self):
        self.assertIsNone(validate_taxonomy({"A": {"B": {}}}))
        self.assertIsNotNone(validate_taxonomy({"A": ["B"]}))


class TestReport(unittest.TestCase):
    def test_csv_report_columns_and_rows(self):
        results = analyse_all([make_student()], [make_job()])
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "sub", "report.csv")  # folder created automatically
            write_csv_report(results, path)
            with open(path, newline="", encoding="utf-8-sig") as file:
                rows = list(csv.reader(file))
        self.assertEqual(rows[0], CSV_COLUMNS)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][-1], "MEETS CRITERIA")

    def test_csv_report_unwritable_path(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(DataFileError):
                write_csv_report([], folder)  # a folder is not a file

    def test_format_table(self):
        table = format_table(["A", "B"], [["1", "22"]])
        self.assertEqual(len(table.splitlines()), 5)
        self.assertIn("| A | B  |", table)


if __name__ == "__main__":
    unittest.main()
