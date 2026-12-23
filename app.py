"""Streamlit interface for the hospital appointment scheduler."""

from collections import Counter
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from database import (
    DatabaseError,
    add_appointment,
    create_table,
    delete_appointment,
    get_busiest_department,
    get_status_summary,
    get_total_appointments,
    update_appointment_status,
    view_appointments,
)


st.set_page_config(
    page_title="Hospital Appointment Scheduler",
    page_icon="🏥",
    layout="wide",
)

st.markdown(
    """
    <style>
        :root {
            --clinic-teal: #087f8c;
            --clinic-deep: #07545c;
            --clinic-mint: #e8f6f4;
            --clinic-ink: #173b45;
        }
        .stApp {
            background: linear-gradient(180deg, #f3fbfa 0%, #f7fafc 55%);
            color: var(--clinic-ink);
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #e4f4f1 0%, #edf7f8 100%);
            border-right: 1px solid #d5eae7;
        }
        h1, h2, h3 {
            color: var(--clinic-deep);
            letter-spacing: -0.02em;
        }
        [data-testid="stMetric"] {
            background: white;
            border: 1px solid #dcecea;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 4px 16px rgba(7, 84, 92, 0.05);
        }
        div.stButton > button,
        div[data-testid="stFormSubmitButton"] > button {
            background: var(--clinic-teal);
            color: white;
            border: 0;
            border-radius: 9px;
            font-weight: 600;
            padding: 0.55rem 1rem;
        }
        div.stButton > button:hover,
        div[data-testid="stFormSubmitButton"] > button:hover {
            background: var(--clinic-deep);
            color: white;
            border: 0;
        }
        div[data-testid="stForm"] {
            background: white;
            border: 1px solid #dcecea;
            border-radius: 14px;
            padding: 22px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

try:
    create_table()
except DatabaseError as exc:
    st.error(f"Could not initialize the appointment database: {exc}")
    st.stop()


DEPARTMENTS = [
    "Cardiology",
    "Neurology",
    "Orthopedics",
    "General Medicine",
    "Dermatology",
]
STATUSES = ["Booked", "Completed", "Cancelled"]

st.sidebar.title("🏥 Clinic Scheduler")
st.sidebar.caption("Appointments, made simpler.")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Add Appointment", "View Appointments"],
)

st.title("Hospital Appointment Scheduler")
st.caption("A clear view of your clinic's schedule and activity.")


if page == "Dashboard":
    st.header("Your clinic at a glance")
    try:
        total_appointments = get_total_appointments()
        busiest_department = get_busiest_department()
        status_summary = get_status_summary()
        appointments = view_appointments()
    except DatabaseError as exc:
        st.error(f"Could not load dashboard data: {exc}")
        st.stop()

    today = date.today()
    today_text = today.isoformat()
    next_week_text = (today + timedelta(days=7)).isoformat()
    upcoming = [
        appointment
        for appointment in appointments
        if (
            today_text <= appointment["appointment_date"] <= next_week_text
            and appointment["status"] == "Booked"
        )
    ]
    today_appointments = sum(
        appointment["appointment_date"] == today_text
        for appointment in appointments
    )

    metric_columns = st.columns(4)
    metric_columns[0].metric("Total appointments", total_appointments)
    metric_columns[1].metric(
        "Busiest department",
        busiest_department or "No appointments",
    )
    metric_columns[2].metric("Today", today_appointments)
    metric_columns[3].metric("Next 7 days", len(upcoming))

    st.subheader("Appointment status")
    status_metrics = st.columns(3)
    for column, status in zip(status_metrics, STATUSES):
        column.metric(status, status_summary.get(status, 0))

    department_counts = Counter(
        appointment["department"] for appointment in appointments
    )
    department_data = pd.DataFrame.from_dict(
        department_counts,
        orient="index",
        columns=["Appointments"],
    )
    department_data.index.name = "Department"
    status_data = pd.DataFrame(
        {
            "Appointments": [
                status_summary.get(status, 0) for status in STATUSES
            ]
        },
        index=STATUSES,
    )
    status_data.index.name = "Status"

    chart_columns = st.columns(2)
    with chart_columns[0]:
        with st.container(border=True):
            st.subheader("Appointments by department")
            if department_data.empty:
                st.info("Department activity will appear here after the first booking.")
            else:
                st.bar_chart(department_data, height=300, color="#087f8c")

    with chart_columns[1]:
        with st.container(border=True):
            st.subheader("Appointments by status")
            st.bar_chart(status_data, height=300, color="#36a89b")

    st.subheader("Coming up")
    if upcoming:
        upcoming_data = pd.DataFrame(upcoming[:5])[
            ["appointment_date", "patient_name", "department", "status"]
        ].rename(
            columns={
                "appointment_date": "Date",
                "patient_name": "Patient",
                "department": "Department",
                "status": "Status",
            }
        )
        st.dataframe(upcoming_data, width="stretch", hide_index=True)
    else:
        st.info("There are no appointments scheduled in the next 7 days.")


elif page == "Add Appointment":
    st.header("Schedule an appointment")
    st.write("Add a patient to the clinic schedule.")

    with st.form("add_appointment_form", clear_on_submit=True):
        patient_name = st.text_input("Patient name")
        department = st.selectbox("Department", DEPARTMENTS)
        appointment_date = st.date_input(
            "Appointment date",
            value=date.today(),
        )
        status = st.selectbox("Status", STATUSES)
        submitted = st.form_submit_button("Add appointment")

    if submitted:
        cleaned_patient_name = patient_name.strip()
        if not cleaned_patient_name:
            st.error("Please enter the patient's name.")
        elif appointment_date is None:
            st.error("Please select an appointment date.")
        else:
            try:
                add_appointment(
                    cleaned_patient_name,
                    department,
                    appointment_date.isoformat(),
                    status,
                )
            except DatabaseError as exc:
                st.error(f"Could not add the appointment: {exc}")
            else:
                st.success("Appointment added successfully.")


else:
    st.header("Appointment records")
    st.write("Search, filter, and manage scheduled appointments.")

    notice = st.session_state.pop("appointments_notice", None)
    if notice:
        st.success(notice)

    try:
        appointments = view_appointments()
    except DatabaseError as exc:
        st.error(f"Could not retrieve appointments: {exc}")
        st.stop()

    if not appointments:
        st.info("There are no appointments to display yet.")
    else:
        filter_columns = st.columns([2, 1, 1])
        search_text = filter_columns[0].text_input(
            "Search appointments",
            placeholder="Patient, department, date, or status",
        ).strip().casefold()
        departments = sorted({item["department"] for item in appointments})
        selected_department = filter_columns[1].selectbox(
            "Department",
            ["All departments"] + departments,
        )
        selected_status = filter_columns[2].selectbox(
            "Status",
            ["All statuses"] + STATUSES,
        )

        filtered_appointments = [
            item
            for item in appointments
            if (
                not search_text
                or search_text
                in " ".join(
                    str(item[field])
                    for field in (
                        "patient_name",
                        "department",
                        "appointment_date",
                        "status",
                    )
                ).casefold()
            )
            and (
                selected_department == "All departments"
                or item["department"] == selected_department
            )
            and (selected_status == "All statuses" or item["status"] == selected_status)
        ]

        st.caption(
            f"Showing {len(filtered_appointments)} of {len(appointments)} appointments"
        )
        if not filtered_appointments:
            st.info("No appointments match these search and filter options.")
        else:
            display_data = pd.DataFrame(filtered_appointments).rename(
                columns={
                    "appointment_id": "ID",
                    "patient_name": "Patient",
                    "department": "Department",
                    "appointment_date": "Date",
                    "status": "Status",
                }
            )
            st.dataframe(
                display_data,
                width="stretch",
                hide_index=True,
            )

            st.subheader("Manage an appointment")
            appointment_by_id = {
                item["appointment_id"]: item for item in filtered_appointments
            }
            appointment_ids = list(appointment_by_id)
            selected_id = st.selectbox(
                "Choose a record",
                appointment_ids,
                format_func=lambda appointment_id: (
                    f"#{appointment_id} · "
                    f"{appointment_by_id[appointment_id]['patient_name']} · "
                    f"{appointment_by_id[appointment_id]['appointment_date']}"
                ),
            )
            selected_appointment = appointment_by_id[selected_id]
            pending_delete_id = st.session_state.get("pending_delete_id")
            if pending_delete_id is not None and pending_delete_id != selected_id:
                st.session_state.pop("pending_delete_id", None)
                pending_delete_id = None

            action_columns = st.columns([2, 1])
            new_status = action_columns[0].selectbox(
                "Update status",
                STATUSES,
                index=(
                    STATUSES.index(selected_appointment["status"])
                    if selected_appointment["status"] in STATUSES
                    else 0
                ),
                key=f"status_{selected_id}",
            )
            if action_columns[0].button(
                "Save status",
                key=f"save_status_{selected_id}",
                width="stretch",
            ):
                try:
                    updated = update_appointment_status(selected_id, new_status)
                except DatabaseError as exc:
                    st.error(f"Could not update appointment status: {exc}")
                else:
                    if updated:
                        st.session_state["appointments_notice"] = (
                            "Appointment status updated."
                        )
                        st.rerun()
                    else:
                        st.warning("That appointment could not be found.")

            if action_columns[1].button(
                "Delete appointment",
                key=f"request_delete_{selected_id}",
                width="stretch",
            ):
                st.session_state["pending_delete_id"] = selected_id
                st.rerun()

            if pending_delete_id == selected_id:
                st.warning(
                    f"Delete the appointment for "
                    f"{selected_appointment['patient_name']}? This cannot be undone."
                )
                confirm_column, cancel_column = st.columns(2)
                if confirm_column.button(
                    "Confirm delete",
                    key=f"confirm_delete_{selected_id}",
                    type="primary",
                ):
                    try:
                        deleted = delete_appointment(selected_id)
                    except DatabaseError as exc:
                        st.error(f"Could not delete appointment: {exc}")
                    else:
                        st.session_state.pop("pending_delete_id", None)
                        if deleted:
                            st.session_state["appointments_notice"] = (
                                "Appointment deleted."
                            )
                            st.rerun()
                        else:
                            st.warning("That appointment could not be found.")
                if cancel_column.button(
                    "Cancel",
                    key=f"cancel_delete_{selected_id}",
                ):
                    st.session_state.pop("pending_delete_id", None)
                    st.rerun()