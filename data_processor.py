import re
from datetime import datetime
from eta_calculator import parse_fois_datetime, duration_until, compare_eta
from distance_calculator import estimate_rail_distance
from rbs_scraper import scraper_rbs

def _get(data, *possible_names):
    normalized = {str(k).strip().upper(): str(v).strip() for k, v in data.items()}
    for name in possible_names:
        if name.upper() in normalized:
            return normalized[name.upper()]
    return ""


def station_code(value):
    match = re.search(r"\(\s*([A-Z0-9]{1,6})\s*\)", value or "")
    return match.group(1).upper() if match else None


def current_station_from_status(status):
    # Handles examples such as "ARRIVED AT WADI(WADI) ON ..." and
    # "DEPARTED FROM WADI(WADI) ON ..."
    match = re.search(
        r"(?:ARRIVED AT|DEPARTED FROM|REACHED)\s+.*?\(([A-Z0-9]{2,6})\)",
        status or "",
        re.IGNORECASE
    )
    return match.group(1).upper() if match else None


def extract_eta_datetime(value):
    if not value:
        return None
    # Expected examples: "12:15 03-12" or "12:15 03-12-2026"
    match = re.search(r"(\d{1,2}:\d{2}\s+\d{1,2}[-/]\d{1,2}(?:[-/]\d{4})?)", value)
    return parse_fois_datetime(match.group(1)) if match else parse_fois_datetime(value)


def process_record(raw):
    origin_text = _get(raw, "STATION FROM")
    destination_text = _get(raw, "STATION TO")
    status = _get(raw, "LAST REPORTED STATUS")
    fois_eta_text = _get(raw, "EXPECTED AT DESTINATION")

    origin = station_code(origin_text)
    destination = station_code(destination_text)
    current = current_station_from_status(status)

    _, travelled = estimate_rail_distance(origin, current)
    _, remaining = estimate_rail_distance(current, destination)
    
    #rbs_km_travelled=scraper_rbs(origin,current)
    rbs_km_remaining= scraper_rbs(current,destination)
    
    eta = extract_eta_datetime(fois_eta_text)

    return {
        "fnr": _get(raw, "FNR"),
        "station_from": origin_text,
        "station_from_code": origin,
        "station_to": destination_text,
        "station_to_code": destination,
        "current_station": current,
        "last_status": status,
        "distance_travelled_km": travelled,
        "remaining_distance_km": rbs_km_remaining,
        "fois_expected_arrival": eta,
        "estimated_duration": duration_until(eta),
        "delay_status": compare_eta(eta),
        "last_updated": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M"),
    }
