"""HawkerSmart — predict, prevent, measure and reward.

This is a Prototyping Streamlit app for hawker food-waste management.
It predicts and suggests how many plates to cook, then records what was sold and what was left.

The app uses Python programming, Streamlit, Pandas, NumPy, scikit-learn and Plotly.
It does not use a database. Tables live in memory while the app is open, and in CSV files when you download them.

Staff, owner, and hawker center operator each live in their own module under screens.
"""

import streamlit as html

from core import ensure_session_state, repair_selection
from helpers import inject_css
from screens.operator import render_operator
from screens.owner import render_owner
from screens.settings import render_settings
from screens.staff import render_staff
from screens.waste import render_waste

html.set_page_config(
    page_title="HawkerSmart - Food Waste management",
    page_icon="🍜",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def render_header():
    html.markdown(
        """
        <div class="app-header">
            <div class="app-icon">  </div>
            <div class="app-title">HawkerSmart Singapore hawker food-waste Management</div>
            <div class="app-motto">Predict | Prevent | Measure | Reward</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    inject_css()
    ensure_session_state()
    repair_selection()
    render_header()

    staff_tab, owner_tab, operator_tab, waste_tab, settings_tab = html.tabs(
        [
            "👩‍🍳 Staff Dashboard",
            "📊 Owner Dashboard",
            "🏢 Centre Operator",
            "♻️ Waste Analysis",
            "⚙️ Stall Settings",
        ]
    )
    with staff_tab:
        render_staff()
    with owner_tab:
        render_owner()
    with operator_tab:
        render_operator()
    with waste_tab:
        render_waste()
    with settings_tab:
        render_settings()


if __name__ == "__main__":
    main()
