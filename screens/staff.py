"""Staff screen: cooking suggestions and today's plates."""

import html
import re
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st
from public_data import (
    SINGAPORE_LATITUDE,
    SINGAPORE_LONGITUDE,
    centre_place,
    fetch_hour_window,
    singapore_now,
)
from core import (
    PREDICTION_COLUMNS,
    count_matching_daily,
    empty_daily,
    ensure_place_weather,
    upsert_daily,
)
from helpers import (
    BLUE,
    DASH,
    GREEN,
    GREEN_CELL,
    GREEN_DARK,
    GREY,
    GREY_CELL,
    ORANGE_CELL,
    RED,
    RED_CELL,
    banner,
    clean_note,
    csv_bytes,
    is_blank,
    iso_date,
    kpi_card,
    number_or_none,
    remember,
    show_cell,
    show_notice,
    show_problem_list,
    whole_plate,
)
from data_model import (
    MIN_RECORDS_FOR_ML,
    WEATHER_CHOICES,
    build_predictions,
    nearest_whole_plate,
)

_SLOT = re.compile(
    r"^(?P<label>.+?) from (?P<start>\d{1,2}(?::\d{2})?(?:am|pm)) to (?P<end>\d{1,2}(?::\d{2})?(?:am|pm))$",
    re.IGNORECASE,
)


def _on_clock(day, text):
    """Turn '2pm' or '8:30am' into a time on this date."""
    lowered = text.lower()
    minute = 0
    if ":" in lowered:
        hour_text, rest = lowered.split(":", 1)
        minute = int(rest[:2])
        suffix = rest[2:]
    else:
        hour_text = lowered[:-2]
        suffix = lowered[-2:]
    hour = int(hour_text) % 12
    if suffix == "pm":
        hour += 12
    return datetime.combine(day, datetime.min.time()).replace(hour=hour, minute=minute)


def forecast_for_now(phrase, day, now):
    """The forecast range that contains the current time, when the date is today.

    Returns (text to show, weather label). The label is empty when the whole phrase stays.
    """
    if not phrase or day != now.date():
        return phrase, ""
    for part in [piece.strip() for piece in phrase.split(". ") if piece.strip()]:
        if part.lower().endswith(" all day"):
            return part, part[: -len(" all day")].strip()
        match = _SLOT.match(part)
        if not match:
            continue
        start = _on_clock(day, match.group("start"))
        end = _on_clock(day, match.group("end"))
        if end <= start:
            end += timedelta(days=1)
        if start <= now < end:
            return part, match.group("label").strip()
    return phrase, ""


def _weather_mark(label):
    marks = {
        "Sunny": "☀️",
        "Cloudy": "☁️",
        "Rain": "🌧️",
        "Heavy rain": "⛈️",
        "Hot": "🌡️",
    }
    return marks.get(label, "•")


def render_hour_weather(centre_name):
    """Show 12 hours: 4 hours before now, the current hour, and the next hours.

    Returns the current hour's weather label, or an empty string if the report failed.
    """
    place = centre_place(centre_name)
    if place is not None and "latitude" in place and "longitude" in place:
        latitude = place["latitude"]
        longitude = place["longitude"]
    else:
        latitude = SINGAPORE_LATITUDE
        longitude = SINGAPORE_LONGITUDE
    rows, error = fetch_hour_window(latitude, longitude, singapore_now())
    if error or not rows:
        st.warning(error or "The hourly weather report could not be loaded.")
        return ""

    area = st.session_state.get("weather_areas", {}).get(centre_name, "") or centre_name
    groups = {"past": [], "current": [], "next": []}
    current_label = ""
    for row in rows:
        groups[row["slot"]].append(row)
        if row["slot"] == "current":
            current_label = row["label"]

    def cards(slot_rows, slot):
        pieces = []
        for row in slot_rows:
            temp = "" if row["celsius"] is None else f"{row['celsius']}°C"
            pieces.append(
                "<div class='wx-card wx-"
                + ("now" if slot == "current" else "past" if slot == "past" else "next")
                + "'>"
                + f"<div class='wx-clock'>{html.escape(row['clock'])}</div>"
                + f"<div class='wx-mark'>{_weather_mark(row['label'])}</div>"
                + f"<div class='wx-name'>{html.escape(row['label'])}</div>"
                + f"<div class='wx-temp'>{html.escape(temp)}</div>"
                + "</div>"
            )
        return "".join(pieces)

    board = (
        "<div class='wx-board'>"
        + f"<div class='wx-title'>Weather report · {html.escape(area)}</div>"
        + "<div class='wx-groups'>"
        + "<div><div class='wx-head'>4 HOURS BEFORE</div><div class='wx-row'>"
        + cards(groups["past"], "past")
        + "</div></div>"
        + "<div><div class='wx-head'>NOW</div><div class='wx-row'>"
        + cards(groups["current"], "current")
        + "</div></div>"
        + "<div><div class='wx-head'>NEXT HOURS</div><div class='wx-row'>"
        + cards(groups["next"], "next")
        + "</div></div>"
        + "</div></div>"
    )
    st.markdown(board, unsafe_allow_html=True)
    return current_label


