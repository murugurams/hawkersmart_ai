"""Settings screen: menu, sales history, model, centres, weather, and calendar."""

import pandas as pd
import plotly.express as px
import streamlit as st
from core import (
    _rename_columns,
    apply_centre_upload,
    apply_daily_upload,
    clean_centre_frame,
    clean_daily_frame,
    ensure_option,
    load_starting_sales,
    menu_frame_from_items,
    menu_items_from_frame,
    load_public_feeds,
    retrain_model,
    sales_template_frame,
    stall_waste_export,
)
from helpers import (
    BLUE,
    DASH,
    GREEN,
    GREEN_DARK,
    GREY,
    ORANGE,
    banner,
    csv_bytes,
    is_blank,
    iso_date,
    kpi_card,
    read_uploaded_table,
    remember,
    show_notice,
    show_problem_list,
    tidy_chart,
)
from data_model import (
    EVENT_TYPES,
    STANDARD_MEALS,
    WEATHER_CHOICES,
    add_recorded_sales,
    canonical_meal,
    check_formula_examples,
    clean_sales_dataframe,
)

# ---------------------------------------------------------------------------
# Tab 5 — Settings
# ---------------------------------------------------------------------------

def render_settings():
    show_notice("settings")
    banner("Settings", "", GREY)
    n1, n2, n3, n4 = st.columns(4)
    with n1:
        kpi_card("Menu dishes", len(st.session_state.menu_items), GREY)
    with n2:
        kpi_card("Historical sales rows", len(st.session_state.historical_sales), GREY)
    with n3:
        kpi_card("Preparation rows", len(st.session_state.daily_records), GREY)
    with n4:
        kpi_card("Centre reports", len(st.session_state.centre_waste_log), GREY)

    st.subheader("A. Menu Setup")
    edited_menu = st.data_editor(
        menu_frame_from_items(st.session_state.menu_items),
        num_rows="dynamic",
        hide_index=True,
        key=f"menu_editor_{st.session_state.menu_version}",
        column_config={
            "Food Item": st.column_config.TextColumn("Food item"),
            "Selling Price": st.column_config.NumberColumn("Selling price (S$)", min_value=0.0, step=0.1, format="%.2f"),
            "Preparation Cost": st.column_config.NumberColumn("Preparation cost (S$)", min_value=0.0, step=0.1, format="%.2f"),
            "Usual Daily Demand": st.column_config.NumberColumn("Usual daily demand (plates)", min_value=0, step=1),
            "Target Waste %": st.column_config.NumberColumn("Target waste %", min_value=0.0, max_value=100.0, step=1.0, format="%.1f"),
            "Includes Rice": st.column_config.CheckboxColumn("Includes rice"),
            "Enabled": st.column_config.CheckboxColumn("Enabled"),
        },
    )
    b1, b2, b3 = st.columns(3)
    with b1:
        save_menu = st.button("Save menu", type="primary")
    with b2:
        add_dish = st.button("Add a dish")
    with b3:
        remove_names = [name for name in edited_menu.get("Food Item", []) if not is_blank(name)]
        remove_options = remove_names or ["(none)"]
        ensure_option("remove_dish_choice", remove_options)
        remove_choice = st.selectbox("Dish to remove", remove_options, key="remove_dish_choice")
        remove_dish = st.button("Remove selected dish")

    if save_menu or add_dish or remove_dish:
        items, errors = menu_items_from_frame(edited_menu)
        if errors:
            show_problem_list(errors)
        elif remove_dish:
            items = [item for item in items if item["name"] != remove_choice]
            if not items:
                st.error("Keep at least one dish on the menu.")
            else:
                st.session_state.menu_items = items
                st.session_state.menu_version += 1
                remember("settings", "success", f"Removed {remove_choice}.")
                st.rerun()
        elif add_dish:
            existing = {item["name"] for item in items}
            new_name = "New dish"
            number = 2
            while new_name in existing:
                new_name = f"New dish {number}"
                number += 1
            items.append(
                {
                    "name": new_name,
                    "price": 3.50,
                    "cost": 1.50,
                    "usual_demand": 20,
                    "target_waste_percent": 10,
                    "includes_rice": False,
                    "enabled": True,
                }
            )
            st.session_state.menu_items = items
            st.session_state.menu_version += 1
            remember("settings", "success", f"Added {new_name}. Rename it, then press Save menu.")
            st.rerun()
        else:
            st.session_state.menu_items = items
            st.session_state.menu_version += 1
            remember("settings", "success", "Menu saved.")
            st.rerun()

    d1, d2 = st.columns(2)
    with d1:
        st.download_button(
            "Download menu CSV",
            data=csv_bytes(menu_frame_from_items(st.session_state.menu_items)),
            file_name="menu_configuration.csv",
            mime="text/csv",
            key="download_menu",
        )
    with d2:
        menu_file = st.file_uploader(
        "Upload a menu CSV to restore it",
        type=["csv"],
        key=f"upload_menu_{st.session_state.menu_upload_version}",
    )
    if menu_file is not None:
        raw_menu = read_uploaded_table(menu_file)
        if raw_menu is not None:
            renamed = _rename_columns(
                raw_menu,
                {
                    "food item": "Food Item",
                    "name": "Food Item",
                    "item": "Food Item",
                    "selling price": "Selling Price",
                    "price": "Selling Price",
                    "preparation cost": "Preparation Cost",
                    "cost": "Preparation Cost",
                    "usual daily demand": "Usual Daily Demand",
                    "usual demand": "Usual Daily Demand",
                    "target waste %": "Target Waste %",
                    "target waste percent": "Target Waste %",
                    "includes rice": "Includes Rice",
                    "enabled": "Enabled",
                },
            )
            restored, menu_errors = menu_items_from_frame(renamed)
            show_problem_list(menu_errors)
            if restored and st.button("Replace the menu with this file", type="primary"):
                st.session_state.menu_items = restored
                st.session_state.menu_version += 1
                st.session_state.menu_upload_version += 1
                remember("settings", "success", f"Menu replaced with {len(restored)} dish(es).")
                st.rerun()

    st.subheader("Smaller first rice portion")
    left, right = st.columns(2)
    with left:
        standard = st.number_input(
            "Standard rice portion (grams)",
            min_value=50,
            max_value=500,
            step=10,
            key="rice_standard_grams",
        )
    with right:
        small = st.number_input(
            "Small rice portion (grams)",
            min_value=50,
            max_value=500,
            step=10,
            key="rice_start_grams",
        )
    extra = int(standard) - int(small)
    rice_plates = sum(
        int(item["usual_demand"])
        for item in st.session_state.menu_items
        if item.get("includes_rice") and item.get("enabled", True)
    )
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        kpi_card("Standard quantity", f"{int(standard)} g", BLUE)
    with m2:
        kpi_card("Small portion", f"{int(small)} g", GREEN)
    with m3:
        kpi_card("Extra if asked", f"{extra} g" if extra > 0 else DASH, GREEN_DARK if extra > 0 else ORANGE)
    with m4:
        if extra > 0 and rice_plates > 0:
            saving_text = f"{rice_plates * extra:,} g"
        else:
            saving_text = DASH
        kpi_card("Potential rice saving (estimate)", saving_text, GREEN)

    st.subheader("B. Historical Sales Data")
    if st.session_state.data_source == "sample":
        st.warning("This is demo data")
    if st.session_state.sample_load_errors and st.session_state.data_source == "sample":
        show_problem_list(st.session_state.sample_load_errors)

    sales = st.session_state.historical_sales
    if not sales.empty:
        st.dataframe(sales.head(8), hide_index=True)
        average = sales.groupby("Item", as_index=False)["Sold"].mean()
        average["Sold"] = average["Sold"].round(1)
        fig = px.bar(average, x="Item", y="Sold", color_discrete_sequence=[GREEN])
        st.plotly_chart(
            tidy_chart(fig, "Average sold by food item in the sales file", "Average plates", "Food item"),
            key="history_average_chart",
        )

    h1, h2 = st.columns(2)
    with h1:
        st.download_button(
            "Download historical sales CSV",
            data=csv_bytes(sales),
            file_name="historical_sales.csv",
            mime="text/csv",
            key="download_history",
        )
    with h2:
        st.download_button(
            "Download a CSV template",
            data=csv_bytes(sales_template_frame()),
            file_name="historical_sales_template.csv",
            mime="text/csv",
            key="download_template",
        )

    history_file = st.file_uploader(
        "Upload historical sales CSV",
        type=["csv"],
        key=f"upload_history_{st.session_state.history_upload_version}",
    )
    if history_file is not None:
        raw_history = read_uploaded_table(history_file)
        if raw_history is not None:
            clean_sales, sales_errors, sales_warnings = clean_sales_dataframe(raw_history)
            show_problem_list(sales_errors, sales_warnings)
            if not clean_sales.empty:
                st.success(f"{len(clean_sales)} row(s) look usable.")
                st.dataframe(clean_sales.head(8), hide_index=True)
                r1, r2 = st.columns(2)
                with r1:
                    replace_sales = st.button("Replace current sales with this file", type="primary")
                with r2:
                    add_sales = st.button("Add these rows to the current sales")
                if replace_sales or add_sales:
                    if replace_sales:
                        st.session_state.historical_sales = clean_sales
                        st.session_state.data_source = "uploaded"
                    else:
                        merged, added, updated = add_recorded_sales(
                            st.session_state.historical_sales, clean_sales
                        )
                        st.session_state.historical_sales = merged
                        st.session_state.data_source = "mixed"
                        st.session_state.notice = None
                        remember(
                            "settings",
                            "success",
                            f"Added {added} row(s) and updated {updated}. The model was trained again.",
                        )
                    retrain_model()
                    if replace_sales:
                        remember(
                            "settings",
                            "success",
                            f"Sales file replaced with {len(clean_sales)} row(s). The model was trained again.",
                        )
                    st.session_state.history_upload_version += 1
                    st.rerun()

    if st.button("Add recorded sales to the history and train again"):
        if st.session_state.daily_records.empty:
            st.warning("Save prepared and sold plates on the Staff Dashboard first.")
        else:
            merged, added, updated = add_recorded_sales(
                st.session_state.historical_sales,
                st.session_state.daily_records,
            )
            st.session_state.historical_sales = merged
            st.session_state.data_source = "mixed"
            retrain_model()
            remember(
                "settings",
                "success",
                f"History now includes the recorded sales ({added} added, {updated} updated). The model was trained again.",
            )
            st.rerun()

    reload_ok = st.checkbox(
        "I want to replace the current sales table with the practice file",
        key=f"confirm_reload_{st.session_state.reload_version}",
    )
    if st.button("Load the demonstration sales file again"):
        if not reload_ok:
            st.error("Tick the box first so the practice file is not loaded by accident.")
        else:
            fresh_sales, fresh_errors, _warnings = load_starting_sales()
            st.session_state.historical_sales = fresh_sales
            st.session_state.sample_load_errors = fresh_errors
            st.session_state.data_source = "sample"
            st.session_state.reload_version += 1
            retrain_model()
            remember("settings", "success", "The demonstration sales file is loaded again and the model was trained.")
            st.rerun()

    st.subheader("C. ML Configuration")
    tree_count = st.slider(
        "Number of Random Forest trees",
        min_value=20,
        max_value=200,
        step=10,
        key="ml_n_trees",
    )
    status = st.session_state.model_status
    st.write(f"Training status: {'Trained' if status.get('trained') else 'Not trained'}.")
    st.write(f"Records used: {status.get('records_used', 0)}.")
    st.write(f"Trees in the current model: {status.get('trees', 0)}.")
    items = status.get("items_in_training") or []
    st.write("Food items in the training data: " + (", ".join(items) if items else "none") + ".")
    if st.button("Train model", type="primary"):
        retrain_model()
        remember("settings", "success", st.session_state.model_status["message"])
        st.rerun()
    if st.button("Check the preparation formula"):
        problems = check_formula_examples()
        if problems:
            show_problem_list(problems)
        else:
            st.success("The formula checks passed.")

    st.subheader("D. Hawker Centre Setup")
    centre_rows = []
    for centre_name, stalls in st.session_state.centres.items():
        for stall_name in stalls:
            centre_rows.append({"Hawker Centre": centre_name, "Stall": stall_name})
    st.dataframe(pd.DataFrame(centre_rows), hide_index=True)
    st.write("Meal periods: " + ", ".join(st.session_state.meal_periods) + ".")

    version = st.session_state.form_version
    new_centre = st.text_input("New hawker centre name", key=f"new_centre_{version}")
    first_stall = st.text_input("First stall at that centre", key=f"first_stall_{version}")
    if st.button("Add hawker centre"):
        centre_name = " ".join(new_centre.split())
        stall_name = " ".join(first_stall.split())
        if centre_name == "" or stall_name == "":
            st.error("Type both a centre name and a first stall.")
        elif centre_name in st.session_state.centres:
            st.error("That centre is already in the list.")
        else:
            st.session_state.centres[centre_name] = [stall_name]
            st.session_state.form_version += 1
            remember("settings", "success", f"Added {centre_name} with {stall_name}.")
            st.rerun()

    centre_names = list(st.session_state.centres.keys())
    ensure_option("add_stall_centre", centre_names)
    add_to_centre = st.selectbox(
        "Add a stall to this centre",
        centre_names,
        key="add_stall_centre",
    )
    new_stall = st.text_input("New stall name", key=f"new_stall_{version}")
    if st.button("Add stall"):
        stall_name = " ".join(new_stall.split())
        if stall_name == "":
            st.error("Type a stall name.")
        elif stall_name in st.session_state.centres[add_to_centre]:
            st.error("That stall is already at this centre.")
        else:
            st.session_state.centres[add_to_centre].append(stall_name)
            st.session_state.form_version += 1
            remember("settings", "success", f"Added {stall_name} to {add_to_centre}.")
            st.rerun()

    ensure_option("remove_centre_name", centre_names)
    remove_centre_name = st.selectbox(
        "Centre to edit",
        centre_names,
        key="remove_centre_name",
    )
    stall_options = st.session_state.centres[remove_centre_name]
    ensure_option("remove_stall_name", stall_options)
    remove_stall_name = st.selectbox(
        "Stall to remove",
        stall_options,
        key="remove_stall_name",
    )
    z1, z2 = st.columns(2)
    with z1:
        if st.button("Remove selected stall"):
            stalls = st.session_state.centres[remove_centre_name]
            if len(stalls) <= 1:
                st.error("A centre needs at least one stall. Add another stall before removing this one.")
            else:
                stalls.remove(remove_stall_name)
                remember("settings", "success", f"Removed {remove_stall_name}.")
                st.rerun()
    with z2:
        if st.button("Remove selected centre"):
            if len(st.session_state.centres) <= 1:
                st.error("Keep at least one hawker centre.")
            else:
                del st.session_state.centres[remove_centre_name]
                remember("settings", "success", f"Removed {remove_centre_name}.")
                st.rerun()

    new_meal = st.text_input("New meal period", key=f"new_meal_{version}")
    if st.button("Add meal period"):
        meal_name = canonical_meal(new_meal)
        if meal_name not in STANDARD_MEALS and meal_name != "":
            meal_name = meal_name.title()
        if meal_name == "":
            st.error("Type a meal name.")
        elif meal_name in st.session_state.meal_periods:
            st.error("That meal period is already in the list.")
        else:
            st.session_state.meal_periods.append(meal_name)
            st.session_state.form_version += 1
            remember("settings", "success", f"Added the meal period {meal_name}.")
            st.rerun()

    custom_meals = [meal for meal in st.session_state.meal_periods if meal not in STANDARD_MEALS]
    if custom_meals:
        drop_meal = st.selectbox("Custom meal to remove", custom_meals, key="drop_meal")
        if st.button("Remove custom meal period"):
            st.session_state.meal_periods.remove(drop_meal)
            remember("settings", "success", f"Removed {drop_meal}. Breakfast, Lunch, Dinner and Full Day stay.")
            st.rerun()

    st.text_input("Default operator name", key="default_operator")
    st.text_area("Reporting note", key="centre_note", height=80)

    st.markdown("**Bring back saved records**")
    #st.caption(SESSION_WARNING)
    p1, p2 = st.columns(2)
    with p1:
        st.download_button(
            "Download preparation and sales CSV",
            data=csv_bytes(st.session_state.daily_records),
            file_name="daily_preparation_sales.csv",
            mime="text/csv",
            key="download_daily_settings",
        )
    with p2:
        st.download_button(
            "Download stall-level waste CSV",
            data=csv_bytes(stall_waste_export(st.session_state.daily_records)),
            file_name="stall_waste.csv",
            mime="text/csv",
            key="download_stall_settings",
        )

    daily_file = st.file_uploader(
        "Upload preparation and sales CSV (or a stall-waste CSV)",
        type=["csv"],
        key=f"upload_daily_{st.session_state.daily_upload_version}",
    )
    if daily_file is not None:
        raw_daily = read_uploaded_table(daily_file)
        if raw_daily is not None:
            clean_daily, daily_errors, daily_warnings = clean_daily_frame(raw_daily)
            show_problem_list(daily_errors, daily_warnings)
            if not clean_daily.empty:
                st.success(f"{len(clean_daily)} preparation row(s) look usable.")
                st.dataframe(clean_daily.head(8), hide_index=True)
                u1, u2 = st.columns(2)
                with u1:
                    replace_daily = st.button("Replace preparation records with this file", type="primary")
                with u2:
                    add_daily = st.button("Add these preparation rows")
                if replace_daily or add_daily:
                    apply_daily_upload(clean_daily, "replace" if replace_daily else "add")
                    st.session_state.daily_upload_version += 1
                    remember("settings", "success", f"Preparation records restored ({len(clean_daily)} row(s) in the file).")
                    st.rerun()

    st.download_button(
        "Download centre-wide waste CSV",
        data=csv_bytes(st.session_state.centre_waste_log),
        file_name="centre_waste_reports.csv",
        mime="text/csv",
        key="download_centre_settings",
    )
    centre_file = st.file_uploader(
        "Upload centre-wide waste CSV",
        type=["csv"],
        key=f"upload_centre_{st.session_state.centre_upload_version}",
    )
    if centre_file is not None:
        raw_centre = read_uploaded_table(centre_file)
        if raw_centre is not None:
            clean_centre, centre_errors, centre_warnings = clean_centre_frame(raw_centre)
            show_problem_list(centre_errors, centre_warnings)
            if not clean_centre.empty:
                st.success(f"{len(clean_centre)} centre report(s) look usable.")
                st.dataframe(clean_centre.head(8), hide_index=True)
                c1, c2 = st.columns(2)
                with c1:
                    replace_centre = st.button("Replace centre reports with this file", type="primary")
                with c2:
                    add_centre = st.button("Add these centre reports")
                if replace_centre or add_centre:
                    apply_centre_upload(clean_centre, "replace" if replace_centre else "add")
                    st.session_state.centre_upload_version += 1
                    remember("settings", "success", "Centre waste reports restored. They stay separate from stall plates.")
                    st.rerun()

    render_weather_and_calendar()


