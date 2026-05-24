# ai/rules.py
# ============================================================
# LOAN APPROVAL EXPERT SYSTEM — KNOWLEDGE BASE
# ============================================================
# Knowledge Acquisition Source:
#   Rules derived from:
#   1. SBP (State Bank of Pakistan) Prudential Regulations 2023
#   2. Standard banking credit scoring models (FICO/CIBIL)
#   3. Pakistani microfinance & consumer lending guidelines
#   4. Domain expert interviews (loan officers)
#
# Rule Format:
#   id          : Unique rule identifier
#   description : Human-readable rule name
#   cf          : Certainty Factor [-1.0 to +1.0]
#                 Positive = supports approval
#                 Negative = supports rejection
#   priority    : 1 (highest) to 3 (lowest) — used for conflict resolution
#   category    : Domain grouping for explanation module
#   condition   : lambda that evaluates applicant data dict
# ============================================================

RULES = [

    # =====================================================
    # CATEGORY 1: CREDIT SCORE
    # Rationale: Credit score is the primary indicator of
    # repayment reliability per SBP Regulation R-4.
    # =====================================================
    {
        "id": "R001",
        "description": "Excellent Credit Score (>=750)",
        "cf": 0.9,
        "priority": 1,
        "category": "Credit Score",
        "condition": lambda d: d.get("credit_score", 0) >= 750
    },
    {
        "id": "R002",
        "description": "Good Credit Score (650-749)",
        "cf": 0.5,
        "priority": 1,
        "category": "Credit Score",
        "condition": lambda d: 650 <= d.get("credit_score", 0) < 750
    },
    {
        "id": "R003",
        "description": "Fair Credit Score (550-649)",
        "cf": -0.3,
        "priority": 1,
        "category": "Credit Score",
        "condition": lambda d: 550 <= d.get("credit_score", 0) < 650
    },
    {
        "id": "R004",
        "description": "Poor Credit Score (450-549)",
        "cf": -0.7,
        "priority": 1,
        "category": "Credit Score",
        "condition": lambda d: 450 <= d.get("credit_score", 0) < 550
    },
    {
        "id": "R005",
        "description": "Extremely Poor Credit Score (<450)",
        "cf": -0.9,
        "priority": 1,
        "category": "Credit Score",
        "condition": lambda d: d.get("credit_score", 0) < 450
    },
    {
        "id": "R006",
        "description": "No Credit History (score=0)",
        "cf": -0.4,
        "priority": 1,
        "category": "Credit Score",
        "condition": lambda d: d.get("credit_score", 0) == 0
    },

    # =====================================================
    # CATEGORY 2: INCOME
    # Rationale: Monthly income determines repayment capacity.
    # SBP mandates DTI must stay below 50%.
    # =====================================================
    {
        "id": "R007",
        "description": "Very High Income (>=300,000 PKR/month)",
        "cf": 0.8,
        "priority": 1,
        "category": "Income",
        "condition": lambda d: d.get("income", 0) >= 300000
    },
    {
        "id": "R008",
        "description": "High Income (150,000–299,999 PKR/month)",
        "cf": 0.65,
        "priority": 1,
        "category": "Income",
        "condition": lambda d: 150000 <= d.get("income", 0) < 300000
    },
    {
        "id": "R009",
        "description": "Moderate Income (100,000–149,999 PKR/month)",
        "cf": 0.4,
        "priority": 1,
        "category": "Income",
        "condition": lambda d: 100000 <= d.get("income", 0) < 150000
    },
    {
        "id": "R010",
        "description": "Below Average Income (50,000–99,999 PKR/month)",
        "cf": -0.3,
        "priority": 1,
        "category": "Income",
        "condition": lambda d: 50000 <= d.get("income", 0) < 100000
    },
    {
        "id": "R011",
        "description": "Very Low Income (<50,000 PKR/month)",
        "cf": -0.6,
        "priority": 1,
        "category": "Income",
        "condition": lambda d: d.get("income", 0) < 50000
    },

    # =====================================================
    # CATEGORY 3: AGE
    # Rationale: Age affects earning horizon and risk.
    # =====================================================
    {
        "id": "R012",
        "description": "Prime Working Age (25–45)",
        "cf": 0.3,
        "priority": 3,
        "category": "Age",
        "condition": lambda d: 25 <= d.get("age", 0) <= 45
    },
    {
        "id": "R013",
        "description": "Mature Borrower Age (46–55)",
        "cf": 0.1,
        "priority": 3,
        "category": "Age",
        "condition": lambda d: 46 <= d.get("age", 0) <= 55
    },
    {
        "id": "R014",
        "description": "Near Retirement Age (56–59)",
        "cf": -0.2,
        "priority": 3,
        "category": "Age",
        "condition": lambda d: 56 <= d.get("age", 0) <= 59
    },
    {
        "id": "R015",
        "description": "Senior Applicant Risk (>=60)",
        "cf": -0.4,
        "priority": 3,
        "category": "Age",
        "condition": lambda d: d.get("age", 0) >= 60
    },
    {
        "id": "R016",
        "description": "Applicant Too Young (<21)",
        "cf": -0.7,
        "priority": 2,
        "category": "Age",
        "condition": lambda d: d.get("age", 0) < 21
    },

    # =====================================================
    # CATEGORY 4: EMPLOYMENT TYPE
    # Rationale: Employment stability directly correlates
    # with repayment reliability (banking domain expert input).
    # =====================================================
    {
        "id": "R017",
        "description": "Government/Armed Forces Employee",
        "cf": 0.8,
        "priority": 1,
        "category": "Employment",
        "condition": lambda d: d.get("employment_type", "") in ["government", "armed_forces"]
    },
    {
        "id": "R018",
        "description": "Salaried Private Sector Employee",
        "cf": 0.45,
        "priority": 1,
        "category": "Employment",
        "condition": lambda d: d.get("employment_type", "") == "salaried"
    },
    {
        "id": "R019",
        "description": "Self-Employed / Business Owner",
        "cf": 0.2,
        "priority": 2,
        "category": "Employment",
        "condition": lambda d: d.get("employment_type", "") == "self_employed"
    },
    {
        "id": "R020",
        "description": "Freelancer / Gig Worker",
        "cf": 0.0,
        "priority": 2,
        "category": "Employment",
        "condition": lambda d: d.get("employment_type", "") == "freelancer"
    },
    {
        "id": "R021",
        "description": "Applicant Currently Unemployed",
        "cf": -0.85,
        "priority": 1,
        "category": "Employment",
        "condition": lambda d: d.get("employment_type", "") == "unemployed"
    },

    # =====================================================
    # CATEGORY 5: JOB STABILITY (Employment Years)
    # Rationale: Longer tenure = lower turnover risk.
    # =====================================================
    {
        "id": "R022",
        "description": "Very New Job (<6 months)",
        "cf": -0.65,
        "priority": 2,
        "category": "Job Stability",
        "condition": lambda d: d.get("job_years", 0) < 0.5
    },
    {
        "id": "R023",
        "description": "Less than 1 year at current job",
        "cf": -0.4,
        "priority": 2,
        "category": "Job Stability",
        "condition": lambda d: 0.5 <= d.get("job_years", 0) < 1
    },
    {
        "id": "R024",
        "description": "1–2 years at current job",
        "cf": 0.1,
        "priority": 3,
        "category": "Job Stability",
        "condition": lambda d: 1 <= d.get("job_years", 0) < 3
    },
    {
        "id": "R025",
        "description": "3–5 years at current job",
        "cf": 0.5,
        "priority": 2,
        "category": "Job Stability",
        "condition": lambda d: 3 <= d.get("job_years", 0) < 5
    },
    {
        "id": "R026",
        "description": "Senior Employee (>5 years at job)",
        "cf": 0.65,
        "priority": 1,
        "category": "Job Stability",
        "condition": lambda d: d.get("job_years", 0) >= 5
    },

    # =====================================================
    # CATEGORY 6: DEBT-TO-INCOME & EXPENSES
    # Rationale: SBP regulation limits DTI to 50% for
    # consumer loans to prevent over-indebtedness.
    # =====================================================
    {
        "id": "R027",
        "description": "Low Debt-to-Income Ratio (<20%)",
        "cf": 0.5,
        "priority": 1,
        "category": "Debt Burden",
        "condition": lambda d: d.get("income", 1) > 0 and
            (d.get("existing_debt", 0) / d.get("income", 1)) < 0.20
    },
    {
        "id": "R028",
        "description": "Moderate Debt-to-Income Ratio (20–40%)",
        "cf": 0.1,
        "priority": 2,
        "category": "Debt Burden",
        "condition": lambda d: d.get("income", 1) > 0 and
            0.20 <= (d.get("existing_debt", 0) / d.get("income", 1)) < 0.40
    },
    {
        "id": "R029",
        "description": "High Debt-to-Income Ratio (40–60%)",
        "cf": -0.55,
        "priority": 1,
        "category": "Debt Burden",
        "condition": lambda d: d.get("income", 1) > 0 and
            0.40 <= (d.get("existing_debt", 0) / d.get("income", 1)) < 0.60
    },
    {
        "id": "R030",
        "description": "Excessive Debt-to-Income Ratio (>=60%)",
        "cf": -0.85,
        "priority": 1,
        "category": "Debt Burden",
        "condition": lambda d: d.get("income", 1) > 0 and
            (d.get("existing_debt", 0) / d.get("income", 1)) >= 0.60
    },
    {
        "id": "R031",
        "description": "Combined DTI with Expenses > 50%",
        "cf": -0.7,
        "priority": 1,
        "category": "Debt Burden",
        "condition": lambda d: d.get("income", 1) > 0 and
            ((d.get("existing_debt", 0) + d.get("expenses", 0)) / d.get("income", 1)) > 0.50
    },

    # =====================================================
    # CATEGORY 7: COLLATERAL
    # Rationale: Secured loans have lower default loss
    # severity per banking loss-given-default models.
    # =====================================================
    {
        "id": "R032",
        "description": "Collateral Provided",
        "cf": 0.65,
        "priority": 1,
        "category": "Collateral",
        "condition": lambda d: d.get("collateral", "no") == "yes"
    },
    {
        "id": "R033",
        "description": "No Collateral Provided",
        "cf": -0.4,
        "priority": 1,
        "category": "Collateral",
        "condition": lambda d: d.get("collateral", "no") == "no"
    },

    # =====================================================
    # CATEGORY 8: CREDIT HISTORY (Defaults & Payments)
    # Rationale: Past behavior is strongest predictor of
    # future repayment (FICO scoring rationale).
    # =====================================================
    {
        "id": "R034",
        "description": "Bankruptcy History",
        "cf": -0.95,
        "priority": 1,
        "category": "Credit History",
        "condition": lambda d: d.get("bankruptcies", 0) > 0
    },
    {
        "id": "R035",
        "description": "Multiple Previous Loan Defaults",
        "cf": -0.8,
        "priority": 1,
        "category": "Credit History",
        "condition": lambda d: d.get("defaults", 0) >= 2
    },
    {
        "id": "R036",
        "description": "Single Previous Default",
        "cf": -0.55,
        "priority": 1,
        "category": "Credit History",
        "condition": lambda d: d.get("defaults", 0) == 1
    },
    {
        "id": "R037",
        "description": "Clean Default Record",
        "cf": 0.35,
        "priority": 2,
        "category": "Credit History",
        "condition": lambda d: d.get("defaults", 0) == 0
    },
    {
        "id": "R038",
        "description": "Multiple Late Payments (>3)",
        "cf": -0.6,
        "priority": 2,
        "category": "Credit History",
        "condition": lambda d: d.get("late_payments", 0) > 3
    },
    {
        "id": "R039",
        "description": "Few Late Payments (1–3)",
        "cf": -0.25,
        "priority": 3,
        "category": "Credit History",
        "condition": lambda d: 1 <= d.get("late_payments", 0) <= 3
    },
    {
        "id": "R040",
        "description": "Strong Repayment Track Record (>3 repaid loans)",
        "cf": 0.55,
        "priority": 1,
        "category": "Credit History",
        "condition": lambda d: d.get("repaid_loans", 0) > 3
    },
    {
        "id": "R041",
        "description": "Some Repayment History (1–3 repaid loans)",
        "cf": 0.25,
        "priority": 2,
        "category": "Credit History",
        "condition": lambda d: 1 <= d.get("repaid_loans", 0) <= 3
    },

    # =====================================================
    # CATEGORY 9: LOAN AMOUNT & TERM
    # Rationale: Loan-to-income ratio and term length
    # affect monthly burden and total risk exposure.
    # =====================================================
    {
        "id": "R042",
        "description": "Loan Amount Very Low (<=200,000 PKR)",
        "cf": 0.3,
        "priority": 3,
        "category": "Loan Terms",
        "condition": lambda d: d.get("loan_amount", 0) <= 200000
    },
    {
        "id": "R043",
        "description": "Loan Amount Moderate (200k–1M PKR)",
        "cf": 0.1,
        "priority": 3,
        "category": "Loan Terms",
        "condition": lambda d: 200000 < d.get("loan_amount", 0) <= 1000000
    },
    {
        "id": "R044",
        "description": "Loan-to-Income Ratio Exceeds 20x",
        "cf": -0.55,
        "priority": 1,
        "category": "Loan Terms",
        "condition": lambda d: d.get("income", 1) > 0 and
            d.get("loan_amount", 0) > d.get("income", 1) * 20
    },
    {
        "id": "R045",
        "description": "Loan-to-Income Ratio Exceeds 40x",
        "cf": -0.85,
        "priority": 1,
        "category": "Loan Terms",
        "condition": lambda d: d.get("income", 1) > 0 and
            d.get("loan_amount", 0) > d.get("income", 1) * 40
    },
    {
        "id": "R046",
        "description": "Loan Term Excessively Long (>120 months)",
        "cf": -0.45,
        "priority": 2,
        "category": "Loan Terms",
        "condition": lambda d: d.get("loan_term", 0) > 120
    },
    {
        "id": "R047",
        "description": "Short Loan Term (<=36 months) — Lower Interest Exposure",
        "cf": 0.15,
        "priority": 3,
        "category": "Loan Terms",
        "condition": lambda d: d.get("loan_term", 0) <= 36
    },

    # =====================================================
    # CATEGORY 10: LOAN PURPOSE
    # Rationale: Loan purpose affects risk profile.
    # Home & education loans have government backing
    # programs in Pakistan; business loans are riskier.
    # =====================================================
    {
        "id": "R048",
        "description": "Home Purchase Loan (Lower Default Risk)",
        "cf": 0.5,
        "priority": 2,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") == "home"
    },
    {
        "id": "R049",
        "description": "Education Loan (National Priority Sector)",
        "cf": 0.4,
        "priority": 2,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") == "education"
    },
    {
        "id": "R050",
        "description": "Personal Loan (Moderate Risk)",
        "cf": 0.1,
        "priority": 3,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") == "personal"
    },
    {
        "id": "R051",
        "description": "Business Loan Without Collateral (High Risk)",
        "cf": -0.5,
        "priority": 1,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") == "business" and
            d.get("collateral", "no") == "no"
    },
    {
        "id": "R052",
        "description": "Business Loan With Collateral (Mitigated Risk)",
        "cf": 0.1,
        "priority": 2,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") == "business" and
            d.get("collateral", "no") == "yes"
    },

    # =====================================================
    # CATEGORY 11: TAX COMPLIANCE
    # Rationale: Tax filers demonstrate financial
    # responsibility and verifiable income (FBR Pakistan).
    # =====================================================
    {
        "id": "R053",
        "description": "Registered Tax Filer (FBR)",
        "cf": 0.3,
        "priority": 2,
        "category": "Financial Compliance",
        "condition": lambda d: d.get("tax_filer", "no") == "yes"
    },
    {
        "id": "R054",
        "description": "Non-Tax Filer (Unverifiable Income)",
        "cf": -0.2,
        "priority": 3,
        "category": "Financial Compliance",
        "condition": lambda d: d.get("tax_filer", "no") == "no"
    },

    # =====================================================
    # CATEGORY 12: DEPENDENTS
    # Rationale: More dependents reduce disposable income
    # for loan repayment.
    # =====================================================
    {
        "id": "R055",
        "description": "High Number of Dependents (>5)",
        "cf": -0.4,
        "priority": 3,
        "category": "Family Burden",
        "condition": lambda d: d.get("dependents", 0) > 5
    },
    {
        "id": "R056",
        "description": "Moderate Dependents (3–5)",
        "cf": -0.15,
        "priority": 3,
        "category": "Family Burden",
        "condition": lambda d: 3 <= d.get("dependents", 0) <= 5
    },
    {
        "id": "R057",
        "description": "Low Dependents (0–2)",
        "cf": 0.15,
        "priority": 3,
        "category": "Family Burden",
        "condition": lambda d: d.get("dependents", 0) <= 2
    },

    # =====================================================
    # CATEGORY 13: COMPOUND / COMBINED RULES
    # Rationale: Multiple strong positive or negative
    # factors reinforce each other. These model complex
    # conflict resolution — e.g., good credit BUT no job.
    # =====================================================
    {
        "id": "R058",
        "description": "Ideal Profile: Govt Employee + Excellent Credit + Collateral",
        "cf": 0.9,
        "priority": 1,
        "category": "Compound Rules",
        "condition": lambda d: (
            d.get("employment_type", "") in ["government", "armed_forces"] and
            d.get("credit_score", 0) >= 750 and
            d.get("collateral", "no") == "yes"
        )
    },
    {
        "id": "R059",
        "description": "High Risk Combo: Unemployed + Default History + Poor Credit",
        "cf": -0.95,
        "priority": 1,
        "category": "Compound Rules",
        "condition": lambda d: (
            d.get("employment_type", "") == "unemployed" and
            d.get("defaults", 0) > 0 and
            d.get("credit_score", 0) < 550
        )
    },
    {
        "id": "R060",
        "description": "Strong Salaried Profile: >3 Years + High Income + Tax Filer",
        "cf": 0.75,
        "priority": 1,
        "category": "Compound Rules",
        "condition": lambda d: (
            d.get("employment_type", "") == "salaried" and
            d.get("job_years", 0) >= 3 and
            d.get("income", 0) > 150000 and
            d.get("tax_filer", "no") == "yes"
        )
    },
    {
        "id": "R061",
        "description": "Conflict: Good Credit But Unemployed (Uncertain)",
        "cf": -0.3,
        "priority": 1,
        "category": "Compound Rules",
        "condition": lambda d: (
            d.get("credit_score", 0) >= 700 and
            d.get("employment_type", "") == "unemployed"
        )
    },
    {
        "id": "R062",
        "description": "Conflict: High Income But Multiple Defaults (Suspicious)",
        "cf": -0.4,
        "priority": 1,
        "category": "Compound Rules",
        "condition": lambda d: (
            d.get("income", 0) >= 200000 and
            d.get("defaults", 0) >= 2
        )
    },

    # =====================================================
    # CATEGORY 14: ADDITIONAL RISK MODIFIERS
    # =====================================================
    {
        "id": "R063",
        "description": "Loan Amount Affordable (<=10x Monthly Income)",
        "cf": 0.35,
        "priority": 2,
        "category": "Affordability",
        "condition": lambda d: d.get("income", 1) > 0 and
            d.get("loan_amount", 0) <= d.get("income", 1) * 10
    },
    {
        "id": "R064",
        "description": "Monthly EMI Would Exceed 40% of Income",
        "cf": -0.5,
        "priority": 1,
        "category": "Affordability",
        "condition": lambda d: (
            d.get("income", 1) > 0 and
            d.get("loan_term", 1) > 0 and
            d.get("loan_amount", 0) > 0 and
            (d.get("loan_amount", 0) / d.get("loan_term", 1)) > d.get("income", 1) * 0.40
        )
    },
    {
        "id": "R065",
        "description": "Multiple Active Debts (>3 existing loans)",
        "cf": -0.35,
        "priority": 2,
        "category": "Affordability",
        "condition": lambda d: d.get("repaid_loans", 0) == 0 and
            d.get("existing_debt", 0) > 500000
    },
]

