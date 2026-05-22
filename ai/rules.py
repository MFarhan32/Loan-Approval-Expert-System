# RULES = [

#     {
#         "id": "R001",
#         "description": "Excellent Credit Score",
#         "cf": 0.9,
#         "condition": lambda d: d["credit_score"] >= 750
#     },
#     {
#         "id": "R002",
#         "description": "Good Credit Score",
#         "cf": 0.5,
#         "condition": lambda d: 650 <= d["credit_score"] < 750
#     },
#     {
#         "id": "R003",
#         "description": "Poor Credit Score",
#         "cf": -0.7,
#         "condition": lambda d: d["credit_score"] < 650
#     },
#     {
#         "id": "R004",
#         "description": "High Monthly Income",
#         "cf": 0.6,
#         "condition": lambda d: d["income"] >= 100000
#     },
#     {
#         "id": "R005",
#         "description": "Low Monthly Income",
#         "cf": -0.5,
#         "condition": lambda d: d["income"] < 100000
#     },
#     {
#         "id": "R006",
#         "description": "Ideal Borrower Age",
#         "cf": 0.3,
#         "condition": lambda d: 25 <= d["age"] <= 55
#     },
#     {
#         "id": "R007",
#         "description": "Applicant Too Young",
#         "cf": -0.6,
#         "condition": lambda d: d["age"] < 21
#     },
#     {
#         "id": "R008",
#         "description": "Stable Salaried Employment",
#         "cf": 0.4,
#         "condition": lambda d: d["employment_type"] == "salaried"
#     },
#     {
#         "id": "R009",
#         "description": "Applicant Unemployed",
#         "cf": -0.8,
#         "condition": lambda d: d["employment_type"] == "unemployed"
#     },
#     {
#         "id": "R010",
#         "description": "Loan Amount Too High",
#         "cf": -0.5,
#         "condition": lambda d: d["loan_amount"] > d["income"] * 20
#     },
#     {
#         "id": "R011",
#         "description": "High Existing Debt",
#         "cf": -0.6,
#         "condition": lambda d: d["existing_debt"] > d["income"] * 0.5
#     }
#     ,
#     {
#         "id": "R012",
#         "description": "Business Loan Risk",
#         "cf": -0.4,
#         "condition": lambda d:
#             d["loan_purpose"] == "business"
#     },

#     {
#         "id": "R013",
#         "description": "Education Loan Priority",
#         "cf": 0.4,
#         "condition": lambda d:
#             d["loan_purpose"] == "education"
#     },

#     {
#         "id": "R014",
#         "description": "Home Loan Stability",
#         "cf": 0.5,
#         "condition": lambda d:
#             d["loan_purpose"] == "home"
#     },

#     {
#         "id": "R015",
#         "description": "Very High Income Applicant",
#         "cf": 0.8,
#         "condition": lambda d:
#             d["income"] >= 300000
#     },

#     {
#         "id": "R016",
#         "description": "Heavy Debt Burden",
#         "cf": -0.8,
#         "condition": lambda d:
#             d["existing_debt"] >= 100000
#     },

#     {
#         "id": "R017",
#         "description": "Senior Applicant Risk",
#         "cf": -0.3,
#         "condition": lambda d:
#             d["age"] >= 60
#     },

#     {
#         "id": "R018",
#         "description": "Low Loan Amount",
#         "cf": 0.2,
#         "condition": lambda d:
#             d["loan_amount"] <= 500000
#     },

#     {
#         "id": "R019",
#         "description": "Extremely Poor Credit",
#         "cf": -0.9,
#         "condition": lambda d:
#             d["credit_score"] <= 400
#     },

#     {
#         "id": "R020",
#         "description": "Trusted Salaried Employee",
#         "cf": 0.5,
#         "condition": lambda d:
#             d["employment_type"] == "salaried"
#     }

#  # Employment years
#     {
#         "id": "R021",
#         "description": "Less than 1 year at current job",
#         "cf": -0.6,
#         "condition": lambda d: d.get("job_years",0) < 1
#     },
#     {
#         "id": "R022",
#         "description": "More than 3 years at current job",
#         "cf": 0.5,
#         "condition": lambda d: d.get("job_years",0) >= 3
#     },

#     # Tax filer
#     {
#         "id": "R023",
#         "description": "Applicant is tax filer",
#         "cf": 0.3,
#         "condition": lambda d: d.get("tax_filer","no") == "yes"
#     },

#     # Collateral
#     {
#         "id": "R024",
#         "description": "Collateral Available",
#         "cf": 0.6,
#         "condition": lambda d: d.get("collateral","no") == "yes"
#     },
#     {
#         "id": "R025",
#         "description": "No Collateral",
#         "cf": -0.5,
#         "condition": lambda d: d.get("collateral","no") == "no"
#     },