def render_weather_and_calendar():
    """Let the user edit the weather report and the calendar that change demand."""
    st.subheader("E. Weather report and calendar")
    for problem in st.session_state.get("public_errors") or []:
        st.warning(problem)
    if st.button("Reload public holidays and weather"):
        holiday_count, weather_count = load_public_feeds()
        remember(
            "settings",
            "success",
            f"Loaded {holiday_count} public holiday(s) and {weather_count} forecast day(s).",
        )
        st.rerun()

    source_names = {"NEA": "National Environment Agency", "Open-Meteo": "Open-Meteo"}
    weather_rows = []
    if st.session_state.get("weather_manual"):
        for day, name in sorted(st.session_state.weather_report.items()):
            weather_rows.append(
                {
                    "Hawker Centre": "",
                    "Area": "",
                    "Date": day,
                    "Weather": name,
                    "Forecast": name,
                    "Source": "Typed in the app",
                }
            )
    else:
        for key, name in sorted(st.session_state.get("weather_loaded_places", {}).items()):
            centre_name, day = key.split("|", 1)
            source = st.session_state.weather_sources.get(key, "")
            weather_rows.append(
                {
                    "Hawker Centre": centre_name,
                    "Area": st.session_state.weather_areas.get(centre_name, ""),
                    "Date": day,
                    "Weather": name,
                    "Forecast": st.session_state.get("weather_phrases", {}).get(key, name),
                    "Source": source_names.get(source, "Typed in the app"),
                }
            )
    weather_table = pd.DataFrame(
        weather_rows,
        columns=["Hawker Centre", "Area", "Date", "Weather", "Forecast", "Source"],
    )
    st.write("Saved weather report")
    if not weather_table.empty:
        st.dataframe(weather_table, hide_index=True)
    download_weather = weather_table.drop(columns=["Source"])
    st.download_button(
        "Download weather report CSV",
        data=csv_bytes(download_weather),
        file_name="weather_report.csv",
        mime="text/csv",
        key="download_weather",
    )
    weather_file = st.file_uploader(
        "Upload a weather report CSV",
        type=["csv"],
        key=f"upload_weather_{st.session_state.get('weather_upload_version', 0)}",
    )
    if weather_file is not None:
        raw_weather = read_uploaded_table(weather_file)
        if raw_weather is not None:
            clean_weather, weather_errors = clean_weather_frame(raw_weather)
            show_problem_list(weather_errors)
            if clean_weather:
                st.success(f"{len(clean_weather)} weather row(s) look usable.")
                if st.button("Replace the weather report with this file", type="primary"):
                    st.session_state.weather_report = clean_weather
                    st.session_state.weather_manual = True
                    st.session_state.weather_loaded_places = {}
                    for state_key in list(st.session_state.keys()):
                        if str(state_key).startswith("staff_weather_"):
                            del st.session_state[state_key]
                    st.session_state.weather_upload_version = st.session_state.get("weather_upload_version", 0) + 1
                    remember("settings", "success", "Weather report replaced. The Staff Dashboard will use it.")
                    st.rerun()

    event_rows = [
        {
            "Event": event["name"],
            "Type": event["event_type"],
            "Start": event["start"],
            "End": event["end"],
            "Source": "Ministry of Manpower" if event.get("source") == "MOM" else "Typed in the app",
        }
        for event in st.session_state.calendar_events
    ]
    event_table = pd.DataFrame(event_rows, columns=["Event", "Type", "Start", "End", "Source"])
    st.write("Calendar events")
    st.dataframe(event_table, hide_index=True)
    st.download_button(
        "Download calendar CSV",
        data=csv_bytes(pd.DataFrame(event_rows, columns=["Event", "Type", "Start", "End"])),
        file_name="calendar_events.csv",
        mime="text/csv",
        key="download_calendar",
    )

    st.write("Add a calendar event")
    a1, a2 = st.columns(2)
    with a1:
        new_event_name = st.text_input("Event name", key="new_event_name")
        new_event_start = st.date_input("Event start", key="new_event_start")
    with a2:
        new_event_type = st.selectbox("Event type", EVENT_TYPES, key="new_event_type")
        new_event_end = st.date_input("Event end", key="new_event_end")
    if st.button("Add calendar event"):
        added, problem = add_calendar_event(
            new_event_name, new_event_type, new_event_start, new_event_end
        )
        if problem:
            st.error(problem)
        else:
            remember("settings", "success", f"Added {added}. The Staff Dashboard will use it.")
            st.rerun()

    if st.session_state.calendar_events:
        labels = [
            f"{event['name']} ({event['start']} to {event['end']})"
            for event in st.session_state.calendar_events
        ]
        remove_label = st.selectbox("Event to remove", labels, key="remove_event_choice")
        if st.button("Remove selected event"):
            index = labels.index(remove_label)
            removed = st.session_state.calendar_events.pop(index)
            remember("settings", "success", f"Removed {removed['name']}.")
            st.rerun()

    calendar_file = st.file_uploader(
        "Upload a calendar CSV",
        type=["csv"],
        key=f"upload_calendar_{st.session_state.get('calendar_upload_version', 0)}",
    )
    if calendar_file is not None:
        raw_calendar = read_uploaded_table(calendar_file)
        if raw_calendar is not None:
            clean_events, calendar_errors = clean_calendar_frame(raw_calendar)
            show_problem_list(calendar_errors)
            if clean_events:
                st.success(f"{len(clean_events)} calendar event(s) look usable.")
                if st.button("Replace the calendar with this file", type="primary"):
                    st.session_state.calendar_events = clean_events
                    st.session_state.calendar_upload_version = st.session_state.get("calendar_upload_version", 0) + 1
                    remember("settings", "success", "Calendar replaced. The Staff Dashboard will use it.")
                    st.rerun()


