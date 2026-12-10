
def generate_confirmation(booking):
    """
    Generate a passenger confirmation for a simulated booking.

    Includes simulated pricing when available.
    No actual airline reservation or payment is made.
    """

    if not booking:
        return {
            "status": "NOT_SENT",
            "message": "No booking available for confirmation."
        }

    if booking.get("status") != "CONFIRMED_SIMULATION":
        return {
            "status": "NOT_SENT",
            "message": "Booking is not confirmed."
        }

    pricing = booking.get("simulated_pricing")

    if isinstance(pricing, dict) and pricing.get("simulated") is True:
        per_passenger = pricing.get("per_passenger")
        group_total = pricing.get("group_total")
        currency = pricing.get("currency", "USD")

        pricing_message = f"""
SIMULATED ADDITIONAL REBOOKING COST
-----------------------------------
Additional Cost Per Passenger: ${per_passenger} {currency}
Total Additional Group Cost: ${group_total} {currency}

These amounts are fictional demonstration values.
No payment has been collected.
"""
    else:
        pricing_message = """
ADDITIONAL REBOOKING COST
-------------------------
Pricing information is not available.
No additional cost has been assumed.
"""

    message = f"""
FLIGHT REBOOKING CONFIRMATION
-----------------------------
Confirmation Number: {booking['confirmation_number']}

Original Flight: {booking['original_flight']}
Replacement Flight: {booking['new_flight']}

Route: {booking['origin']} to {booking['destination']}
Passengers: {booking['passengers']}

Booking Status: SIMULATED CONFIRMATION
{pricing_message}
Your replacement flight has been approved
and recorded in our simulation.

IMPORTANT: This is a demonstration.
No actual airline reservation has been made.
No payment has been processed.
"""

    return {
        "status": "CONFIRMATION_GENERATED",
        "confirmation_number": booking["confirmation_number"],
        "message": message
    }

