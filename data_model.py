"""The prediction brain for HawkerSmart.

Machine learning looks at previous sales and learns patterns.
It uses those patterns to estimate how much food customers may buy
in the future.

This file does not draw the screens. The modules under screens/ do that.
There is no database. Sales stay in a table that can be saved as a CSV file.
"""

import math

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

# Train only when we have enough past sales to learn from.
MIN_RECORDS_TO_TRAIN = 30

# Use machine learning for one dish only when this stall has enough
# past sales for that dish and that meal. Otherwise we use a fallback.
MIN_RECORDS_FOR_ML = 5

DAY_NAMES = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

# These four names are the normal meal choices. Extra names can be added later.
STANDARD_MEALS = ["Breakfast", "Lunch", "Dinner", "Full Day"]
PART_MEALS = ["Breakfast", "Lunch", "Dinner"]

# The model uses these text columns. Each one is turned into yes/no columns.
CATEGORY_COLUMNS = ["Hawker_Centre", "Stall", "Meal_Period", "Item"]

# The screens pass in a weather label and calendar events from public feeds, or from what the user typed.
# After the forest, average, or baseline guess, these multiply the number of plates.
WEATHER_CHOICES = ["Sunny", "Cloudy", "Rain", "Heavy rain", "Hot"]
WEATHER_FACTOR = {
    "Sunny": 1.00,
    "Cloudy": 0.95,
    "Rain": 0.85,
    "Heavy rain": 0.70,
    "Hot": 1.05,
}
# Rain and heavy rain keep people at home. Used with a public holiday.
RAINY_WEATHER = ("Rain", "Heavy rain")
# Extra cut when it is both raining and a public holiday.
RAINY_HOLIDAY_FACTOR = 0.80
WEATHER_REASON = {
    "Sunny": "A sunny day follows the normal pattern.",
    "Cloudy": "Some people stay home when the sky is cloudy.",
    "Rain": "Fewer people walk to the hawker centre in the rain.",
    "Heavy rain": "Many people stay indoors in heavy rain.",
    "Hot": "A hot day can bring a few more people out for a meal.",
}
EVENT_TYPES = ["Public holiday", "School holiday", "Festival", "Centre event"]
# School holiday does not change Saturday or Sunday. Weekends are already in the sales pattern.
# Public holidays close offices, so hawker sales fall. A rainy public holiday
# is quieter than a normal weekend. School holidays, festivals and centre
# events stay as smaller shifts around the learned weekend pattern.
EVENT_FACTOR = {
    "Public holiday": {"Breakfast": 0.75, "Lunch": 0.70, "Dinner": 0.80},
    "School holiday": {"Breakfast": 1.00, "Lunch": 0.90, "Dinner": 1.05},
    "Festival": {"Breakfast": 1.05, "Lunch": 1.08, "Dinner": 1.10},
    "Centre event": {"Breakfast": 1.00, "Lunch": 1.08, "Dinner": 1.12},
}

# Date columns the forest can learn from the sales file.
DATE_FEATURES = ["day_of_week", "is_weekend", "is_friday", "is_payday", "month"]

SALES_COLUMNS = [
    "Date",
    "Hawker_Centre",
    "Stall",
    "Meal_Period",
    "Item",
    "Sold",
    "Prepared",
]


def nearest_whole_plate(value):
    """Round to the nearest whole plate. A half plate rounds up."""
    if value is None or pd.isna(value):
        return None
    number = float(value)
    if number < 0:
        number = 0
    return int(math.floor(number + 0.5))


def recommended_plates(predicted_whole, safety_buffer_percent):
    """Cook a little extra, then round up so we never suggest part of a plate.

    Recommended preparation = predicted demand x (1 + safety buffer).
    Example: 86 plates and a 5% buffer become 91 plates.
    """
    predicted_whole = int(predicted_whole)
    buffer_fraction = float(safety_buffer_percent) / 100.0
    exact = predicted_whole * (1.0 + buffer_fraction)
    # Round to 6 decimal places first so 84.0000001 does not become 85.
    exact = round(exact, 6)
    return int(math.ceil(exact))


