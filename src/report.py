"""Create the CSV report and the terminal tables."""
import csv
import os

from .exceptions import DataFileError

CSV_COLUMNS = [
    "student_id", "name", "programme", "role", "academic_checked",
    "skill_match_percent", "matched_skills", "missing_skills",
    "unmet_criteria", "status",
]


def _join(items):
    return "; ".join(items) if items else "None"


def write_csv_report(results, path):
    """Write the full report to a CSV file (folder is created if needed)."""
    try:
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(CSV_COLUMNS)
            for r in results:
                writer.writerow([
                    r["student_id"], r["name"], r["programme"], r["role"],
                    r["academic_checked"], r["skill_match"],
                    _join(r["matched_skills"]), _join(r["missing_skills"]),
                    _join(r["unmet_criteria"]), r["status"],
                ])
    except PermissionError:
        raise DataFileError(f"No permission to write report: {path} (is it open in Excel?)")
    except OSError as problem:
        raise DataFileError(f"Could not write report {path}: {problem}")


def format_table(headers, rows):
    """Return a simple text table (ASCII only, works in every terminal)."""
    rows = [[str(cell) for cell in row] for row in rows]
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def make_row(cells):
        return "| " + " | ".join(c.ljust(w) for c, w in zip(cells, widths)) + " |"

    out = [line, make_row(headers), line]
    out.extend(make_row(row) for row in rows)
    out.append(line)
    return "\n".join(out)


def _short(text, limit=30):
    return text if len(text) <= limit else text[: limit - 3] + "..."


def results_table(results):
    """On-screen table for ONE role (full details are in the CSV)."""
    headers = ["ID", "Name", "Match %", "Missing skills", "Unmet criteria", "Status"]
    rows = [
        [
            r["student_id"], r["name"], f"{r['skill_match']:.1f}",
            _short(_join(r["missing_skills"])), _short(_join(r["unmet_criteria"]), 46),
            r["status"],
        ]
        for r in results
    ]
    return format_table(headers, rows)
