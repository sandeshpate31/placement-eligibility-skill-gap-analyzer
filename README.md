# Placement Eligibility and Skill-Gap Analyzer (Case Study 04)

| | |
|---|---|
| **Student name** | Sandesh Suresh Pate |
| **Roll no** | 25 |
| **Student ID** | LAB_SANDESHPATE_25 |
| **Programme** | MCA (Gen AI), ITM Skill University |
| **Subject** | Python Programming - Industry Case Study Pack, Case Study 04 |

## 1. Problem statement
The placement cell receives student profiles and job descriptions as CSV/JSON and compares
them by hand. This tool reads both files, compares each student with each role, and produces
a **transparent** eligibility summary with reasons and a skill-gap report. It does not make
opaque or discriminatory decisions: only fields present in the input data are used.

## 2. Features (mapped to the case-study requirements)
| Requirement from the case study | Where it is implemented |
|---|---|
| Read student profiles from CSV (ID, name, programme, percentage/CGPA, skills) | `src/loaders.py` -> `load_students()` |
| Read job roles from a separate JSON file (minimum academic criteria + required skills) | `src/loaders.py` -> `load_jobs()`, `data/jobs.json` |
| Validate records | `src/validators.py` |
| Normalise skill names | `src/skills.py` -> `normalise_skill()`, `parse_skill_list()` |
| Transparent skill-match score | `src/skills.py` -> `calculate_skill_match()` |
| Conditions + loops to classify meets / does not meet, with reasons | `src/eligibility.py` -> `evaluate_student_for_role()` |
| CSV report: matched skills, missing skills, unmet criteria | `src/report.py` -> `write_csv_report()` -> `output/placement_report.csv` |
| Exception handling: missing files, invalid numbers, missing columns, malformed rows | `src/exceptions.py`, `src/loaders.py`, `src/validators.py` |
| Recursive function for nested skill categories | `src/taxonomy.py` -> `count_skills()`, `tree_lines()` |
| Tabular output in the terminal | `src/report.py` -> `format_table()`, `results_table()` |
| At least 5 tests incl. invalid input and edge cases | `tests/test_application.py` (30 tests) |

## 3. Folder structure
```
case-study-04/
├── README.md
├── requirements.txt            (no external packages needed)
├── AI_VERIFICATION_LOG.md      (claims from the case brief, checked)
├── main.py                     (program entry point)
├── data/
│   ├── students.csv            (sample input: 10 students)
│   ├── jobs.json               (sample input: 3 roles)
│   ├── skill_taxonomy.json     (nested categories for the recursive function)
│   ├── students_with_errors.csv    (demo: bad rows)
│   └── students_missing_column.csv (demo: missing column)
├── src/
│   ├── exceptions.py           (custom error classes)
│   ├── skills.py               (normalise + score formula)
│   ├── validators.py           (validate student row / job role)
│   ├── loaders.py              (read CSV/JSON safely)
│   ├── eligibility.py          (decide + reasons)
│   ├── taxonomy.py             (recursion)
│   └── report.py               (CSV report + text tables)
├── tests/
│   └── test_application.py
├── output/
│   ├── placement_report.csv        (generated report)
│   ├── sample_terminal_output.txt  (sample screen output)
│   ├── error_handling_demo.txt     (error demos)
│   └── test_results.txt            (test evidence)
└── docs/
    └── CODE_EXPLANATION_Hinglish.md  (simple explanation for viva preparation)
```

## 4. Setup and run
Requires **Python 3.8+**. No installation of packages is needed.

```bash
cd case-study-04
python main.py                      # run with the sample data
python main.py --help               # see options
python main.py --students data/students_with_errors.csv   # demo of error handling
python -m unittest discover tests -v                      # run the tests
```
Options: `--students`, `--jobs`, `--taxonomy`, `--output` (all have defaults).

## 5. Input formats
**students.csv** columns: `student_id,name,programme,percentage,cgpa,skills`
- Give percentage, CGPA, or both (at least one). Percentage 0-100, CGPA 0-10.
- `skills` are separated by `;` or `|` (because `,` separates CSV columns).