def canonical_meal(value):
    """Turn 'lunch' or 'Full day' into the standard label."""
    text = "" if value is None or (isinstance(value, float) and pd.isna(value)) else str(value)
    text = " ".join(text.strip().split())
    if text == "":
        return ""
    key = text.lower()
    aliases = {
        "breakfast": "Breakfast",
        "lunch": "Lunch",
        "dinner": "Dinner",
        "full day": "Full Day",
        "fullday": "Full Day",
        "all day": "Full Day",
        "all-day": "Full Day",
    }
    return aliases.get(key, text)


def _is_missing(value):
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _clean_text(value):
    if _is_missing(value):
        return ""
    return " ".join(str(value).strip().split())


def _parse_date(value):
    """Read a date. Year-first dates stay year-first. Other dates use day/month/year."""
    if _is_missing(value):
        return pd.NaT
    if isinstance(value, pd.Timestamp):
        return value
    text = str(value).strip()
    if text == "" or text.lower() in {"nan", "none", "nat"}:
        return pd.NaT
    # 2026-12-05 or 2026/12/05 starts with a 4-digit year.
    if len(text) >= 8 and text[:4].isdigit() and text[4] in "-/":
        return pd.to_datetime(text, errors="coerce", dayfirst=False)
    return pd.to_datetime(text, errors="coerce", dayfirst=True)


def standardise_sales_columns(raw_df):
    """Accept a few friendly header names and return a copy with standard headers."""
    renamed = {}
    for column in raw_df.columns:
        key = " ".join(str(column).strip().lower().replace("_", " ").split())
        aliases = {
            "date": "Date",
            "item": "Item",
            "food item": "Item",
            "food": "Item",
            "dish": "Item",
            "sold": "Sold",
            "quantity sold": "Sold",
            "qty sold": "Sold",
            "sales": "Sold",
            "prepared": "Prepared",
            "quantity prepared": "Prepared",
            "qty prepared": "Prepared",
            "hawker centre": "Hawker_Centre",
            "hawker center": "Hawker_Centre",
            "centre": "Hawker_Centre",
            "center": "Hawker_Centre",
            "stall": "Stall",
            "stall name": "Stall",
            "meal period": "Meal_Period",
            "meal": "Meal_Period",
            "period": "Meal_Period",
        }
        if key in aliases:
            renamed[column] = aliases[key]
    return raw_df.rename(columns=renamed).copy()


