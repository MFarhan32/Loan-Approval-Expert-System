import unittest

from ai.inference_engine import evaluate_loan, calculate_emi
from ai.certainty_factor import combine_cf


class TestCertaintyFactor(unittest.TestCase):
    def test_combine_positive(self):
        self.assertAlmostEqual(combine_cf(0.5, 0.5), 0.75)

    def test_combine_negative(self):
        result = combine_cf(-0.5, -0.5)
        self.assertLess(result, 0)


class TestInferenceEngine(unittest.TestCase):
    def test_high_income_approved_profile(self):
        data = {
            "age": "32",
            "credit_score": "760",
            "income": "250000",
            "expenses": "50000",
            "existing_debt": "10000",
            "employment_type": "government",
            "job_years": "5",
            "tax_filer": "yes",
            "loan_amount": "1000000",
            "loan_purpose": "home",
            "loan_term": "60",
            "defaults": "0",
            "repaid_loans": "3",
            "dependents": "2",
            "collateral": "yes",
        }
        result = evaluate_loan(data)
        self.assertIn(result["decision"], ("APPROVED", "MANUAL REVIEW"))
        self.assertGreater(len(result["fired_rules"]), 0)
        self.assertGreater(len(result["rule_trace"]), 0)

    def test_poor_profile_rejected_or_review(self):
        data = {
            "age": "20",
            "credit_score": "480",
            "income": "40000",
            "expenses": "35000",
            "existing_debt": "80000",
            "employment_type": "unemployed",
            "job_years": "0",
            "tax_filer": "no",
            "loan_amount": "900000",
            "loan_purpose": "personal",
            "loan_term": "36",
            "defaults": "2",
            "repaid_loans": "0",
            "dependents": "5",
            "collateral": "no",
        }
        result = evaluate_loan(data)
        self.assertIn(result["decision"], ("REJECTED", "MANUAL REVIEW"))

    def test_emi_uses_loan_term(self):
        emi_12 = calculate_emi(1000000, 12, 12)
        emi_60 = calculate_emi(1000000, 12, 60)
        self.assertGreater(emi_12, emi_60)


if __name__ == "__main__":
    unittest.main()
