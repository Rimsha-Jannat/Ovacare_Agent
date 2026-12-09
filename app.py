import streamlit as st
from style import apply_theme
from database import init_db


st.set_page_config(
    page_title="OvaCare",
    page_icon="🌸",
    layout="wide"
)

apply_theme()
init_db()

is_dark = st.session_state.get("theme_mode", "Dark") == "Dark"

if is_dark:
    description_color = "#D8C9DE"
else:
    description_color = "#78677F"


# Main Heading
st.title("🌸 OvaCare")

st.subheader("Your Personal Women's Health Companion")

st.write(
    "Welcome to OvaCare! Manage your cycle, "
    "symptoms, sleep and daily routine in one place."
)


# Sidebar Instruction
st.markdown(
    f"""
    <p style="
        color:{description_color};
        font-size:16px;
        margin-top:15px;
    ">
        Select a section from the sidebar to get started.
    </p>
    """,
    unsafe_allow_html=True
)


st.markdown("---")


# Health Journey
st.subheader("Your Health Journey Starts Here")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Cycle Tracking", "Ready")

with col2:
    st.metric("Daily Routine", "Ready")

with col3:
    st.metric("AI Assistant", "Ready")
