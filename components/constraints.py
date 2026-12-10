def check_flight_eligibility(flight, request):
    """Check whether a flight meets passenger requirements."""

    if flight["origin"] != request["origin"]:
        return False

    if flight["destination"] != request["destination"]:
        return False

    passengers = request["passengers"]
    seats = flight["available_seats"]

    if request["travel_together"] and seats < passengers:
        return False

    return seats > 0
