
def evaluate_rebooking(best_flight, expected_flight_number, action_result=None):
    """Evaluate the recommendation and passenger decision."""

    if action_result is None:
        actual = (
            best_flight["flight_number"]
            if best_flight is not None
            else None
        )
        passed = actual == expected_flight_number

        return {
            "result": "PASS" if passed else "FAIL",
            "expected": expected_flight_number,
            "actual": actual,
            "reason": (
                "Recommendation matches expected outcome."
                if passed
                else "Recommendation differs from expected outcome."
            )
        }

    status = action_result["status"]

    if status == "APPROVED":
        actual = action_result.get("flight_number")
        passed = actual is not None

        reason = (
            "Passenger approved an eligible replacement flight."
            if passed
            else "Approved action has no flight number."
        )

    elif status == "ALL_OPTIONS_DECLINED":
        actual = None
        passed = action_result.get("flight_number") is None

        reason = (
            "All replacement flights were declined."
            if passed
            else "Declined action unexpectedly contains a selected flight."
        )

    elif status == "SEARCH_REQUIRED":
        actual = None
        passed = best_flight is None

        reason = (
            "No eligible replacement flight was available."
            if passed
            else "Search requested despite an eligible recommendation."
        )

    else:
        actual = action_result.get("flight_number")
        passed = False
        reason = f"Unexpected action status: {status}"

    return {
        "result": "PASS" if passed else "FAIL",
        "expected": expected_flight_number,
        "actual": actual,
        "reason": reason
    }

