
import unittest

from components.evaluation import evaluate_rebooking


class TestRebookingEvaluation(unittest.TestCase):

    def setUp(self):
        self.best_flight = {
            "flight_number": "AA5678",
            "origin": "DFW",
            "destination": "MIA",
            "available_seats": 8,
            "arrival": "2026-11-10T19:30"
        }

    def test_correct_recommendation(self):
        result = evaluate_rebooking(
            self.best_flight, "AA5678"
        )
        self.assertEqual(result["result"], "PASS")
        self.assertEqual(result["actual"], "AA5678")

    def test_incorrect_recommendation(self):
        result = evaluate_rebooking(
            self.best_flight, "AA9012"
        )
        self.assertEqual(result["result"], "FAIL")

    def test_approved_flight(self):
        action = {
            "status": "APPROVED",
            "flight_number": "AA5678"
        }
        result = evaluate_rebooking(
            self.best_flight, "AA5678", action
        )
        self.assertEqual(result["result"], "PASS")

    def test_approval_missing_flight_number(self):
        action = {
            "status": "APPROVED"
        }
        result = evaluate_rebooking(
            self.best_flight, "AA5678", action
        )
        self.assertEqual(result["result"], "FAIL")

    def test_all_options_declined(self):
        action = {
            "status": "ALL_OPTIONS_DECLINED"
        }
        result = evaluate_rebooking(
            self.best_flight, None, action
        )
        self.assertEqual(result["result"], "PASS")

    def test_search_required(self):
        action = {
            "status": "SEARCH_REQUIRED"
        }
        result = evaluate_rebooking(
            None, None, action
        )
        self.assertEqual(result["result"], "PASS")

    def test_unexpected_status(self):
        action = {
            "status": "UNKNOWN",
            "flight_number": "AA5678"
        }
        result = evaluate_rebooking(
            self.best_flight, "AA5678", action
        )
        self.assertEqual(result["result"], "FAIL")


if __name__ == "__main__":
    unittest.main()
