
import unittest
import json
import os
import tempfile

from components.agent_logging import log_agent_execution


class TestAgentLogging(unittest.TestCase):

    def setUp(self):
        self.request = {
            "flight_number": "AA1234",
            "origin": "DFW",
            "destination": "MIA",
            "passengers": 6
        }

        self.action = {
            "status": "APPROVED",
            "flight_number": "AA5678"
        }

        self.evaluation = {
            "result": "PASS",
            "expected": "AA5678",
            "actual": "AA5678"
        }

    def test_execution_log_created(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            original_directory = os.getcwd()

            try:
                os.chdir(temp_dir)

                log_agent_execution(
                    self.request,
                    self.action,
                    self.evaluation
                )

                self.assertTrue(
                    os.path.exists("agent_execution_log.json")
                )

            finally:
                os.chdir(original_directory)

    def test_execution_log_contents(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            original_directory = os.getcwd()

            try:
                os.chdir(temp_dir)

                log_agent_execution(
                    self.request,
                    self.action,
                    self.evaluation
                )

                with open(
                    "agent_execution_log.json",
                    "r",
                    encoding="utf-8"
                ) as file:
                    saved_log = json.load(file)

                self.assertEqual(
                    saved_log["passenger_request"]["flight_number"],
                    "AA1234"
                )

                self.assertEqual(
                    saved_log["action"]["status"],
                    "APPROVED"
                )

                self.assertEqual(
                    saved_log["evaluation"]["result"],
                    "PASS"
                )

                self.assertIn("timestamp", saved_log)

            finally:
                os.chdir(original_directory)


if __name__ == "__main__":
    unittest.main()
