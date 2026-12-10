
import json
from pathlib import Path

import streamlit as st

from components.input import get_flight_request
from components.constraints import check_flight_eligibility
from components.decisions import (
    rank_eligible_flights,
    select_best_flight,
)
from components.booking import (
    create_booking,
    get_simulated_pricing,
)
from components.confirmation import generate_confirmation
from components.ai_reasoning import explain_flight_decision


st.set_page_config(
    page_title="Flight Rebooking Assistant",
    layout="centered",
)

st.title("Flight Rebooking Assistant")
st.caption(
    "AI-assisted passenger rebooking | Demonstration environment"
)

request = get_flight_request()

st.warning(
    f"Flight {request['flight_number']} has been delayed "
    "by 180 minutes."
)

col1, col2 = st.columns(2)

col1.metric(
    "Route",
    f"{request['origin']} → {request['destination']}",
)

col2.metric(
    "Passengers",
    request["passengers"],
)

data_file = Path(__file__).resolve().parent / "flights.json"

with data_file.open("r", encoding="utf-8") as file:
    flights = json.load(file)

eligible_flights = rank_eligible_flights(
    [
        flight
        for flight in flights
        if check_flight_eligibility(flight, request)
    ]
)

if not eligible_flights:
    st.error("No eligible replacement flights are available.")
    st.stop()

best_flight = select_best_flight(eligible_flights)

st.subheader("AI Flight Recommendation")

st.write(
    "**Recommended flight:**",
    best_flight["flight_number"],
)

# Cache the explanation to avoid repeated Bedrock charges
# when the passenger changes selections.
@st.cache_data(show_spinner=False, ttl=3600)
def get_ai_explanation(
    passenger_request,
    eligible_flight_data,
    recommended_flight,
):
    return explain_flight_decision(
        json.loads(passenger_request),
        json.loads(eligible_flight_data),
        json.loads(recommended_flight),
    )


if st.button("Generate AI Explanation"):
    with st.spinner("Analyzing eligible flights with AWS Bedrock..."):
        try:
            explanation = get_ai_explanation(
                json.dumps(request, sort_keys=True),
                json.dumps(eligible_flights, sort_keys=True),
                json.dumps(best_flight, sort_keys=True),
            )

            st.session_state.ai_explanation = explanation

        except Exception as error:
            st.error(
                "The AI explanation is temporarily unavailable. "
                "Flight selection remains available."
            )
            st.session_state.ai_explanation = None

if st.session_state.get("ai_explanation"):
    st.info(st.session_state.ai_explanation)

st.caption(
    "AI explanations are advisory. Flight eligibility and "
    "booking approval are enforced by the application."
)

st.divider()
st.subheader("Available Replacement Flights")

flight_lookup = {
    flight["flight_number"]: flight
    for flight in eligible_flights
}

flight_numbers = list(flight_lookup)

default_index = (
    flight_numbers.index("DL4455")
    if "DL4455" in flight_numbers
    else 0
)

selected_number = st.radio(
    "Choose your preferred flight",
    options=flight_numbers,
    index=default_index,
    format_func=lambda number: (
        f"{number} — "
        f"{flight_lookup[number].get('airline', 'Unknown airline')}"
    ),
)

selected_flight = flight_lookup[selected_number]

st.divider()
st.subheader("Your Selected Flight")

st.write("**Flight:**", selected_flight["flight_number"])
st.write(
    "**Airline:**",
    selected_flight.get("airline", "Unavailable"),
)
st.write("**Arrival:**", selected_flight["arrival"])
st.write(
    "**Available seats:**",
    selected_flight["available_seats"],
)

pricing = get_simulated_pricing(
    selected_flight,
    request["passengers"],
)

if pricing:
    st.metric(
        "Simulated additional group cost",
        f"${pricing['group_total']} {pricing['currency']}",
    )

    st.caption(
        f"${pricing['per_passenger']} per passenger. "
        "Fictional demonstration pricing."
    )
else:
    st.info("Additional pricing is unavailable.")

st.info(
    "Demonstration only. No actual airline reservation "
    "or payment will be made."
)

if "booking_result" not in st.session_state:
    st.session_state.booking_result = None

if "confirmation_result" not in st.session_state:
    st.session_state.confirmation_result = None

if "booked_flight_number" not in st.session_state:
    st.session_state.booked_flight_number = None

if st.session_state.booking_result is None:
    st.subheader("Passenger Approval")

    approved = st.checkbox(
        "I approve the selected replacement flight "
        "and its displayed simulated additional cost.",
        key=f"approval_{selected_number}",
    )

    if st.button(
        "Confirm Simulated Rebooking",
        type="primary",
        disabled=not approved,
    ):
        approval = {
            "status": "APPROVED",
            "flight_number": selected_number,
            "message": "Passenger approved the selected flight.",
            "next_action": "Submit rebooking request.",
        }

        try:
            booking_result = create_booking(
                selected_flight,
                request,
                approval=approval,
            )

            confirmation_result = generate_confirmation(
                booking_result
            )

            st.session_state.booking_result = booking_result
            st.session_state.confirmation_result = confirmation_result
            st.session_state.booked_flight_number = selected_number

            st.rerun()

        except (ValueError, OSError, json.JSONDecodeError) as error:
            st.error(
                f"Simulated booking could not be completed: {error}"
            )

else:
    st.success("Simulated rebooking completed!")

    st.write(
        "**Booked flight:**",
        st.session_state.booked_flight_number,
    )

    st.write(
        "**Confirmation number:**",
        st.session_state.booking_result["confirmation_number"],
    )

    st.text(
        st.session_state.confirmation_result["message"]
    )

    if st.button("Start New Simulation"):
        st.session_state.booking_result = None
        st.session_state.confirmation_result = None
        st.session_state.booked_flight_number = None
        st.rerun()
