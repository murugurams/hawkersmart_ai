
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as html

from data_model import (
    SALES_COLUMNS,
    STANDARD_MEALS,
    canonical_meal,
    load_sales_csv,
    train_demand_model,
)
from public_data import (
    clear_location_cache,
    fetch_public_holidays,
    fetch_weather_for_place,
    singapore_today,
)

from helpers import (
    BLUE,
    GREEN,
    ORANGE,
    RED,
    as_bool,
    clean_note,
    is_blank,
    money,
    tidy_chart,
    whole_plate,
)

APP_DIR = Path(__file__).resolve().parent
SAMPLE_SALES_PATH = APP_DIR / "sample_historical_sales.csv"

DAILY_COLUMNS = [
    "Date",
    "Hawker_Centre",
    "Stall",
    "Meal_Period",
    "Item",
    "Prepared",
    "Sold",
    "Notes",
]
CENTRE_COLUMNS = [
    "Hawker_Centre",
    "Date",
    "Meal_Period",
    "Waste_Kg",
    "Operator_Name",
    "Notes",
]
MENU_COLUMNS = [
    "Food Item",
    "Selling Price",
    "Preparation Cost",
    "Usual Daily Demand",
    "Target Waste %",
    "Includes Rice",
    "Enabled",
]
PREDICTION_COLUMNS = [
    "Food Item",
    "Historical Average",
    "ML Predicted Demand",
    "Recommended Preparation",
    "Actual Prepared",
    "Actual Sold",
    "Unsold / Waste",
    "Prediction Method",
]

def demo_menu():
    return [
        {"name": "Chicken Rice", "price": 4.50, "cost": 2.20, "usual_demand": 80, "target_waste_percent": 8, "includes_rice": True, "enabled": True},
        {"name": "Nasi Lemak", "price": 4.00, "cost": 1.80, "usual_demand": 45, "target_waste_percent": 8, "includes_rice": True, "enabled": True},
        {"name": "Char Kway Teow", "price": 5.00, "cost": 2.40, "usual_demand": 35, "target_waste_percent": 10, "includes_rice": False, "enabled": True},
        {"name": "Fried Bee Hoon", "price": 3.50, "cost": 1.40, "usual_demand": 30, "target_waste_percent": 10, "includes_rice": False, "enabled": True},
        {"name": "Fishball Noodles", "price": 4.00, "cost": 1.70, "usual_demand": 40, "target_waste_percent": 10, "includes_rice": False, "enabled": True},
        {"name": "Vegetarian Rice", "price": 4.50, "cost": 2.00, "usual_demand": 36, "target_waste_percent": 8, "includes_rice": True, "enabled": True},
    ]


def demo_centres():
    return {
        "Maxwell Food Centre": ["Ah Seng Chicken Rice", "Mei Ling Noodles"],
        "Newton Food Centre": ["Uncle Tan's Kitchen", "Green Garden Vegetarian"],
    }


def choose_default_day():
    """Open on the Singapore date. The demo flag is only for days outside the sample file."""
    today = singapore_today()
    in_sample = date(2026, 11, 16) <= today <= date(2026, 12, 31)
    return today, not in_sample


def load_public_feeds():
    clear_location_cache()
    holidays, holiday_error = fetch_public_holidays()
    errors = [holiday_error] if holiday_error else []
    kept = [
        event
        for event in html.session_state.get("calendar_events", [])
        if event.get("source") != "MOM"
    ]
    if holidays:
        html.session_state.calendar_events = kept + holidays
    elif "calendar_events" not in html.session_state:
        html.session_state.calendar_events = kept

    html.session_state.weather_manual = False
    html.session_state.weather_report = {}
    html.session_state.weather_loaded_places = {}
    html.session_state.weather_areas = {}
    html.session_state.weather_sources = {}
    html.session_state.weather_phrases = {}
    html.session_state.weather_errors = {}
    html.session_state.weather_checked = set()
    for state_key in list(html.session_state.keys()):
        if str(state_key).startswith("staff_weather_"):
            del html.session_state[state_key]

    today = singapore_today().isoformat()
    count = 0
    shared_error = ""
    for centre_name in html.session_state.get("centres", {}):
        choice, area, source, error, phrase = fetch_weather_for_place(centre_name, today)
        place_key = centre_name + "|" + today
        if area:
            html.session_state.weather_areas[centre_name] = area
        if phrase:
            html.session_state.weather_phrases[place_key] = phrase
        if choice:
            html.session_state.weather_loaded_places[place_key] = choice
            html.session_state.weather_sources[place_key] = source
            count += 1
        elif error:
            html.session_state.weather_errors[place_key] = error
            shared_error = error
    if shared_error:
        errors.append(shared_error)
    selected = html.session_state.get("selected_centre")
    if selected:
        choice = html.session_state.weather_loaded_places.get(selected + "|" + today)
        if choice:
            html.session_state.weather_report[today] = choice
    html.session_state.public_notes = []
    html.session_state.public_errors = errors
    return len(holidays), count


