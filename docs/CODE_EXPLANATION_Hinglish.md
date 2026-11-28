# Code kaise kaam karta hai (simple Hinglish) - viva ke liye

## Pura flow (main.py)
1. `load_students()` -> students.csv padhta hai, har row check karta hai (galat row skip + reason).
2. `load_jobs()` -> jobs.json padhta hai (role, minimum marks, required skills).
3. `load_taxonomy()` -> skills ka nested tree padhta hai.
4. `analyse_all()` -> har student ko har role se compare karta hai.
5. Table screen par print hoti hai + `output/placement_report.csv` banti hai.

## Har file ka kaam
| File | Kaam | Ek line mein |
|---|---|---|
| `exceptions.py` | Apne error ke naam | Error ko clear naam dene ke liye |
| `skills.py` | Skill naam saaf karna + score | "py" -> "python", score = matched/required*100 |
| `validators.py` | Data check | Number hai? range sahi hai? naam khaali to nahi? |
| `loaders.py` | Files padhna | File nahi mili / JSON kharab ho to crash nahi, message |
| `eligibility.py` | Decision + reasons | Marks aur skill score minimum se kam ho to reason likho |
| `taxonomy.py` | Recursion | Tree ke andar tree ginna / print karna |
| `report.py` | Output | CSV file + table |

## Score ka example
Role ko 4 skills chahiye: python, sql, git, fastapi. Student ke paas python, sql, git hai.
Score = 3/4 x 100 = **75%**. Missing = fastapi. Agar role ka minimum 75% hai aur marks bhi theek hain -> **MEETS CRITERIA**.

## Recursion simple mein
`count_skills({"Python": {"FastAPI": {}}})`:
- Python ginta hai (1) + andar ka `count_skills({"FastAPI": {}})` bulata hai.
- FastAPI ginta hai (1) + andar ka `count_skills({})` bulata hai.
- `{}` khaali hai -> **base case** -> 0 return, ruk jao.
- Total = 2.
Base case na ho to function khud ko bulata hi rahega -> `RecursionError`.

## Viva ke sawal - short jawab
- **Input validate kyun?** Galat data (text marks, 150%) se galat result aata; crash bhi ho sakta hai.
- **Base case kya hai?** Wo condition jahan function khud ko bulana band karta hai (empty category).
- **Keyword match = skill proof kyun nahi?** Kisi ne "Python" likh diya matlab usse aata hai ye zaroori nahi.
- **Formula transparent kyun?** Student/coordinator dekh sake ki result kaise aaya; koi hidden ya biased rule na ho.
- **99.7% claim testable hai?** Haan, labelled data par test karke (train/test split, accuracy, confusion matrix); par yahan koi data/method diya hi nahi.
- **Name/college se skill kyun nahi?** Wo proxy hai, bias aata hai; sirf CSV ke fields use kiye.
- **Tail-call optimisation?** Python (CPython) mein nahi hota, isliye deep recursion mein error aa sakta hai.

## Chalane ke commands
```
python main.py
python main.py --students data/students_with_errors.csv
python -m unittest discover tests -v
```
