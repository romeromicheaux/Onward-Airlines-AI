
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from components.input import get_flight_request
from components.constraints import check_flight_eligibility
from components.decisions import rank_eligible_flights
from components.booking import create_booking, get_simulated_pricing
from components.confirmation import generate_confirmation
from components.ai_reasoning import explain_flight_decision


BASE = Path(__file__).resolve().parent

st.set_page_config(
    page_title="ONWARD AIRLINES | Flight Recovery",
    page_icon="✈",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -------------------------------------------------
# STYLING
# -------------------------------------------------

st.markdown("""
<style>
:root {
    color-scheme: light;
}

.stApp {
    background: linear-gradient(
        150deg,
        #f5faff 0%,
        #e8f3ff 65%,
        #c7e3ff 100%
    );
    color: #092b5b;
}

header[data-testid="stHeader"] {
    background: #051b43;
    border-bottom: 3px solid #e7b64b;
}

.block-container {
    max-width: 1540px;
    padding-top: .6rem;
    padding-bottom: 2rem;
}

/* NAVY SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #04183a 0%,
        #092e6b 70%,
        #397fc4 100%
    ) !important;

    border-right: 2px solid #91bce8;
}

/* CLOUD IMAGE AT BOTTOM OF SIDEBAR */

[data-testid="stSidebar"]::after {
    content: "";
    position: fixed;
    bottom: 0;
    left: 0;
    width: 285px;
    height: 235px;
    pointer-events: none;
    z-index: 0;

    background-image: url(
        "https://images.unsplash.com/photo-1534088568595-a066f410bcda?w=600"
    );

    background-size: cover;
    background-position: center bottom;
    opacity: .50;

    -webkit-mask-image: linear-gradient(
        to bottom,
        transparent 0%,
        rgba(0,0,0,.15) 18%,
        black 75%
    );

    mask-image: linear-gradient(
        to bottom,
        transparent 0%,
        rgba(0,0,0,.15) 18%,
        black 75%
    );
}

[data-testid="stSidebar"] > div {
    position: relative;
    z-index: 1;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #fff;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #d6e6fa;
}

.brand {
    font-size: 1.65rem;
    font-weight: 850;
    line-height: 1.04;
    color: #fff;
    letter-spacing: .04em;
}

.side-sub {
    font-size: .72rem;
    letter-spacing: .1em;
    color: #d5e6fa;
    margin: .35rem 0;
}

.rule {
    height: 1px;
    background: #9aafcd;
    margin: 1rem 0;
}

.nav {
    padding: .6rem .7rem;
    border-radius: 8px;
    color: #fff;
    font-weight: 650;
    font-size: .9rem;
}

.nav.active {
    background: linear-gradient(#ffe29b, #d5a033);
    color: #07244e;
}

.flightbox {
    background: rgba(6,44,100,.82);
    border: 1px solid #6596d0;
    border-radius: 12px;
    padding: 1rem;
    color: #fff;
}

.flightbox .route {
    font-size: 1.3rem;
    font-weight: 850;
    margin: .65rem 0;
}

.flightbox .detail {
    font-size: .85rem;
    margin: .4rem 0;
    color: #d9e8fa;
}

.chip {
    display: inline-block;
    background: #ca223b;
    border-radius: 6px;
    padding: .3rem .65rem;
    font-weight: 750;
    font-size: .75rem;
}

.topbar {
    background: linear-gradient(90deg, #061e4c, #0b3675);
    border-bottom: 3px solid #e6b64d;
    color: #fff;
    border-radius: 8px 8px 0 0;
    padding: 12px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.topbar .logo {
    font-size: 1.55rem;
    font-weight: 850;
    font-style: italic;
    color: #fff;
}

.topbar .portal {
    font-size: .9rem;
    color: #e1ecff;
}

[data-testid="stImage"] img {
    border-radius: 0 0 12px 12px;
}

.hero {
    font-size: 2rem;
    font-weight: 850;
    color: #092b5b;
    margin: .8rem 0 .15rem;
}

.sub {
    color: #46658a;
    font-size: .94rem;
    margin-bottom: 1rem;
}

/* CUSTOM INFORMATION BOXES */

.delay-box {
    background: #fff0f3;
    color: #a91932 !important;
    border: 1px solid #ed9aab;
    border-left: 4px solid #d52243;
    border-radius: 10px;
    padding: .9rem 1rem;
    font-weight: 750;
    margin: .5rem 0;
}

.demo-box {
    background: #e3f0ff;
    color: #083d82 !important;
    border: 1px solid #93bff0;
    border-radius: 10px;
    padding: .9rem 1rem;
    font-weight: 750;
    margin: .55rem 0 1.1rem;
}

.advice-box {
    background: #e3f0ff;
    color: #092f67 !important;
    border: 1px solid #93bff0;
    border-radius: 10px;
    padding: 1rem;
    font-weight: 600;
    font-size: 1rem;
    line-height: 1.55;
    margin-top: .75rem;
}

.notice-box {
    background: #e3f0ff;
    color: #092f67 !important;
    border: 1px solid #93bff0;
    border-radius: 10px;
    padding: 1rem;
    font-weight: 600;
    line-height: 1.5;
    margin-top: .75rem;
}

/* WHITE CONTENT PANELS */

[data-testid="stVerticalBlockBorderWrapper"]:has(.anchor) {
    background: #fff;
    border: 1px solid #bfd2e9;
    border-radius: 14px;
    padding: 1rem;
    box-shadow: 0 5px 16px rgba(10,50,105,.12);
}

.anchor {
    display: none;
}

.heading {
    font-size: 1.16rem;
    font-weight: 850;
    color: #082c61;
    margin-bottom: .65rem;
}

[data-testid="stMetric"] {
    background: #eef6ff;
    border: 1px solid #d1e2f5;
    border-radius: 9px;
    padding: .7rem;
}

[data-testid="stMetricLabel"] p {
    color: #476588 !important;
}

[data-testid="stMetricValue"] {
    color: #082c61;
    font-size: 1.22rem;
}

[data-testid="stRadio"] label,
[data-testid="stRadio"] p {
    color: #092b5b !important;
}

[data-testid="stRadio"] [role="radiogroup"] > label {
    background: #f5f9ff;
    border: 1px solid #dbe7f5;
    border-radius: 9px;
    padding: .65rem;
    margin: .25rem 0;
}

[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) {
    background: #e1efff;
    border-color: #3382dc;
}

/* BUTTONS */

div.stButton > button {
    background: linear-gradient(#1684e8, #0746b3);
    color: #fff !important;
    border: 1px solid #0750b9;
    border-radius: 9px;
    font-weight: 750;
    min-height: 2.7rem;
}

div.stButton > button p {
    color: #fff !important;
}

div.stButton > button:disabled {
    opacity: .5;
}

/* STREAMLIT ALERT FALLBACK */

[data-testid="stAlert"] {
    background-color: #e3f0ff !important;
    border: 1px solid #93bff0 !important;
}

[data-testid="stAlert"] p {
    color: #092f67 !important;
}

[data-testid="stExpander"] {
    background: #fff;
    border: 1px solid #c5d9ef;
    border-radius: 11px;
}

[data-testid="stExpander"] summary {
    background: #e8f2ff;
}

[data-testid="stExpander"] summary p {
    color: #092d63 !important;
    font-weight: 750;
}

[data-testid="stExpander"] [data-testid="stMarkdownContainer"] * {
    color: #092b5b !important;
}

[data-testid="stCheckbox"] p {
    color: #092b5b !important;
}

@media(max-width:800px) {
    .topbar .portal {
        display: none;
    }

    .hero {
        font-size: 1.55rem;
    }
}
</style>
""", unsafe_allow_html=True)


# -------------------------------------------------
# FLIGHT DATA
# -------------------------------------------------

request = get_flight_request()

with (BASE / "flights.json").open(
    "r",
    encoding="utf-8",
) as fh:
    flights = json.load(fh)

eligible = rank_eligible_flights([
    flight
    for flight in flights
    if check_flight_eligibility(flight, request)
])


# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

with st.sidebar:
    st.markdown(
        """
        <div class="brand">ONWARD<br>AIRLINES</div>
        <div class="side-sub">FLIGHT RECOVERY</div>
        <div class="rule"></div>
        <div class="nav active">✈ &nbsp; Flight Rebooking</div>
        <div class="nav">Passenger Self-Service</div>
        <div class="rule"></div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="flightbox">
            <strong>FLIGHT INFORMATION</strong>
            <div class="route">
                ✈ {request['origin']} → {request['destination']}
            </div>
            <div class="detail">
                Flight: {request['flight_number']}
            </div>
            <div class="chip">DELAYED</div>
            <div class="detail">Delay: 180 minutes</div>
            <div class="detail">
                Passengers: {request['passengers']}
            </div>
        </div>
        <div class="rule"></div>
        <div class="nav">◷ &nbsp; Flight Status</div>
        <div class="nav">▣ &nbsp; My Bookings</div>
        <div class="nav">☎ &nbsp; Help &amp; Support</div>
        <div class="rule"></div>
        """,
        unsafe_allow_html=True,
    )

    # LIVE DALLAS CLOCK

    components.html(
        """
        <!doctype html>
        <html>
        <head>
        <style>
            body {
                margin: 0;
                font-family: Arial, sans-serif;
                color: white;
            }

            .card {
                background: linear-gradient(
                    140deg,
                    #174a91,
                    #062655
                );
                border: 1px solid #6293ce;
                border-radius: 12px;
                text-align: center;
                padding: 14px 8px;
            }

            .label {
                font-size: 11px;
                font-weight: bold;
                color: #d7e8fb;
            }

            .time {
                font-size: 25px;
                font-weight: 800;
                margin: 8px 0;
                font-variant-numeric: tabular-nums;
            }

            .date {
                font-size: 13px;
                color: #e7f0ff;
            }

            .zone {
                font-size: 11px;
                color: #bdd5f3;
                margin-top: 5px;
            }
        </style>
        </head>
        <body>
            <div class="card">
                <div class="label">CURRENT TIME · DALLAS</div>
                <div class="time" id="t">--:--:--</div>
                <div class="date" id="d"></div>
                <div class="zone">CENTRAL TIME</div>
            </div>

            <script>
            function tick() {
                let n = new Date();

                document.getElementById('t').textContent =
                    new Intl.DateTimeFormat('en-US', {
                        timeZone: 'America/Chicago',
                        hour: 'numeric',
                        minute: '2-digit',
                        second: '2-digit',
                        hour12: true
                    }).format(n);

                document.getElementById('d').textContent =
                    new Intl.DateTimeFormat('en-US', {
                        timeZone: 'America/Chicago',
                        weekday: 'short',
                        month: 'short',
                        day: 'numeric',
                        year: 'numeric'
                    }).format(n);
            }

            tick();
            setInterval(tick, 1000);
            </script>
        </body>
        </html>
        """,
        height=150,
    )

    st.caption("SIMULATION ENVIRONMENT")
    st.caption("No real reservations or payments")


# -------------------------------------------------
# MAIN HEADER
# -------------------------------------------------

st.markdown(
    """
    <div class="topbar">
        <span class="logo">✈ ONWARD AIRLINES</span>
        <span class="portal">Flight Rebooking Portal</span>
    </div>
    """,
    unsafe_allow_html=True,
)

banner = BASE / "onward_airlines_banner.png"

if banner.exists():
    st.image(str(banner), use_container_width=True)
else:
    st.warning(
        "Place onward_airlines_banner.png beside "
        "onward_new.py to display the aircraft image."
    )

st.markdown(
    """
    <div class="hero">✈ Flight Rebooking Assistant</div>
    <div class="sub">
        AI-assisted passenger recovery
        &nbsp;•&nbsp; Powered by AWS Bedrock
        &nbsp;•&nbsp; Demonstration environment
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="delay-box">
        ⚠ &nbsp; Flight {request['flight_number']}
        has been delayed by 180 minutes.
    </div>
    <div class="demo-box">
        ℹ &nbsp; Demonstration Only:
        No airline reservation or payment will be made.
    </div>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------
# ELIGIBLE FLIGHTS
# -------------------------------------------------

if not eligible:
    st.error("No eligible replacement flights are available.")
    st.stop()

best = eligible[0]

lookup = {
    flight["flight_number"]: flight
    for flight in eligible
}

numbers = list(lookup)


# -------------------------------------------------
# AWS BEDROCK EXPLANATION
# -------------------------------------------------

@st.cache_data(ttl=3600, show_spinner=False)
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


# -------------------------------------------------
# THREE MAIN PANELS
# -------------------------------------------------

left, middle, right = st.columns(
    [1.1, 1.25, 1.1],
    gap="medium",
)


# TRAVEL DETAILS AND AI

with left:
    with st.container(border=True):
        st.markdown(
            """
            <div class="anchor"></div>
            <div class="heading">✈ &nbsp; Travel Details</div>
            """,
            unsafe_allow_html=True,
        )

        a, b = st.columns([1.4, 1], gap="small")

        a.metric(
            "Route",
            f"{request['origin']} → {request['destination']}",
        )

        b.metric(
            "Passengers",
            request["passengers"],
        )

        st.divider()

        st.markdown(
            '<div class="heading">AI Flight Recommendation</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f"**Recommended flight: {best['flight_number']}**"
        )

        if st.button(
            "Generate AI Explanation",
            use_container_width=True,
        ):
            with st.spinner("Consulting AWS Bedrock..."):
                try:
                    st.session_state.ai_explanation = (
                        cached_explanation(
                            json.dumps(
                                request,
                                sort_keys=True,
                                default=str,
                            ),
                            json.dumps(
                                eligible,
                                sort_keys=True,
                                default=str,
                            ),
                            json.dumps(
                                best,
                                sort_keys=True,
                                default=str,
                            ),
                        )
                    )

                except Exception:
                    st.session_state.ai_explanation = None

                    st.error(
                        "AI explanation unavailable. "
                        "Simulated booking remains available."
                    )

        st.markdown(
            """
            <div class="advice-box">
                ℹ &nbsp; AI provides rebooking advice only.
                The passenger must approve the selected flight.
            </div>
            """,
            unsafe_allow_html=True,
        )


# REPLACEMENT FLIGHTS

with middle:
    with st.container(border=True):
        st.markdown(
            """
            <div class="anchor"></div>
            <div class="heading">
                ▦ &nbsp; Choose Your Itinerary
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("**Replacement Flights**")

        selected = st.radio(
            "Select your preferred flight",
            options=numbers,
            index=(
                numbers.index("DL4455")
                if "DL4455" in numbers
                else 0
            ),
            format_func=lambda number: (
                f"{number} — "
                f"{lookup[number].get('airline', 'Airline')}"
                f" | Arrives "
                f"{lookup[number]['arrival'].replace('T', ' ')}"
                f" | {lookup[number]['available_seats']} seats"
            ),
            key="selected_replacement_flight",
        )

flight = lookup[selected]

pricing = get_simulated_pricing(
    flight,
    request["passengers"],
)


# SELECTED FLIGHT

with right:
    with st.container(border=True):
        st.markdown(
            """
            <div class="anchor"></div>
            <div class="heading">
                ☑ &nbsp; Your Selection
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.write("**Flight:**", selected)

        st.write(
            "**Airline:**",
            flight.get("airline", "Unavailable"),
        )

        st.write(
            "**Arrival:**",
            flight["arrival"].replace("T", " "),
        )

        st.write(
            "**Available seats:**",
            flight["available_seats"],
        )

        st.divider()

        if pricing:
            st.metric(
                "Simulated additional group cost",
                f"${pricing['group_total']} "
                f"{pricing['currency']}",
            )

            st.caption(
                f"${pricing['per_passenger']} per passenger. "
                "Fictional demonstration pricing, "
                "not an airline quote."
            )
        else:
            st.markdown(
                """
                <div class="notice-box">
                    Additional pricing is unavailable.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            """
            <div class="notice-box">
                ℹ &nbsp; Demonstration only.
                No airline reservation or payment will be made.
            </div>
            """,
            unsafe_allow_html=True,
        )


# -------------------------------------------------
# DETAILED AI EXPLANATION
# -------------------------------------------------

if st.session_state.get("ai_explanation"):
    with st.expander(
        "View Detailed AI Flight Recommendation",
        expanded=False,
    ):
        st.markdown(
            st.session_state.ai_explanation
        )

        st.markdown(
            """
            <div class="advice-box">
                AI provides advice only.
                Passenger approval is required
                for simulated rebooking.
            </div>
            """,
            unsafe_allow_html=True,
        )


# -------------------------------------------------
# BOOKING SESSION STATE
# -------------------------------------------------

for key in (
    "booking_result",
    "confirmation_result",
    "booked_flight_number",
):
    if key not in st.session_state:
        st.session_state[key] = None


# -------------------------------------------------
# PASSENGER APPROVAL
# -------------------------------------------------

st.write("")

with st.container(border=True):
    st.markdown(
        '<div class="anchor"></div>',
        unsafe_allow_html=True,
    )

    if st.session_state.booking_result is None:
        st.markdown(
            '<div class="heading">Passenger Approval</div>',
            unsafe_allow_html=True,
        )

        approved = st.checkbox(
            "I approve the selected replacement flight "
            "and its displayed simulated additional cost.",
            key=f"approval_{selected}",
        )

        if st.button(
            "Confirm Simulated Rebooking",
            type="primary",
            disabled=not approved,
        ):
            approval = {
                "status": "APPROVED",
                "flight_number": selected,
                "message": (
                    "Passenger approved the selected flight."
                ),
                "next_action": "Submit rebooking request.",
            }

            try:
                result = create_booking(
                    flight,
                    request,
                    approval=approval,
                )

                confirmation = generate_confirmation(
                    result
                )

                st.session_state.booking_result = result
                st.session_state.confirmation_result = (
                    confirmation
                )
                st.session_state.booked_flight_number = (
                    selected
                )

                st.rerun()

            except (
                ValueError,
                OSError,
                json.JSONDecodeError,
            ) as exc:
                st.error(
                    "Simulated booking could not "
                    f"be completed: {exc}"
                )

    else:
        st.success("Simulated rebooking completed!")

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

        if st.button("Start New Simulation"):
            for key in (
                "booking_result",
                "confirmation_result",
                "booked_flight_number",
                "ai_explanation",
            ):
                st.session_state[key] = None

            st.rerun()

