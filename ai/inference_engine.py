# ai/inference_engine.py
# ============================================================
# INFERENCE ENGINE — LOAN APPROVAL EXPERT SYSTEM
# ============================================================
# Implements:
#   1. Forward Chaining  — evaluate all rules against facts
#   2. Backward Chaining — goal-driven rule lookup
#   3. Certainty Factor combination (MYCIN method)
#   4. Conflict Resolution Strategy (priority-based)
#   5. Explanation module (rule trace + natural language)
# ============================================================

from ai.rules import RULES
from ai.certainty_factor import combine_cf


# ──────────────────────────────────────────────
# HELPER: EMI CALCULATION
# Formula: EMI = P * r * (1+r)^n / ((1+r)^n - 1)
# ──────────────────────────────────────────────
def calculate_emi(principal, annual_rate, months):
    if months <= 0 or principal <= 0:
        return 0
    monthly_rate = annual_rate / 12 / 100
    if monthly_rate == 0:
        return round(principal / months, 2)
    emi = (
        principal
        * monthly_rate
        * ((1 + monthly_rate) ** months)
    ) / (
        ((1 + monthly_rate) ** months) - 1
    )
    return round(emi, 2)


# ──────────────────────────────────────────────
# HELPER: INTEREST RATE FROM CREDIT SCORE
# Based on SBP benchmark lending rate bands
# ──────────────────────────────────────────────
def get_interest_rate(credit_score):
    if credit_score >= 750:
        return 8      # Prime rate
    elif credit_score >= 650:
        return 12     # Standard rate
    elif credit_score >= 550:
        return 16     # Sub-prime rate
    else:
        return 20     # High-risk rate (if approved)


# ──────────────────────────────────────────────
# CONFLICT RESOLUTION STRATEGY
# When multiple rules fire, priority-1 rules
# (hard constraints) are weighted 1.5x, priority-2
# normal, priority-3 weighted 0.7x.
# This models expert preference for hard banking
# regulations over soft scoring adjustments.
# ──────────────────────────────────────────────
PRIORITY_WEIGHTS = {1: 1.2, 2: 1.0, 3: 0.8}


# ──────────────────────────────────────────────
# FORWARD CHAINING
# Iterates all rules and fires those whose
# conditions are satisfied by applicant data.
# ──────────────────────────────────────────────
def forward_chain(processed_data):
    final_cf = 0
    fired_rules = []
    reasons = []
    rule_trace = []

    for rule in RULES:
        try:
            if rule["condition"](processed_data):
                weight = PRIORITY_WEIGHTS.get(rule.get("priority", 2), 1.0)
                weighted_cf = rule["cf"] * weight
                # Clamp to [-1, 1] after weighting
                weighted_cf = max(-1.0, min(1.0, weighted_cf))

                final_cf = combine_cf(final_cf, weighted_cf)
                fired_rules.append(rule["id"])
                reasons.append(
                    f'{rule["id"]} [{rule.get("category","General")}]: {rule["description"]} '
                    f'(CF={rule["cf"]:+.2f}, Priority={rule.get("priority",2)})'
                )
                rule_trace.append({
                    "id": rule["id"],
                    "description": rule["description"],
                    "category": rule.get("category", "General"),
                    "cf": rule["cf"],
                    "weighted_cf": round(weighted_cf, 3),
                    "priority": rule.get("priority", 2),
                    "running_cf": round(final_cf, 3),
                })
        except Exception:
            continue  # Skip malformed rules gracefully

    return final_cf, fired_rules, reasons, rule_trace


# ──────────────────────────────────────────────
# BACKWARD CHAINING
# Goal-driven: given a goal ("APPROVED"),
# find which rules support or block it.
# Returns rules that *would* flip the decision.
# ──────────────────────────────────────────────
def backward_chain(goal, processed_data):
    """
    Given a goal ('APPROVED' or 'REJECTED'), return:
      - supporting_rules : rules that fire AND align with goal
      - blocking_rules   : rules that fire BUT oppose the goal
      - missing_rules    : rules that don't fire but would help
    """
    supporting_rules = []
    blocking_rules = []
    missing_rules = []

    goal_direction = 1 if goal == "APPROVED" else -1

    for rule in RULES:
        try:
            fires = rule["condition"](processed_data)
            cf = rule["cf"]
            aligns = (cf > 0 and goal_direction > 0) or (cf < 0 and goal_direction < 0)

            if fires and aligns:
                supporting_rules.append({
                    "id": rule["id"],
                    "description": rule["description"],
                    "cf": cf,
                    "category": rule.get("category", "General")
                })
            elif fires and not aligns:
                blocking_rules.append({
                    "id": rule["id"],
                    "description": rule["description"],
                    "cf": cf,
                    "category": rule.get("category", "General")
                })
            elif not fires and aligns:
                missing_rules.append({
                    "id": rule["id"],
                    "description": rule["description"],
                    "cf": cf,
                    "category": rule.get("category", "General")
                })
        except Exception:
            continue

    return {
        "goal": goal,
        "supporting_rules": supporting_rules,
        "blocking_rules": blocking_rules,
        "missing_rules": missing_rules[:5],  # Top 5 improvement suggestions
    }


