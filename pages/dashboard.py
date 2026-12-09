
import streamlit as st
from datetime import date
from style import apply_theme
from database import get_cycle_records, get_routine_records, get_symptom_records

st.set_page_config(
    page_title="OvaCare - Dashboard",
    page_icon="🌸",
    layout="wide"
)

apply_theme()


# Welcome Heading
st.title("Welcome to OvaCare 🌸")

st.markdown(
    """
    <p style="font-size:17px;">
        Your personal companion for better health and wellness.
    </p>
    """,
    unsafe_allow_html=True
)

st.write("")


# Welcome Banner
st.markdown(
    "<h2 style='color:#F04491;'>💗 Your Health, Your Journey</h2>",
    unsafe_allow_html=True
)

st.write(
    "Small steps towards understanding your body better."
)


# Daily Overview - values are read from the SQLite database.
st.subheader("Daily Overview")

cycle_records = get_cycle_records()
routine_records = get_routine_records()
symptom_records = get_symptom_records()

if cycle_records:
    latest_cycle = cycle_records[0]
    last_start = date.fromisoformat(latest_cycle["period_start"])
    elapsed_days = max(0, (date.today() - last_start).days)
    cycle_day = (elapsed_days % latest_cycle["cycle_length"]) + 1
    cycle_day_text = f"Day {cycle_day}"
    period_duration_text = f"{latest_cycle['period_length']} Days"
else:
    cycle_day_text = "Not recorded"
    period_duration_text = "Not recorded"

today_record = next(
    (record for record in routine_records if record["record_date"] == date.today().isoformat()),
    None
)

if today_record:
    wellness_text = today_record["energy_level"] or "Recorded"
    wellness_detail = f"Today's routine saved · {today_record['sleep_hours'] or 0}h sleep"
else:
    wellness_text = "Not recorded"
    wellness_detail = "Add your daily routine for today"

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        f"""<div class='ova-card'>
        <p class='card-label'>Cycle Day</p>
        <h2 class='card-value'>{cycle_day_text}</h2>
        <p class='card-description'>Based on your latest saved cycle</p>
        </div>""",
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        f"""<div class='ova-card'>
        <p class='card-label'>Period Duration</p>
        <h2 class='card-value'>{period_duration_text}</h2>
        <p class='card-description'>Latest saved period duration</p>
        </div>""",
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        f"""<div class='ova-card'>
        <p class='card-label'>Daily Wellness</p>
        <h2 class='card-value'>{wellness_text}</h2>
        <p class='card-description'>{wellness_detail}</p>
        </div>""",
        unsafe_allow_html=True
    )

st.caption(
    f"Saved records: {len(cycle_records)} cycle entries · "
    f"{len(symptom_records)} symptom entries · "
    f"{len(routine_records)} routine entries"
)


st.write("")


# Quick Actions
st.subheader("Quick Actions")

col1, col2 = st.columns(2)

with col1:

    if st.button("🌸 Track Your Cycle", use_container_width=True):
        st.switch_page("pages/cycle_tracking.py")

    if st.button("💗 Record Symptoms", use_container_width=True):
        st.switch_page("pages/symptom_tracking.py")


with col2:

    if st.button("🌙 Update Sleep & Routine", use_container_width=True):
        st.switch_page("pages/sleep_routine.py")

    if st.button("💬 Chat with OvaCare", use_container_width=True):
        st.switch_page("pages/assistant.py")


st.write("")


# Gentle Reminder
is_dark = st.session_state.get("theme_mode", "Dark") == "Dark"

if is_dark:
    reminder_bg = "#302438"
    reminder_border = "#6B5275"
    reminder_text = "#FFFFFF"
else:
    reminder_bg = "#FFF0F7"
    reminder_border = "#F0DCE9"
    reminder_text = "#302039"


st.subheader("A Gentle Reminder")

st.markdown(
    f"""
    <div style="
        background-color: {reminder_bg};
        border: 1px solid {reminder_border};
        border-radius: 12px;
        padding: 18px 20px;
        color: {reminder_text} !important;
        font-size: 15px;
        font-weight: 500;
        line-height: 1.7;
    ">
        Your body deserves attention and care.
        Remember to record your daily health information. 💗
    </div>
    """,
    unsafe_allow_html=True
)
