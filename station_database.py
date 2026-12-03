from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

STATIONS_FILE = DATA_DIR / "railway_stations.csv"
ROUTES_FILE = DATA_DIR / "railway_routes.csv"
LIVE_FILE = DATA_DIR / "live_tracking.csv"


def ensure_data_files():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not STATIONS_FILE.exists():
        pd.DataFrame(columns=["station_code", "station_name", "zone", "division"]).to_csv(
            STATIONS_FILE, index=False
        )

    if not ROUTES_FILE.exists():
        pd.DataFrame(columns=["from_station", "to_station", "distance_km"]).to_csv(
            ROUTES_FILE, index=False
        )

    if not LIVE_FILE.exists():
        pd.DataFrame(columns=[
            "fnr", "station_from", "station_to", "current_station",
            "last_status", "last_reported_time", "fois_expected_arrival",
            "scraped_at"
        ]).to_csv(LIVE_FILE, index=False)


def load_stations():
    ensure_data_files()
    return pd.read_csv(STATIONS_FILE).fillna("")


def load_routes():
    ensure_data_files()
    routes = pd.read_csv(ROUTES_FILE)
    if not routes.empty:
        routes["from_station"] = routes["from_station"].astype(str).str.upper().str.strip()
        routes["to_station"] = routes["to_station"].astype(str).str.upper().str.strip()
        routes["distance_km"] = pd.to_numeric(routes["distance_km"], errors="coerce")
        routes = routes.dropna(subset=["distance_km"])
    return routes