def clean_sales_dataframe(raw_df):
    """Check a sales table.

    Returns (clean_df, errors, warnings).
    Bad rows are listed in errors and are left out.
    Good rows stay. Missing stall or meal names get a clear default.
    """
    if raw_df is None:
        empty = pd.DataFrame(columns=SALES_COLUMNS)
        return empty, ["The sales table is empty."], []

    frame = standardise_sales_columns(raw_df)
    errors = []
    warnings = []

    required = ["Date", "Item", "Sold"]
    missing = [name for name in required if name not in frame.columns]
    if missing:
        empty = pd.DataFrame(columns=SALES_COLUMNS)
        errors.append(
            "The file needs these columns: Date, Item, Sold. Missing: "
            + ", ".join(missing)
            + "."
        )
        return empty, errors, warnings

    filled_defaults = []
    if "Hawker_Centre" not in frame.columns:
        frame["Hawker_Centre"] = "Not specified"
        filled_defaults.append("Hawker Centre (Not specified)")
    if "Stall" not in frame.columns:
        frame["Stall"] = "Not specified"
        filled_defaults.append("Stall (Not specified)")
    if "Meal_Period" not in frame.columns:
        frame["Meal_Period"] = "Full Day"
        filled_defaults.append("Meal Period (Full Day)")
    if "Prepared" not in frame.columns:
        frame["Prepared"] = np.nan

    if filled_defaults:
        warnings.append(
            "Some columns were missing, so these defaults were used: "
            + ", ".join(filled_defaults)
            + "."
        )

    clean_rows = []
    rounded_sold = 0
    for row_number, (_, row) in enumerate(frame.iterrows(), start=1):
        # Row 1 is the first data row under the header.
        row_label = f"Row {row_number}"
        item_name = _clean_text(row.get("Item"))
        centre_name = _clean_text(row.get("Hawker_Centre")) or "Not specified"
        stall_name = _clean_text(row.get("Stall")) or "Not specified"
        meal_name = canonical_meal(row.get("Meal_Period")) or "Full Day"

        parsed_date = _parse_date(row.get("Date"))
        if pd.isna(parsed_date) or item_name == "":
            if pd.isna(parsed_date) and item_name == "":
                errors.append(f"{row_label}: needs a date and a food item.")
            elif pd.isna(parsed_date):
                errors.append(f"{row_label} ({item_name}): the date could not be read.")
            else:
                errors.append(f"{row_label}: the food item name is empty.")
            continue

        sold_number = pd.to_numeric(row.get("Sold"), errors="coerce")
        if pd.isna(sold_number):
            errors.append(f"{row_label} ({item_name}): Sold must be a number.")
            continue
        if float(sold_number) < 0:
            errors.append(f"{row_label} ({item_name}): Sold cannot be negative.")
            continue

        whole_sold = nearest_whole_plate(sold_number)
        if abs(float(sold_number) - whole_sold) > 0.001:
            rounded_sold += 1

        prepared_raw = row.get("Prepared")
        prepared_number = pd.to_numeric(prepared_raw, errors="coerce")
        prepared_value = np.nan
        if _clean_text(prepared_raw) != "" and not pd.isna(prepared_raw):
            if pd.isna(prepared_number):
                errors.append(f"{row_label} ({item_name}): Prepared must be a number.")
                continue
            if float(prepared_number) < 0:
                errors.append(f"{row_label} ({item_name}): Prepared cannot be negative.")
                continue
            prepared_value = nearest_whole_plate(prepared_number)

        clean_rows.append(
            {
                "Date": parsed_date.strftime("%Y-%m-%d"),
                "Hawker_Centre": centre_name,
                "Stall": stall_name,
                "Meal_Period": meal_name,
                "Item": item_name,
                "Sold": int(whole_sold),
                "Prepared": prepared_value,
            }
        )

    if rounded_sold:
        warnings.append(
            f"{rounded_sold} sold quantities were rounded to the nearest whole plate."
        )

    clean_df = pd.DataFrame(clean_rows, columns=SALES_COLUMNS)
    if clean_df.empty and not errors:
        errors.append("The file has no sales rows.")
    return clean_df, errors, warnings


def load_sales_csv(path):
    """Read a sales CSV. Lines that start with # are notes, not data."""
    raw = pd.read_csv(path, comment="#", encoding="utf-8-sig")
    clean_df, errors, warnings = clean_sales_dataframe(raw)
    return clean_df, errors, warnings


def baseline_amount(usual_daily_demand, meal_period):
    """Turn the usual full-day demand into a fallback number.

    The menu stores one number for a whole day.
    Breakfast, Lunch and Dinner each use one third of that number.
    Full Day uses the whole number.
    """
    usual = 0 if usual_daily_demand is None or pd.isna(usual_daily_demand) else float(usual_daily_demand)
    if usual < 0:
        usual = 0
    if canonical_meal(meal_period) == "Full Day":
        return usual
    return usual / 3.0


def _history_slice(sales_df, hawker_centre, stall, meal_period, item_name):
    if sales_df is None or sales_df.empty:
        return sales_df.iloc[0:0] if sales_df is not None else pd.DataFrame(columns=SALES_COLUMNS)
    data = sales_df
    mask = (
        (data["Hawker_Centre"] == hawker_centre)
        & (data["Stall"] == stall)
        & (data["Meal_Period"] == meal_period)
        & (data["Item"] == item_name)
    )
    return data.loc[mask]


