
from components.decisions import rank_eligible_flights


def format_additional_cost(flight, passenger_count):
    """Format simulated pricing without inventing missing prices."""
    cost = flight.get("additional_cost")

    if not isinstance(cost, dict):
        return "Additional Cost: Not provided"

    amount = cost.get("amount")
    currency = cost.get("currency")
    basis = cost.get("basis")
    simulated = cost.get("simulated")

    if (
        isinstance(amount, bool)
        or not isinstance(amount, (int, float))
        or amount < 0
        or currency != "USD"
        or basis != "per_passenger"
        or simulated is not True
    ):
        return "Additional Cost: Not provided"

    total = amount * passenger_count

    return (
        f"Additional Cost (SIMULATED): "
        f"${amount:,.2f} USD per passenger | "
        f"${total:,.2f} USD for {passenger_count} passengers"
    )


def execute_rebooking_action(
    best_flight,
    valid_flights=None,
    passenger_count=1
):
    """
    Display eligible flights and require explicit passenger approval.
    All pricing is simulated and informational.
    """

    if valid_flights is None:
        valid_flights = [best_flight] if best_flight else []

    if not valid_flights:
        return {
            "status": "SEARCH_REQUIRED",
            "message": "No eligible replacement flight found.",
            "next_action": "Search for additional flights."
        }

    ranked_flights = rank_eligible_flights(valid_flights)

    print("\nPASSENGER FLIGHT SELECTION")
    print("Select a flight to review, or enter 0 to decline.")
    print("Pricing shown below is simulated, not an airline quote.")

    for index, flight in enumerate(ranked_flights, start=1):
        print(f"\n{index}. Flight: {flight['flight_number']}")
        print(f"   Arrival: {flight['arrival']}")
        print(
            f"   Available Seats: "
            f"{flight.get('available_seats', 'Unknown')}"
        )
        print(
            "   " + format_additional_cost(
                flight, passenger_count
            )
        )

    while True:
        selection = input(
            f"\nChoose a flight number (1-{len(ranked_flights)}) "
            "or 0 to decline: "
        ).strip()

        if selection == "0":
            return {
                "status": "ALL_OPTIONS_DECLINED",
                "message": "Passenger declined all eligible replacement flights.",
                "next_action": "Search for additional flights."
            }

        if not selection.isdigit():
            print("Please enter a valid option number.")
            continue

        selected_index = int(selection) - 1

        if not 0 <= selected_index < len(ranked_flights):
            print("That flight option is not available.")
            continue

        selected_flight = ranked_flights[selected_index]
        flight_number = selected_flight["flight_number"]

        print("\nSELECTED FLIGHT")
        print("Flight:", flight_number)
        print("Arrival:", selected_flight["arrival"])
        print(
            format_additional_cost(
                selected_flight, passenger_count
            )
        )

        while True:
            approval = input(
                "Confirm this flight? (yes/no): "
            ).strip().lower()

            if approval in ("yes", "y"):
                return {
                    "status": "APPROVED",
                    "flight_number": flight_number,
                    "message": "Passenger approved the selected flight.",
                    "next_action": "Submit rebooking request."
                }

            if approval in ("no", "n"):
                print("Selection canceled. Choose another flight.")
                break

            print("Please enter yes or no.")