def ensure_place_weather(centre_name, day_text):
    if html.session_state.get("weather_manual"):
        return
    place_key = str(centre_name) + "|" + str(day_text)
    loaded = html.session_state.setdefault("weather_loaded_places", {})
    phrases = html.session_state.setdefault("weather_phrases", {})
    saved_phrase = phrases.get(place_key, "")
    has_times = " from " in saved_phrase or saved_phrase.lower().endswith("all day")
    has_area = bool(html.session_state.get("weather_areas", {}).get(centre_name))
    if place_key in loaded and has_times and has_area:
        html.session_state.weather_report[day_text] = loaded[place_key]
        return
    checked = html.session_state.setdefault("weather_checked", set())
    if place_key in checked:
        return
    checked.add(place_key)
    choice, area, source, error, phrase = fetch_weather_for_place(centre_name, day_text)
    if area:
        html.session_state.setdefault("weather_areas", {})[centre_name] = area
    if phrase:
        html.session_state.setdefault("weather_phrases", {})[place_key] = phrase
    if choice:
        loaded[place_key] = choice
        html.session_state.weather_report[day_text] = choice
        html.session_state.setdefault("weather_sources", {})[place_key] = source
        return
    if error:
        html.session_state.setdefault("weather_errors", {})[place_key] = error


def load_starting_sales():
    if not SAMPLE_SALES_PATH.exists():
        empty = pd.DataFrame(columns=SALES_COLUMNS)
        return empty, ["The sample file sample_historical_sales.csv is missing."], []
    return load_sales_csv(SAMPLE_SALES_PATH)


def empty_daily():
    return pd.DataFrame(columns=DAILY_COLUMNS)


def empty_centre():
    return pd.DataFrame(columns=CENTRE_COLUMNS)


def ensure_session_state():
    """Create the app memory the first time this browser session opens."""
    if html.session_state.get("app_ready"):
        return

    default_day, used_demo_day = choose_default_day()
    sales, errors, _warnings = load_starting_sales()

    html.session_state.menu_items = demo_menu()
    html.session_state.centres = demo_centres()
    html.session_state.meal_periods = list(STANDARD_MEALS)
    html.session_state.historical_sales = sales
    html.session_state.sample_load_errors = errors
    html.session_state.daily_records = empty_daily()

    # Centre-wide reports stay in their own table. Do not mix them with stall plates.
    html.session_state.centre_waste_log = empty_centre()
    html.session_state.data_source = "sample"
    html.session_state.used_demo_day = used_demo_day
    html.session_state.editor_version = 0
    html.session_state.menu_version = 0
    html.session_state.form_version = 0
    html.session_state.reload_version = 0
    html.session_state.history_upload_version = 0
    html.session_state.menu_upload_version = 0
    html.session_state.daily_upload_version = 0
    html.session_state.centre_upload_version = 0
    html.session_state.notice = None

    first_centre = next(iter(html.session_state.centres))
    html.session_state.selected_centre = first_centre
    html.session_state.selected_stall = html.session_state.centres[first_centre][0]
    html.session_state.selected_date = default_day
    html.session_state.selected_meal = "Lunch"
    html.session_state.safety_buffer = 5
    html.session_state.ml_n_trees = 80
    html.session_state.rice_standard_grams = 150
    html.session_state.rice_start_grams = 120
    html.session_state.weather_report = {}
    html.session_state.weather_manual = False
    html.session_state.weather_loaded_places = {}
    html.session_state.weather_areas = {}
    html.session_state.weather_sources = {}
    html.session_state.weather_phrases = {}
    html.session_state.weather_errors = {}
    html.session_state.weather_checked = set()
    html.session_state.calendar_events = []
    html.session_state.public_notes = []
    html.session_state.public_errors = []
    load_public_feeds()
    html.session_state.default_operator = ""
    html.session_state.centre_note = ""

    html.session_state.owner_start = default_day
    html.session_state.owner_end = default_day
    html.session_state.owner_centre = "All"
    html.session_state.owner_stall = "All"
    html.session_state.owner_meal = "All"
    html.session_state.owner_all_dates = False

    html.session_state.waste_start = default_day
    html.session_state.waste_end = default_day
    html.session_state.waste_centre = "All"
    html.session_state.waste_stall = "All"
    html.session_state.waste_meal = "All"
    html.session_state.waste_all_dates = False

    html.session_state.centre_form_centre = first_centre
    html.session_state.centre_form_date = default_day
    html.session_state.centre_form_meal = "Full Day"
    html.session_state.centre_form_kg = 0.0
    html.session_state.centre_form_operator = ""
    html.session_state.centre_form_notes = ""
    html.session_state.centre_view_centre = "All"

    html.session_state.app_ready = True
    retrain_model()


