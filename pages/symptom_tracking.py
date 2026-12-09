import streamlit as st
from datetime import date

from style import apply_theme
from database import save_symptoms, get_symptom_records, delete_symptom_record

st.set_page_config(
    page_title="Symptom Tracking",
    page_icon="💗",
    layout="wide"
)

apply_theme()

st.title("💗 Symptom Tracking")
st.write("Record how you feel and keep track of your daily symptoms.")
st.divider()

st.subheader("How are you feeling today?")

record_date = st.date_input(
    "Select Date",
    value=date.today(),
    max_value=date.today()
)

symptoms = st.multiselect(
    "Select the symptoms you are experiencing",
    [
        "Abdominal Pain", "Cramps", "Bloating", "Headache",
        "Fatigue", "Acne", "Mood Swings", "Breast Tenderness",
        "Irregular Bleeding", "None"
    ]
)

severity = st.select_slider(
    "How severe are your symptoms?",
    options=["Mild", "Moderate", "Severe"],
    value="Mild"
)

mood = st.selectbox(
    "Current Mood",
    ["Happy", "Normal", "Sad", "Anxious", "Irritated", "Tired"]
)

notes = st.text_area(
    "Additional Notes",
    placeholder="Describe anything else you are experiencing..."
)

if st.button("Save Symptom Record", use_container_width=True):
    if not symptoms:
        st.warning("Please select at least one symptom.")
    elif "None" in symptoms and len(symptoms) > 1:
        st.warning("Select None separately from other symptoms.")
    else:
        save_symptoms(
            str(record_date),
            symptoms,
            severity,
            mood,
            notes
        )
        st.success("Your symptom record has been saved successfully! 💗")
        st.rerun()

st.divider()
st.subheader("📖 Your Symptom History")

records = get_symptom_records()

if records:
    for record in records:
        with st.expander(
            f"{record['record_date']} — {record['symptom']} ({record['severity']})"
        ):
            st.write("**Symptom:**", record["symptom"])
            st.write("**Severity:**", record["severity"])
            st.write("**Mood:**", record["mood"] or "Not recorded")
            st.write("**Notes:**", record["notes"] or "No additional notes")
            if st.button("Delete This Record", key=f"delete_symptom_{record['id']}"):
                delete_symptom_record(record["id"])
                st.success("Symptom record deleted successfully.")
                st.rerun()
else:
    st.info("No symptom records available yet. Save your first record!")

st.divider()
st.subheader("Why Track Your Symptoms?")
st.info(
    "Regular symptom tracking helps you notice patterns "
    "and share useful information during a doctor visit."
)
