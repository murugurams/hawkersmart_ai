"""Stall waste screen, in plates. Kept separate from centre kilograms."""

import streamlit as st

from core import (
    chart_prepared_vs_sold,
    chart_waste_by_item,
    chart_waste_cost,
    chart_waste_percent,
    filter_records,
    render_record_filters,
    stall_waste_export,
    stall_waste_summary,
    totals_from_summary,
    waste_alert,
)
from helpers import (
    BLUE,
    DASH,
    GREEN,
    GREY,
    ORANGE,
    RED,
    alert_box,
    banner,
    csv_bytes,
    kpi_card,
    money,
    show_notice,
)

# ---------------------------------------------------------------------------
# Tab 4 — Waste Analysis
# ---------------------------------------------------------------------------

def render_waste():
    show_notice("waste")
    banner("Waste Analysis", "", ORANGE)
    st.subheader("Stall-level waste")
    start_date, end_date, centre, stall, meal, all_dates = render_record_filters("waste")
    filtered = filter_records(
        st.session_state.daily_records, start_date, end_date, centre, stall, meal, all_dates
    )
    summary, unknown = stall_waste_summary(filtered)
    prepared, sold, unsold, percent, cost, _sales = totals_from_summary(summary)

    if filtered.empty:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            kpi_card("Prepared (plates)", DASH, GREY)
        with c2:
            kpi_card("Sold (plates)", DASH, GREY)
        with c3:
            kpi_card("Unsold (plates)", DASH, GREY)
        with c4:
            kpi_card("Estimated waste cost", DASH, GREY)
        alert_box("info", "No stall records for this filter", "")
    else:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            kpi_card("Prepared (plates)", prepared, BLUE)
        with c2:
            kpi_card("Sold (plates)", sold, GREEN)
        with c3:
            kpi_card("Unsold (plates)", unsold, RED if unsold > 0 else GREEN)
        with c4:
            kpi_card("Estimated waste cost", money(cost), RED if cost > 0 else GREEN)
        kind, title, _text = waste_alert(summary)
        alert_box(kind, title, "")
        if unknown:
            st.warning("Cost is zero for dishes that are not on the menu: " + ", ".join(unknown))
        show_summary = summary.drop(columns=["Sales Value", "Target %"])
        st.dataframe(
            show_summary,
            hide_index=True,
            column_config={
                "Waste %": st.column_config.NumberColumn("Waste %", format="%.1f"),
                "Estimated Waste Cost": st.column_config.NumberColumn("Estimated waste cost (S$)", format="%.2f"),
            },
        )
        left, right = st.columns(2)
        with left:
            st.plotly_chart(chart_waste_by_item(summary), key="waste_by_item")
            st.plotly_chart(chart_prepared_vs_sold(summary), key="waste_compare")
        with right:
            st.plotly_chart(chart_waste_percent(filtered), key="waste_over_time")
            st.plotly_chart(chart_waste_cost(summary), key="waste_cost")

    st.download_button(
        "Download stall-level waste CSV",
        data=csv_bytes(stall_waste_export(filtered)),
        file_name="stall_waste.csv",
        mime="text/csv",
        key="download_stall_waste",
    )
