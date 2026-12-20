"""Public Singapore data for holidays and weather.

Public holidays come from the Ministry of Manpower list on data.gov.sg.
Today's weather is the National Environment Agency forecast for the area
nearest to that hawker centre's address. A later date uses Open-Meteo
at the same coordinates.
"""

import json
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

HOLIDAY_URL = (
    "https://data.gov.sg/api/action/datastore_search?resource_id=d_8ef23381f9417e4d4254ee8b4dcdb176&limit=500"
)
NEA_24H_URL = "https://api-open.data.gov.sg/v2/real-time/api/twenty-four-hr-forecast"
NEA_4DAY_URL = "https://api-open.data.gov.sg/v2/real-time/api/four-day-outlook"
NEA_2HR_URL = "https://api-open.data.gov.sg/v2/real-time/api/two-hr-forecast"
HAWKER_DATASET = "d_4a086da0a5553be1d89383cd90d07ecd"
OPEN_METEO_FORECAST = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
SINGAPORE_LATITUDE = 1.3521
SINGAPORE_LONGITUDE = 103.8198
HOT_CELSIUS = 34
SINGAPORE = timezone(timedelta(hours=8))

# Used only for demo purpose
FALLBACK_PLACES = (
    {
        "name": "Maxwell Food Centre",
        "address": "1, Kadayanallur Street, Singapore 069184",
        "latitude": 1.280331,
        "longitude": 103.844747,
    },
    {
        "name": "Newton Food Centre",
        "address": "500, Clemenceau Ave North, Singapore 229495",
        "latitude": 1.311916,
        "longitude": 103.839570,
    },
        {
        "name": "East Coast at Madras Square",
        "address": "601 Cathedral Road, Chennai, Tamil Nadu 600006",
        "latitude": 13.046603,
        "longitude":  80.254876,
    },
)

_places_cache = None
_areas_cache = None
_day_cache = None
_hour_cache = {}

# 24-hour forecast regions for the town areas used by the 2-hour forecast.
AREA_REGION = {
    "Ang Mo Kio": "central",
    "Bishan": "central",
    "Bukit Timah": "central",
    "Geylang": "central",
    "Kallang": "central",
    "Novena": "central",
    "Tanglin": "central",
    "Toa Payoh": "central",
    "Bedok": "east",
    "Changi": "east",
    "Hougang": "east",
    "Marine Parade": "east",
    "Pasir Ris": "east",
    "Paya Lebar": "east",
    "Pulau Tekong": "east",
    "Pulau Ubin": "east",
    "Punggol": "east",
    "Sengkang": "east",
    "Serangoon": "east",
    "Tampines": "east",
    "Central Water Catchment": "north",
    "Lim Chu Kang": "north",
    "Mandai": "north",
    "Seletar": "north",
    "Sembawang": "north",
    "Sungei Kadut": "north",
    "Woodlands": "north",
    "Yishun": "north",
    "Bukit Merah": "south",
    "City": "south",
    "Queenstown": "south",
    "Sentosa": "south",
    "Southern Islands": "south",
    "Boon Lay": "west",
    "Bukit Batok": "west",
    "Bukit Panjang": "west",
    "Choa Chu Kang": "west",
    "Clementi": "west",
    "Jalan Bahar": "west",
    "Jurong East": "west",
    "Jurong Island": "west",
    "Jurong West": "west",
    "Pioneer": "west",
    "Tengah": "west",
    "Tuas": "west",
    "Western Islands": "west",
    "Western Water Catchment": "west",
}


def singapore_now():
    """Current date and time in Singapore, without a timezone attached."""
    return datetime.now(SINGAPORE).replace(tzinfo=None)


def singapore_today():
    return singapore_now().date()


def _read_json(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "HawkerSmart/1.0",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=12) as response:
        return json.loads(response.read().decode("utf-8"))


def _problem(action, error):
    if isinstance(error, urllib.error.HTTPError):
        return f"{action} The service replied with HTTP {error.code}."
    return f"{action} {error}"


def simplify_forecast(text, high_celsius):
   
    lowered = " ".join(str(text or "").lower().split())
    stormy = any(word in lowered for word in ("thunder", "shower", "rain", "drizzle"))
    if stormy and "heavy" in lowered:
        return "Heavy rain"
    if stormy:
        return "Rain"
    hot = _is_hot(high_celsius)
    cloudy = any(word in lowered for word in ("cloud", "overcast", "fog", "hazy"))
    if hot and not cloudy:
        return "Hot"
    if cloudy:
        return "Cloudy"
    if hot:
        return "Hot"
    return "Sunny"