def weather_report_line(location, shown, weather):
    """WHETHER <location> : EXPECTED RAIN FROM <start> TO <end>."""
    place = str(location or "").strip() or "Singapore"
    lines = []
    for part in [piece.strip() for piece in str(shown or "").split(". ") if piece.strip()]:
        match = _SLOT.match(part)
        if match:
            condition = match.group("label").strip().upper()
            start = match.group("start")
            end = match.group("end")
            lines.append(f"WHETHER {place} : EXPECTED {condition} FROM {start} TO {end}")
            continue
        if part.lower().endswith(" all day"):
            condition = part[: -len(" all day")].strip().upper()
            lines.append(f"WHETHER {place} : EXPECTED {condition} ALL DAY")
    if lines:
        return ". ".join(lines)
    return f"WHETHER {place} : EXPECTED {str(weather).upper()}"


def current_predictions():

    chosen = iso_date(st.session_state.selected_date)
    weather = st.session_state.weather_report.get(chosen, "Sunny")
    if weather not in WEATHER_CHOICES:
        weather = "Sunny"
    return build_predictions(
        st.session_state.historical_sales,
        st.session_state.menu_items,
        st.session_state.model_bundle,
        st.session_state.selected_centre,
        st.session_state.selected_stall,
        st.session_state.selected_meal,
        st.session_state.selected_date,
        int(st.session_state.safety_buffer),
        weather,
        st.session_state.calendar_events,
    )


def records_for_selection(records, centre, stall, day, meal):
    if records is None or records.empty:
        return empty_daily()
    day_text = iso_date(day)
    mask = (
        (records["Date"] == day_text)
        & (records["Hawker_Centre"] == centre)
        & (records["Stall"] == stall)
        & (records["Meal_Period"] == meal)
    )
    return records.loc[mask].copy()


def build_staff_table(predictions, actual_records):
    """Join predictions with saved plates. Missing actuals stay as a dash."""
    saved = {}
    if actual_records is not None and not actual_records.empty:
        for _, row in actual_records.iterrows():
            saved[row["Item"]] = row

    display_rows = []
    for pred in predictions:
        actual = saved.get(pred["food_item"])
        if actual is None:
            prepared = DASH
            sold = DASH
            unsold = DASH
        else:
            prepared = int(actual["Prepared"])
            sold = int(actual["Sold"])
            unsold = prepared - sold
        historical = pred["historical_average"]
        display_rows.append(
            {
                "Food Item": pred["food_item"],
                "Historical Average": DASH if historical is None else int(historical),
                "ML Predicted Demand": int(pred["predicted"]),
                "Recommended Preparation": int(pred["recommended"]),
                "Actual Prepared": prepared,
                "Actual Sold": sold,
                "Unsold / Waste": unsold,
                "Prediction Method": pred["method"],
            }
        )
    frame = pd.DataFrame(display_rows, columns=PREDICTION_COLUMNS)
    # Keep dash columns as text so the table does not mix numbers and dashes.
    for column in ("Historical Average", "Actual Prepared", "Actual Sold", "Unsold / Waste"):
        frame[column] = frame[column].map(show_cell)
    frame["ML Predicted Demand"] = frame["ML Predicted Demand"].map(show_cell)
    frame["Recommended Preparation"] = frame["Recommended Preparation"].map(show_cell)
    return frame


