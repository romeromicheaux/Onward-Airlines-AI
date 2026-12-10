import asyncio
import json
from pathlib import Path

from components.input import get_flight_request
from components.constraints import check_flight_eligibility
from components.decisions import (
    select_best_flight,
    rank_eligible_flights,
)
from components.actions import execute_rebooking_action
from components.evaluation import evaluate_rebooking
from components.agent_logging import log_agent_execution
from components.booking import create_booking
from components.confirmation import generate_confirmation
from components.ai_reasoning import explain_flight_decision
from flight_mcp_client import check_seats_via_mcp


# ==========================================================
# 1. INPUT ENGINE
# ==========================================================

request = get_flight_request()

print("FLIGHT DISRUPTION REBOOKING AGENT")
print("Passenger Request:", request)


# ==========================================================
# 2. CURRENT FLIGHT
# ==========================================================

flight = {
    "flight_number": "AA1234",
    "airline": "American Airlines",
    "origin": "DFW",
    "destination": "MIA",
    "status": "Delayed",
    "delay_minutes": 180,
}

print("\nCURRENT FLIGHT")
print("Flight:", flight["flight_number"])
print("Status:", flight["status"])
print("Delay:", flight["delay_minutes"], "minutes")


# ==========================================================
# 3. LOAD ALTERNATIVE FLIGHTS
# ==========================================================

data_file = Path(__file__).resolve().parent / "flights.json"

with open(data_file, "r", encoding="utf-8") as file:
    alternatives = json.load(file)

print("\nAVAILABLE ALTERNATIVE FLIGHTS")
print("Flights loaded:", len(alternatives))


# ==========================================================
# 4. CONSTRAINT ENGINE
# ==========================================================

valid_flights = [
    option
    for option in alternatives
    if check_flight_eligibility(option, request)
]

print("Eligible flights:", len(valid_flights))


# ==========================================================
# 5. DECISION ENGINE
# ==========================================================

ranked_flights = rank_eligible_flights(valid_flights)

print("\nELIGIBLE FLIGHT OPTIONS")
print("Sorted by earliest arrival")

for index, option in enumerate(ranked_flights, start=1):
    print(f"\nOption {index}")
    print("Flight:", option["flight_number"])
    print("Arrival:", option["arrival"])
    print(
        "Available Seats:",
        option.get("available_seats", "Unknown"),
    )

    cost = option.get("additional_cost")

    if isinstance(cost, dict):
        print("Additional Cost: SIMULATED PRICING")
    else:
        print("Additional Cost: Not provided")


if not ranked_flights:
    print("\nNo eligible flights available.")
    print("No rebooking action will be attempted.")
    raise SystemExit(0)


best_flight = select_best_flight(valid_flights)


# ==========================================================
# 5A. AI REASONING ENGINE
# ==========================================================

print("\nAI FLIGHT RECOMMENDATION")

ai_explanation = explain_flight_decision(
    request,
    valid_flights,
    best_flight,
)

print(ai_explanation)


# ==========================================================
# 6. ACTION ENGINE - PASSENGER SELECTION AND PRICING
# ==========================================================

action_result = execute_rebooking_action(
    best_flight,
    valid_flights,
    passenger_count=request["passengers"],
)

print("\nAGENT ACTION")
print("Status:", action_result["status"])
print("Message:", action_result["message"])
print("Next Action:", action_result["next_action"])


# ==========================================================
# 7. MCP SEAT CHECK AND SIMULATED BOOKING
# ==========================================================

if action_result["status"] == "APPROVED":

    approved_flight_number = action_result["flight_number"]

    approved_flight = next(
        (
            option
            for option in valid_flights
            if option["flight_number"] == approved_flight_number
        ),
        None,
    )

    if approved_flight is None:
        raise ValueError(
            "Approved flight was not found in eligible flights."
        )

    print("\nMCP SEAT AVAILABILITY CHECK")

    try:
        seat_result = asyncio.run(
            check_seats_via_mcp(
                approved_flight_number,
                request["passengers"],
            )
        )

        seats = seat_result.get("available_seats")

        verified = (
            seat_result.get("flight_number")
            == approved_flight_number.strip().upper()
            and seat_result.get("passengers")
            == request["passengers"]
            and seat_result.get("status") == "AVAILABLE"
            and seat_result.get("available") is True
            and type(seats) is int
            and seats >= request["passengers"]
        )

        if not verified:
            raise RuntimeError(
                seat_result.get(
                    "message",
                    "Seat availability could not be confirmed.",
                )
            )

    except Exception as error:
        print("Booking blocked:", error)

        action_result = {
            **action_result,
            "status": "BLOCKED",
            "message": (
                "MCP could not confirm enough seats. "
                "No booking was created."
            ),
            "next_action": "Review availability and try again.",
        }

    else:
        print("Flight:", seat_result["flight_number"])
        print("Available Seats:", seats)
        print("Passengers:", seat_result["passengers"])
        print("Status:", seat_result["status"])

        approved_flight = {
            **approved_flight,
            "available_seats": seats,
        }

        booking_result = create_booking(
            approved_flight,
            request,
            approval=action_result,
        )

        print("\nSIMULATED BOOKING CONFIRMATION")
        print(
            "Confirmation:",
            booking_result["confirmation_number"],
        )
        print("Status:", booking_result["status"])
        print("Original Flight:", booking_result["original_flight"])
        print("New Flight:", booking_result["new_flight"])
        print("Passengers:", booking_result["passengers"])

        confirmation_result = generate_confirmation(
            booking_result
        )

        print("\nPASSENGER CONFIRMATION")
        print("Status:", confirmation_result["status"])
        print(confirmation_result["message"])

else:
    print("\nBOOKING ENGINE")
    print("No booking created. Passenger approval required.")


# ==========================================================
# 8. EVALUATION ENGINE
# ==========================================================

expected_flight_number = action_result.get("flight_number")

evaluation_result = evaluate_rebooking(
    best_flight,
    expected_flight_number=expected_flight_number,
    action_result=action_result,
)

print("\nEVALUATION:", evaluation_result["result"])
print("Reason:", evaluation_result["reason"])
print("Expected:", evaluation_result["expected"])
print("Actual:", evaluation_result["actual"])


# ==========================================================
# 9. LOGGING ENGINE
# ==========================================================

log_agent_execution(
    request,
    action_result,
    evaluation_result,
)

print("\nAgent execution completed.")