def repair_selection():
    """Keep the chosen centre, stall and meal on the lists."""
    centres = html.session_state.centres
    if not centres:
        html.session_state.centres = {"My Hawker Centre": ["My stall"]}
        centres = html.session_state.centres
    if html.session_state.selected_centre not in centres:
        html.session_state.selected_centre = next(iter(centres))
    stalls = centres[html.session_state.selected_centre]
    if not stalls:
        stalls = ["My stall"]
        centres[html.session_state.selected_centre] = stalls
    if html.session_state.selected_stall not in stalls:
        html.session_state.selected_stall = stalls[0]
    if html.session_state.selected_meal not in html.session_state.meal_periods:
        html.session_state.selected_meal = html.session_state.meal_periods[0]
    if html.session_state.centre_form_centre not in centres:
        html.session_state.centre_form_centre = next(iter(centres))
    if html.session_state.centre_form_meal not in html.session_state.meal_periods:
        html.session_state.centre_form_meal = html.session_state.meal_periods[0]
    view_choices = ["All"] + list(centres.keys())
    if html.session_state.centre_view_centre not in view_choices:
        html.session_state.centre_view_centre = "All"


def retrain_model():
    """Train again from the sales table currently in memory."""
    try:
        bundle, status = train_demand_model(
            html.session_state.historical_sales,
            int(html.session_state.ml_n_trees),
        )
    except Exception as error:
        bundle = None
        status = {
            "trained": False,
            "records_used": 0,
            "trees": 0,
            "items_in_training": [],
            "message": f"The model could not be trained. {error}",
        }
    html.session_state.model_bundle = bundle
    html.session_state.model_status = status


def upsert_daily(frame, new_rows):
    """Save rows. The same date, centre, stall, meal and dish updates the old row."""
    working = empty_daily() if frame is None or frame.empty else frame.copy()
    for row in new_rows:
        if not working.empty:
            mask = (
                (working["Date"] == row["Date"])
                & (working["Hawker_Centre"] == row["Hawker_Centre"])
                & (working["Stall"] == row["Stall"])
                & (working["Meal_Period"] == row["Meal_Period"])
                & (working["Item"] == row["Item"])
            )
            if mask.any():
                working = working.loc[~mask]
        working = pd.concat([working, pd.DataFrame([row])], ignore_index=True)
    if working.empty:
        return empty_daily()
    return working.sort_values(
        ["Date", "Hawker_Centre", "Stall", "Meal_Period", "Item"]
    ).reset_index(drop=True)


def count_matching_daily(frame, new_rows):
    if frame is None or frame.empty:
        return 0
    found = 0
    for row in new_rows:
        mask = (
            (frame["Date"] == row["Date"])
            & (frame["Hawker_Centre"] == row["Hawker_Centre"])
            & (frame["Stall"] == row["Stall"])
            & (frame["Meal_Period"] == row["Meal_Period"])
            & (frame["Item"] == row["Item"])
        )
        if mask.any():
            found += 1
    return found