def simplify_wmo(code, high_celsius):
    """Turn an Open-Meteo weather code into one of the five labels."""
    try:
        number = int(code)
    except (TypeError, ValueError):
        return "Sunny"
    if number >= 95 or number in (65, 67, 82):
        return "Heavy rain"
    if number >= 51:
        return "Rain"
    if number in (2, 3, 45, 48):
        return "Cloudy"
    if _is_hot(high_celsius):
        return "Hot"
    return "Sunny"


def _is_hot(high_celsius):
    try:
        return float(high_celsius) >= HOT_CELSIUS
    except (TypeError, ValueError):
        return False


def _wmo_phrase(code):
    try:
        number = int(code)
    except (TypeError, ValueError):
        return "a forecast"
    if number == 0:
        return "clear sky"
    if number == 1:
        return "mainly clear"
    if number == 2:
        return "partly cloudy"
    if number == 3:
        return "overcast"
    if number in (45, 48):
        return "fog"
    if 51 <= number <= 57:
        return "drizzle"
    if 61 <= number <= 67:
        return "rain"
    if 80 <= number <= 82:
        return "showers"
    if number >= 95:
        return "a thunderstorm"
    return "a forecast"


def fetch_public_holidays():
    """Ministry of Manpower public holidays. Returns (events, error)."""
    try:
        payload = _read_json(HOLIDAY_URL)
        records = payload["result"]["records"]
    except Exception as error:
        return [], _problem("Public holidays could not be loaded from data.gov.sg.", error)

    events = []
    for row in records:
        raw_date = str(row.get("date", "")).strip()
        name = " ".join(str(row.get("holiday", "")).strip().split())
        if len(raw_date) < 10 or name == "":
            continue
        day_text = raw_date[:10]
        events.append(
            {
                "name": name[:80],
                "event_type": "Public holiday",
                "start": day_text,
                "end": day_text,
                "source": "MOM",
            }
        )
    events.sort(key=lambda event: (event["start"], event["name"]))
    if not events:
        return [], "The Ministry of Manpower holiday list came back empty."
    return events, ""


def clear_location_cache():
    """Drop the saved centre map and area forecast so the next read calls the services again."""
    global _places_cache, _areas_cache, _day_cache, _hour_cache
    _places_cache = None
    _areas_cache = None
    _day_cache = None
    _hour_cache = {}


def _plain_name(value):
    letters = []
    for character in str(value).lower():
        letters.append(character if character.isalnum() else " ")
    return " ".join("".join(letters).split())


def centre_place(centre_name):
    """Address and coordinates for one hawker ceParticipants have to submit a video presentation and project that addresses at least 1 of 4 topics from the United Nations Sustainable Development Goals as listed on the competition website. Be as creative and innovative as you like! If you need some inspiration, here are some ideas to help you.

The video has to be a minimum of 1 minute and should not exceed 3 minutes. The video can be edited, if needed.

The video should show the participant’s face and code, and guide us through your project. It should cover the following:

Describe your project and codes
What inspired you to make it?
What is the purpose of your project?
Video Tips:

It is recommended to perform a one-take with Zoom, which allows you to simultaneously record your face and your screen. You may access our guide to recording a video presentation by clicking here.
Alternatively, you can also use your screen recorder tool, a webcam or even stitch together videos made with your phone or DSLR.
Whether you use Zoom / Screen Recording / Webcam / Phone / DSLR - it's up to you and your creativity! For inspiration, you may also refer to the 2025/26 winning projects of the Junior, Senior & Master categories.
Project Submission Tips:

Python OR HTML/CSS/Javascript: All projects are to be hosted on Replit or Google Colab. Kindly submit the Replit / Google Colab project link. Please ensure that the Google Colab file is viewable to anyone with the link.
App Inventor: Please ‘Export selected project to computer’ and submit the downloaded .aia file for your App Inventor project.
Scratch: Please share your project and submit the Scratch project link.
IMPORTANT: The project submitted should be original, not copied or remixed from other programmers or AI tools such as ChatGPT without tweaks or edits. Plagiarised projects will be penalised!ntre. None when the map has no match."""
    query = _plain_name(centre_name)
    if query == "":
        return None
    best = None
    best_score = 0
    for place in _hawker_places():
        official = _plain_name(place["name"])
        if query == official or query in official or official in query:
            score = min(len(query), len(official))
            if score > best_score:
                best = place
                best_score = score
    return best