#     # Dependents
#     {
#         "id": "R026",
#         "description": "More than 5 dependents",
#         "cf": -0.4,
#         "condition": lambda d: d.get("dependents",0) > 5
#     },

#     # Monthly expenses / Debt-to-income
#     {
#         "id": "R027",
#         "description": "Debt-to-Income ratio > 50%",
#         "cf": -0.8,
#         "condition": lambda d: ("expenses" in d and (d.get("existing_debt",0)+d["expenses"])/max(1,d["income"])>0.5)
#     },

#     # Previous defaults
#     {
#         "id": "R028",
#         "description": "Previous loan defaults > 0",
#         "cf": -0.7,
#         "condition": lambda d: d.get("defaults",0) > 0
#     },

#     # Bankruptcies
#     {
#         "id": "R029",
#         "description": "Bankruptcies > 0",
#         "cf": -0.9,
#         "condition": lambda d: d.get("bankruptcies",0) > 0
#     },

#     # Loan term
#     {
#         "id": "R030",
#         "description": "Loan term longer than 120 months",
#         "cf": -0.5,
#         "condition": lambda d: d.get("loan_term",60) > 120
#     },

#     # Late payments
#     {
#         "id": "R031",
#         "description": "Late payments in last 2 years > 2",
#         "cf": -0.6,
#         "condition": lambda d: d.get("late_payments",0) > 2
#     },

#     # Additional positive rules
#     {
#         "id": "R032",
#         "description": "Income above 150,000 PKR/month",
#         "cf": 0.7,
#         "condition": lambda d: d["income"] > 150000
#     },
#     {
#         "id": "R033",
#         "description": "Salaried Employment with >3 years",
#         "cf": 0.8,
#         "condition": lambda d: d["employment_type"]=="salaried" and d.get("job_years",0)>=3
#     },

#     # Loan purpose specific
#     {
#         "id": "R034",
#         "description": "Business Loan",
#         "cf": -0.3,
#         "condition": lambda d: d["loan_purpose"]=="business"
#     },
#     {
#         "id": "R035",
#         "description": "Education Loan",
#         "cf": 0.4,
#         "condition": lambda d: d["loan_purpose"]=="education"
#     },
#     {
#         "id": "R036",
#         "description": "Home Loan",
#         "cf": 0.5,
#         "condition": lambda d: d["loan_purpose"]=="home"
#     },
# ]

# ai/rules.py