def filter_records(frame, start_date, end_date, centre, stall, meal, all_dates):
    if frame is None or frame.empty:
        return empty_daily()
    data = frame.copy()
    if not all_dates:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        if end < start:
            start, end = end, start
        dates = pd.to_datetime(data["Date"])
        data = data[(dates >= start) & (dates <= end)]
    if centre != "All":
        data = data[data["Hawker_Centre"] == centre]
    if stall != "All":
        data = data[data["Stall"] == stall]
    if meal != "All":
        data = data[data["Meal_Period"] == meal]
    return data.reset_index(drop=True)


def stall_choices(centre_name):
    choices = ["All"]
    if centre_name == "All":
        for stalls in html.session_state.centres.values():
            for stall in stalls:
                if stall not in choices:
                    choices.append(stall)
    else:
        for stall in html.session_state.centres.get(centre_name, []):
            choices.append(stall)
    return choices


def menu_lookup():
    return {item["name"]: item for item in html.session_state.menu_items}


def order_by_menu(frame, column):
    if frame.empty:
        return frame
    order = [item["name"] for item in html.session_state.menu_items]
    extra = [name for name in frame[column].tolist() if name not in order]
    rank = {name: index for index, name in enumerate(order + extra)}
    ordered = frame.copy()
    ordered["_rank"] = ordered[column].map(lambda name: rank.get(name, 999))
    return ordered.sort_values("_rank").drop(columns="_rank").reset_index(drop=True)


def stall_waste_summary(records):
    columns = [
        "Food Item",
        "Prepared",
        "Sold",
        "Unsold",
        "Waste %",
        "Estimated Waste Cost",
        "Sales Value",
        "Target %",
    ]
    if records is None or records.empty:
        return pd.DataFrame(columns=columns), []
    lookup = menu_lookup()
    rows = []
    unknown = []
    for item_name, group in records.groupby("Item", sort=False):
        prepared = float(pd.to_numeric(group["Prepared"], errors="coerce").fillna(0).sum())
        sold = float(pd.to_numeric(group["Sold"], errors="coerce").fillna(0).sum())
        unsold = prepared - sold
        percent = (unsold / prepared * 100.0) if prepared > 0 else np.nan
        item = lookup.get(item_name)
        if item is None:
            unknown.append(item_name)
            cost = 0.0
            price = 0.0
            target = 10.0
        else:
            cost = float(item.get("cost", 0) or 0)
            price = float(item.get("price", 0) or 0)
            target = float(item.get("target_waste_percent", 10) or 0)
        rows.append(
            {
                "Food Item": item_name,
                "Prepared": int(round(prepared)),
                "Sold": int(round(sold)),
                "Unsold": int(round(unsold)),
                "Waste %": np.nan if pd.isna(percent) else round(float(percent), 1),
                "Estimated Waste Cost": round(unsold * cost, 2),
                "Sales Value": round(sold * price, 2),
                "Target %": target,
            }
        )
    summary = order_by_menu(pd.DataFrame(rows), "Food Item")
    return summary, unknown


def stall_waste_export(records):
    """A CSV that can also be uploaded again as preparation records."""
    export_columns = [
        "Date",
        "Hawker_Centre",
        "Stall",
        "Meal_Period",
        "Item",
        "Prepared",
        "Sold",
        "Unsold",
        "Waste_Percent",
        "Estimated_Waste_Cost",
        "Notes",
    ]
    if records is None or records.empty:
        return pd.DataFrame(columns=export_columns)
    lookup = menu_lookup()
    rows = []
    for _, row in records.iterrows():
        prepared = int(row["Prepared"])
        sold = int(row["Sold"])
        unsold = prepared - sold
        percent = round(unsold / prepared * 100.0, 1) if prepared > 0 else np.nan
        cost = float(lookup.get(row["Item"], {}).get("cost", 0) or 0)
        rows.append(
            {
                "Date": row["Date"],
                "Hawker_Centre": row["Hawker_Centre"],
                "Stall": row["Stall"],
                "Meal_Period": row["Meal_Period"],
                "Item": row["Item"],
                "Prepared": prepared,
                "Sold": sold,
                "Unsold": unsold,
                "Waste_Percent": percent,
                "Estimated_Waste_Cost": round(unsold * cost, 2),
                "Notes": row.get("Notes", ""),
            }
        )
    return pd.DataFrame(rows, columns=export_columns)


