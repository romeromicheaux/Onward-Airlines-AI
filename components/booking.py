
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from components.constraints import check_flight_eligibility


BOOKING_FILE = (
    Path(__file__).resolve().parent.parent
    / "booking_transactions.json"
)


def get_simulated_pricing(flight, passenger_count):
    """
    Calculate simulated additional rebooking costs.

    Never treat missing or invalid pricing as a free flight.
    """

    cost = flight.get("additional_cost")

    if not isinstance(cost, dict):
        return None

    if (
        cost.get("simulated") is not True
        or cost.get("currency") != "USD"
        or cost.get("basis") != "per_passenger"
    ):
        return None

    amount = cost.get("amount")

    if isinstance(amount, bool) or not isinstance(
        amount, (int, float, str)
    ):
        return None

    try:
        per_passenger = Decimal(str(amount))
    except InvalidOperation:
        return None

    if not per_passenger.is_finite() or per_passenger < 0:
        return None

    if not isinstance(passenger_count, int) or passenger_count < 1:
        return None

    total = per_passenger * passenger_count

    return {
        "per_passenger": str(per_passenger.quantize(Decimal("0.01"))),
        "group_total": str(total.quantize(Decimal("0.01"))),
        "currency": "USD",
        "passengers": passenger_count,
        "basis": "per_passenger",
        "simulated": True
    }


def create_booking(flight, request, approval=None):
    """
    Create and record a simulated flight rebooking.

    Security requirements:
    1. Explicit passenger approval is required.
    2. Approval must match the selected flight.
    3. Flight must satisfy passenger eligibility rules.
    4. Pricing is informational and simulated only.
    """

    # 1. Verify explicit passenger approval.
    if not isinstance(approval, dict):
        raise ValueError(
            "Booking denied: passenger approval is required."
        )

    if approval.get("status") != "APPROVED":
        raise ValueError(
            "Booking denied: passenger has not approved."
        )

    # 2. Verify approval matches the selected flight.
    approved_flight_number = approval.get("flight_number")

    if approved_flight_number != flight.get("flight_number"):
        raise ValueError(
            "Booking denied: approved flight does not match "
            "the selected flight."
        )

    # 3. Independently validate flight eligibility.
    if not check_flight_eligibility(flight, request):
        raise ValueError(
            "Booking denied: flight does not meet "
            "passenger eligibility requirements."
        )

    # 4. Calculate simulated pricing.
    simulated_pricing = get_simulated_pricing(
        flight,
        request["passengers"]
    )

    # 5. Generate simulated confirmation.
    confirmation_number = (
        "RB-" + uuid.uuid4().hex[:8].upper()
    )

    booking = {
        "confirmation_number": confirmation_number,
        "original_flight": request["flight_number"],
        "new_flight": flight["flight_number"],
        "origin": flight["origin"],
        "destination": flight["destination"],
        "passengers": request["passengers"],
        "arrival": flight["arrival"],
        "simulated_pricing": simulated_pricing,
        "status": "CONFIRMED_SIMULATION",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    # 6. Load existing transactions.
    transactions = []

    if BOOKING_FILE.exists():
        with BOOKING_FILE.open(
            "r", encoding="utf-8"
        ) as file:
            transactions = json.load(file)

    # 7. Record simulated booking.
    transactions.append(booking)

    with BOOKING_FILE.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(transactions, file, indent=4)

    return booking

