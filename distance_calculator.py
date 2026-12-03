import csv
from pathlib import Path
from geopy.distance import geodesic
from geopy.geocoders import Nominatim

COORDS_FILE = Path(__file__).resolve().parent / "data" / "station_coords.csv"


def get_station_coordinates(code):
    """Look in data/station_coords.csv first; otherwise look up once online and cache it."""
    code = (code or "").strip().upper()
    if not code:
        return None
    if COORDS_FILE.exists():
        with open(COORDS_FILE, newline="") as f:
            for row in csv.DictReader(f):
                if row["code"].upper() == code:
                    return float(row["lat"]), float(row["lon"])
    try:
        loc = Nominatim(user_agent="railway_station_locator").geocode(f"{code} railway station, India", timeout=20)
    except Exception:
        loc = None
    if loc:
        new = not COORDS_FILE.exists()
        with open(COORDS_FILE, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["code", "lat", "lon"])
            w.writerow([code, loc.latitude, loc.longitude])
        return (loc.latitude, loc.longitude)
    return None


def estimate_rail_distance(src, dst, circuity_factor=1.38):
    """Returns (straight_km, estimated_rail_km), or (None, None) if a station can't be located."""
    if src and dst and src == dst:
        return 0.0, 0.0
    a, b = get_station_coordinates(src), get_station_coordinates(dst)
    if not a or not b:
        return None, None
    straight_km = geodesic(a, b).kilometers
    return round(straight_km, 2), round(straight_km * circuity_factor, 2)