def totals_from_summary(summary):
    prepared = int(summary["Prepared"].sum()) if not summary.empty else 0
    sold = int(summary["Sold"].sum()) if not summary.empty else 0
    unsold = int(summary["Unsold"].sum()) if not summary.empty else 0
    cost = float(summary["Estimated Waste Cost"].sum()) if not summary.empty else 0.0
    sales = float(summary["Sales Value"].sum()) if not summary.empty else 0.0
    percent = (unsold / prepared * 100.0) if prepared > 0 else None
    return prepared, sold, unsold, percent, cost, sales


def waste_alert(summary):
    prepared, _sold, unsold, percent, cost, _sales = totals_from_summary(summary)
    if summary.empty or prepared <= 0 or percent is None:
        return "neutral", "No records yet", "Record prepared and sold plates on the Staff Dashboard."
    worst = summary.sort_values("Unsold", ascending=False).iloc[0]
    extra = ""
    if int(worst["Unsold"]) > 0:
        extra = f" {worst['Food Item']} has the most unsold plates ({int(worst['Unsold'])})."
    over_target = []
    for _, row in summary.iterrows():
        if pd.notna(row["Waste %"]) and float(row["Waste %"]) > float(row["Target %"]):
            over_target.append(row["Food Item"])
    if over_target:
        extra += " Above the Settings target: " + ", ".join(over_target) + "."
    if percent <= 8:
        return (
            "good",
            "Good performance",
            f"Unsold food is {percent:.1f}% of what was prepared.{extra} Estimated unsold cost: {money(cost)}.",
        )
    if percent <= 15:
        return (
            "warn",
            "Moderate waste",
            f"About {percent:.1f}% of prepared food was not sold. Cooking a little less could help.{extra} Estimated unsold cost: {money(cost)}.",
        )
    return (
        "bad",
        "High waste",
        f"About {percent:.1f}% of prepared food was not sold. Look at the dishes with the most unsold plates.{extra} Estimated unsold cost: {money(cost)}.",
    )


def chart_daily_sales(records):
    daily = records.groupby("Date", as_index=False)[["Sold"]].sum().sort_values("Date")
    fig = px.line(daily, x="Date", y="Sold", markers=True, color_discrete_sequence=[GREEN])
    return tidy_chart(fig, "Daily sales", "Plates sold", "Date")


def chart_waste_by_item(summary):
    fig = px.bar(summary, x="Food Item", y="Unsold", color_discrete_sequence=[ORANGE])
    return tidy_chart(fig, "Waste by food item", "Unsold plates", "Food item")


def chart_prepared_vs_sold(summary):
    long = summary.melt(
        id_vars="Food Item",
        value_vars=["Prepared", "Sold"],
        var_name="Type",
        value_name="Plates",
    )
    fig = px.bar(
        long,
        x="Food Item",
        y="Plates",
        color="Type",
        barmode="group",
        color_discrete_map={"Prepared": BLUE, "Sold": GREEN},
    )
    return tidy_chart(fig, "Prepared versus sold", "Plates", "Food item")


def chart_waste_percent(records):
    daily = records.groupby("Date", as_index=False)[["Prepared", "Sold"]].sum().sort_values("Date")
    unsold = daily["Prepared"] - daily["Sold"]
    daily["Waste %"] = np.where(daily["Prepared"] > 0, unsold / daily["Prepared"] * 100.0, 0)
    fig = px.line(daily, x="Date", y="Waste %", markers=True, color_discrete_sequence=[RED])
    return tidy_chart(fig, "Waste percentage over time", "Waste %", "Date")


def chart_waste_cost(summary):
    fig = px.bar(summary, x="Food Item", y="Estimated Waste Cost", color_discrete_sequence=[RED])
    return tidy_chart(fig, "Estimated waste cost", "S$", "Food item")