def average_sold(sales_df, hawker_centre, stall, meal_period, item_name):
    """Mean plates sold. Returns None when there are no matching rows."""
    subset = _history_slice(sales_df, hawker_centre, stall, meal_period, item_name)
    if subset is None or subset.empty:
        return None, 0
    return float(subset["Sold"].mean()), int(len(subset))


def _is_payday(day_number):
    """Salary window in Singapore: the last days of the month and the first two."""
    day_number = int(day_number)
    return day_number <= 2 or day_number >= 25


def _date_features(when):
    """Numbers the forest reads for one date."""
    moment = pd.to_datetime(when)
    weekday = int(moment.dayofweek)
    return {
        "day_of_week": weekday,
        "is_weekend": 1 if weekday >= 5 else 0,
        "is_friday": 1 if weekday == 4 else 0,
        "is_payday": 1 if _is_payday(moment.day) else 0,
        "month": int(moment.month),
    }


def _add_date_parts(sales_df):
    data = sales_df.copy()
    parsed = pd.to_datetime(data["Date"])
    data["day_of_week"] = parsed.dt.dayofweek
    data["is_weekend"] = (data["day_of_week"] >= 5).astype(int)
    data["is_friday"] = (data["day_of_week"] == 4).astype(int)
    data["is_payday"] = parsed.dt.day.map(lambda day: int(_is_payday(day)))
    data["month"] = parsed.dt.month
    return data


def _feature_column_names(categories):
    names = list(DATE_FEATURES)
    for column in CATEGORY_COLUMNS:
        for value in categories[column]:
            names.append(f"{column}={value}")
    return names


def _make_feature_frame(data, categories):
    """Turn dates and names into number columns the forest can read."""
    frame = pd.DataFrame(index=data.index)
    for name in DATE_FEATURES:
        frame[name] = data[name].astype(int)
    for column in CATEGORY_COLUMNS:
        values = data[column].astype(str)
        for category in categories[column]:
            frame[f"{column}={category}"] = (values == category).astype(int)
    return frame[_feature_column_names(categories)]


def train_demand_model(sales_df, n_trees):
    """Train a random forest, or refuse if there are not enough rows.

    A random forest is a group of simple decision trees.
    Each tree looks at past sales and makes a guess.
    The app averages those guesses.
    """
    clean_df, errors, _warnings = clean_sales_dataframe(sales_df)
    tree_count = int(n_trees)
    if tree_count < 10:
        tree_count = 10
    if tree_count > 300:
        tree_count = 300

    status = {
        "trained": False,
        "records_used": int(len(clean_df)),
        "trees": 0,
        "items_in_training": [],
        "message": "",
    }

    if len(clean_df) < MIN_RECORDS_TO_TRAIN:
        status["message"] = (
            f"The model is not trained. There are {len(clean_df)} sales rows, "
            f"and we need at least {MIN_RECORDS_TO_TRAIN}. "
            "HawkerSmart will use averages or your usual demand instead."
        )
        return None, status

    learning = _add_date_parts(clean_df)
    categories = {}
    for column in CATEGORY_COLUMNS:
        categories[column] = sorted(learning[column].astype(str).unique().tolist())

    features = _make_feature_frame(learning, categories)
    target = learning["Sold"].astype(float).to_numpy()

    model = RandomForestRegressor(
        n_estimators=tree_count,
        random_state=42,
        min_samples_leaf=2,
    )
    model.fit(features, target)

    bundle = {
        "model": model,
        "categories": categories,
        "records_used": int(len(clean_df)),
        "trees": tree_count,
    }
    status["trained"] = True
    status["trees"] = tree_count
    status["items_in_training"] = categories["Item"]
    status["message"] = (
        f"The model is trained and ready. It learned from {len(clean_df)} past sales "
        f"using {tree_count} trees."
    )
    # Training errors from bad rows are already excluded by clean_sales_dataframe.
    # Keep the message short. The upload screen shows row errors separately.
    if errors:
        status["message"] += f" {len(errors)} row(s) were skipped because they were not valid."
    return bundle, status


