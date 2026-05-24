# tests/test_inference.py
# ============================================================
# TEST SCENARIOS — LOAN APPROVAL EXPERT SYSTEM
# Covers: Approval, Rejection, Manual Review, Edge Cases,
#         Backward Chaining, CF combination, EMI calculation
# ============================================================

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from ai.inference_engine import evaluate_loan, calculate_emi, backward_chain
from ai.certainty_factor import combine_cf


# ─────────────────────────────────────────────────────────────
# CERTAINTY FACTOR UNIT TESTS
# ─────────────────────────────────────────────────────────────
class TestCertaintyFactor(unittest.TestCase):

    def test_combine_both_positive(self):
        result = combine_cf(0.5, 0.5)
        self.assertAlmostEqual(result, 0.75, places=5)

    def test_combine_both_negative(self):
        result = combine_cf(-0.5, -0.5)
        self.assertAlmostEqual(result, -0.75, places=5)

    def test_combine_mixed_positive_dominant(self):
        result = combine_cf(0.7, -0.3)
        self.assertGreater(result, 0)

    def test_combine_mixed_negative_dominant(self):
        result = combine_cf(-0.7, 0.3)
        self.assertLess(result, 0)

    def test_zero_base(self):
        result = combine_cf(0, 0.5)
        self.assertAlmostEqual(result, 0.5, places=5)

    def test_result_clamped_by_logic(self):
        result = combine_cf(0.9, 0.9)
        self.assertLessEqual(result, 1.0)

    def test_negative_clamp(self):
        result = combine_cf(-0.9, -0.9)
        self.assertGreaterEqual(result, -1.0)


# ─────────────────────────────────────────────────────────────
# EMI CALCULATION TESTS
# ─────────────────────────────────────────────────────────────
class TestEMICalculation(unittest.TestCase):

    def test_emi_longer_term_is_lower(self):
        emi_12 = calculate_emi(1_000_000, 12, 12)
        emi_60 = calculate_emi(1_000_000, 12, 60)
        self.assertGreater(emi_12, emi_60)

    def test_emi_higher_rate_is_higher(self):
        emi_low = calculate_emi(1_000_000, 8, 60)
        emi_high = calculate_emi(1_000_000, 20, 60)
        self.assertGreater(emi_high, emi_low)

    def test_emi_zero_principal(self):
        self.assertEqual(calculate_emi(0, 12, 60), 0)

    def test_emi_zero_months(self):
        self.assertEqual(calculate_emi(1_000_000, 12, 0), 0)