def ensure_option(key, options):
    """Keep a select box on a choice that still exists."""
    if not options:
        return
    if html.session_state.get(key) not in options:
        html.session_state[key] = options[0]


def render_record_filters(prefix):
    centres = ["All"] + list(html.session_state.centres.keys())
    meals = ["All"] + list(html.session_state.meal_periods)
    if html.session_state[f"{prefix}_centre"] not in centres:
        html.session_state[f"{prefix}_centre"] = "All"
    if html.session_state[f"{prefix}_meal"] not in meals:
        html.session_state[f"{prefix}_meal"] = "All"

    c1, c2, c3, c4, c5 = html.columns(5)
    with c1:
        start_date = html.date_input("From date", key=f"{prefix}_start")
    with c2:
        end_date = html.date_input("To date", key=f"{prefix}_end")
    with c3:
        centre = html.selectbox("Hawker Centre", centres, key=f"{prefix}_centre")
    stall_options = stall_choices(centre)
    if html.session_state[f"{prefix}_stall"] not in stall_options:
        html.session_state[f"{prefix}_stall"] = stall_options[0]
    with c4:
        stall = html.selectbox("Stall", stall_options, key=f"{prefix}_stall")
    with c5:
        meal = html.selectbox("Meal period", meals, key=f"{prefix}_meal")
    all_dates = html.checkbox("Show all saved days", key=f"{prefix}_all_dates")
    return start_date, end_date, centre, stall, meal, all_dates


def upsert_centre(frame, row):
    working = empty_centre() if frame is None or frame.empty else frame.copy()
    replaced = False
    if not working.empty:
        mask = (
            (working["Hawker_Centre"] == row["Hawker_Centre"])
            & (working["Date"] == row["Date"])
            & (working["Meal_Period"] == row["Meal_Period"])
        )
        replaced = bool(mask.any())
        if replaced:
            working = working.loc[~mask]
    working = pd.concat([working, pd.DataFrame([row])], ignore_index=True)
    working = working.sort_values(["Date", "Hawker_Centre", "Meal_Period"]).reset_index(drop=True)
    return working, replaced


# ---------------------------------------------------------------------------
# CSV cleaning for uploads
# ---------------------------------------------------------------------------

def _rename_columns(raw_df, aliases):
    renamed = {}
    for column in raw_df.columns:
        key = " ".join(str(column).strip().lower().replace("_", " ").split())
        if key in aliases:
            renamed[column] = aliases[key]
    return raw_df.rename(columns=renamed).copy()