def _seen(bundle, column, value):
    return value in bundle["categories"][column]


def _predict_number(bundle, when, hawker_centre, stall, meal_period, item_name):
    """Ask the forest for one number. Return None if a name was not in training."""
    if bundle is None:
        return None
    if not _seen(bundle, "Hawker_Centre", hawker_centre):
        return None
    if not _seen(bundle, "Stall", stall):
        return None
    if not _seen(bundle, "Meal_Period", meal_period):
        return None
    if not _seen(bundle, "Item", item_name):
        return None

    row = _date_features(when)
    row.update(
        {
            "Hawker_Centre": hawker_centre,
            "Stall": stall,
            "Meal_Period": meal_period,
            "Item": item_name,
        }
    )
    frame = _make_feature_frame(pd.DataFrame([row]), bundle["categories"])
    guess = float(bundle["model"].predict(frame)[0])
    if guess < 0:
        guess = 0.0
    return guess


def _predict_single_meal(
    sales_df,
    bundle,
    hawker_centre,
    stall,
    meal_period,
    item_name,
    when,
    usual_daily_demand,
    weather,
    calendar_events,
):
    """Choose ML, Average, or Baseline for one meal. Never call a fallback ML.

    The weather report and calendar can then raise or lower that guess.
    The method name keeps the original word, then adds weather or calendar.
    """
    average, row_count = average_sold(sales_df, hawker_centre, stall, meal_period, item_name)
    ml_guess = None
    if row_count >= MIN_RECORDS_FOR_ML and bundle is not None:
        ml_guess = _predict_number(bundle, when, hawker_centre, stall, meal_period, item_name)

    if ml_guess is not None:
        base_method = "ML"
        raw = ml_guess
    elif average is not None:
        base_method = "Average"
        raw = average
    else:
        base_method = "Baseline"
        raw = baseline_amount(usual_daily_demand, meal_period)

    base_predicted = nearest_whole_plate(raw)
    influence = influence_for_meal(when, meal_period, weather, calendar_events)
    adjusted = (
        float(base_predicted)
        * influence["weather_factor"]
        * influence["event_factor"]
        * influence["scenario_factor"]
    )
    predicted = nearest_whole_plate(adjusted)
    if influence["rainy_holiday"]:
        weekend_level = weekend_average(
            sales_df, hawker_centre, stall, meal_period, item_name
        )
        if weekend_level is not None:
            cap = _below_weekend(weekend_level)
            if predicted > cap:
                predicted = cap
    historical = nearest_whole_plate(average) if average is not None else None
    return {
        "meal": meal_period,
        "predicted": int(predicted),
        "base_predicted": int(base_predicted),
        "base_method": base_method,
        "method": method_with_influences(base_method, influence),
        "history_rows": int(row_count),
        "historical_average": historical,
        "weather": influence["weather"],
        "weather_factor": influence["weather_factor"],
        "weather_changed": influence["weather_changed"],
        "event_name": influence["event_name"],
        "event_factor": influence["event_factor"],
        "calendar_changed": influence["calendar_changed"],
        "scenario_factor": influence["scenario_factor"],
        "rainy_holiday": influence["rainy_holiday"],
    }


def weekend_average(sales_df, hawker_centre, stall, meal_period, item_name):
    """Mean plates sold on Saturday and Sunday. None when there is no weekend history."""
    subset = _history_slice(sales_df, hawker_centre, stall, meal_period, item_name)
    if subset is None or subset.empty:
        return None
    weekend = subset.loc[pd.to_datetime(subset["Date"]).dt.dayofweek >= 5, "Sold"]
    if weekend.empty:
        return None
    return float(weekend.mean())


def _below_weekend(weekend_level):
    """A whole-plate count that is strictly under the weekend average."""
    weekend_plates = nearest_whole_plate(weekend_level)
    quieter = nearest_whole_plate(float(weekend_level) * 0.90)
    if quieter >= weekend_plates:
        quieter = weekend_plates - 1
    if quieter < 0:
        quieter = 0
    return int(quieter)


