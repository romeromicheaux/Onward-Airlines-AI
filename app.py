
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import streamlit as st
import streamlit.components.v1 as components

from components.input import get_flight_request
from components.constraints import check_flight_eligibility
from components.decisions import rank_eligible_flights
from components.booking import create_booking, get_simulated_pricing
from components.confirmation import generate_confirmation
from components.ai_reasoning import explain_flight_decision


# ============================================================
# ONWARD AIRLINES - FLIGHT REBOOKING PORTAL
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="ONWARD AIRLINES | Flight Rebooking Portal",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# DESIGN SYSTEM
# ============================================================

st.markdown(
    """
<style>
:root {
    color-scheme: light;
    --navy: #061c43;
    --navy2: #0a3472;
    --blue: #075ac4;
    --gold: #d7ae50;
    --ink: #092956;
    --muted: #526c8c;
}

.stApp {
    color: var(--ink);
    background:
        radial-gradient(
            ellipse at 70% 100%,
            rgba(181, 214, 248, .58),
            transparent 55%
        ),
        linear-gradient(
            180deg,
            #f7faff 0%,
            #e8f3ff 75%,
            #dcecff 100%
        );
}

/* TOP AIRLINE HEADER */

header[data-testid="stHeader"] {
    background: linear-gradient(
        90deg,
        #061b42,
        #0b3675
    );
    border-bottom: 3px solid var(--gold);
}

header[data-testid="stHeader"] * {
    color: white;
}

.block-container {
    max-width: 1560px;
    padding-top: .85rem;
    padding-bottom: 2.5rem;
}

.top-brand {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: linear-gradient(
        90deg,
        #061b42,
        #0b3675
    );
    color: white;
    border-bottom: 3px solid var(--gold);
    padding: 13px 22px;
    border-radius: 8px 8px 0 0;
    margin-bottom: 0;
}

.top-brand-name {
    color: white;
    font-size: 1.45rem;
    font-weight: 850;
    letter-spacing: .045em;
}

.top-brand-label {
    color: #dce9fa;
    font-size: .82rem;
    font-weight: 600;
}

h1, h2, h3 {
    color: var(--ink) !important;
}

h3 {
    font-size: 1.2rem !important;
    font-weight: 800 !important;
}

[data-testid="stImage"] img {
    border-radius: 0 0 8px 8px;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #061b41,
        #0a3473
    );
    border-right: 1px solid #3b6395;
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #d9e7f8;
}

.sidebar-brand {
    font-size: 1.4rem;
    font-weight: 850;
    line-height: 1.1;
    letter-spacing: .05em;
    color: white;
}

.sidebar-sub {
    color: #c5d7ef;
    font-size: .73rem;
    letter-spacing: .08em;
    margin-top: 6px;
}

.side-rule {
    height: 1px;
    background: rgba(223, 191, 112, .7);
    margin: 16px 0;
}

.side-link {
    padding: 10px 12px;
    border-radius: 8px;
    font-size: .91rem;
    font-weight: 650;
    color: white;
    margin-bottom: 4px;
}

.side-link.active {
    background: linear-gradient(
        180deg,
        #f4d47c,
        #d2a13a
    );
    color: #082653;
}

.sidebar-flight {
    background: rgba(11, 56, 121, .82);
    border: 1px solid #4e82bd;
    border-radius: 11px;
    padding: 15px;
}

.sidebar-flight-title {
    font-size: .78rem;
    font-weight: 800;
    letter-spacing: .06em;
    color: #e3efff;
}

.sidebar-route {
    font-size: 1.3rem;
    font-weight: 850;
    color: white;
    margin: 11px 0 5px;
}

.sidebar-small {
    color: #dce8f8;
    font-size: .87rem;
    margin: 5px 0;
}

.sidebar-delay {
    display: inline-block;
    background: #c7243b;
    color: white;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: .76rem;
    font-weight: 800;
    margin: 7px 0;
}

/* HERO AND NOTICES */

.hero-title {
    font-size: 2rem;
    font-weight: 850;
    color: var(--ink);
    letter-spacing: -.03em;
    margin: 15px 0 3px;
}

.hero-sub {
    color: #49688e;
    font-size: .96rem;
    margin-bottom: 17px;
}

.delay-alert {
    background: #fff1f3;
    color: #a91931;
    border: 1px solid #e7abb5;
    border-left: 5px solid #ce2540;
    border-radius: 10px;
    padding: 12px 16px;
    font-weight: 750;
    margin: 9px 0;
}

.demo-alert {
    background: #e6f1ff;
    color: #0b3c80;
    border: 1px solid #9ec8f5;
    border-radius: 10px;
    padding: 12px 16px;
    font-weight: 700;
    margin: 9px 0 19px;
}

/* WHITE BOOKING CARDS */

[data-testid="stVerticalBlockBorderWrapper"]:has(.card-anchor) {
    background: rgba(255, 255, 255, .97);
    border: 1px solid #c8d9ef;
    border-radius: 13px;
    padding: 13px;
    box-shadow: 0 4px 15px rgba(11, 47, 95, .08);
}

.card-anchor {
    display: none;
}

.card-heading {
    font-size: 1.12rem;
    font-weight: 850;
    color: var(--ink);
    margin-bottom: 10px;
}

.card-subheading {
    font-size: .98rem;
    font-weight: 800;
    color: #0b3978;
    margin: 9px 0;
}

.card-divider {
    height: 1px;
    background: #d7e3f1;
    margin: 14px 0;
}

[data-testid="stMetric"] {
    background: #edf5ff;
    border: 1px solid #cbdff5;
    border-radius: 9px;
    padding: 10px;
}

[data-testid="stMetricLabel"] {
    color: #4c6687;
}

[data-testid="stMetricValue"] {
    color: #082b60;
    font-size: 1.2rem;
}

/* FLIGHT SELECTION */

[data-testid="stRadio"] label,
[data-testid="stRadio"] p {
    color: #092653 !important;
}

[data-testid="stRadio"] [role="radiogroup"] > label {
    background: #f4f8ff;
    border: 1px solid #d5e3f4;
    border-radius: 9px;
    padding: 9px;
    margin: 4px 0;
}

[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) {
    background: #e4f0ff;
    border-color: #3787e1;
}

[data-testid="stRadio"] [data-testid="stMarkdownContainer"] p {
    color: #092653 !important;
    font-size: .9rem;
    line-height: 1.5;
}

/* BUTTONS */

div.stButton > button {
    background: linear-gradient(
        180deg,
        #1680e3,
        #0646b3
    );
    border: 1px solid #0753bd;
    border-radius: 8px;
    min-height: 2.7rem;
    color: white !important;
    font-weight: 750;
}

div.stButton > button p {
    color: white !important;
}

div.stButton > button:hover {
    background: #0757be;
    border-color: #0757be;
    color: white !important;
}

div.stButton > button:disabled {
    opacity: .5;
}

/* INFORMATION AND AI */

[data-testid="stAlert"] {
    border-radius: 9px;
}

[data-testid="stAlert"] p {
    color: #103c79 !important;
}

[data-testid="stCaptionContainer"] p {
    color: #4a6689;
}

[data-testid="stExpander"] {
    background: white;
    border: 1px solid #c4d8f0;
    border-radius: 11px;
}

[data-testid="stExpander"] summary {
    background: #e8f2ff;
}

[data-testid="stExpander"] summary p {
    color: #092b61 !important;
    font-weight: 750;
}

[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] li,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] h3,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] td,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] th {
    color: #092653 !important;
}

[data-testid="stCheckbox"] p {
    color: #092653 !important;
}

.approval-heading {
    color: #092b60;
    font-size: 1.4rem;
    font-weight: 850;
    margin-bottom: 8px;
}

@media (max-width: 900px) {
    .top-brand-name {
        font-size: 1.1rem;
    }

    .top-brand-label {
        display: none;
    }

    .hero-title {
        font-size: 1.6rem;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# REQUEST AND FLIGHT DATA
# ============================================================

request = get_flight_request()

with (BASE_DIR / "flights.json").open(
    "r",
    encoding="utf-8",
) as file:
    flights = json.load(file)

eligible_flights = rank_eligible_flights(
    [
        flight
        for flight in flights
        if check_flight_eligibility(flight, request)
    ]
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
<div class="sidebar-brand">
    ONWARD<br>AIRLINES
</div>
<div class="sidebar-sub">
    AIRLINES · FLIGHT RECOVERY
</div>
<div class="side-rule"></div>
<div class="side-link active">
    ✈ &nbsp; Flight Rebooking
</div>
<div class="side-link">
    Passenger Self-Service
</div>
<div class="side-rule"></div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
<div class="sidebar-flight">
    <div class="sidebar-flight-title">
        FLIGHT INFORMATION
    </div>
    <div class="sidebar-route">
        {request['origin']} → {request['destination']}
    </div>
    <div class="sidebar-small">
        Flight: {request['flight_number']}
    </div>
    <div class="sidebar-delay">
        DELAYED
    </div>
    <div class="sidebar-small">
        Delay: 180 minutes
    </div>
    <div class="sidebar-small">
        Passengers: {request['passengers']}
    </div>
</div>
<div class="side-rule"></div>
<div class="side-link">
    ◷ &nbsp; Flight Status
</div>
<div class="side-link">
    ▣ &nbsp; My Bookings
</div>
<div class="side-link">
    ☎ &nbsp; Help &amp; Support
</div>
<div class="side-rule"></div>
""",
        unsafe_allow_html=True,
    )

    # Live Dallas clock.
    # Runs in the browser without rerunning Streamlit.

    components.html(
        """
<!DOCTYPE html>
<html>
<head>
<style>
body {
    margin: 0;
    font-family: Arial, sans-serif;
}

.clock-card {
    background: linear-gradient(
        145deg,
        #123f80,
        #062453
    );
    border: 1px solid #6192ce;
    border-radius: 11px;
    padding: 14px 9px;
    text-align: center;
    box-sizing: border-box;
}

.clock-label {
    color: #d5e6fa;
    font-size: 11px;
    font-weight: 750;
    letter-spacing: .06em;
    margin-bottom: 9px;
}

.clock-time {
    color: white;
    font-size: 25px;
    font-weight: 850;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}

.clock-date {
    color: #e0edfc;
    font-size: 13px;
    margin-top: 9px;
}

.clock-zone {
    color: #b7d2f2;
    font-size: 11px;
    margin-top: 7px;
}
</style>
</head>
<body>
<div class="clock-card">
    <div class="clock-label">
        CURRENT TIME · DALLAS
    </div>
    <div id="clock" class="clock-time">
        --:--:--
    </div>
    <div id="date" class="clock-date"></div>
    <div class="clock-zone">
        CENTRAL TIME
    </div>
</div>

<script>
function updateClock() {
    const now = new Date();

    document.getElementById("clock").textContent =
        new Intl.DateTimeFormat("en-US", {
            timeZone: "America/Chicago",
            hour: "numeric",
            minute: "2-digit",
            second: "2-digit",
            hour12: true
        }).format(now);

    document.getElementById("date").textContent =
        new Intl.DateTimeFormat("en-US", {
            timeZone: "America/Chicago",
            weekday: "short",
            month: "short",
            day: "numeric",
            year: "numeric"
        }).format(now);
}

updateClock();
setInterval(updateClock, 1000);
</script>
</body>
</html>
""",
        height=145,
    )

    st.caption("SIMULATION ENVIRONMENT")
    st.caption("No real reservations or payments")