def clean_daily_frame(raw_df):
    """Check a preparation-and-sales file. Extra waste columns are ignored."""
    if raw_df is None or raw_df.empty:
        return empty_daily(), ["The file has no rows."], []
    aliases = {
        "date": "Date",
        "item": "Item",
        "food item": "Item",
        "dish": "Item",
        "prepared": "Prepared",
        "actual prepared": "Prepared",
        "quantity prepared": "Prepared",
        "sold": "Sold",
        "actual sold": "Sold",
        "quantity sold": "Sold",
        "notes": "Notes",
        "note": "Notes",
        "hawker centre": "Hawker_Centre",
        "hawker center": "Hawker_Centre",
        "centre": "Hawker_Centre",
        "center": "Hawker_Centre",
        "stall": "Stall",
        "meal period": "Meal_Period",
        "meal": "Meal_Period",
    }
    frame = _rename_columns(raw_df, aliases)
    errors = []
    warnings = []
    for required in ("Date", "Item", "Prepared", "Sold"):
        if required not in frame.columns:
            errors.append(f"The file needs a {required} column.")
    if errors:
        return empty_daily(), errors, warnings
    if "Hawker_Centre" not in frame.columns:
        frame["Hawker_Centre"] = "Not specified"
        warnings.append("Hawker Centre was missing, so those rows use 'Not specified'.")
    if "Stall" not in frame.columns:
        frame["Stall"] = "Not specified"
        warnings.append("Stall was missing, so those rows use 'Not specified'.")
    if "Meal_Period" not in frame.columns:
        frame["Meal_Period"] = "Full Day"
        warnings.append("Meal period was missing, so those rows use Full Day.")
    if "Notes" not in frame.columns:
        frame["Notes"] = ""

    good = []
    for row_number, (_, row) in enumerate(frame.iterrows(), start=1):
        item_name = " ".join(str(row.get("Item", "")).strip().split())
        parsed = pd.to_datetime(row.get("Date"), errors="coerce", dayfirst=False)
        text_date = "" if is_blank(row.get("Date")) else str(row.get("Date")).strip()
        if not (len(text_date) >= 8 and text_date[:4].isdigit()):
            parsed = pd.to_datetime(row.get("Date"), errors="coerce", dayfirst=True)
        prepared = whole_plate(row.get("Prepared"))
        sold = whole_plate(row.get("Sold"))
        label = f"Row {row_number}"
        if item_name == "" or pd.isna(parsed):
            errors.append(f"{label}: needs a valid date and a food item.")
            continue
        if prepared is None or sold is None:
            errors.append(f"{label} ({item_name}): prepared and sold must be whole numbers.")
            continue
        if prepared < 0 or sold < 0:
            errors.append(f"{label} ({item_name}): quantities cannot be negative.")
            continue
        if sold > prepared:
            errors.append(f"{label} ({item_name}): sold cannot be more than prepared.")
            continue
        centre_name = " ".join(str(row.get("Hawker_Centre", "")).strip().split()) or "Not specified"
        stall_name = " ".join(str(row.get("Stall", "")).strip().split()) or "Not specified"
        meal_name = canonical_meal(row.get("Meal_Period")) or "Full Day"
        good.append(
            {
                "Date": parsed.strftime("%Y-%m-%d"),
                "Hawker_Centre": centre_name,
                "Stall": stall_name,
                "Meal_Period": meal_name,
                "Item": item_name,
                "Prepared": prepared,
                "Sold": sold,
                "Notes": clean_note(row.get("Notes"))[:200],
            }
        )
    clean = pd.DataFrame(good, columns=DAILY_COLUMNS) if good else empty_daily()
    return clean, errors, warnings


def clean_centre_frame(raw_df):
    if raw_df is None or raw_df.empty:
        return empty_centre(), ["The file has no rows."], []
    aliases = {
        "hawker centre": "Hawker_Centre",
        "hawker center": "Hawker_Centre",
        "centre": "Hawker_Centre",
        "center": "Hawker_Centre",
        "date": "Date",
        "meal period": "Meal_Period",
        "meal": "Meal_Period",
        "waste kg": "Waste_Kg",
        "total food waste kg": "Waste_Kg",
        "waste kilograms": "Waste_Kg",
        "operator name": "Operator_Name",
        "operator": "Operator_Name",
        "notes": "Notes",
        "note": "Notes",
    }
    frame = _rename_columns(raw_df, aliases)
    errors = []
    for required in ("Hawker_Centre", "Date", "Meal_Period", "Waste_Kg"):
        if required not in frame.columns:
            errors.append(f"The file needs a {required.replace('_', ' ')} column.")
    if errors:
        return empty_centre(), errors, []
    if "Operator_Name" not in frame.columns:
        frame["Operator_Name"] = ""
    if "Notes" not in frame.columns:
        frame["Notes"] = ""

    good = []
    for row_number, (_, row) in enumerate(frame.iterrows(), start=1):
        centre_name = " ".join(str(row.get("Hawker_Centre", "")).strip().split())
        parsed = pd.to_datetime(row.get("Date"), errors="coerce", dayfirst=True)
        text_date = "" if is_blank(row.get("Date")) else str(row.get("Date")).strip()
        if len(text_date) >= 8 and text_date[:4].isdigit() and text_date[4] in "-/":
            parsed = pd.to_datetime(row.get("Date"), errors="coerce", dayfirst=False)
        meal_name = canonical_meal(row.get("Meal_Period"))
        kilograms = pd.to_numeric(row.get("Waste_Kg"), errors="coerce")
        label = f"Row {row_number}"
        if centre_name == "" or pd.isna(parsed) or meal_name == "":
            errors.append(f"{label}: needs a hawker centre, a date and a meal period.")
            continue
        if pd.isna(kilograms) or float(kilograms) < 0:
            errors.append(f"{label}: waste kilograms must be a number that is zero or more.")
            continue
        good.append(
            {
                "Hawker_Centre": centre_name,
                "Date": parsed.strftime("%Y-%m-%d"),
                "Meal_Period": meal_name,
                "Waste_Kg": round(float(kilograms), 2),
                "Operator_Name": clean_note(row.get("Operator_Name"))[:80],
                "Notes": clean_note(row.get("Notes"))[:200],
            }
        )
    clean = pd.DataFrame(good, columns=CENTRE_COLUMNS) if good else empty_centre()
    return clean, errors, []