def _hawker_places():
    global _places_cache
    if _places_cache is not None:
        return _places_cache
    try:
        meta = _read_json(
            "https://api-open.data.gov.sg/v1/public/api/datasets/"
            + HAWKER_DATASET
            + "/poll-download"
        )
        payload = _read_json(meta["data"]["url"])
    except Exception:
        return list(FALLBACK_PLACES)

    places = []
    for feature in payload.get("features") or []:
        properties = feature.get("properties") or {}
        coordinates = (feature.get("geometry") or {}).get("coordinates") or []
        name = str(properties.get("NAME") or "").strip()
        if name == "" or len(coordinates) < 2:
            continue
        places.append(
            {
                "name": name,
                "address": str(properties.get("ADDRESS_MYENV") or "").strip(),
                "latitude": float(coordinates[1]),
                "longitude": float(coordinates[0]),
            }
        )
    _places_cache = places or list(FALLBACK_PLACES)
    return _places_cache


def nearest_forecast_area(latitude, longitude):
    """NEA forecast area closest to this point. Returns (area, text, error)."""
    areas, forecasts, error = _forecast_areas()
    if error or not areas:
        return "", "", error or "The area forecast had no locations."
    nearest = min(
        areas,
        key=lambda area: (area["latitude"] - latitude) ** 2 + (area["longitude"] - longitude) ** 2,
    )
    return nearest["name"], forecasts.get(nearest["name"], ""), ""


def _forecast_areas():
    global _areas_cache
    if _areas_cache is not None:
        return _areas_cache
    try:
        payload = _read_json(NEA_2HR_URL)
        data = payload.get("data") or {}
        areas = []
        for area in data.get("area_metadata") or []:
            point = area.get("label_location") or {}
            name = str(area.get("name") or "").strip()
            if name == "" or "latitude" not in point or "longitude" not in point:
                continue
            areas.append(
                {
                    "name": name,
                    "latitude": float(point["latitude"]),
                    "longitude": float(point["longitude"]),
                }
            )
        forecasts = {}
        items = data.get("items") or []
        if items:
            for row in items[0].get("forecasts") or []:
                forecasts[str(row.get("area") or "").strip()] = str(row.get("forecast") or "").strip()
    except Exception as error:
        return [], {}, _problem("The area weather forecast could not be loaded.", error)
    _areas_cache = (areas, forecasts, "")
    return _areas_cache


def fetch_hour_window(latitude, longitude, now=None):
    """12 weather hours: the 4 hours before now, the current hour, and the next 7.

    Returns (rows, error). Each row has clock, label, celsius, and slot
    (past, current, or next). Times are in the Singapore clock.
    """
    moment = now or singapore_now()
    hour = moment.replace(minute=0, second=0, microsecond=0)
    try:
        lat = round(float(latitude), 3)
        lon = round(float(longitude), 3)
    except (TypeError, ValueError):
        return [], "The hawker centre has no map position for an hourly weather report."

    cache_key = (lat, lon, hour.isoformat(), 4, 7)
    if cache_key in _hour_cache:
        return _hour_cache[cache_key]

    url = (
        f"{OPEN_METEO_FORECAST}?latitude={lat}&longitude={lon}"
        f"&hourly=weather_code,temperature_2m&timezone=Asia%2FSingapore"
        f"&past_hours=4&forecast_hours=8"
    )
    try:
        payload = _read_json(url)
        hourly = payload.get("hourly") or {}
        times = hourly.get("time") or []
        codes = hourly.get("weather_code") or []
        temps = hourly.get("temperature_2m") or []
    except Exception as error:
        return [], _problem("The hourly weather report could not be loaded.", error)

    rows = _sorted_hour_rows(times, codes, temps, hour)
    if not any(row["slot"] == "current" for row in rows):
        result = [], "The hourly weather report did not include the current hour."
    else:
        result = rows, ""
    _hour_cache[cache_key] = result
    return result


def _sorted_hour_rows(times, codes, temps, hour):
    """Keep the 4 hours before now, this hour, and the next 7 hours, in time order."""
    rows = []
    for index, time_text in enumerate(times):
        if index >= len(codes):
            break
        try:
            start = _local_time(time_text).replace(minute=0, second=0, microsecond=0)
        except (TypeError, ValueError):
            continue
        if start < hour - timedelta(hours=4) or start > hour + timedelta(hours=7):
            continue
        if start == hour:
            slot = "current"
        elif start < hour:
            slot = "past"
        else:
            slot = "next"
        high = temps[index] if index < len(temps) else None
        try:
            celsius = int(round(float(high)))
        except (TypeError, ValueError):
            celsius = None
        rows.append(
            {
                "start": start,
                "clock": _clock_label(start),
                "label": simplify_wmo(codes[index], high),
                "celsius": celsius,
                "slot": slot,
            }
        )
    rows.sort(key=lambda row: row["start"])
    for row in rows:
        del row["start"]
    return rows