def _is_public_holiday(events):
    for event in events or []:
        if _clean_text(event.get("event_type")) == "Public holiday":
            return True
    return False


def matching_events(calendar_events, when):
    """Return calendar rows whose start and end cover this date."""
    day = pd.to_datetime(when).normalize()
    found = []
    for event in calendar_events or []:
        start = pd.to_datetime(event.get("start"), errors="coerce")
        end = pd.to_datetime(event.get("end"), errors="coerce")
        if pd.isna(start) or pd.isna(end):
            continue
        if start.normalize() <= day <= end.normalize():
            found.append(event)
    return found


def factor_for_event(event, meal_period, when):
    """How much one event changes one meal. 1.00 means no change."""
    kind = _clean_text(event.get("event_type"))
    meal_period = canonical_meal(meal_period) or "Lunch"
    if kind == "School holiday" and int(pd.to_datetime(when).dayofweek) >= 5:
        return 1.0
    table = EVENT_FACTOR.get(kind)
    if table is None:
        return 1.0
    if meal_period == "Full Day":
        return 1.0
    return float(table.get(meal_period, 1.0))


def choose_event(events, meal_period, when):
    """If several events fall on one day, use the one that changes demand the most."""
    best_name = ""
    best_factor = 1.0
    best_gap = 0.0
    for event in events:
        factor = factor_for_event(event, meal_period, when)
        gap = abs(factor - 1.0)
        if gap > best_gap + 0.0001:
            best_name = _clean_text(event.get("name")) or "Calendar event"
            best_factor = factor
            best_gap = gap
    return best_name, best_factor


def influence_for_meal(when, meal_period, weather, calendar_events):
    """Read the weather report and the calendar for one meal."""
    weather_name = _clean_text(weather)
    if weather_name not in WEATHER_FACTOR:
        weather_name = "Sunny"
    weather_factor = float(WEATHER_FACTOR[weather_name])
    events = matching_events(calendar_events, when)
    event_name, event_factor = choose_event(events, meal_period, when)
    rainy_holiday = weather_name in RAINY_WEATHER and _is_public_holiday(events)
    scenario_factor = RAINY_HOLIDAY_FACTOR if rainy_holiday else 1.0
    return {
        "weather": weather_name,
        "weather_factor": weather_factor,
        "weather_changed": abs(weather_factor - 1.0) > 0.001 or rainy_holiday,
        "event_name": event_name,
        "event_factor": float(event_factor),
        "calendar_changed": abs(float(event_factor) - 1.0) > 0.001 or rainy_holiday,
        "scenario_factor": float(scenario_factor),
        "rainy_holiday": rainy_holiday,
        "events": events,
    }


def method_with_influences(base_method, influence):
    """Keep Average and Baseline honest. Add weather or calendar only when they change the number."""
    tags = []
    if influence["weather_changed"]:
        tags.append("weather")
    if influence["calendar_changed"]:
        tags.append("calendar")
    if not tags:
        return base_method
    return base_method + " + " + " + ".join(tags)


