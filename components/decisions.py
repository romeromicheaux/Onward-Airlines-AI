
from datetime import datetime


def flight_score(flight):
    arrival = datetime.fromisoformat(flight["arrival"])
    available_seats = flight.get("available_seats", 0)

    # Earliest arrival first.
    # More available seats breaks a tie.
    return (
        arrival,
        -available_seats
    )


def rank_eligible_flights(valid_flights):
    """
    Return all eligible flights sorted by earliest arrival.
    Do not modify the original list.
    """
    return sorted(valid_flights, key=flight_score)


def select_best_flight(valid_flights):
    """
    Preserve compatibility with the existing agent.
    """
    ranked_flights = rank_eligible_flights(valid_flights)

    if not ranked_flights:
        return None

    return ranked_flights[0]