def style_prediction_table(display_df):
    def paint(row):
        styles = [""] * len(row)
        index = {name: position for position, name in enumerate(row.index)}

        def put(column, css):
            styles[index[column]] = css

        put("Recommended Preparation", GREEN_CELL)
        prepared = number_or_none(row["Actual Prepared"])
        recommended = number_or_none(row["Recommended Preparation"])
        waste = number_or_none(row["Unsold / Waste"])
        if prepared is not None and recommended is not None and prepared > recommended:
            put("Actual Prepared", ORANGE_CELL)
        if waste is not None and waste > 0:
            put("Unsold / Waste", RED_CELL)
        method = str(row["Prediction Method"])
        if method.startswith("ML"):
            put("Prediction Method", GREEN_CELL)
        elif method.startswith("Average") or method.startswith("Mixed"):
            put("Prediction Method", ORANGE_CELL)
        else:
            put("Prediction Method", GREY_CELL)
        return styles

    return display_df.style.apply(paint, axis=1)


def explain_part(pred, part):
    name = pred["food_item"]
    base_method = part.get("base_method", part["method"])
    base = part.get("base_predicted", part["predicted"])
    change = ""
    if part.get("weather_changed") or part.get("calendar_changed"):
        bits = []
        if part.get("weather_changed"):
            bits.append(f"{part['weather']} × {part['weather_factor']:.2f}")
        if part.get("calendar_changed"):
            bits.append(f"{part['event_name']} × {part['event_factor']:.2f}")
        change = (
            f" The weather report and calendar then changed {base} to {part['predicted']} plates"
            f" ({', '.join(bits)})."
        )
    if base_method == "ML":
        return (
            f"{name} ({part['meal']}): ML. The forest used {part['history_rows']} past sales "
            f"and estimated {base} plates.{change}"
        )
    if base_method == "Average":
        return (
            f"{name} ({part['meal']}): Average, not ML. There are only {part['history_rows']} "
            f"past sales and we need {MIN_RECORDS_FOR_ML}. The average is {base} plates.{change}"
        )
    usual = pred.get("usual_demand", 0)
    if part["meal"] == "Full Day":
        basis = f"the usual daily demand of {nearest_whole_plate(usual)} plates"
    else:
        basis = f"about one third of the usual daily demand ({usual:g} divided by 3)"
    return (
        f"{name} ({part['meal']}): Baseline, not ML. This stall has no past sales for this dish "
        f"and meal, so we use {basis}.{change}"
    )


def selection_caption():
    chosen_day = iso_date(st.session_state.selected_date)
    weekday = DAY_NAMES[pd.to_datetime(chosen_day).dayofweek]
    return (
        f"{st.session_state.selected_centre} · {st.session_state.selected_stall} · "
        f"{chosen_day} ({weekday}) · {st.session_state.selected_meal} · "
        f"safety buffer {int(st.session_state.safety_buffer)}%"
    )


def collect_entry_rows(edited, centre, stall, day, meal):
    """Check the staff grid. Blank rows are skipped. Bad rows block the save."""
    good = []
    errors = []
    for _, row in edited.iterrows():
        item_name = " ".join(str(row["Food Item"]).strip().split())
        prepared_blank = is_blank(row["Prepared"])
        sold_blank = is_blank(row["Sold"])
        # Prepared starts as the recommendation. A dish is recorded once sold is entered.
        if sold_blank:
            continue
        if prepared_blank:
            errors.append(f"{item_name}: enter how many plates were prepared.")
            continue
        prepared = whole_plate(row["Prepared"])
        sold = whole_plate(row["Sold"])
        if prepared is None or sold is None:
            errors.append(f"{item_name}: use whole numbers, not decimals.")
            continue
        if prepared < 0 or sold < 0:
            errors.append(f"{item_name}: quantities cannot be negative.")
            continue
        if sold > prepared:
            errors.append(f"{item_name}: sold cannot be more than prepared.")
            continue
        good.append(
            {
                "Date": iso_date(day),
                "Hawker_Centre": centre,
                "Stall": stall,
                "Meal_Period": meal,
                "Item": item_name,
                "Prepared": prepared,
                "Sold": sold,
                "Notes": clean_note(row["Notes"])[:200],
            }
        )
    return good, errors

# ---------------------------------------------------------------------------
# Tab 1 — Staff Dashboard
# ---------------------------------------------------------------------------