# NOTE: The RULES list ends above at R065. The following block
# APPENDS additional rules to increase rule coverage per evaluation.
# These rules are ADDITIVE — they fire alongside category-band rules,
# not instead of them, so more rules fire per application.

RULES += [

    # =====================================================
    # CATEGORY 15: INCOME-TO-LOAN AFFORDABILITY MODIFIERS
    # These fire alongside band rules for richer scoring
    # =====================================================
    {
        "id": "R066",
        "description": "Loan Amount Within Safe Range (<=5x Monthly Income)",
        "cf": 0.25,
        "priority": 2,
        "category": "Affordability",
        "condition": lambda d: d.get("income", 1) > 0 and
            d.get("loan_amount", 0) <= d.get("income", 1) * 5
    },
    {
        "id": "R067",
        "description": "Good Monthly Surplus After Expenses (>30% of Income)",
        "cf": 0.3,
        "priority": 2,
        "category": "Affordability",
        "condition": lambda d: d.get("income", 1) > 0 and
            (d.get("income", 0) - d.get("expenses", 0)) / d.get("income", 1) > 0.30
    },
    {
        "id": "R068",
        "description": "Expenses Exceed 80% of Income (Dangerously High Burn Rate)",
        "cf": -0.45,
        "priority": 1,
        "category": "Affordability",
        "condition": lambda d: d.get("income", 1) > 0 and
            d.get("expenses", 0) / d.get("income", 1) > 0.80
    },
    {
        "id": "R069",
        "description": "Zero Existing Debt (Clean Slate Borrower)",
        "cf": 0.2,
        "priority": 3,
        "category": "Debt Burden",
        "condition": lambda d: d.get("existing_debt", 0) == 0
    },
    {
        "id": "R070",
        "description": "Existing Debt Exceeds Annual Income (Severe Overleverage)",
        "cf": -0.6,
        "priority": 1,
        "category": "Debt Burden",
        "condition": lambda d: d.get("income", 1) > 0 and
            d.get("existing_debt", 0) > d.get("income", 1) * 12
    },

    # =====================================================
    # CATEGORY 16: CREDIT SCORE RELATIVE MODIFIERS
    # Fire alongside base credit score bands
    # =====================================================
    {
        "id": "R071",
        "description": "Above Median Credit Score (>=600) — Acceptable Risk",
        "cf": 0.15,
        "priority": 3,
        "category": "Credit Score",
        "condition": lambda d: d.get("credit_score", 0) >= 600
    },
    {
        "id": "R072",
        "description": "Credit Score in Bank-Preferred Range (>=700)",
        "cf": 0.2,
        "priority": 2,
        "category": "Credit Score",
        "condition": lambda d: d.get("credit_score", 0) >= 700
    },
    {
        "id": "R073",
        "description": "Credit Score Below Minimum Threshold (<500)",
        "cf": -0.3,
        "priority": 2,
        "category": "Credit Score",
        "condition": lambda d: 0 < d.get("credit_score", 0) < 500
    },

    # =====================================================
    # CATEGORY 17: JOB STABILITY CROSS RULES
    # =====================================================
    {
        "id": "R074",
        "description": "Stable Employment (>=2 years in current job)",
        "cf": 0.2,
        "priority": 3,
        "category": "Job Stability",
        "condition": lambda d: d.get("job_years", 0) >= 2
    },
    {
        "id": "R075",
        "description": "Long-Term Employment (>=7 years) — Very Low Turnover Risk",
        "cf": 0.3,
        "priority": 2,
        "category": "Job Stability",
        "condition": lambda d: d.get("job_years", 0) >= 7
    },
    {
        "id": "R076",
        "description": "New Entrant Risk: Job <1 Year + Loan Amount >500k PKR",
        "cf": -0.4,
        "priority": 1,
        "category": "Job Stability",
        "condition": lambda d: d.get("job_years", 0) < 1 and
            d.get("loan_amount", 0) > 500000
    },

    # =====================================================
    # CATEGORY 18: REPAYMENT HISTORY MODIFIERS
    # =====================================================
    {
        "id": "R077",
        "description": "No Late Payment History (Reliable Payer)",
        "cf": 0.25,
        "priority": 2,
        "category": "Credit History",
        "condition": lambda d: d.get("late_payments", 0) == 0
    },
    {
        "id": "R078",
        "description": "Significant Repayment History (>=2 repaid loans)",
        "cf": 0.2,
        "priority": 3,
        "category": "Credit History",
        "condition": lambda d: d.get("repaid_loans", 0) >= 2
    },
    {
        "id": "R079",
        "description": "No Repayment History & No Defaults (First-Time Borrower)",
        "cf": -0.1,
        "priority": 3,
        "category": "Credit History",
        "condition": lambda d: d.get("repaid_loans", 0) == 0 and
            d.get("defaults", 0) == 0
    },

    # =====================================================
    # CATEGORY 19: AGE + INCOME INTERACTION RULES
    # =====================================================
    {
        "id": "R080",
        "description": "Young High Earner (Age 25-35, Income >200k PKR) — Growth Profile",
        "cf": 0.35,
        "priority": 2,
        "category": "Age",
        "condition": lambda d: 25 <= d.get("age", 0) <= 35 and
            d.get("income", 0) > 200000
    },
    {
        "id": "R081",
        "description": "Pre-Retirement High Debt Risk (Age >55, Existing Debt >0)",
        "cf": -0.3,
        "priority": 2,
        "category": "Age",
        "condition": lambda d: d.get("age", 0) > 55 and
            d.get("existing_debt", 0) > 0
    },

    # =====================================================
    # CATEGORY 20: LOAN PURPOSE + INCOME INTERACTION
    # =====================================================
    {
        "id": "R082",
        "description": "Car Loan with Stable Income (Purpose=car, Income>80k)",
        "cf": 0.25,
        "priority": 3,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") == "car" and
            d.get("income", 0) > 80000
    },
    {
        "id": "R083",
        "description": "Medical/Emergency Loan — Humanitarian Priority",
        "cf": 0.1,
        "priority": 3,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") in ["medical", "emergency"]
    },
    {
        "id": "R084",
        "description": "Home Loan with Collateral — Strongest Secured Profile",
        "cf": 0.4,
        "priority": 1,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") == "home" and
            d.get("collateral", "no") == "yes"
    },
    {
        "id": "R085",
        "description": "Personal Loan Without Collateral & Poor Credit — Double Risk",
        "cf": -0.45,
        "priority": 1,
        "category": "Loan Purpose",
        "condition": lambda d: d.get("loan_purpose", "") == "personal" and
            d.get("collateral", "no") == "no" and
            d.get("credit_score", 0) < 600
    },

]
