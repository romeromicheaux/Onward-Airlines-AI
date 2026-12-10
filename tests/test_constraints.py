
import unittest

from components.constraints import check_flight_eligibility


class TestFlightConstraints(unittest.TestCase):

    def setUp(self):
        self.request = {
            "origin": "DFW",
            "destination": "MIA",
            "passengers": 6,
            "travel_together": True
        }

        self.flight = {
            "flight_number": "AA5678",
            "origin": "DFW",
            "destination": "MIA",
            "available_seats": 8
        }

    def test_eligible_flight(self):
        self.assertTrue(
            check_flight_eligibility(self.flight, self.request)
        )

    def test_not_enough_seats(self):
        self.flight["available_seats"] = 4

        self.assertFalse(
            check_flight_eligibility(self.flight, self.request)
        )

    def test_wrong_destination(self):
        self.flight["destination"] = "LAX"

        self.assertFalse(
            check_flight_eligibility(self.flight, self.request)
        )

    def test_wrong_origin(self):
        self.flight["origin"] = "DAL"

        self.assertFalse(
            check_flight_eligibility(self.flight, self.request)
        )


if __name__ == "__main__":
    unittest.main()