# ──────────────────────────────────────────────
# NATURAL LANGUAGE EXPLANATION GENERATOR
# Produces human-readable justification for
# the loan officer / applicant.
# ──────────────────────────────────────────────
def generate_explanation(decision, rule_trace, final_cf):
    positive = [r for r in rule_trace if r["cf"] > 0]
    negative = [r for r in rule_trace if r["cf"] < 0]

    lines = [f"Decision: {decision} (Certainty Factor: {final_cf:+.3f})"]
    lines.append("")

    if positive:
        lines.append("✅ Factors Supporting Approval:")
        for r in sorted(positive, key=lambda x: abs(x["cf"]), reverse=True)[:5]:
            lines.append(f"  • [{r['category']}] {r['description']} (CF={r['cf']:+.2f})")

    if negative:
        lines.append("")
        lines.append("❌ Risk Factors Against Approval:")
        for r in sorted(negative, key=lambda x: abs(x["cf"]), reverse=True)[:5]:
            lines.append(f"  • [{r['category']}] {r['description']} (CF={r['cf']:+.2f})")

    lines.append("")
    lines.append(f"Total rules fired: {len(rule_trace)}")
    lines.append(f"Conflict resolution: Priority-weighted CF combination (MYCIN method)")

    return "\n".join(lines)


# ──────────────────────────────────────────────
# MAIN EVALUATION FUNCTION
# ──────────────────────────────────────────────
def evaluate_loan(data):
    # Normalise and type-cast all inputs
    processed_data = {
        "name":            data.get("name", "Applicant"),
        "age":             int(data.get("age", 0)),
        "credit_score":    int(data.get("credit_score", 0)),
        "income":          int(data.get("income", 0)),
        "expenses":        int(data.get("expenses", 0)),
        "loan_amount":     int(data.get("loan_amount", 0)),
        "existing_debt":   int(data.get("existing_debt", 0)),
        "employment_type": data.get("employment_type", ""),
        "job_years":       float(data.get("job_years", 0)),
        "tax_filer":       data.get("tax_filer", "no"),
        "loan_purpose":    data.get("loan_purpose", ""),
        "loan_term":       int(data.get("loan_term", 60)),
        "collateral":      data.get("collateral", "no"),
        "defaults":        int(data.get("defaults", 0)),
        "repaid_loans":    int(data.get("repaid_loans", 0)),
        "dependents":      int(data.get("dependents", 0)),
        "late_payments":   int(data.get("late_payments", 0)),
        "bankruptcies":    int(data.get("bankruptcies", 0)),
    }

    # ── FORWARD CHAINING ──
    final_cf, fired_rules, reasons, rule_trace = forward_chain(processed_data)
    final_cf = max(-1.0, min(1.0, final_cf))  # Clamp

    # ── DECISION ──
    # Count positive vs negative rules for nuanced decisions
    positive_rules = [r for r in rule_trace if r["cf"] > 0]
    negative_rules = [r for r in rule_trace if r["cf"] < 0]
    positive_count = len(positive_rules)
    negative_count = len(negative_rules)
    total_fired = len(rule_trace)

    # Conflict ratio: how mixed are the signals? (0=all one direction, 0.5=balanced)
    conflict_ratio = min(positive_count, negative_count) / max(total_fired, 1)

    if final_cf >= 0.45:
        decision = "APPROVED"
    elif final_cf >= 0.05:
        decision = "MANUAL REVIEW"
    elif conflict_ratio >= 0.40:
        # Nearly equal positive/negative signals — send for human review
        decision = "MANUAL REVIEW"
    elif conflict_ratio >= 0.28 and final_cf >= -0.8:
        # Some positive signals exist — conditional offer possible
        decision = "CONDITIONAL"
    else:
        decision = "REJECTED"

    # ── CONFIDENCE % (mapped from [-1,1] to [0,100]) ──
    confidence = round(((final_cf + 1) / 2) * 100, 2)

    # ── RISK LEVEL ──
    if final_cf >= 0.6:
        risk = "LOW RISK"
    elif final_cf >= 0.2:
        risk = "MEDIUM-LOW RISK"
    elif final_cf >= 0:
        risk = "MEDIUM RISK"
    elif final_cf >= -0.3:
        risk = "MEDIUM-HIGH RISK"
    else:
        risk = "HIGH RISK"

    # ── FINANCIAL CALCULATIONS ──
    interest_rate = get_interest_rate(processed_data["credit_score"])
    loan_term = max(1, processed_data["loan_term"])
    emi = calculate_emi(processed_data["loan_amount"], interest_rate, loan_term)
    recommended_amount = processed_data["income"] * 20

    # ── BACKWARD CHAINING (for explanation) ──
    backward_analysis = backward_chain(
        "APPROVED" if decision in ("APPROVED", "MANUAL REVIEW") else "REJECTED",
        processed_data
    )

    # ── NATURAL LANGUAGE EXPLANATION ──
    explanation = generate_explanation(decision, rule_trace, final_cf)

    return {
        "decision":              decision,
        "certainty_factor":      round(final_cf, 3),
        "confidence":            confidence,
        "risk_level":            risk,
        "interest_rate":         interest_rate,
        "emi":                   emi,
        "loan_term":             loan_term,
        "recommended_amount":    recommended_amount,
        "fired_rules":           fired_rules,
        "reasons":               reasons,
        "rule_trace":            rule_trace,
        "backward_analysis":     backward_analysis,
        "explanation":           explanation,
        "total_rules_fired":     len(fired_rules),
        "inference_method":      "Forward Chaining + Backward Chaining + Priority-Weighted CF",
        "summary": (
            f"{decision} with {confidence:.1f}% confidence. "
            f"{len(fired_rules)} rules fired. Risk: {risk}. "
            f"CF={final_cf:+.3f}. EMI=PKR {emi:,.0f}/month at {interest_rate}% p.a."
        ),
    }