def add_calendar_event(name, event_type, start, end):
    """Add one event. Returns (name, error). Error is an empty string when the add worked."""
    clean_name = " ".join(str(name).split())
    if clean_name == "":
        return "", "Type an event name."
    if event_type not in EVENT_TYPES:
        return "", "Choose a known event type."
    start_text = iso_date(start)
    end_text = iso_date(end)
    if end_text < start_text:
        return "", "The end date cannot be before the start date."
    st.session_state.calendar_events.append(
        {
            "name": clean_name[:80],
            "event_type": event_type,
            "start": start_text,
            "end": end_text,
        }
    )
    return clean_name, ""


def clean_weather_frame(raw_df):
    """Check an uploaded weather report. Returns (date_to_weather, errors)."""
    if raw_df is None or raw_df.empty:
        return {}, ["The weather file is empty."]
    renamed = {}
    for column in raw_df.columns:
        key = " ".join(str(column).strip().lower().replace("_", " ").split())
        if key == "date":
            renamed[column] = "Date"
        elif key == "weather":
            renamed[column] = "Weather"
    frame = raw_df.rename(columns=renamed)
    errors = []
    if "Date" not in frame.columns or "Weather" not in frame.columns:
        return {}, ["The weather file needs Date and Weather columns."]
    report = {}
    for row_number, (_, row) in enumerate(frame.iterrows(), start=2):
        parsed = pd.to_datetime(row.get("Date"), errors="coerce")
        if pd.isna(parsed):
            errors.append(f"Row {row_number}: the date could not be read.")
            continue
        weather = " ".join(str(row.get("Weather", "")).strip().split())
        if weather not in WEATHER_CHOICES:
            errors.append(
                f"Row {row_number}: weather must be one of {', '.join(WEATHER_CHOICES)}."
            )
            continue
        report[parsed.strftime("%Y-%m-%d")] = weather
    if not report and not errors:
        errors.append("The weather file has no usable rows.")
    return report, errors


