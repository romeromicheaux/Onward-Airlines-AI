
import json
from components.bedrock import ask_bedrock


def explain_flight_decision(request, valid_flights, best_flight):
    """
    Ask Claude Sonnet 4.6 to explain the flight selection.
    Claude provides reasoning but does not authorize bookings.
    """

    if best_flight is None:
        return "No eligible flights are available for rebooking."

    prompt = f"""
You are an airline flight rebooking assistant.

Analyze the passenger request, eligible flights,
and the flight selected by the deterministic decision engine.

PASSENGER REQUEST:
{json.dumps(request, indent=2)}

ELIGIBLE FLIGHTS:
{json.dumps(valid_flights, indent=2)}

SELECTED FLIGHT:
{json.dumps(best_flight, indent=2)}

Selection rules:
1. Earliest arrival time wins.
2. More available seats breaks an arrival-time tie.

Your responsibilities:
- Explain why the selected flight is recommended.
- Identify any relevant tradeoffs.
- Do not invent flight details.
- Do not change the selected flight.
- Do not authorize or execute a booking.

Keep your explanation concise and professional.
"""

    return ask_bedrock(prompt)