def menu_frame_from_items(menu_items):
    rows = []
    for item in menu_items:
        rows.append(
            {
                "Food Item": item["name"],
                "Selling Price": float(item["price"]),
                "Preparation Cost": float(item["cost"]),
                "Usual Daily Demand": int(item["usual_demand"]),
                "Target Waste %": float(item["target_waste_percent"]),
                "Includes Rice": bool(item["includes_rice"]),
                "Enabled": bool(item["enabled"]),
            }
        )
    return pd.DataFrame(rows, columns=MENU_COLUMNS)


def menu_items_from_frame(frame):
    errors = []
    items = []
    seen = set()
    if frame is None or frame.empty:
        return [], ["Add at least one dish, or press Add a dish."]
    for row_number, (_, row) in enumerate(frame.iterrows(), start=1):
        name = "" if is_blank(row.get("Food Item")) else " ".join(str(row.get("Food Item")).strip().split())
        other_blank = all(is_blank(row.get(column)) for column in MENU_COLUMNS if column != "Food Item")
        if name == "" and other_blank:
            continue
        if name == "":
            errors.append(f"Menu row {row_number}: type a food name.")
            continue
        if name in seen:
            errors.append(f"{name} is listed twice. Each dish needs one row.")
            continue
        seen.add(name)
        price = pd.to_numeric(row.get("Selling Price"), errors="coerce")
        cost = pd.to_numeric(row.get("Preparation Cost"), errors="coerce")
        usual = whole_plate(row.get("Usual Daily Demand"))
        target = pd.to_numeric(row.get("Target Waste %"), errors="coerce")
        if pd.isna(price) or float(price) < 0:
            errors.append(f"{name}: selling price must be zero or more.")
            continue
        if pd.isna(cost) or float(cost) < 0:
            errors.append(f"{name}: preparation cost must be zero or more.")
            continue
        if usual is None or usual < 0:
            errors.append(f"{name}: usual daily demand must be a whole number, zero or more.")
            continue
        if pd.isna(target) or float(target) < 0 or float(target) > 100:
            errors.append(f"{name}: target waste percent must be from 0 to 100.")
            continue
        items.append(
            {
                "name": name,
                "price": round(float(price), 2),
                "cost": round(float(cost), 2),
                "usual_demand": int(usual),
                "target_waste_percent": round(float(target), 1),
                "includes_rice": as_bool(row.get("Includes Rice")),
                "enabled": as_bool(row.get("Enabled")),
            }
        )
    if not items and not errors:
        errors.append("The menu is empty.")
    return items, errors


def sales_template_frame():
    return pd.DataFrame(
        [
            {
                "Date": "2026-12-05",
                "Hawker_Centre": "Maxwell Food Centre",
                "Stall": "Ah Seng Chicken Rice",
                "Meal_Period": "Lunch",
                "Item": "Chicken Rice",
                "Sold": 80,
                "Prepared": 90,
            }
        ]
    )


def apply_daily_upload(clean, mode):
    if mode == "replace":
        html.session_state.daily_records = upsert_daily(empty_daily(), clean.to_dict("records"))
    else:
        html.session_state.daily_records = upsert_daily(
            html.session_state.daily_records,
            clean.to_dict("records"),
        )
    html.session_state.editor_version += 1


def apply_centre_upload(clean, mode):
    if mode == "replace":
        working = empty_centre()
    else:
        working = html.session_state.centre_waste_log
    for row in clean.to_dict("records"):
        working, _replaced = upsert_centre(working, row)
    html.session_state.centre_waste_log = working
