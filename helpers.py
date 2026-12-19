"""Small helpers shared by the HawkerSmart screens.

Colors, notices, number checks, and chart layout live here.
Session data and CSV cleaning stay in core.py.
"""

import html

import pandas as pd
import streamlit as st

DASH = "—"
GREEN = "#14804a"
GREEN_DARK = "#0f6b3c"
BLUE = "#1d6fb8"
ORANGE = "#e07a1f"
RED = "#c0392b"
GREY = "#5f6b76"

GREEN_CELL = "background-color: #d8f5e4; color: #0b5c32; font-weight: 700"
ORANGE_CELL = "background-color: #ffe8cc; color: #8a4b08; font-weight: 700"
RED_CELL = "background-color: #ffd6d6; color: #8f1d1d; font-weight: 700"
GREY_CELL = "background-color: #eceff1; color: #37474f; font-weight: 700"

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def inject_css():
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="collapsedControl"],
        button[data-testid="stExpandSidebarButton"] {
            display: none !important;
        }
        .stApp { background: #f4f7f5; }
        .block-container { padding-top: 1.1rem; max-width: 1380px; }
        .app-header {
            background: linear-gradient(100deg, #0f6b3c 0%, #1aa35a 58%, #0e8f7a 100%);
            color: white;
            padding: 18px 22px;
            border-radius: 16px;
            margin-bottom: 10px;
        }
        .app-kicker { font-size: 0.95rem; font-weight: 600; opacity: 0.95; }
        .app-title { font-size: 2.15rem; font-weight: 800; line-height: 1.1; margin-top: 2px; }
        .app-motto { margin-top: 8px; font-size: 1.2rem; font-weight: 800; letter-spacing: 0.03em; }
        .app-tagline { margin-top: 6px; font-size: 1.02rem; }
        .stTabs [data-baseweb="tab-list"] {
            gap: 0.4rem;
            background: #e7f0ea;
            border-radius: 12px;
            padding: 0.35rem;
        }
        .stTabs [data-baseweb="tab"] {
            height: 3rem;
            border-radius: 10px;
            background: white;
            font-weight: 700;
        }
        .stTabs [aria-selected="true"] {
            background: #14804a !important;
            color: white !important;
        }
        button[data-testid="stBaseButton-primary"] {
            background-color: #14804a;
            border: 1px solid #0f6b3c;
            color: white;
        }
        button[data-testid="stBaseButton-primary"]:hover {
            background-color: #0f6b3c;
            color: white;
        }
        .wx-board {
            background: white;
            border: 1px solid #d5e3da;
            border-radius: 14px;
            padding: 12px 12px 8px 12px;
            margin: 4px 0 12px 0;
        }
        .wx-title { font-size: 1.05rem; font-weight: 800; color: #143026; }
        .wx-groups { display: grid; grid-template-columns: 4fr 1.15fr 7fr; gap: 8px; margin-top: 8px; }
        .wx-head { font-size: 0.78rem; font-weight: 800; letter-spacing: 0.04em; color: #5f6b76; margin-bottom: 6px; }
        .wx-row { display: flex; gap: 6px; overflow-x: auto; }
        .wx-card {
            min-width: 68px;
            border-radius: 10px;
            padding: 6px 4px;
            text-align: center;
            line-height: 1.15;
        }
        .wx-past { background: #eef2f4; color: #37474f; }
        .wx-now { background: #14804a; color: white; }
        .wx-next { background: #e8f3fb; color: #1d4e89; }
        .wx-clock { font-size: 0.78rem; font-weight: 800; }
        .wx-mark { font-size: 1.05rem; }
        .wx-name { font-size: 0.72rem; font-weight: 700; }
        .wx-temp { font-size: 0.72rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def remember(tab, kind, text):
    st.session_state.notice = {"tab": tab, "kind": kind, "text": text}


def show_notice(tab):
    notice = st.session_state.get("notice")
    if not notice or notice.get("tab") != tab:
        return
    text = notice["text"]
    kind = notice["kind"]
    st.session_state.notice = None
    if kind == "success":
        st.success(text)
    elif kind == "warning":
        st.warning(text)
    elif kind == "error":
        st.error(text)
    else:
        st.info(text)


def banner(title, subtitle, color):
    subtitle_html = ""
    if subtitle:
        subtitle_html = f'<div style="font-size:1rem;margin-top:2px;">{subtitle}</div>'
    st.markdown(
        f"""
        <div style="background:{color};color:white;padding:14px 18px;border-radius:12px;margin:4px 0 12px 0;">
            <div style="font-size:1.45rem;font-weight:800;">{title}</div>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
def kpi_card(label, value, color):
    st.markdown(
        f"""
        <div style="background:{color};color:white;padding:14px 16px;border-radius:14px;min-height:108px;">
            <div style="font-size:0.95rem;font-weight:650;">{label}</div>
            <div style="font-size:1.7rem;font-weight:800;margin-top:6px;line-height:1.15;">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
def alert_box(kind, title, text):
    palette = {
        "good": ("#e7f6ee", GREEN),
        "warn": ("#fff4e5", ORANGE),
        "bad": ("#fdecea", RED),
        "info": ("#e8f3fb", BLUE),
        "neutral": ("#f3f4f6", GREY),
    }
    background, border = palette[kind]
    safe_title = html.escape(str(title))
    text_html = ""
    if text:
        safe_text = html.escape(str(text))
        text_html = f'<div style="color:#1f2933;margin-top:4px;">{safe_text}</div>'
    st.markdown(
        f"""
        <div style="background:{background};border-left:6px solid {border};padding:12px 14px;border-radius:10px;margin:8px 0 12px 0;">
            <div style="font-weight:800;color:#1f2933;">{safe_title}</div>
            {text_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

def iso_date(value):
    return pd.to_datetime(value).strftime("%Y-%m-%d")


def money(amount):
    return f"S${float(amount):,.2f}"


def is_blank(value):
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        return False
    return isinstance(value, str) and value.strip() == ""


def whole_plate(value):
    """Return a whole number of plates, or None if the value is not a whole number."""
    if is_blank(value):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if pd.isna(number) or abs(number - round(number)) > 0.001:
        return None
    return int(round(number))


def as_bool(value):
    if isinstance(value, bool):
        return value
    if is_blank(value):
        return False
    if isinstance(value, (int, float)):
        return bool(value)
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def clean_note(value):
    if is_blank(value):
        return ""
    text = str(value).strip()
    if text.lower() == "nan":
        return ""
    return text


def show_cell(value):
    """Show a whole number, or a dash when the number has not been saved."""
    if value is None or value == DASH:
        return DASH
    try:
        if pd.isna(value):
            return DASH
    except (TypeError, ValueError):
        return DASH
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        number = float(value)
        if number.is_integer():
            return str(int(number))
        return str(value)
    return str(value)


def number_or_none(value):
    if value is None or value == DASH:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def csv_bytes(frame):
    return frame.to_csv(index=False).encode("utf-8-sig")


def show_problem_list(errors, warnings=None):
    for warning in warnings or []:
        st.warning(warning)
    if not errors:
        return
    for error in errors[:8]:
        st.error(error)
    extra = len(errors) - 8
    if extra > 0:
        st.error(f"And {extra} more problem(s).")


def read_uploaded_table(uploaded_file):
    if uploaded_file is None:
        return None
    try:
        return pd.read_csv(uploaded_file, comment="#", encoding="utf-8-sig")
    except Exception:
        st.error("That file could not be read. Please upload a CSV file.")
        return None


def tidy_chart(fig, title, y_title, x_title):
    fig.update_layout(
        title=title,
        yaxis_title=y_title,
        xaxis_title=x_title,
        height=340,
        margin=dict(l=10, r=10, t=52, b=10),
        legend_title_text="",
    )
    return fig
