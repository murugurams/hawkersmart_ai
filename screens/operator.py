"""Centre operator screen: hawker-centre waste in kilograms."""

import plotly.express as px
import streamlit as st

from core import upsert_centre
from helpers import (
    BLUE,
    DASH,
    GREEN,
    GREY,
    ORANGE,
    RED,
    banner,
    clean_note,
    csv_bytes,
    iso_date,
    kpi_card,
    remember,
    show_notice,
    tidy_chart,
)

# ---------------------------------------------------------------------------
# Tab 3 — Centre Operator
# ---------------------------------------------------------------------------

def render_operator():
    show_notice("operator")
    banner("Centre Operator", "", ORANGE)
    if st.session_state.default_operator or st.session_state.centre_note:
        note_bits = []
        if st.session_state.default_operator:
            note_bits.append(f"Default operator: {st.session_state.default_operator}")
        if st.session_state.centre_note:
            note_bits.append(f"Reporting note: {st.session_state.centre_note}")
        st.caption(" ".join(note_bits))

    f1, f2, f3 = st.columns(3)
    with f1:
        centre_name = st.selectbox(
            "Hawker Centre",
            list(st.session_state.centres.keys()),
            key="centre_form_centre",
        )
    with f2:
        report_date = st.date_input("Date", key="centre_form_date")
    with f3:
        report_meal = st.selectbox("Meal period", st.session_state.meal_periods, key="centre_form_meal")
    g1, g2 = st.columns(2)
    with g1:
        waste_kg = st.number_input(
            "Total food waste (kg)",
            min_value=0.0,
            step=0.1,
            key="centre_form_kg",
        )
    with g2:
        operator = st.text_input("Operator name", key="centre_form_operator")
    notes = st.text_area("Notes", key="centre_form_notes")
    if st.button("Save centre waste report", type="primary"):
        operator_name = clean_note(operator) or clean_note(st.session_state.default_operator)
        row = {
            "Hawker_Centre": centre_name,
            "Date": iso_date(report_date),
            "Meal_Period": report_meal,
            "Waste_Kg": round(float(waste_kg), 2),
            "Operator_Name": operator_name[:80],
            "Notes": clean_note(notes)[:200],
        }
        updated, replaced = upsert_centre(st.session_state.centre_waste_log, row)
        st.session_state.centre_waste_log = updated
        if replaced:
            message = "Updated the centre report for this centre, date and meal."
        else:
            message = "Saved a new centre waste report."
        remember("operator", "success", message)
        st.rerun()

    log = st.session_state.centre_waste_log
    view_options = ["All"] + list(st.session_state.centres.keys())
    view_centre = st.selectbox("Show centre reports for", view_options, key="centre_view_centre")
    if view_centre != "All" and not log.empty:
        visible = log[log["Hawker_Centre"] == view_centre].copy()
    else:
        visible = log.copy()

    if visible.empty:
        kpi_card("Total reported centre waste (kg)", DASH, GREY)
    else:
        total_kg = float(visible["Waste_Kg"].sum())
        kpi_card("Total reported centre waste (kg)", f"{total_kg:.2f} kg", ORANGE)
        st.dataframe(visible, hide_index=True)
        fig = px.bar(
            visible,
            x="Date",
            y="Waste_Kg",
            color="Meal_Period",
            barmode="group",
            color_discrete_sequence=[ORANGE, RED, BLUE, GREEN],
        )
        st.plotly_chart(
            tidy_chart(fig, "Centre waste over time", "Kilograms", "Date"),
            key="centre_waste_chart",
        )

    st.download_button(
        "Download centre-wide waste CSV",
        data=csv_bytes(st.session_state.centre_waste_log),
        file_name="centre_waste_reports.csv",
        mime="text/csv",
        key="download_centre_waste",
    )