def fetch_weather_for_place(centre_name, day_text):
    """Weather at one hawker centre.

    Returns (choice, area, source, error, phrase).
    phrase is plain text such as "Rain from 12pm to 6pm".
    """
    try:
        day = date.fromisoformat(str(day_text)[:10])
    except ValueError:
        return None, "", "", "That date could not be read.", ""

    place = centre_place(centre_name)
    if place is None or "latitude" not in place or "longitude" not in place:
        choice, _detail, source, error = fetch_weather_for_day(day.isoformat())
        return choice, "", source, error, choice or ""

    area, text, area_error = nearest_forecast_area(place["latitude"], place["longitude"])
    phrase = _forecast_phrase(area, day, place["latitude"], place["longitude"])
    if day == singapore_today() and text:
        return simplify_forecast(text, None), area, "NEA", "", phrase

    choice, _detail, source, error = _fetch_open_meteo(
        day,
        archive=day < singapore_today(),
        latitude=place["latitude"],
        longitude=place["longitude"],
    )
    if choice:
        return choice, area, source, "", phrase or choice
    return None, area, "", error or area_error, phrase


def _forecast_phrase(area, day, latitude, longitude):
    nea_spans = _nea_period_spans(area, day)
    hourly_spans = _hourly_spans(day, latitude, longitude, archive=day < singapore_today())
    if not nea_spans:
        return _time_phrase(hourly_spans)
    if not hourly_spans:
        return _time_phrase(nea_spans)
    covered_start = min(start for _label, start, _end in nea_spans)
    covered_end = max(end for _label, _start, end in nea_spans)
    extra = []
    for label, start, end in hourly_spans:
        if end <= covered_start:
            extra.append((label, start, end))
        elif start >= covered_end:
            extra.append((label, start, end))
        else:
            if start < covered_start:
                extra.append((label, start, covered_start))
            if end > covered_end:
                extra.append((label, covered_end, end))
    combined = sorted(nea_spans + extra, key=lambda item: item[1])
    return _time_phrase(combined)


def _nea_day_record():
    global _day_cache
    if _day_cache is not None:
        return _day_cache
    payload = _read_json(NEA_24H_URL)
    records = payload.get("data", {}).get("records") or []
    _day_cache = records[0] if records else {}
    return _day_cache


def _nea_period_spans(area_name, day):
    region = AREA_REGION.get(area_name, "")
    if region == "":
        return []
    try:
        record = _nea_day_record()
    except Exception:
        return []
    spans = []
    for period in record.get("periods") or []:
        window = period.get("timePeriod") or {}
        try:
            start = _local_time(window.get("start"))
            end = _local_time(window.get("end"))
        except (TypeError, ValueError):
            continue
        if start.date() != day:
            continue
        text = ((period.get("regions") or {}).get(region) or {}).get("text")
        if not text:
            continue
        spans.append((simplify_forecast(text, None), start, end))
    return spans


def _hourly_spans(day, latitude, longitude, archive):
    base = OPEN_METEO_ARCHIVE if archive else OPEN_METEO_FORECAST
    url = (
        f"{base}?latitude={latitude}&longitude={longitude}"
        f"&hourly=weather_code,temperature_2m&timezone=Asia%2FSingapore"
        f"&start_date={day.isoformat()}&end_date={day.isoformat()}"
    )
    try:
        payload = _read_json(url)
        hourly = payload.get("hourly") or {}
        times = hourly.get("time") or []
        codes = hourly.get("weather_code") or []
        temps = hourly.get("temperature_2m") or []
    except Exception:
        return []
    spans = []
    for index, time_text in enumerate(times):
        if index >= len(codes):
            break
        try:
            start = _local_time(time_text)
        except (TypeError, ValueError):
            continue
        high = temps[index] if index < len(temps) else None
        spans.append((simplify_wmo(codes[index], high), start, start + timedelta(hours=1)))
    return spans


def _local_time(value):
    moment = datetime.fromisoformat(str(value))
    return moment.replace(tzinfo=None)


def _clock_label(moment):
    hour = moment.hour
    suffix = "am" if hour < 12 else "pm"
    hour12 = hour % 12 or 12
    if moment.minute:
        return f"{hour12}:{moment.minute:02d}{suffix}"
    return f"{hour12}{suffix}"