RULES = [

    # -------------------
    # Credit Score
    # -------------------
    {
        "id": "R001",
        "description": "Excellent Credit Score",
        "cf": 0.9,
        "condition": lambda d: d.get("credit_score",0) >= 750
    },
    {
        "id": "R002",
        "description": "Good Credit Score",
        "cf": 0.5,
        "condition": lambda d: 650 <= d.get("credit_score",0) < 750
    },
    {
        "id": "R003",
        "description": "Poor Credit Score",
        "cf": -0.7,
        "condition": lambda d: d.get("credit_score",0) < 650
    },
    {
        "id": "R004",
        "description": "Extremely Poor Credit",
        "cf": -0.9,
        "condition": lambda d: d.get("credit_score",0) <= 400
    },

    # -------------------
    # Income
    # -------------------
    {
        "id": "R005",
        "description": "High Monthly Income",
        "cf": 0.6,
        "condition": lambda d: d.get("income",0) >= 100000
    },
    {
        "id": "R006",
        "description": "Very High Monthly Income",
        "cf": 0.8,
        "condition": lambda d: d.get("income",0) >= 300000
    },
    {
        "id": "R007",
        "description": "Low Monthly Income",
        "cf": -0.5,
        "condition": lambda d: d.get("income",0) < 100000
    },

    # -------------------
    # Age
    # -------------------
    {
        "id": "R008",
        "description": "Ideal Borrower Age",
        "cf": 0.3,
        "condition": lambda d: 25 <= d.get("age",0) <= 55
    },
    {
        "id": "R009",
        "description": "Applicant Too Young",
        "cf": -0.6,
        "condition": lambda d: d.get("age",0) < 21
    },
    {
        "id": "R010",
        "description": "Senior Applicant Risk",
        "cf": -0.3,
        "condition": lambda d: d.get("age",0) >= 60
    },

    # -------------------
    # Employment Type
    # -------------------
    {
        "id": "R011",
        "description": "Stable Salaried Employment",
        "cf": 0.4,
        "condition": lambda d: d.get("employment_type","") == "salaried"
    },
    {
        "id": "R012",
        "description": "Trusted Salaried Employee",
        "cf": 0.5,
        "condition": lambda d: d.get("employment_type","") == "salaried"
    },
    {
        "id": "R013",
        "description": "Applicant Unemployed",
        "cf": -0.8,
        "condition": lambda d: d.get("employment_type","") == "unemployed"
    },
    {
        "id": "R014",
        "description": "Government Employee",
        "cf": 0.8,
        "condition": lambda d: d.get("employment_type","") == "government"
    },
    {
        "id": "R015",
        "description": "Self Employed / Freelancer",
        "cf": 0.3,
        "condition": lambda d: d.get("employment_type","") in ["self_employed","freelancer"]
    },

    # -------------------
    # Employment Years
    # -------------------
    {
        "id": "R016",
        "description": "Less than 1 year at current job",
        "cf": -0.6,
        "condition": lambda d: d.get("job_years",0) < 1
    },
    {
        "id": "R017",
        "description": "More than 3 years at current job",
        "cf": 0.5,
        "condition": lambda d: d.get("job_years",0) >= 3
    },

    # -------------------
    # Tax Filer
    # -------------------
    {
        "id": "R018",
        "description": "Applicant is tax filer",
        "cf": 0.3,
        "condition": lambda d: d.get("tax_filer","no") == "yes"
    },

    # -------------------
    # Loan Amount & Term
    # -------------------
    {
        "id": "R019",
        "description": "Loan Amount Too High",
        "cf": -0.5,
        "condition": lambda d: d.get("loan_amount",0) > d.get("income",1) * 20
    },
    {
        "id": "R020",
        "description": "Loan Term > 120 months",
        "cf": -0.5,
        "condition": lambda d: d.get("loan_term",0) > 120
    },
    {
        "id": "R021",
        "description": "Low Loan Amount",
        "cf": 0.2,
        "condition": lambda d: d.get("loan_amount",0) <= 500000
    },

    # -------------------
    # Existing Debt
    # -------------------
    {
        "id": "R022",
        "description": "High Existing Debt",
        "cf": -0.6,
        "condition": lambda d: d.get("existing_debt",0) > d.get("income",1)*0.5
    },
    {
        "id": "R023",
        "description": "Heavy Debt Burden",
        "cf": -0.8,
        "condition": lambda d: d.get("existing_debt",0) >= 100000
    },
    {
        "id": "R024",
        "description": "Debt-to-Income Ratio > 50%",
        "cf": -0.8,
        "condition": lambda d: ("expenses" in d and (d.get("existing_debt",0)+d["expenses"])/max(1,d["income"])>0.5)
    },

    # -------------------
    # Loan Purpose
    # -------------------
    {
        "id": "R025",
        "description": "Business Loan Risk",
        "cf": -0.4,
        "condition": lambda d: d.get("loan_purpose","") == "business"
    },
    {
        "id": "R026",
        "description": "Education Loan Priority",
        "cf": 0.4,
        "condition": lambda d: d.get("loan_purpose","") == "education"
    },
    {
        "id": "R027",
        "description": "Home Loan Stability",
        "cf": 0.5,
        "condition": lambda d: d.get("loan_purpose","") == "home"
    },
    {
        "id": "R028",
        "description": "Personal Loan",
        "cf": 0.2,
        "condition": lambda d: d.get("loan_purpose","") == "personal"
    },

    # -------------------
    # Collateral
    # -------------------
    {
        "id": "R029",
        "description": "Collateral Available",
        "cf": 0.6,
        "condition": lambda d: d.get("collateral","no")=="yes"
    },
    {
        "id": "R030",
        "description": "No Collateral",
        "cf": -0.5,
        "condition": lambda d: d.get("collateral","no")=="no"
    },

    # -------------------
    # Credit History
    # -------------------
    {
        "id": "R031",
        "description": "Previous Defaults",
        "cf": -0.7,
        "condition": lambda d: d.get("defaults",0) > 0
    },
    {
        "id": "R032",
        "description": "Repaid Loans",
        "cf": 0.5,
        "condition": lambda d: d.get("repaid_loans",0) > 3
    },
    {
        "id": "R033",
        "description": "Dependents more than 5",
        "cf": -0.4,
        "condition": lambda d: d.get("dependents",0) > 5
    },
    {
        "id": "R034",
        "description": "Bankruptcies > 0",
        "cf": -0.9,
        "condition": lambda d: d.get("bankruptcies",0) > 0
    },
    {
        "id": "R035",
        "description": "Late payments in last 2 years > 2",
        "cf": -0.6,
        "condition": lambda d: d.get("late_payments",0) > 2
    },

    # -------------------
    # Optional Advanced Rules
    # -------------------
    {
        "id": "R036",
        "description": "Salaried Employee with >3 Years",
        "cf": 0.8,
        "condition": lambda d: d.get("employment_type","")=="salaried" and d.get("job_years",0)>=3
    },
    {
        "id": "R037",
        "description": "High Monthly Income >150k",
        "cf": 0.7,
        "condition": lambda d: d.get("income",0) > 150000
    },

    # -------------------
    # Future Rules Placeholder (R038-R060)
    # Add more rules here as needed for your project expansion
]