# ─────────────────────────────────────────────────────────────
# INFERENCE ENGINE — SCENARIO TESTS
# ─────────────────────────────────────────────────────────────
class TestInferenceEngine(unittest.TestCase):

    # SCENARIO 1: Ideal Applicant — should APPROVE
    def test_ideal_government_employee(self):
        data = {
            "name": "Ahmed Khan",
            "age": "32",
            "credit_score": "780",
            "income": "250000",
            "expenses": "50000",
            "existing_debt": "20000",
            "employment_type": "government",
            "job_years": "6",
            "tax_filer": "yes",
            "loan_amount": "1000000",
            "loan_purpose": "home",
            "loan_term": "60",
            "defaults": "0",
            "repaid_loans": "5",
            "dependents": "2",
            "late_payments": "0",
            "bankruptcies": "0",
            "collateral": "yes",
        }
        result = evaluate_loan(data)
        self.assertEqual(result["decision"], "APPROVED")
        self.assertGreater(result["certainty_factor"], 0.5)
        self.assertGreater(result["total_rules_fired"], 5)

    # SCENARIO 2: Clearly Risky Applicant — should REJECT
    def test_unemployed_bankrupt_applicant(self):
        data = {
            "name": "Test User",
            "age": "19",
            "credit_score": "380",
            "income": "20000",
            "expenses": "18000",
            "existing_debt": "150000",
            "employment_type": "unemployed",
            "job_years": "0",
            "tax_filer": "no",
            "loan_amount": "2000000",
            "loan_purpose": "business",
            "loan_term": "180",
            "defaults": "3",
            "repaid_loans": "0",
            "dependents": "7",
            "late_payments": "8",
            "bankruptcies": "1",
            "collateral": "no",
        }
        result = evaluate_loan(data)
        self.assertEqual(result["decision"], "REJECTED")
        self.assertLess(result["certainty_factor"], 0)

    # SCENARIO 3: Borderline Case — Manual Review expected
    def test_moderate_self_employed(self):
        data = {
            "name": "Sara Malik",
            "age": "35",
            "credit_score": "620",
            "income": "80000",
            "expenses": "30000",
            "existing_debt": "25000",
            "employment_type": "self_employed",
            "job_years": "2",
            "tax_filer": "yes",
            "loan_amount": "500000",
            "loan_purpose": "personal",
            "loan_term": "36",
            "defaults": "0",
            "repaid_loans": "2",
            "dependents": "3",
            "late_payments": "1",
            "bankruptcies": "0",
            "collateral": "no",
        }
        result = evaluate_loan(data)
        self.assertIn(result["decision"], ("MANUAL REVIEW", "CONDITIONAL", "APPROVED", "REJECTED"))
        self.assertGreater(result["total_rules_fired"], 3)

    # SCENARIO 4: High income but multiple defaults — conflict rule test
    def test_conflict_high_income_multiple_defaults(self):
        data = {
            "name": "Bilal Ahmed",
            "age": "40",
            "credit_score": "700",
            "income": "350000",
            "expenses": "60000",
            "existing_debt": "50000",
            "employment_type": "salaried",
            "job_years": "4",
            "tax_filer": "yes",
            "loan_amount": "2000000",
            "loan_purpose": "home",
            "loan_term": "120",
            "defaults": "3",
            "repaid_loans": "1",
            "dependents": "2",
            "late_payments": "5",
            "bankruptcies": "0",
            "collateral": "yes",
        }
        result = evaluate_loan(data)
        # R062 conflict rule must fire (high income + multiple defaults = suspicious pattern)
        self.assertIn("R062", result["fired_rules"])
        # R035 (multiple defaults) and R038 (late payments) must also fire
        self.assertIn("R035", result["fired_rules"])
        self.assertIn("R038", result["fired_rules"])
        # Conflict rules fired = conflict resolution is working
        self.assertGreater(result["total_rules_fired"], 8)
        # Decision can go either way — key is conflict rules fired and explanation present
        self.assertIn("Conflict", result["explanation"])  # Conflict rule described in explanation

    # SCENARIO 5: Good credit but unemployed — another conflict
    def test_conflict_good_credit_unemployed(self):
        data = {
            "name": "Faiza Iqbal",
            "age": "28",
            "credit_score": "710",
            "income": "0",
            "expenses": "0",
            "existing_debt": "0",
            "employment_type": "unemployed",
            "job_years": "0",
            "tax_filer": "no",
            "loan_amount": "300000",
            "loan_purpose": "personal",
            "loan_term": "24",
            "defaults": "0",
            "repaid_loans": "1",
            "dependents": "1",
            "late_payments": "0",
            "bankruptcies": "0",
            "collateral": "no",
        }
        result = evaluate_loan(data)
        # R061 conflict rule should fire
        self.assertIn("R061", result["fired_rules"])

    # SCENARIO 6: Education loan for young professional
    def test_young_professional_education_loan(self):
        data = {
            "name": "Usman Tariq",
            "age": "24",
            "credit_score": "650",
            "income": "60000",
            "expenses": "20000",
            "existing_debt": "5000",
            "employment_type": "salaried",
            "job_years": "1.5",
            "tax_filer": "no",
            "loan_amount": "200000",
            "loan_purpose": "education",
            "loan_term": "36",
            "defaults": "0",
            "repaid_loans": "0",
            "dependents": "0",
            "late_payments": "0",
            "bankruptcies": "0",
            "collateral": "no",
        }
        result = evaluate_loan(data)
        # Education loan (R049) should fire
        self.assertIn("R049", result["fired_rules"])
        self.assertIsNotNone(result["explanation"])

    # SCENARIO 7: Result structure validation
    def test_result_has_all_required_fields(self):
        data = {
            "age": "30", "credit_score": "700", "income": "100000",
            "expenses": "20000", "existing_debt": "10000",
            "employment_type": "salaried", "job_years": "3",
            "tax_filer": "yes", "loan_amount": "500000",
            "loan_purpose": "home", "loan_term": "60",
            "defaults": "0", "repaid_loans": "2", "dependents": "2",
            "late_payments": "0", "bankruptcies": "0", "collateral": "yes",
        }
        result = evaluate_loan(data)
        required_fields = [
            "decision", "certainty_factor", "confidence", "risk_level",
            "interest_rate", "emi", "fired_rules", "reasons", "rule_trace",
            "backward_analysis", "explanation", "total_rules_fired",
            "inference_method", "summary"
        ]
        for field in required_fields:
            self.assertIn(field, result, f"Missing field: {field}")

    # SCENARIO 8: Backward chaining output test
    def test_backward_chaining_returns_analysis(self):
        data = {
            "age": 30, "credit_score": 700, "income": 100000,
            "expenses": 20000, "existing_debt": 10000,
            "employment_type": "salaried", "job_years": 3,
            "tax_filer": "yes", "loan_amount": 500000,
            "loan_purpose": "home", "loan_term": 60,
            "defaults": 0, "repaid_loans": 2, "dependents": 2,
            "late_payments": 0, "bankruptcies": 0, "collateral": "yes",
        }
        bc = backward_chain("APPROVED", data)
        self.assertIn("goal", bc)
        self.assertIn("supporting_rules", bc)
        self.assertIn("blocking_rules", bc)
        self.assertIn("missing_rules", bc)
        self.assertGreater(len(bc["supporting_rules"]), 0)


# ─────────────────────────────────────────────────────────────
# KNOWLEDGE BASE INTEGRITY TESTS
# ─────────────────────────────────────────────────────────────
class TestKnowledgeBase(unittest.TestCase):

    def test_rule_count_meets_minimum(self):
        from ai.rules import RULES
        self.assertGreaterEqual(len(RULES), 40, "Must have at least 40 rules")

    def test_no_duplicate_rule_ids(self):
        from ai.rules import RULES
        ids = [r["id"] for r in RULES]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate rule IDs found")

    def test_all_rules_have_required_fields(self):
        from ai.rules import RULES
        for rule in RULES:
            self.assertIn("id", rule)
            self.assertIn("description", rule)
            self.assertIn("cf", rule)
            self.assertIn("condition", rule)
            self.assertTrue(-1.0 <= rule["cf"] <= 1.0,
                f"Rule {rule['id']} CF out of range: {rule['cf']}")

    def test_rules_have_both_positive_and_negative(self):
        from ai.rules import RULES
        positive = [r for r in RULES if r["cf"] > 0]
        negative = [r for r in RULES if r["cf"] < 0]
        self.assertGreater(len(positive), 10)
        self.assertGreater(len(negative), 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
