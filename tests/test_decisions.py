
import unittest

from components.decisions import select_best_flight


class TestFlightDecisions(unittest.TestCase):

    def setUp(self):
        self.flights = [
            {
                "flight_number": "AA5678",
                "arrival": "2026-11-10T19:30"
            },
            {
                "flight_number": "AA9012",
                "arrival": "2026-11-10T20:45"
            },
            {
                "flight_number": "AA3456",
                "arrival": "2026-11-10T17:15"
            }
        ]

    def test_select_earliest_flight(self):
        result = select_best_flight(self.flights)
        self.assertEqual(result["flight_number"], "AA3456")

    def test_single_flight(self):
        result = select_best_flight([self.flights[0]])
        self.assertEqual(result["flight_number"], "AA5678")

    def test_no_available_flights(self):
        result = select_best_flight([])
        self.assertIsNone(result)

    def test_flight_order_does_not_matter(self):
        reversed_flights = list(reversed(self.flights))
        result = select_best_flight(reversed_flights)
        self.assertEqual(result["flight_number"], "AA3456")

    def test_more_seats_wins_when_arrival_times_match(self):
        flights = [
            {
                "flight_number": "AA5678",
                "arrival": "2026-11-10T19:30",
                "available_seats": 8
            },
            {
                "flight_number": "DL4455",
                "arrival": "2026-11-10T19:30",
                "available_seats": 10
            }
        ]

        result = select_best_flight(flights)

        self.assertEqual(
            result["flight_number"],
            "DL4455"
        )


if __name__ == "__main__":
    unittest.main()