def _time_phrase(spans):
    """Turn timed weather labels into 'Rain from 8am to 2pm'."""
    merged = []
    for label, start, end in spans:
        if merged and merged[-1][0] == label and merged[-1][2] == start:
            merged[-1][2] = end
        else:
            merged.append([label, start, end])
    parts = []
    for label, start, end in merged:
        full_day = (
            start.hour == 0
            and start.minute == 0
            and end - start >= timedelta(hours=24)
        )
        if full_day:
            parts.append(f"{label} all day")
        else:
            parts.append(f"{label} from {_clock_label(start)} to {_clock_label(end)}")
    return ". ".join(parts)


def fetch_nea_weather():
    """Today from the 24-hour forecast, then the 4-day outlook.

    Returns (weather, details, sources, notes, errors).
    weather maps a date to Sunny, Cloudy, Rain, Heavy rain, or Hot.
    """
    weather = {}
    details = {}
    sources = {}
    notes = []
    errors = []

    try:
        payload = _read_json(NEA_4DAY_URL)
        records = payload.get("data", {}).get("records") or []
        for record in records:
            for forecast in record.get("forecasts") or []:
                _store_nea_day(
                    weather,
                    details,
                    sources,
                    forecast.get("timestamp"),
                    (forecast.get("forecast") or {}).get("text")
                    or (forecast.get("forecast") or {}).get("summary"),
                    (forecast.get("temperature") or {}).get("high"),
                    "4-day outlook",
                )
        if weather:
            notes.append("The 4-day outlook is the National Environment Agency forecast on data.gov.sg.")
    except Exception as error:
        errors.append(_problem("The 4-day weather outlook could not be loaded.", error))

    try:
        payload = _read_json(NEA_24H_URL)
        records = payload.get("data", {}).get("records") or []
        if records:
            record = records[0]
            general = record.get("general") or {}
            _store_nea_day(
                weather,
                details,
                sources,
                record.get("date"),
                (general.get("forecast") or {}).get("text"),
                (general.get("temperature") or {}).get("high"),
                "24-hour forecast",
            )
            notes.insert(0, "Today uses the National Environment Agency 24-hour forecast.")
    except Exception as error:
        errors.append(_problem("Today's weather forecast could not be loaded.", error))

    return weather, details, sources, notes, errors


def _store_nea_day(weather, details, sources, raw_day, text, high, kind):
    day_text = str(raw_day or "")[:10]
    if len(day_text) < 10 or day_text[4] != "-":
        return
    label = " ".join(str(text or "").split()) or "forecast"
    choice = simplify_forecast(label, high)
    weather[day_text] = choice
    sources[day_text] = "NEA"
    details[day_text] = (
        f"National Environment Agency, {kind}: {label}. HawkerSmart reads that as {choice}."
    )


def fetch_weather_for_day(day_text):
    """One date. Prefer the NEA window, then Open-Meteo.

    Returns (choice, detail, source, error). Choice is None when nothing was published.
    """
    try:
        day = date.fromisoformat(str(day_text)[:10])
    except ValueError:
        return None, "", "", "That date could not be read."

    today = singapore_today()
    if today <= day <= today + timedelta(days=4):
        weather, details, sources, _notes, errors = fetch_nea_weather()
        if day.isoformat() in weather:
            key = day.isoformat()
            return weather[key], details[key], sources[key], ""
        if errors and day == today:
            return None, "", "", errors[0]

    return _fetch_open_meteo(day, archive=day < today)


def _fetch_open_meteo(day, archive, latitude=None, longitude=None):
    if latitude is None:
        latitude = SINGAPORE_LATITUDE
    if longitude is None:
        longitude = SINGAPORE_LONGITUDE
    base = OPEN_METEO_ARCHIVE if archive else OPEN_METEO_FORECAST
    url = (
        f"{base}?latitude={latitude}&longitude={longitude}"
        f"&daily=weather_code,temperature_2m_max&timezone=Asia%2FSingapore"
        f"&start_date={day.isoformat()}&end_date={day.isoformat()}"
    )
    try:
        payload = _read_json(url)
        daily = payload.get("daily") or {}
        days = daily.get("time") or []
        codes = daily.get("weather_code") or []
        highs = daily.get("temperature_2m_max") or []
    except Exception as error:
        return None, "", "", _problem("Open-Meteo could not be loaded.", error)

    if not days or not codes:
        return (
            None,
            "",
            "",
            "No public forecast is published for this date yet. "
            "The National Environment Agency covers about four days, and Open-Meteo about sixteen.",
        )
    choice = simplify_wmo(codes[0], highs[0] if highs else None)
    phrase = _wmo_phrase(codes[0])
    which = "past weather" if archive else "forecast"
    detail = f"Open-Meteo {which}: {phrase}. HawkerSmart reads that as {choice}."
    return choice, detail, "Open-Meteo", ""
