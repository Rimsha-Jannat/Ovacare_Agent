import streamlit as st
from datetime import date, timedelta

from style import apply_theme
from database import (
    save_cycle,
    get_cycle_records,
    update_cycle_end,
    delete_cycle_record
)

st.set_page_config(
    page_title="Cycle Tracking",
    page_icon="🌸",
    layout="wide"
)

apply_theme()

secondary_color = "#78677F"

st.title("🌸 Cycle Tracking")

st.markdown(
    f'<p style="color:{secondary_color};font-size:16px;">'
    'Record and manage your menstrual cycle information.'
    '</p>',
    unsafe_allow_html=True
)

st.divider()

# RECORD PERIOD

st.subheader("Record Your Period")

period_start = st.date_input(
    "Period start date",
    value=None,
    max_value=date.today(),
    key="period_start"
)

period_ongoing = st.checkbox(
    "My period is still ongoing",
    value=False,
    key="period_ongoing"
)

if period_ongoing:
    st.info(
        "Your period is currently ongoing. "
        "You can add the end date later."
    )
    period_end = None
else:
    period_end = st.date_input(
        "Period end date",
        value=None,
        max_value=date.today(),
        key="period_end"
    )

cycle_length = st.number_input(
    "Average cycle length (days)",
    min_value=1,
    max_value=60,
    value=28
)

period_length = st.number_input(
    "Usual period duration (days)",
    min_value=1,
    max_value=15,
    value=5
)

if st.button("Save Cycle Information", type="primary"):

    if period_start is None:
        st.error("Please enter your period start date.")

    elif not period_ongoing and period_end is None:
        st.error(
            "Please enter your period end date "
            "or select 'My period is still ongoing'."
        )

    elif period_end is not None and period_end < period_start:
        st.error("Period end date cannot be before start date.")

    else:
        actual_duration = None

        if period_end is not None:
            actual_duration = (period_end - period_start).days + 1

        if (
            actual_duration is not None
            and actual_duration != int(period_length)
        ):
            st.error(
                f"Selected dates represent {actual_duration} days. "
                "Please check your usual period duration."
            )

        else:
            try:
                end_date_value = (
                    str(period_end) if period_end is not None else None
                )

                save_cycle(
                    str(period_start),
                    end_date_value,
                    int(cycle_length),
                    int(period_length)
                )

                st.success(
                    "Your period information has been saved successfully! 💗"
                )

                st.rerun()

            except Exception as error:
                st.error(f"Could not save cycle information: {error}")


# CYCLE INFORMATION

st.divider()
st.subheader("Cycle Information")

records = get_cycle_records()

if records:

    latest_record = records[0]

    last_start = date.fromisoformat(
        latest_record["period_start"]
    )

    last_end_value = latest_record["period_end"]

    last_end = (
        date.fromisoformat(last_end_value)
        if last_end_value
        else None
    )

    expected_date = last_start + timedelta(
        days=int(latest_record["cycle_length"])
    )

    today = date.today()

    days_from_start = (today - last_start).days
    cycle_day = max(1, days_from_start + 1)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Average Cycle Length",
            f"{latest_record['cycle_length']} days"
        )

    with col2:
        st.metric(
            "Usual Period Duration",
            f"{latest_record['period_length']} days"
        )

    with col3:
        st.metric(
            "Next Expected Period",
            expected_date.strftime("%d %b %Y")
        )

    end_text = (
        last_end.strftime("%d %b %Y")
        if last_end
        else "Currently ongoing"
    )

    st.markdown(
        f'<p style="color:{secondary_color};">'
        f'Last Period: {last_start.strftime("%d %b %Y")} – {end_text}'
        f'</p>',
        unsafe_allow_html=True
    )

    if last_end is None:
        st.info(
            "Your period is currently ongoing. "
            "Add its end date when your period finishes."
        )

    elif today > expected_date:
        days_late = (today - expected_date).days

        st.warning(
            f"Your period may be late by {days_late} days. "
            f"Your expected date was {expected_date.strftime('%d %b %Y')}. "
            "No newer period start has been recorded."
        )

    elif today == expected_date:
        st.info(
            "Your period is expected today based on your average cycle length."
        )

    else:
        days_until = (expected_date - today).days

        st.success(
            f"Your next period is expected in approximately {days_until} days."
        )

    st.caption(
        f"Current estimated cycle day: Day {cycle_day}. "
        "These dates are estimates based on your recorded average cycle length. "
        "Cycle timing can vary. A late estimate is not a diagnosis."
    )

else:
    st.info(
        "Your cycle information will appear here "
        "after you save your first period record."
    )


# CYCLE HISTORY

st.divider()
st.subheader("📅 Your Cycle History")

if records:

    for record in records:

        start = date.fromisoformat(record["period_start"])

        end = (
            date.fromisoformat(record["period_end"])
            if record["period_end"]
            else None
        )

        end_label = (
            end.strftime("%d %b %Y")
            if end
            else "Ongoing"
        )

        with st.expander(
            f"{start.strftime('%d %b %Y')} – {end_label}"
        ):

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Period Start:**", start)
                st.write(
                    "**Cycle Length:**",
                    record["cycle_length"],
                    "days"
                )

            with col2:
                st.write(
                    "**Period End:**",
                    end_label
                )
                st.write(
                    "**Usual Period Duration:**",
                    record["period_length"],
                    "days"
                )

            # UPDATE END DATE FOR ONGOING PERIOD

            if end is None:

                st.info(
                    "This period is marked as ongoing. "
                    "Enter its end date when it finishes."
                )

                new_end_date = st.date_input(
                    "Select period end date",
                    value=None,
                    min_value=start,
                    max_value=date.today(),
                    key=f"end_date_{record['id']}"
                )

                if st.button(
                    "Update Period End Date",
                    key=f"update_end_{record['id']}"
                ):

                    if new_end_date is None:
                        st.error("Please select the period end date.")

                    else:
                        try:
                            update_cycle_end(
                                record["id"],
                                str(new_end_date)
                            )

                            st.success(
                                "Period end date updated successfully! 💗"
                            )

                            st.rerun()

                        except Exception as error:
                            st.error(
                                f"Could not update period: {error}"
                            )

            if st.button(
                "Delete This Record",
                key=f"delete_cycle_{record['id']}"
            ):

                delete_cycle_record(record["id"])

                st.success("Cycle record deleted successfully.")

                st.rerun()

else:

    st.info(
        "No cycle records available yet. "
        "Save your first period record to see your history!"
    )