def describe_day(when, meal_period, weather, calendar_events):
    """Short sentences a student can read aloud. One list, no screens."""
    meal_period = canonical_meal(meal_period) or "Lunch"
    influence = influence_for_meal(when, meal_period if meal_period != "Full Day" else "Lunch", weather, calendar_events)
    # Weather is the same for every meal, so read it once.
    weather_name = influence["weather"]
    weather_factor = WEATHER_FACTOR[weather_name]
    lines = []
    if abs(weather_factor - 1.0) < 0.001:
        lines.append(f"Weather report: {weather_name}. This does not change the estimate.")
    else:
        lines.append(
            f"Weather report: {weather_name}. {WEATHER_REASON[weather_name]} "
            f"Every estimate is multiplied by {weather_factor:.2f}."
        )
    if influence.get("rainy_holiday"):
        lines.append(
            "Rain on a public holiday keeps more people at home than a normal weekend, "
            f"so the estimate is also multiplied by {RAINY_HOLIDAY_FACTOR:.2f} "
            "and kept below the weekend average."
        )

    events = matching_events(calendar_events, when)
    if not events:
        lines.append("Calendar: no event on this date, so the calendar does not change the estimate.")
        return lines

    if meal_period == "Full Day":
        meals_to_describe = PART_MEALS
    else:
        meals_to_describe = [meal_period]

    for event in events:
        name = _clean_text(event.get("name")) or "Calendar event"
        kind = _clean_text(event.get("event_type")) or "Event"
        changes = []
        for one_meal in meals_to_describe:
            factor = factor_for_event(event, one_meal, when)
            if abs(factor - 1.0) > 0.001:
                changes.append(f"{one_meal} × {factor:.2f}")
        if not changes:
            if kind == "School holiday" and int(pd.to_datetime(when).dayofweek) >= 5:
                lines.append(
                    f"Calendar: {name} is a school holiday, but {DAY_NAMES[int(pd.to_datetime(when).dayofweek)]} "
                    "already follows the weekend pattern, so this event does not change the estimate."
                )
            else:
                lines.append(f"Calendar: {name} is listed, and it does not change this meal.")
        else:
            lines.append(
                f"Calendar: {name} is a {kind.lower()}. It changes the estimate ({', '.join(changes)})."
            )

    changing = []
    for event in events:
        if any(abs(factor_for_event(event, one_meal, when) - 1.0) > 0.001 for one_meal in meals_to_describe):
            changing.append(event)
    if len(changing) > 1:
        lines.append("Several events fall on this date. HawkerSmart uses the one that changes the plates the most.")
    return lines


def _combine_methods(methods):
    unique = []
    for method in methods:
        if method not in unique:
            unique.append(method)
    if len(unique) == 1:
        return unique[0]
    return "Mixed"


def build_predictions(
    sales_df,
    menu_items,
    model_bundle,
    hawker_centre,
    stall,
    meal_period,
    prediction_date,
    safety_buffer_percent,
    weather="Sunny",
    calendar_events=None,
):
    """Build one prediction for every switched-on menu item.

    Full Day adds Breakfast, Lunch and Dinner, then applies the safety buffer once.
    Weather and calendar events change the guess before that buffer is applied.
    """
    when = pd.to_datetime(prediction_date)
    meal_period = canonical_meal(meal_period) or "Lunch"
    if calendar_events is None:
        calendar_events = []
    results = []
    seen_names = set()

    for item in menu_items:
        if not item.get("enabled", True):
            continue
        name = _clean_text(item.get("name"))
        if name == "" or name in seen_names:
            continue
        seen_names.add(name)

        if meal_period == "Full Day":
            parts = []
            for part_meal in PART_MEALS:
                parts.append(
                    _predict_single_meal(
                        sales_df,
                        model_bundle,
                        hawker_centre,
                        stall,
                        part_meal,
                        name,
                        when,
                        item.get("usual_demand", 0),
                        weather,
                        calendar_events,
                    )
                )
            predicted = int(sum(part["predicted"] for part in parts))
            base_predicted = int(sum(part["base_predicted"] for part in parts))
            base_method = _combine_methods([part["base_method"] for part in parts])
            tags = []
            if any(part["weather_changed"] for part in parts):
                tags.append("weather")
            if any(part["calendar_changed"] for part in parts):
                tags.append("calendar")
            method = base_method if not tags else base_method + " + " + " + ".join(tags)
            history_rows = int(sum(part["history_rows"] for part in parts))
            known_averages = [
                part["historical_average"]
                for part in parts
                if part["historical_average"] is not None
            ]
            historical = int(sum(known_averages)) if known_averages else None
            event_name = ""
            event_factor = 1.0
        else:
            part = _predict_single_meal(
                sales_df,
                model_bundle,
                hawker_centre,
                stall,
                meal_period,
                name,
                when,
                item.get("usual_demand", 0),
                weather,
                calendar_events,
            )
            parts = [part]
            predicted = int(part["predicted"])
            base_predicted = int(part["base_predicted"])
            base_method = part["base_method"]
            method = part["method"]
            history_rows = int(part["history_rows"])
            historical = part["historical_average"]
            event_name = part["event_name"]
            event_factor = part["event_factor"]

        weather_name = parts[0]["weather"]
        weather_factor = parts[0]["weather_factor"]
        recommended = recommended_plates(predicted, safety_buffer_percent)
        results.append(
            {
                "food_item": name,
                "historical_average": historical,
                "predicted": predicted,
                "base_predicted": base_predicted,
                "recommended": recommended,
                "method": method,
                "base_method": base_method,
                "history_rows": history_rows,
                "includes_rice": bool(item.get("includes_rice", False)),
                "usual_demand": float(item.get("usual_demand", 0) or 0),
                "price": float(item.get("price", 0) or 0),
                "cost": float(item.get("cost", 0) or 0),
                "target_waste_percent": float(item.get("target_waste_percent", 10) or 0),
                "weather": weather_name,
                "weather_factor": weather_factor,
                "event_name": event_name,
                "event_factor": event_factor,
                "parts": parts,
            }
        )

    return results


