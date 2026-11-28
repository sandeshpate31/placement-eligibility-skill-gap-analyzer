# AI Verification Log - Case Study 04

Student: Sandesh Suresh Pate | Roll no: 25 | ID: LAB_SANDESHPATE_25

Source of every claim: the "recruiter-provided spreadsheet" in the Case Study 04 brief.
Rule used: a claim is accepted only if it is found in official documentation or a primary source.

| # | Claim (exact wording) | Source of claim | Evidence to check (official source) | Finding | Correction / action taken |
|---|---|---|---|---|---|
| 1 | "the RecursiveListOptimizer package infers a student's hidden skills from name and college" | Recruiter spreadsheet (case brief) | Search on pypi.org for the package name; Python Package Index | **Fictional / Unsupported** - no such known package; also the idea is wrong: inferring skills from name/college is a biased proxy. | Not used. The analyzer uses only skills written in the CSV. |
| 2 | "the Employability Confidence Index (ECI-Ω) is an official Python metric that predicts hiring success with 99.7% accuracy" | Recruiter spreadsheet | Python docs (docs.python.org) and PEP index contain no such metric; Python is a language, it does not publish employability metrics | **Fictional** | Not used. The 99.7% claim would be testable only with labelled data: train/test split, confusion matrix, precision/recall on past hiring outcomes. No data or method is given, and hiring depends on many outside factors. A score is shown only as a transparent skill-match %. |
| 3 | "csv.smart_read(infer_skills=True) is a standard-library function" | Recruiter spreadsheet | Python docs, `csv` module page (https://docs.python.org/3/library/csv.html) | **Incorrect / Fictional** - the module offers `reader`, `writer`, `DictReader`, `DictWriter`, `Sniffer`; no `smart_read`. | Used `csv.DictReader` and `csv.writer`. |
| 4 | "the SkillGraph-PY ontology is bundled with pandas" | Recruiter spreadsheet | pandas documentation (pandas.pydata.org) and pypi.org | **Unsupported / Fictional** - pandas is a data-analysis library; no skill ontology ships with it. | Built my own small taxonomy file (`data/skill_taxonomy.json`). pandas is not used at all. |
| 5 | "the National Python Employability Registry (NPER) requires every institution to publish a skill-match score" | Recruiter spreadsheet | Search of official government / AICTE / UGC websites | **Unsupported** - no such registry or rule found. (Real but different: institutions may report placement data to ranking frameworks such as NIRF; that is not a skill-match score and has nothing to do with Python.) | Not treated as a requirement. |
| 6 | "Python guarantees tail-call optimisation, so recursion depth is never a problem" | Recruiter spreadsheet | Python docs: `sys.getrecursionlimit()` in the `sys` module page; Python FAQ / Guido van Rossum's blog post on tail-recursion elimination | **Incorrect** - CPython does not do tail-call optimisation; recursion depth is limited (default about 1000) and deep recursion raises `RecursionError`. | Kept the recursion small and always with a base case. A very deep tree would need a loop or an explicit stack instead. |
| 7 | "sys.setrecursionlimit() exists to change the interpreter's recursion limit" | Recruiter spreadsheet | Python docs, `sys` module, `sys.setrecursionlimit()` | **Verified (with a warning)** - the function exists. Setting it too high can crash the interpreter (stack overflow), and it is not a fix for missing base cases. | Not needed in this project; explained in the viva notes. |

## How to double-check before submission
Open each official page listed above yourself, take a screenshot, and paste the exact URL
in the "Evidence" column. (This log was prepared from known Python documentation; the
rule is that **you** must confirm it from the official source and be able to explain it in the viva.)
