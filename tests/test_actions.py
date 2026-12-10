
import unittest
from unittest.mock import patch

from components.actions import execute_rebooking_action


class TestFlightActions(unittest.TestCase):

    def setUp(self):
        self.flights = [
            {
                "flight_number": "AA5678",
                "arrival": "2026-11-10T19:30"
            },
            {
                "flight_number": "AA9012",
                "arrival": "2026-11-10T20:45"
            }
        ]

    @patch("builtins.input", side_effect=["1", "yes"])
    def test_approve_first_flight(self, mock_input):
        result = execute_rebooking_action(
            self.flights[0], self.flights
        )
        self.assertEqual(result["status"], "APPROVED")
        self.assertEqual(result["flight_number"], "AA5678")

    @patch("builtins.input", side_effect=["1", "no", "2", "yes"])
    def test_reject_first_approve_second(self, mock_input):
        result = execute_rebooking_action(
            self.flights[0], self.flights
        )
        self.assertEqual(result["status"], "APPROVED")
        self.assertEqual(result["flight_number"], "AA9012")

    @patch("builtins.input", return_value="0")
    def test_reject_all_flights(self, mock_input):
        result = execute_rebooking_action(
            self.flights[0], self.flights
        )
        self.assertEqual(result["status"], "ALL_OPTIONS_DECLINED")

    def test_no_eligible_flights(self):
        result = execute_rebooking_action(None, [])
        self.assertEqual(result["status"], "SEARCH_REQUIRED")

    @patch("builtins.input", side_effect=["99", "2", "yes"])
    def test_invalid_selection_then_approve(self, mock_input):
        result = execute_rebooking_action(
            self.flights[0], self.flights
        )
        self.assertEqual(result["status"], "APPROVED")
        self.assertEqual(result["flight_number"], "AA9012")

    @patch("builtins.input", side_effect=["abc", "1", "yes"])
    def test_non_numeric_selection_then_approve(self, mock_input):
        result = execute_rebooking_action(
            self.flights[0], self.flights
        )
        self.assertEqual(result["status"], "APPROVED")
        self.assertEqual(result["flight_number"], "AA5678")


if __name__ == "__main__":
    unittest.main()
