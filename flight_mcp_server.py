import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer


mcp = MCPServer("OnwardAirlines")

FLIGHTS_FILE = Path(__file__).resolve().parent / "flights.json"


@mcp.tool()
def check_seat_availability(
    flight_id: str,
    passengers: int
) -> dict:
    """Check simulated flight inventory before approving a booking."""

    flight_number = flight_id.strip().upper()

    result = {
        "flight_number": flight_number,
        "passengers": passengers,
        "available": False,
        "available_seats": None,
        "simulated": True,
    }

    if passengers <= 0:
        return {
            **result,
            "status": "INVALID_REQUEST",
            "message": "Passenger count must be greater than zero.",
        }

    try:
        with FLIGHTS_FILE.open("r", encoding="utf-8") as file:
            flights = json.load(file)

        if not isinstance(flights, list):
            raise ValueError("Flight inventory must be a list.")

        for flight in flights:
            if not isinstance(flight, dict):
                raise ValueError("Each flight must be an object.")

            if flight.get("flight_number") != flight_number:
                continue

            seats = flight.get("available_seats")

            if type(seats) is not int or seats < 0:
                raise ValueError(
                    f"Invalid seat inventory for {flight_number}."
                )

            available = seats >= passengers

            return {
                **result,
                "status": (
                    "AVAILABLE" if available
                    else "INSUFFICIENT_SEATS"
                ),
                "available": available,
                "available_seats": seats,
                "message": (
                    f"Flight {flight_number} has {seats} seats "
                    f"available for {passengers} passengers."
                ),
            }

        return {
            **result,
            "status": "NOT_FOUND",
            "message": f"Flight {flight_number} was not found.",
        }

    except (OSError, ValueError) as error:
        return {
            **result,
            "status": "INVENTORY_ERROR",
            "message": f"Cannot verify seat availability: {error}",
        }


if __name__ == "__main__":
    mcp.run(transport="stdio")