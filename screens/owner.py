"""Owner screen: sales, unsold food, and waste cost."""

import streamlit as st

from core import (
    chart_daily_sales,
    chart_prepared_vs_sold,
    chart_waste_by_item,
    chart_waste_percent,
    filter_records,
    render_record_filters,
    stall_waste_summary,
    totals_from_summary,
    waste_alert,
)
from helpers import (
    DASH,
    GREEN,
    GREY,
    alert_box,
    banner,
    kpi_card,
    money,
    show_notice,
)

# ---------------------------------------------------------------------------
# Tab 2 — Owner Dashboard
# ---------------------------------------------------------------------------

def render_owner():
    show_notice("owner")
    banner("Owner Dashboard", "", GREEN)
    start_date, end_date, centre, stall, meal, all_dates = render_record_filters("owner")
    filtered = filter_records(
        st.session_state.daily_records, start_date, end_date, centre, stall, meal, all_dates
    )
    summary, unknown = stall_waste_summary(filtered)
    prepared, sold, unsold, percent, cost, sales_value = totals_from_summary(summary)

    if filtered.empty:
        values = [DASH, DASH, DASH, DASH, DASH, DASH]
        colors = [GREY, GREY, GREY, GREY, GREY, GREY]
    else:
        percent_text = DASH if percent is None else f"{percent:.1f}%"
        values = [
            prepared,
            sold,
            unsold,
            percent_text,
            money(cost),
            money(sales_value),
        ]
        colors = [GREEN, GREEN, GREEN, GREEN, GREEN, GREEN]

    labels = [
        "Total food prepared (plates)",
        "Total food sold (plates)",
        "Total unsold food (plates)",
        "Waste percentage",
        "Estimated cost of unsold food",
        "Estimated sales value",
    ]
    for row_start in (0, 3):
        columns = st.columns(3)
        for offset, column in enumerate(columns):
            index = row_start + offset
            with column:
                kpi_card(labels[index], values[index], colors[index])

    if filtered.empty:
        alert_box("info", "No preparation records for this filter", "")
        return

    kind, title, _text = waste_alert(summary)
    alert_box(kind, title, "")
    if unknown:
        st.warning("These recorded dishes are not on the menu, so their cost and price are counted as zero: " + ", ".join(unknown))

    left, right = st.columns(2)
    with left:
        st.plotly_chart(chart_daily_sales(filtered), key="owner_sales")
        st.plotly_chart(chart_prepared_vs_sold(summary), key="owner_compare")
    with right:
        st.plotly_chart(chart_waste_by_item(summary), key="owner_waste_item")
        st.plotly_chart(chart_waste_percent(filtered), key="owner_waste_pct")

    st.dataframe(
        summary.drop(columns=["Target %", "Sales Value"]),
        hide_index=True,
        column_config={
            "Waste %": st.column_config.NumberColumn("Waste %", format="%.1f"),
            "Estimated Waste Cost": st.column_config.NumberColumn("Estimated waste cost (S$)", format="%.2f"),
        },
    )