def clean_calendar_frame(raw_df):
    """Check an uploaded calendar. Returns (events, errors)."""
    if raw_df is None or raw_df.empty:
        return [], ["The calendar file is empty."]
    renamed = {}
    for column in raw_df.columns:
        key = " ".join(str(column).strip().lower().replace("_", " ").split())
        aliases = {
            "event": "Event",
            "name": "Event",
            "type": "Type",
            "event type": "Type",
            "start": "Start",
            "end": "End",
        }
        if key in aliases:
            renamed[column] = aliases[key]
    frame = raw_df.rename(columns=renamed)
    missing = [name for name in ("Event", "Type", "Start", "End") if name not in frame.columns]
    if missing:
        return [], ["The calendar file needs Event, Type, Start and End. Missing: " + ", ".join(missing) + "."]
    events = []
    errors = []
    for row_number, (_, row) in enumerate(frame.iterrows(), start=2):
        name = " ".join(str(row.get("Event", "")).strip().split())
        kind = " ".join(str(row.get("Type", "")).strip().split())
        start = pd.to_datetime(row.get("Start"), errors="coerce")
        end = pd.to_datetime(row.get("End"), errors="coerce")
        if name == "" or name.lower() == "nan":
            errors.append(f"Row {row_number}: the event name is missing.")
            continue
        if kind not in EVENT_TYPES:
            errors.append(f"Row {row_number}: type must be one of {', '.join(EVENT_TYPES)}.")
            continue
        if pd.isna(start) or pd.isna(end):
            errors.append(f"Row {row_number}: the start or end date could not be read.")
            continue
        if end < start:
            errors.append(f"Row {row_number}: the end date is before the start date.")
            continue
        events.append(
            {
                "name": name[:80],
                "event_type": kind,
                "start": start.strftime("%Y-%m-%d"),
                "end": end.strftime("%Y-%m-%d"),
            }
        )
    if not events and not errors:
        errors.append("The calendar file has no usable rows.")
    return events, errors
