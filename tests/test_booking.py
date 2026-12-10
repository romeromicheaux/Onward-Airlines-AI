
import unittest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import components.booking as booking_module


class TestBooking(unittest.TestCase):

    def setUp(self):
        self.flight = {
            "flight_number": "AA5678",
            "origin": "DFW",
            "destination": "MIA",
            "arrival": "2026-11-10T19:30",
            "available_seats": 8,
            "additional_cost": {
                "amount": 50,
                "currency": "USD",
                "basis": "per_passenger",
                "simulated": True
            }
        }

        self.request = {
            "flight_number": "AA1234",
            "origin": "DFW",
            "destination": "MIA",
            "passengers": 6,
            "travel_together": True
        }

        self.approval = {
            "status": "APPROVED",
            "flight_number": "AA5678"
        }

    def test_booking_creates_confirmation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "bookings.json"

            with patch.object(
                booking_module, "BOOKING_FILE", test_file
            ):
                booking = booking_module.create_booking(
                    self.flight,
                    self.request,
                    approval=self.approval
                )

            self.assertTrue(
                booking["confirmation_number"].startswith("RB-")
            )
            self.assertEqual(
                booking["new_flight"], "AA5678"
            )

    def test_booking_saved_to_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "bookings.json"

            with patch.object(
                booking_module, "BOOKING_FILE", test_file
            ):
                booking = booking_module.create_booking(
                    self.flight,
                    self.request,
                    approval=self.approval
                )

                self.assertTrue(test_file.exists())

                with test_file.open(
                    "r", encoding="utf-8"
                ) as file:
                    saved_bookings = json.load(file)

                self.assertEqual(len(saved_bookings), 1)
                self.assertEqual(
                    saved_bookings[0]["confirmation_number"],
                    booking["confirmation_number"]
                )

    def test_booking_rejects_missing_approval(self):
        with self.assertRaises(ValueError):
            booking_module.create_booking(
                self.flight,
                self.request
            )

    def test_booking_rejects_wrong_flight_approval(self):
        with self.assertRaises(ValueError):
            booking_module.create_booking(
                self.flight,
                self.request,
                approval={
                    "status": "APPROVED",
                    "flight_number": "WRONG123"
                }
            )

    def test_booking_rejects_ineligible_flight(self):
        ineligible_flight = dict(self.flight)
        ineligible_flight["available_seats"] = 2

        with self.assertRaises(ValueError):
            booking_module.create_booking(
                ineligible_flight,
                self.request,
                approval=self.approval
            )

    def test_simulated_group_pricing_saved_to_booking(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "bookings.json"

            with patch.object(
                booking_module, "BOOKING_FILE", test_file
            ):
                booking = booking_module.create_booking(
                    self.flight,
                    self.request,
                    approval=self.approval
                )

                with test_file.open(
                    "r", encoding="utf-8"
                ) as file:
                    saved_bookings = json.load(file)

            pricing = booking["simulated_pricing"]
            saved_pricing = saved_bookings[0]["simulated_pricing"]

            self.assertEqual(pricing["per_passenger"], "50.00")
            self.assertEqual(pricing["group_total"], "300.00")
            self.assertEqual(pricing["currency"], "USD")
            self.assertEqual(pricing["passengers"], 6)
            self.assertTrue(pricing["simulated"])

            self.assertEqual(saved_pricing, pricing)

    def test_missing_pricing_is_not_assumed_free(self):
        flight_without_pricing = dict(self.flight)
        flight_without_pricing.pop("additional_cost")

        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "bookings.json"

            with patch.object(
                booking_module, "BOOKING_FILE", test_file
            ):
                booking = booking_module.create_booking(
                    flight_without_pricing,
                    self.request,
                    approval=self.approval
                )

            self.assertIsNone(booking["simulated_pricing"])


if __name__ == "__main__":
    unittest.main()
