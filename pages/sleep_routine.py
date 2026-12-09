import streamlit as st
from datetime import date, time, datetime, timedelta

from style import apply_theme
from database import save_routine, get_routine_records

st.set_page_config(
    page_title="Sleep & Daily Routine",
    page_icon="🌙",
    layout="wide"
)

apply_theme()

st.title("🌙 Sleep & Daily Routine")
st.write("Keep track of your sleep patterns and daily habits.")
st.divider()

st.subheader("Sleep Information")
record_date = st.date_input(
    "Record Date",
    value=date.today(),
    max_value=date.today(),
    key="routine_record_date"
)

col1, col2 = st.columns(2)
with col1:
    sleep_time = st.time_input("What time did you sleep?", value=time(23, 0), key="routine_sleep_time")
with col2:
    wake_time = st.time_input("What time did you wake up?", value=time(7, 0), key="routine_wake_time")

sleep_start = datetime.combine(record_date, sleep_time)
sleep_end = datetime.combine(record_date, wake_time)
if sleep_end <= sleep_start:
    sleep_end += timedelta(days=1)
sleep_hours = round((sleep_end - sleep_start).total_seconds() / 3600, 2)

st.metric("Total Sleep Duration", f"{sleep_hours} hours")
st.divider()

st.subheader("Daily Wellness")
water = st.number_input(
    "Glasses of water consumed", min_value=0, max_value=30, value=6,
    key="routine_water"
)
activity = st.selectbox(
    "Physical Activity",
    ["No Activity", "Light Walking", "Moderate Exercise", "Intense Exercise"],
    key="routine_activity"
)
energy = st.selectbox("Today's Energy Level", ["Low", "Moderate", "High"], key="routine_energy")
notes = st.text_area(
    "Additional Notes",
    placeholder="Write about your daily routine...",
    key="routine_notes"
)

if st.button("Save Sleep & Routine", type="primary", use_container_width=True):
    try:
        save_routine(
            str(record_date), str(sleep_time), str(wake_time), sleep_hours,
            int(water), activity, energy, notes.strip()
        )
        st.session_state["routine_saved_message"] = str(record_date)
        st.rerun()
    except Exception as error:
        st.error(f"Could not save your routine. Please try again. Details: {error}")

saved_message = st.session_state.get("routine_saved_message")
if saved_message == str(record_date):
    st.success(f"Your sleep and wellness record for {record_date.strftime('%d %b %Y')} has been saved successfully!")

st.divider()
st.subheader("📊 Your Weekly Sleep Progress")
records = get_routine_records()
today = date.today()
week_start = today - timedelta(days=6)
weekly_records = {}
for record in records:
    record_day = date.fromisoformat(record["record_date"])
    if week_start <= record_day <= today and record_day not in weekly_records:
        weekly_records[record_day] = record

if weekly_records:
    recorded_hours = [float(record["sleep_hours"] or 0) for record in weekly_records.values()]
    average_sleep = round(sum(recorded_hours) / len(recorded_hours), 1)
    st.metric("Average Sleep (recorded days)", f"{average_sleep} hours")
    st.caption(f"You have {len(weekly_records)} saved daily record(s) in the last 7 days.")
    chart_data = [
        {"Date": day.strftime("%d %b"), "Sleep Hours": float(record["sleep_hours"] or 0)}
        for day, record in sorted(weekly_records.items())
    ]
    st.bar_chart(chart_data, x="Date", y="Sleep Hours")
else:
    st.info("No sleep records available for the last 7 days. Save your first record!")

st.divider()
st.subheader("Your Saved Daily Wellness Records")
if records:
    for record in records[:10]:
        with st.expander(f"{record['record_date']} · {record['energy_level'] or 'Energy not recorded'}"):
            st.write(f"**Sleep:** {record['sleep_time'] or '—'} to {record['wake_time'] or '—'}")
            st.write(f"**Sleep duration:** {record['sleep_hours'] or 0} hours")
            st.write(f"**Water:** {record['water_glasses'] if record['water_glasses'] is not None else '—'} glasses")
            st.write(f"**Activity:** {record['activity'] or '—'}")
            st.write(f"**Energy:** {record['energy_level'] or '—'}")
            st.write(f"**Notes:** {record['notes'] or 'No additional notes'}")
else:
    st.info("No daily wellness records saved yet. Complete the form above and press Save Sleep & Routine.")

st.divider()
st.subheader("Daily Wellness Reminder")
st.markdown(
    """<div style="background-color:#FCE7F3 !important;padding:18px 20px;border-radius:12px;border-left:5px solid #D92F83;">
    <p style="color:#000000 !important;-webkit-text-fill-color:#000000 !important;font-size:15px;font-weight:600;line-height:1.6;margin:0;">
    Try to maintain a consistent sleep schedule and include healthy habits in your daily routine.
    </p></div>""",
    unsafe_allow_html=True
)