def render_staff():
    show_notice("staff")
    banner("Staff Dashboard", "", GREEN)
    for problem in st.session_state.get("public_errors") or []:
        st.warning(problem)

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        centre = st.selectbox(
            "Hawker Centre",
            list(st.session_state.centres.keys()),
            key="selected_centre",
        )
    stall_options = st.session_state.centres.get(centre, [])
    if st.session_state.selected_stall not in stall_options and stall_options:
        st.session_state.selected_stall = stall_options[0]
    with c2:
        stall = st.selectbox("Stall", stall_options, key="selected_stall")
    now = singapore_now()
    if "clock_date" not in st.session_state:
        st.session_state.clock_date = now.date()
        st.session_state.selected_date = now.date()
        st.session_state.date_follows_clock = True
    elif st.session_state.get("date_follows_clock", True) and st.session_state.clock_date != now.date():
        st.session_state.clock_date = now.date()
        st.session_state.selected_date = now.date()
    with c3:
        chosen_date = st.date_input("Prediction date", key="selected_date")
    if chosen_date == now.date():
        st.session_state.date_follows_clock = True
        st.session_state.clock_date = now.date()
    else:
        st.session_state.date_follows_clock = False
    with c4:
        meal = st.selectbox("Meal period", st.session_state.meal_periods, key="selected_meal")
    with c5:
        st.slider(
            "Safety buffer %",
            min_value=0,
            max_value=30,
            key="safety_buffer",
        )

    weather_day = iso_date(chosen_date)
    place_key = centre + "|" + weather_day
    if not st.session_state.get("weather_manual"):
        ensure_place_weather(centre, weather_day)
        weather = st.session_state.get("weather_loaded_places", {}).get(place_key, "Sunny")
        phrase = st.session_state.get("weather_phrases", {}).get(place_key, "")
    else:
        weather = st.session_state.weather_report.get(weather_day, "Sunny")
        phrase = ""
    shown, active_label = forecast_for_now(phrase, chosen_date, now)
    if active_label in WEATHER_CHOICES:
        weather = active_label
    hour_label = render_hour_weather(centre)
    if (
        not st.session_state.get("weather_manual")
        and chosen_date == now.date()
        and hour_label in WEATHER_CHOICES
    ):
        weather = hour_label
    if weather not in WEATHER_CHOICES:
        weather = "Sunny"
    st.session_state.weather_report[weather_day] = weather
    area = st.session_state.get("weather_areas", {}).get(centre, "") or centre
    if hour_label:
        st.caption(
            f"The green box is the current hour. Cooking numbers for today use {hour_label}. "
            "Past hours already happened. Next hours are the forecast."
        )
    else:
        st.text(weather_report_line(area, shown or weather, weather))
    weather_error = st.session_state.weather_errors.get(place_key)
    loaded_places = st.session_state.get("weather_loaded_places", {})
    if weather_error and place_key not in loaded_places:
        st.warning(weather_error)

    predictions = current_predictions()
    actuals = records_for_selection(
        st.session_state.daily_records, centre, stall, chosen_date, meal
    )
    table = build_staff_table(predictions, actuals)

    if predictions:
        total_predicted = int(sum(item["predicted"] for item in predictions))
        total_recommended = int(sum(item["recommended"] for item in predictions))
    else:
        total_predicted = DASH
        total_recommended = DASH
    if actuals.empty:
        total_prepared = DASH
        total_unsold = DASH
        prepared_color = GREY
        unsold_color = GREY
    else:
        total_prepared = int(actuals["Prepared"].sum())
        total_unsold = int((actuals["Prepared"] - actuals["Sold"]).sum())
        prepared_color = GREEN
        unsold_color = RED if total_unsold > 0 else GREEN

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("Total predicted demand (plates)", total_predicted, GREEN)
    with k2:
        kpi_card("Total recommended preparation (plates)", total_recommended, GREEN_DARK)
    with k3:
        kpi_card("Total actual food prepared (plates)", total_prepared, prepared_color)
    with k4:
        kpi_card("Total actual unsold food (plates)", total_unsold, unsold_color)

    if predictions:
        st.dataframe(style_prediction_table(table), hide_index=True, height=320)

    render_rice_service(predictions, centre, stall, chosen_date, meal)

    st.subheader("Record Today's Food Preparation and Sales")
    if not predictions:
        return

    entry_rows = []
    saved_by_item = {row["Item"]: row for _, row in actuals.iterrows()}
    for item in predictions:
        saved = saved_by_item.get(item["food_item"])
        if saved is None:
            entry_rows.append(
                {
                    "Food Item": item["food_item"],
                    "Prepared": str(int(item["recommended"])),
                    "Sold": "",
                    "Notes": "",
                }
            )
        else:
            entry_rows.append(
                {
                    "Food Item": item["food_item"],
                    "Prepared": str(int(saved["Prepared"])),
                    "Sold": str(int(saved["Sold"])),
                    "Notes": saved.get("Notes", "") or "",
                }
            )
    entry_frame = pd.DataFrame(entry_rows)
    recommended_key = "|".join(str(int(item["recommended"])) for item in predictions)
    entry_key = "staff_entry_" + "|".join(
        [
            centre,
            stall,
            iso_date(chosen_date),
            meal,
            str(st.session_state.editor_version),
            recommended_key,
        ]
    )
    edited = st.data_editor(
        entry_frame,
        hide_index=True,
        disabled=["Food Item"],
        num_rows="fixed",
        key=entry_key,
        column_config={
            "Food Item": st.column_config.TextColumn("Food item"),
            "Prepared": st.column_config.TextColumn("Actual quantity prepared"),
            "Sold": st.column_config.TextColumn("Actual quantity sold"),
            "Notes": st.column_config.TextColumn("Notes (optional)"),
        },
    )
    if st.button("Save preparation and sales", type="primary"):
        good_rows, errors = collect_entry_rows(edited, centre, stall, chosen_date, meal)
        if errors:
            show_problem_list(errors)
            st.error("Nothing was saved. Fix the rows above and press Save again.")
        elif not good_rows:
            st.warning("Enter sold plates for at least one dish.")
        else:
            updates = count_matching_daily(st.session_state.daily_records, good_rows)
            st.session_state.daily_records = upsert_daily(st.session_state.daily_records, good_rows)
            st.session_state.editor_version += 1
            fresh = len(good_rows) - updates
            remember(
                "staff",
                "success",
                f"Saved {len(good_rows)} dish(es): {fresh} new and {updates} updated.",
            )
            st.rerun()

    st.download_button(
        "Download preparation and sales CSV",
        data=csv_bytes(st.session_state.daily_records),
        file_name="daily_preparation_sales.csv",
        mime="text/csv",
        key="download_daily_staff",
    )


