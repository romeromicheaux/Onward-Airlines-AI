
import unittest

from components.confirmation import generate_confirmation


class TestConfirmation(unittest.TestCase):

    def setUp(self):
        self.booking = {
            "confirmation_number": "RB-12345678",
            "original_flight": "AA1234",
            "new_flight": "AA5678",
            "origin": "DFW",
            "destination": "MIA",
            "passengers": 6,
            "arrival": "2026-11-10T19:30",
            "status": "CONFIRMED_SIMULATION",
            "simulated_pricing": {
                "per_passenger": "50.00",
                "group_total": "300.00",
                "currency": "USD",
                "passengers": 6,
                "basis": "per_passenger",
                "simulated": True
            }
        }

    def test_confirmation_generated(self):
        result = generate_confirmation(self.booking)
        self.assertEqual(
            result["status"],
            "CONFIRMATION_GENERATED"
        )

    def test_confirmation_contains_booking_number(self):
        result = generate_confirmation(self.booking)
        self.assertIn("RB-12345678", result["message"])

    def test_confirmation_contains_new_flight(self):
        result = generate_confirmation(self.booking)
        self.assertIn("AA5678", result["message"])

    def test_confirmation_contains_destination(self):
        result = generate_confirmation(self.booking)
        self.assertIn("MIA", result["message"])

    def test_confirmation_contains_per_passenger_cost(self):
        result = generate_confirmation(self.booking)
        self.assertIn("$50.00 USD", result["message"])

    def test_confirmation_contains_group_total(self):
        result = generate_confirmation(self.booking)
        self.assertIn("$300.00 USD", result["message"])

    def test_confirmation_identifies_simulated_pricing(self):
        result = generate_confirmation(self.booking)
        self.assertIn(
            "SIMULATED ADDITIONAL REBOOKING COST",
            result["message"]
        )
        self.assertIn(
            "No payment has been processed",
            result["message"]
        )

    def test_missing_pricing_is_not_assumed_free(self):
        self.booking.pop("simulated_pricing")
        result = generate_confirmation(self.booking)

        self.assertIn(
            "Pricing information is not available",
            result["message"]
        )
        self.assertNotIn(
            "$0.00",
            result["message"]
        )

    def test_unconfirmed_booking_rejected(self):
        self.booking["status"] = "SIMULATED"
        result = generate_confirmation(self.booking)
        self.assertEqual(result["status"], "NOT_SENT")

    def test_missing_booking_rejected(self):
        result = generate_confirmation(None)
        self.assertEqual(result["status"], "NOT_SENT")


if __name__ == "__main__":
    unittest.main()