def add_recorded_sales(historical_df, daily_df):
    """Copy recorded plates into the historical sales table.

    The same date, centre, stall, meal and item updates the old row.
    Returns (new_historical_df, added_count, updated_count).
    """
    base, _errors, _warnings = clean_sales_dataframe(historical_df)
    if daily_df is None or daily_df.empty:
        return base, 0, 0

    added = 0
    updated = 0
    working = base.copy()

    for _, row in daily_df.iterrows():
        sold_number = pd.to_numeric(row.get("Sold"), errors="coerce")
        if pd.isna(sold_number) or float(sold_number) < 0:
            continue
        prepared_number = pd.to_numeric(row.get("Prepared"), errors="coerce")
        prepared_value = np.nan
        if not pd.isna(prepared_number) and float(prepared_number) >= 0:
            prepared_value = nearest_whole_plate(prepared_number)

        new_row = {
            "Date": pd.to_datetime(row.get("Date")).strftime("%Y-%m-%d"),
            "Hawker_Centre": _clean_text(row.get("Hawker_Centre")) or "Not specified",
            "Stall": _clean_text(row.get("Stall")) or "Not specified",
            "Meal_Period": canonical_meal(row.get("Meal_Period")) or "Full Day",
            "Item": _clean_text(row.get("Item")),
            "Sold": int(nearest_whole_plate(sold_number)),
            "Prepared": prepared_value,
        }
        if new_row["Item"] == "":
            continue

        mask = (
            (working["Date"] == new_row["Date"])
            & (working["Hawker_Centre"] == new_row["Hawker_Centre"])
            & (working["Stall"] == new_row["Stall"])
            & (working["Meal_Period"] == new_row["Meal_Period"])
            & (working["Item"] == new_row["Item"])
        )
        if mask.any():
            working.loc[mask, "Sold"] = new_row["Sold"]
            working.loc[mask, "Prepared"] = new_row["Prepared"]
            updated += int(mask.sum())
        else:
            working = pd.concat([working, pd.DataFrame([new_row])], ignore_index=True)
            added += 1

    return working, added, updated


def check_formula_examples():
    """Check the preparation maths used in the project brief."""
    problems = []
    examples = [
        (86, 5, 91),
        (48, 5, 51),
        (32, 5, 34),
        (28, 5, 30),
        (42, 5, 45),
        (80, 5, 84),
        (100, 0, 100),
        (10, 30, 13),
    ]
    for predicted, buffer_percent, expected in examples:
        got = recommended_plates(predicted, buffer_percent)
        if got != expected:
            problems.append(
                f"{predicted} with {buffer_percent}% should be {expected}, got {got}."
            )
    return problems
