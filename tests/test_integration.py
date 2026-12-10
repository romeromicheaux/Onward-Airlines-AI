
import unittest
import json
import tempfile
import runpy
import contextlib
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import components.booking as booking_module


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestAgentIntegration(unittest.TestCase):

    def run_agent(self, responses):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_booking_file = Path(temp_dir) / "bookings.json"
            output = StringIO()

            with patch.object(
                booking_module,
                "BOOKING_FILE",
                test_booking_file
            ):
                with patch(
                    "builtins.input",
                    side_effect=responses
                ):
                    with patch(
                        "components.agent_logging.log_agent_execution"
                    ):
                        with contextlib.redirect_stdout(output):
                            runpy.run_path(
                                str(PROJECT_ROOT / "agent.py"),
                                run_name="__main__"
                            )

            bookings = []

            if test_booking_file.exists():
                with test_booking_file.open(
                    "r", encoding="utf-8"
                ) as file:
                    bookings = json.load(file)

            return output.getvalue(), bookings

    def test_approved_booking_workflow(self):
        # Select the first ranked flight, then approve it.
        output, bookings = self.run_agent(["1", "yes"])

        self.assertIn("Status: APPROVED", output)
        self.assertIn("Status: CONFIRMATION_GENERATED", output)

        self.assertEqual(len(bookings), 1)

        self.assertEqual(
            bookings[0]["new_flight"],
            "DL4455"
        )

    def test_all_flights_declined_workflow(self):
        # Enter 0 to decline all available flights.
        output, bookings = self.run_agent(["0"])

        self.assertIn(
            "Status: ALL_OPTIONS_DECLINED",
            output
        )

        self.assertEqual(len(bookings), 0)
        self.assertIn("EVALUATION: PASS", output)


if __name__ == "__main__":
    unittest.main()

