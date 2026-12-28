# NexaBank AI: loan approval expert system

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask) ![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white) ![Tests](https://img.shields.io/badge/tests-23-0d766e)

A rule-based expert system that scores a loan application and explains its answer. It checks the applicant against 85 rules, combines the results into one score and shows which facts counted for and against them. Unclear cases go to a person.

This is a demonstration project. It is not lending advice and it is not connected to a real bank.

![An approved application with its score, risk level and monthly payment](docs/images/result.webp)

**[Try the loan demo in your browser](https://www.mfarhan.tech)**, on my portfolio.

## What it does

**For applicants**
- Sign up, fill in one application form and get a decision at once
- See the approval score, risk level, interest rate, monthly payment and recommended amount
- Read the reasons in plain words, with the rules that matched
- View past applications and charts, and download a PDF for each application

**For admins**
- Dashboard, charts and a list of every application
- Final decision on applications marked for manual review or conditional approval
- PDF report of the latest 20 applications

## How a decision is made

1. **Forward chaining** checks the applicant's facts against every rule.
2. Each matching rule has a **certainty factor** from -1 (reject) to +1 (approve). More important rules carry more weight.
3. The factors are combined with the MYCIN method into one final score.
4. **Backward chaining** then lists the rules that support the decision, those that oppose it and those that would have helped.

| Final score | Decision |
| --- | --- |
| 0.45 or more | Approved |
| 0.05 to 0.45 | Manual review |
| Below 0.05, with strongly mixed signals | Manual review or conditional |
| Below 0.05 otherwise | Rejected |

```mermaid
flowchart LR
    A[Application form] --> B[Forward chaining over 85 rules]
    B --> C[Combine certainty factors]
    C --> D{Final score}
    D --> E[Approved]
    D --> F[Manual review or conditional]
    D --> G[Rejected]
    E & F & G --> H[Backward chaining explains why]
```

The rules cover credit score, credit history, income, employment, job stability, debt burden, affordability, age, family burden, collateral, loan purpose, loan terms, tax filing and combinations of these.

Every rule can be read inside the app:

![The knowledge base page listing the rules and their certainty factors](docs/images/rules.webp)

## Built with

- Python and Flask
- SQLite
- ReportLab for PDFs
- Chart.js for charts

## Run it locally

You need Python 3.

```
git clone https://github.com/MFarhan32/Loan-Approval-Expert-System.git
cd Loan-Approval-Expert-System
pip install -r requirements.txt
python seed_data.py
python app.py
```

Open http://127.0.0.1:5000. `seed_data.py` adds sample users and applications. Their sign-in details are at the top of that file.

`python reset_db.py` deletes every user and application, then creates a new admin.

Set `SECRET_KEY` to keep people signed in after a restart, and `FLASK_DEBUG=1` for debug mode. Before putting this online, replace the sample passwords.

## Tests

```
python -m unittest discover -s tests
```

The 23 tests cover the certainty factors, monthly payment, decisions and backward chaining.

## Where things are

| Path | What is in it |
| --- | --- |
| `ai/rules.py` | The 85 rules |
| `ai/inference_engine.py` | Scoring, decision and explanation |
| `ai/certainty_factor.py` | How two factors are combined |
| `app.py` | Pages and routes |
| `database.py` | Tables and saving an application |
| `utils` | Passwords, sign-in checks and form validation |
| `templates`, `static` | Pages, styles and scripts |

## Author

Muhammad Farhan, [mfarhan.tech](https://www.mfarhan.tech)
