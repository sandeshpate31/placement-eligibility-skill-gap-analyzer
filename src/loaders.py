"""Read the three input files: students (CSV), jobs (JSON), taxonomy (JSON).

Every loader turns low-level problems (missing file, bad JSON, permission
error...) into a clear message instead of letting the program crash.
"""
import csv
import json

from .exceptions import (
    DataFileError,
    InvalidRecordError,
    MissingColumnError,
)
from .taxonomy import validate_taxonomy
from .validators import validate_job, validate_student_row

REQUIRED_STUDENT_COLUMNS = ["student_id", "name", "programme", "percentage", "cgpa", "skills"]


def load_students(path):
    """Return (students, errors). Bad rows are skipped and listed in errors."""
    students = []
    errors = []
    seen_ids = set()
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:
                raise DataFileError(f"Students file is empty: {path}")

            headers = [h.strip().lower() for h in reader.fieldnames]
            missing = [c for c in REQUIRED_STUDENT_COLUMNS if c not in headers]
            if missing:
                raise MissingColumnError(
                    "Students file is missing column(s): " + ", ".join(missing)
                )
            reader.fieldnames = headers

            for row in reader:
                line_no = reader.line_num
                try:
                    student = validate_student_row(row)
                    if student["student_id"] in seen_ids:
                        raise InvalidRecordError(
                            f"duplicate student_id {student['student_id']}"
                        )
                    seen_ids.add(student["student_id"])
                    students.append(student)
                except InvalidRecordError as problem:
                    errors.append(f"Line {line_no}: {problem}")
    except FileNotFoundError:
        raise DataFileError(f"Students file not found: {path}")
    except PermissionError:
        raise DataFileError(f"No permission to read students file: {path}")
    except UnicodeDecodeError:
        raise DataFileError(f"Students file is not valid UTF-8 text: {path}")
    except (csv.Error, OSError) as problem:
        raise DataFileError(f"Could not read students file {path}: {problem}")
    return students, errors


def _read_json(path, label):
    """Open a JSON file and return its content, or raise DataFileError."""
    try:
        with open(path, encoding="utf-8-sig") as file:
            return json.load(file)
    except FileNotFoundError:
        raise DataFileError(f"{label} file not found: {path}")
    except PermissionError:
        raise DataFileError(f"No permission to read {label} file: {path}")
    except json.JSONDecodeError as problem:
        raise DataFileError(f"{label} file is not valid JSON ({problem})")
    except (UnicodeDecodeError, OSError) as problem:
        raise DataFileError(f"Could not read {label} file {path}: {problem}")


def load_jobs(path):
    """Return (jobs, errors). Invalid roles are skipped and listed in errors."""
    data = _read_json(path, "Jobs")
    if not isinstance(data, list):
        raise DataFileError("Jobs file must contain a JSON list of roles")

    jobs = []
    errors = []
    for number, item in enumerate(data, start=1):
        try:
            jobs.append(validate_job(item))
        except InvalidRecordError as problem:
            errors.append(f"Role #{number}: {problem}")
    return jobs, errors


def load_taxonomy(path):
    """Return the nested skill-category dictionary."""
    data = _read_json(path, "Skill taxonomy")
    problem = validate_taxonomy(data)
    if problem:
        raise DataFileError(f"Skill taxonomy file is invalid: {problem}")
    return data