def render_rice_service(predictions, centre, stall, day, meal):
    """Serve the small rice portion unless the customer asks for extra."""
    rice_items = [item for item in predictions if item.get("includes_rice")]
    if not rice_items:
        return
    small = int(st.session_state.rice_start_grams)
    extra = int(st.session_state.rice_standard_grams) - small
    extra_text = f"{extra} g" if extra > 0 else DASH
    st.subheader("Rice")
    left, right = st.columns(2)
    with left:
        kpi_card("Small portion (default)", f"{small} g", GREEN)
    with right:
        kpi_card("Extra if asked", extra_text, BLUE if extra > 0 else GREY)
    rows = []
    for item in rice_items:
        rows.append(
            {
                "Food item": item["food_item"],
                "Plates": int(item["recommended"]),
                "Serve": f"{small} g",
                "Extra if asked": extra_text,
                "Extra plates": 0,
            }
        )
    editor_key = "rice_extra_" + "|".join(
        [centre, stall, iso_date(day), meal, str(small), str(max(extra, 0))]
    )
    edited = st.data_editor(
        pd.DataFrame(rows),
        hide_index=True,
        disabled=["Food item", "Plates", "Serve", "Extra if asked"],
        num_rows="fixed",
        key=editor_key,
        column_config={
            "Extra plates": st.column_config.NumberColumn(
                "Extra plates",
                min_value=0,
                step=1,
                format="%d",
            ),
        },
    )
    asked = 0
    for value in edited["Extra plates"]:
        plates = whole_plate(value)
        if plates is not None and plates > 0:
            asked += plates
    if extra > 0:
        kpi_card("Extra rice", f"{asked * extra:,} g", BLUE)