**jobs.json**: a list of roles. Each has `role_name`, `min_percentage`, `min_cgpa`,
`required_skills` and optional `min_skill_match` (default 60).

**skill_taxonomy.json**: nested objects, e.g. `{"Programming": {"Python": {"FastAPI": {}}}}`.

## 6. Scoring formula (transparent)
```
skill_match % = (required skills the student has / total required skills) * 100
```
A student **MEETS CRITERIA** for a role only if all three are true:
1. percentage (if given) >= role `min_percentage`
2. CGPA (if given) >= role `min_cgpa`
3. skill_match % >= role `min_skill_match`

Every failed rule is written in the report as a reason (`unmet_criteria`).
Example: Role needs 4 skills, student has 3 -> 3/4 * 100 = 75.0 %.

**Limits of the formula (be honest in the viva):**
- It is a *keyword* match. Writing "Python" in a list is not proof of competence.
- All required skills have the same weight.
- Synonyms are handled only through a small alias table (`py` -> `python`); unknown spellings are not matched.
- Percentage and CGPA are compared with their own minimums; no conversion between them is guessed.
- The result is a screening **aid** for the placement coordinator, not a hiring decision.

## 7. Fairness: what is NOT used
Name, programme and college are displayed but **never** used in any rule. No skill is guessed
from them. A test (`test_name_and_programme_do_not_change_result`) checks this.

## 8. Recursion (nested skill categories)
`count_skills(category)` counts every name in the tree. **Base case:** an empty category `{}`
has nothing inside, so it returns 0 and stops. Without a base case the function would call
itself forever and raise `RecursionError`. `tree_lines()` uses the same idea to print the tree.
Tested with an empty category, a single child and several nested levels.

## 9. Sample output
See `output/sample_terminal_output.txt` for the full screen output. Short extract:
```
ROLE: Python Backend Developer  |  min % 60, min CGPA 6, min skill match 75%
+------+----------------+---------+----------------------+--------------------------------+----------------+
| ID   | Name           | Match % | Missing skills       | Unmet criteria                 | Status         |
+------+----------------+---------+----------------------+--------------------------------+----------------+ 
| S001 | Aarav Sharma   | 100.0   | None                 | None                           | MEETS CRITERIA |
| S002 | Priya Nair     | 50.0    | git; fastapi         | Skill match 50% < required 75% | DOES NOT MEET  |
```
(Sample names are fictional.)

## 10. Tests
30 automated tests (`unittest`): normalisation, scoring, valid/invalid numbers, missing file,
empty file, missing column, malformed row, duplicate ID, bad JSON, boundary case (exactly at the
minimum), CGPA-only student, fairness check, recursion (empty / single / nested), CSV report
writing. Evidence: `output/test_results.txt`.

## 13. Screenshots / Execution Evidence

The following screenshots demonstrate the successful execution of
the Placement Eligibility and Skill-Gap Analyzer application.

### Screenshot 01 – Main Application Execution
![Main Application Execution](Evidence/01.png)

### Screenshot 02 – Placement Eligibility Results
![Placement Eligibility Results](Evidence/02.png)

### Screenshot 03 – Unit Test Execution
![Unit Test Execution](Evidence/03.png)

### Screenshot 04 – Error Handling / Validation
![Error Handling and Validation](Evidence/04.png)

## 11. AI Verification Log
Claims from the recruiter spreadsheet were checked; see `AI_VERIFICATION_LOG.md`.
None of the fictional packages/functions are used in the code.

## 12. Known limitations
- Keyword matching only; no proof of real skill (see section 6).
- Equal weights for all required skills.
- Alias table is small and manual.
- Skills must use `;` or `|` as separator.
- CSV is read fully into memory (fine for a college-size file).
- The CSV report is overwritten on each run.
- No GUI/web interface; command line only.


python main.py
python -m unittest discover tests -v