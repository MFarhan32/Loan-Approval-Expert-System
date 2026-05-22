# from ai.rules import RULES
# from ai.certainty_factor import combine_cf


# # EMI CALCULATION
# def calculate_emi(principal, annual_rate, months):

#     monthly_rate = annual_rate / 12 / 100

#     emi = (
#         principal
#         * monthly_rate
#         * ((1 + monthly_rate) ** months)
#     ) / (
#         ((1 + monthly_rate) ** months) - 1
#     )

#     return round(emi, 2)


# # INTEREST RATE LOGIC
# def get_interest_rate(credit_score):

#     if credit_score >= 750:
#         return 8

#     elif credit_score >= 650:
#         return 12

#     else:
#         return 18


# def evaluate_loan(data):

#     processed_data = {

#         "name": data.get("name", "User"),

#         "age": int(data["age"]),

#         "credit_score":
#         int(data["credit_score"]),

#         "income":
#         int(data["income"]),

#         "loan_amount":
#         int(data["loan_amount"]),

#         "existing_debt":
#         int(data["existing_debt"]),

#         "employment_type":
#         data["employment_type"],

#         "loan_purpose":
#         data["loan_purpose"]
#     }

#     final_cf = 0

#     fired_rules = []

#     reasons = []

#     # FORWARD CHAINING

#     for rule in RULES:

#         if rule["condition"](processed_data):

#             final_cf = combine_cf(
#                 final_cf,
#                 rule["cf"]
#             )

#             fired_rules.append(
#                 rule["id"]
#             )

#             reasons.append(
#                 f'{rule["id"]}: {rule["description"]}'
#             )

#     # FINAL DECISION

#     if final_cf >= 0.5:
#         decision = "APPROVED"

#     elif final_cf >= 0:
#         decision = "MANUAL REVIEW"

#     else:
#         decision = "REJECTED"

#     # CONFIDENCE %

#     confidence = round(
#         ((final_cf + 1) / 2) * 100,
#         2
#     )

#     # INTEREST RATE

#     interest_rate = get_interest_rate(
#         processed_data["credit_score"]
#     )

#     # EMI

#     emi = calculate_emi(
#         processed_data["loan_amount"],
#         interest_rate,
#         60
#     )

#     # RISK LEVEL

#     if final_cf >= 0.6:
#         risk = "LOW RISK"

#     elif final_cf >= 0:
#         risk = "MEDIUM RISK"

#     else:
#         risk = "HIGH RISK"

#     # RECOMMENDED AMOUNT

#     recommended_amount = processed_data[
#         "income"
#     ] * 20

#     return {

#         "decision": decision,

#         "certainty_factor":
#         round(final_cf, 2),

#         "confidence":
#         confidence,

#         "risk_level":
#         risk,

#         "interest_rate":
#         interest_rate,

#         "emi":
#         emi,

#         "recommended_amount":
#         recommended_amount,

#         "summary":
# f"{decision} generated with "
# f"{confidence}% confidence "
# f"using rule-based AI inference.",

#         "fired_rules":
#         fired_rules,

#         "reasons":
#         reasons
#     }


# ai/inference_engine.py
from ai.rules import RULES
from ai.certainty_factor import combine_cf

# EMI CALCULATION
def calculate_emi(principal, annual_rate, months):
    monthly_rate = annual_rate / 12 / 100
    emi = (
        principal
        * monthly_rate
        * ((1 + monthly_rate) ** months)
    ) / (
        ((1 + monthly_rate) ** months) - 1
    )
    return round(emi, 2)

# INTEREST RATE LOGIC
def get_interest_rate(credit_score):
    if credit_score >= 750:
        return 8
    elif credit_score >= 650:
        return 12
    else:
        return 18

# MAIN LOAN EVALUATION
def evaluate_loan(data):
    # Process all fields from multistep form
    processed_data = {
        "name": data.get("name", "User"),
        "age": int(data.get("age",0)),
        "credit_score": int(data.get("credit_score",0)),
        "income": int(data.get("income",0)),
        "loan_amount": int(data.get("loan_amount",0)),
        "existing_debt": int(data.get("existing_debt",0)),
        "employment_type": data.get("employment_type",""),
        "job_years": int(data.get("job_years",0)),
        "tax_filer": data.get("tax_filer","no"),
        "loan_purpose": data.get("loan_purpose",""),
        "loan_term": int(data.get("loan_term",60)),
        "collateral": data.get("collateral","no"),
        "defaults": int(data.get("defaults",0)),
        "repaid_loans": int(data.get("repaid_loans",0)),
        "dependents": int(data.get("dependents",0)),
        "late_payments": int(data.get("late_payments",0)),
        "bankruptcies": int(data.get("bankruptcies",0)),
        "expenses": int(data.get("expenses",0))
    }

    final_cf = 0
    fired_rules = []
    reasons = []
    rule_trace = []

    # FORWARD CHAINING: apply all rules
    for rule in RULES:
        if rule["condition"](processed_data):
            final_cf = combine_cf(final_cf, rule["cf"])
            fired_rules.append(rule["id"])
            reasons.append(f'{rule["id"]}: {rule["description"]}')
            rule_trace.append({
                "id": rule["id"],
                "description": rule["description"],
                "cf": rule["cf"],
                "running_cf": round(final_cf, 2),
            })

    # FINAL DECISION
    if final_cf >= 0.5:
        decision = "APPROVED"
    elif final_cf >= 0:
        decision = "MANUAL REVIEW"
    else:
        decision = "REJECTED"

    # CONFIDENCE %
    confidence = round(((final_cf + 1) / 2) * 100, 2)

    # INTEREST RATE
    interest_rate = get_interest_rate(processed_data["credit_score"])

    loan_term = max(1, processed_data["loan_term"])

    # EMI (uses applicant-selected loan term)
    emi = calculate_emi(
        processed_data["loan_amount"],
        interest_rate,
        loan_term,
    )

    # RISK LEVEL
    if final_cf >= 0.6:
        risk = "LOW RISK"
    elif final_cf >= 0:
        risk = "MEDIUM RISK"
    else:
        risk = "HIGH RISK"

    # RECOMMENDED AMOUNT
    recommended_amount = processed_data["income"] * 20

    return {
        "decision": decision,
        "certainty_factor": round(final_cf, 2),
        "confidence": confidence,
        "risk_level": risk,
        "interest_rate": interest_rate,
        "emi": emi,
        "recommended_amount": recommended_amount,
        "summary": (
            f"{decision} with {confidence}% confidence over {loan_term} months. "
            f"Rule-based expert system evaluated credit, income, employment, and risk factors."
        ),
        "loan_term": loan_term,
        "fired_rules": fired_rules,
        "reasons": reasons,
        "rule_trace": rule_trace,
    }