# ============================================================
# TOP BRAND HEADER
# ============================================================

st.markdown(
    """
<div class="top-brand">
    <div class="top-brand-name">
        ✈ ONWARD AIRLINES
    </div>
    <div class="top-brand-label">
        Flight Rebooking Portal
    </div>
</div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# AIRCRAFT HERO
# ============================================================

banner = BASE_DIR / "onward_airlines_banner.png"

if banner.exists():
    st.image(
        str(banner),
        use_container_width=True,
    )
else:
    st.info(
        "Place onward_airlines_banner.png beside app.py "
        "to display the aircraft banner."
    )


# ============================================================
# PAGE TITLE AND ALERTS
# ============================================================

st.markdown(
    """
<div class="hero-title">
    Flight Rebooking Assistant
</div>
<div class="hero-sub">
    AI-assisted passenger recovery
    &nbsp;•&nbsp;
    Powered by AWS Bedrock
    &nbsp;•&nbsp;
    Demonstration environment
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<div class="delay-alert">
    ⚠ &nbsp; Flight {request['flight_number']}
    has been delayed by 180 minutes.
</div>
<div class="demo-alert">
    ℹ &nbsp; Demonstration Only:
    No airline reservation or payment will be made.
</div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# ELIGIBLE FLIGHTS
# ============================================================

if not eligible_flights:
    st.error(
        "No eligible replacement flights are available."
    )
    st.stop()

best_flight = eligible_flights[0]

flight_lookup = {
    flight["flight_number"]: flight
    for flight in eligible_flights
}

flight_numbers = list(flight_lookup)


# ============================================================
# AWS BEDROCK EXPLANATION
# ============================================================

@st.cache_data(
    ttl=3600,
    show_spinner=False,
)
def cached_explanation(
    request_json,
    flights_json,
    best_json,
):
    return explain_flight_decision(
        json.loads(request_json),
        json.loads(flights_json),
        json.loads(best_json),
    )


# ============================================================
# THREE BOOKING PANELS
# ============================================================

left, middle, right = st.columns(
    [1.05, 1.35, 1.05],
    gap="medium",
)


# ------------------------------------------------------------
# PANEL 1 - TRAVEL DETAILS AND AI
# ------------------------------------------------------------

with left:

    with st.container(border=True):

        st.markdown(
            '<div class="card-anchor"></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="card-heading">✈ Travel Details</div>',
            unsafe_allow_html=True,
        )

        route_col, passenger_col = st.columns(
            [1.35, 1],
            gap="small",
        )

        with route_col:
            st.metric(
                "Route",
                f"{request['origin']} → {request['destination']}",
            )

        with passenger_col:
            st.metric(
                "Passengers",
                request["passengers"],
            )

        st.markdown(
            '<div class="card-divider"></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="card-heading">AI Flight Recommendation</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f"**Recommended flight: "
            f"{best_flight['flight_number']}**"
        )

        if st.button(
            "Generate AI Explanation",
            use_container_width=True,
            key="generate_ai_explanation",
        ):

            with st.spinner(
                "Consulting AWS Bedrock..."
            ):

                try:
                    st.session_state.ai_explanation = (
                        cached_explanation(
                            json.dumps(
                                request,
                                sort_keys=True,
                                default=str,
                            ),
                            json.dumps(
                                eligible_flights,
                                sort_keys=True,
                                default=str,
                            ),
                            json.dumps(
                                best_flight,
                                sort_keys=True,
                                default=str,
                            ),
                        )
                    )

                except Exception:
                    st.session_state.ai_explanation = None

                    st.error(
                        "AI explanation unavailable. "
                        "You can still complete a "
                        "simulated rebooking."
                    )

        st.info(
            "**AI provides rebooking advice only.** "
            "The passenger must approve the "
            "selected flight before any "
            "simulated booking."
        )


# ------------------------------------------------------------
# PANEL 2 - REPLACEMENT FLIGHTS
# ------------------------------------------------------------

with middle:

    with st.container(border=True):

        st.markdown(
            '<div class="card-anchor"></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="card-heading">Choose Your Itinerary</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="card-subheading">Replacement Flights</div>',
            unsafe_allow_html=True,
        )

        selected_number = st.radio(
            "Select your preferred flight",
            options=flight_numbers,
            index=(
                flight_numbers.index("DL4455")
                if "DL4455" in flight_numbers
                else 0
            ),
            format_func=lambda number: (
                f"{number} — "
                f"{flight_lookup[number].get('airline', 'Airline')}"
                f" | Arrives "
                f"{flight_lookup[number]['arrival'].replace('T', ' ')}"
                f" | "
                f"{flight_lookup[number]['available_seats']} seats"
            ),
            key="selected_replacement_flight",
        )


# ------------------------------------------------------------
# PANEL 3 - SELECTED FLIGHT
# ------------------------------------------------------------

selected_flight = flight_lookup[selected_number]

pricing = get_simulated_pricing(
    selected_flight,
    request["passengers"],
)

with right:

    with st.container(border=True):

        st.markdown(
            '<div class="card-anchor"></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="card-heading">Your Selection</div>',
            unsafe_allow_html=True,
        )

        st.write(
            "**Flight:**",
            selected_number,
        )

        st.write(
            "**Airline:**",
            selected_flight.get(
                "airline",
                "Unavailable",
            ),
        )

        st.write(
            "**Arrival:**",
            selected_flight["arrival"].replace(
                "T",
                " ",
            ),
        )

        st.write(
            "**Available seats:**",
            selected_flight["available_seats"],
        )

        st.markdown(
            '<div class="card-divider"></div>',
            unsafe_allow_html=True,
        )

        if pricing:

            st.metric(
                "Simulated additional group cost",
                f"${pricing['group_total']} "
                f"{pricing['currency']}",
            )

            st.caption(
                f"${pricing['per_passenger']} "
                "per passenger. Fictional "
                "demonstration pricing, "
                "not an airline quote."
            )

        else:
            st.info(
                "Additional pricing is unavailable."
            )

        st.info(
            "Demonstration only. "
            "No airline reservation or "
            "payment will be made."
        )


# ============================================================
# FULL-WIDTH EXPANDABLE AI ANALYSIS
# ============================================================

if st.session_state.get("ai_explanation"):

    st.write("")

    with st.expander(
        "View Detailed AI Flight Recommendation",
        expanded=False,
    ):

        st.markdown(
            st.session_state.ai_explanation
        )

        st.divider()

        st.info(
            "AI provides recommendations only. "
            "The passenger makes the final decision. "
            "No real airline reservation is created."
        )


# ============================================================
# BOOKING SESSION STATE
# ============================================================

for key in (
    "booking_result",
    "confirmation_result",
    "booked_flight_number",
):
    if key not in st.session_state:
        st.session_state[key] = None


# ============================================================
# PASSENGER APPROVAL
# ============================================================

st.write("")

with st.container(border=True):

    st.markdown(
        '<div class="card-anchor"></div>',
        unsafe_allow_html=True,
    )

    if st.session_state.booking_result is None:

        st.markdown(
            '<div class="approval-heading">Passenger Approval</div>',
            unsafe_allow_html=True,
        )

        approved = st.checkbox(
            "I approve the selected replacement "
            "flight and its displayed simulated "
            "additional cost.",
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
                "message": (
                    "Passenger approved "
                    "the selected flight."
                ),
                "next_action": (
                    "Submit rebooking request."
                ),
            }

            try:

                booking_result = create_booking(
                    selected_flight,
                    request,
                    approval=approval,
                )

                confirmation_result = (
                    generate_confirmation(
                        booking_result
                    )
                )

                st.session_state.booking_result = (
                    booking_result
                )

                st.session_state.confirmation_result = (
                    confirmation_result
                )

                st.session_state.booked_flight_number = (
                    selected_number
                )

                st.rerun()

            except (
                ValueError,
                OSError,
                json.JSONDecodeError,
            ) as error:

                st.error(
                    "Simulated booking could not "
                    f"be completed: {error}"
                )

    else:

        st.success(
            "Simulated rebooking completed!"
        )

        st.write(
            "**Booked flight:**",
            st.session_state.booked_flight_number,
        )

        st.write(
            "**Confirmation number:**",
            st.session_state.booking_result[
                "confirmation_number"
            ],
        )

        st.text(
            st.session_state.confirmation_result[
                "message"
            ]
        )

        if st.button(
            "Start New Simulation"
        ):

            for key in (
                "booking_result",
                "confirmation_result",
                "booked_flight_number",
                "ai_explanation",
            ):
                st.session_state[key] = None

            st.rerun()
