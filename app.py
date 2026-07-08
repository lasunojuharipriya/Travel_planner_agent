"""
Travel Planner Agent — Streamlit UI
Problem Statement No. 5 | Powered by IBM Granite (watsonx.ai) on IBM Cloud Lite
"""
import streamlit as st
from config import config
from src.preference_parser import parse_preferences
from src.itinerary_planner import build_itinerary
from src.booking_manager import replan_day_for_disruption, create_booking, list_bookings

st.set_page_config(page_title="Travel Planner Agent", page_icon="🧳", layout="wide")

st.markdown(
    """
    <style>
    .day-card {
        background-color: #f4f6fb;
        border-left: 5px solid #1c64f2;
        border-radius: 8px;
        padding: 16px 20px;
        margin-bottom: 14px;
    }
    .badge {
        display: inline-block;
        background-color: #2f9e44;
        color: white;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        margin-right: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧳 Travel Planner Agent")
st.caption("Powered by **IBM Granite** via **watsonx.ai** · IBM Cloud Lite services")

if config.DEMO_MODE:
    st.info(
        "Running in **demo mode** (no watsonx.ai credentials found). "
        "Add `WATSONX_API_KEY` / `WATSONX_PROJECT_ID` in `.env` to use live IBM Granite calls.",
        icon="ℹ️",
    )

if "itinerary" not in st.session_state:
    st.session_state.itinerary = None

with st.sidebar:
    st.header("Plan your trip")
    user_message = st.text_area(
        "Describe your trip in your own words",
        placeholder="e.g. 4-day relaxed beach trip to Goa for 2 people, budget ₹25,000, "
                     "love seafood and nightlife",
        height=120,
    )
    plan_clicked = st.button("✨ Generate Itinerary", use_container_width=True)

if plan_clicked and user_message.strip():
    with st.spinner("Understanding your preferences with Granite..."):
        prefs = parse_preferences(user_message)
    with st.spinner("Building your itinerary..."):
        itinerary = build_itinerary(prefs)
    st.session_state.itinerary = itinerary
    st.session_state.prefs = prefs

if st.session_state.itinerary:
    itinerary = st.session_state.itinerary
    prefs = st.session_state.prefs

    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader(f"📍 {itinerary.get('destination', prefs.get('destination'))}")
        badges = " ".join(f'<span class="badge">{tag}</span>' for tag in prefs.get("interests", []))
        st.markdown(badges, unsafe_allow_html=True)
    with col2:
        st.metric("Budget status", itinerary.get("budget_status", "n/a").replace("_", " ").title())

    if itinerary.get("alerts"):
        for alert in itinerary["alerts"]:
            st.warning(alert, icon="⚠️")

    for day in itinerary.get("days", []):
        with st.container():
            st.markdown(
                f"""<div class="day-card">
                <b>Day {day['day']}: {day.get('theme', '')}</b><br>
                🗓 <b>Activities:</b> {', '.join(day.get('activities', []))}<br>
                🍽 <b>Meals:</b> {', '.join(day.get('meals', []))}<br>
                🚕 <b>Transport:</b> {day.get('transport', '-')}<br>
                💰 <b>Estimated cost:</b> ₹{day.get('est_cost_inr', 0):,}
                </div>""",
                unsafe_allow_html=True,
            )

    st.divider()
    st.subheader("🌦 Simulate a disruption")
    dcol1, dcol2, dcol3 = st.columns([1, 2, 1])
    with dcol1:
        day_num = st.number_input("Day #", min_value=1, max_value=len(itinerary.get("days", [1])) or 1, value=1)
    with dcol2:
        reason = st.text_input("Disruption reason", value="Heavy rain forecast, beach activities unsafe")
    with dcol3:
        st.write("")
        st.write("")
        if st.button("🔁 Re-plan this day"):
            with st.spinner("Asking Granite to re-plan around the disruption..."):
                st.session_state.itinerary = replan_day_for_disruption(itinerary, day_num, reason)
            st.rerun()

    st.divider()
    st.subheader("🧾 Bookings")
    if st.button("Create demo booking for this trip"):
        booking = create_booking("stay", {
            "destination": itinerary.get("destination"),
            "nights": len(itinerary.get("days", [])),
        })
        st.success(f"Booking {booking['id']} confirmed for {booking['destination']}.")

    if list_bookings():
        st.table(list_bookings())
else:
    st.write("👈 Enter your trip details in the sidebar to get started.")
