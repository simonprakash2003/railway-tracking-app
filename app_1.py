from pathlib import Path
import pandas as pd
import streamlit as st

from main import run_once, get_fnr
from station_database import ensure_data_files

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "output" / "railway_tracking_history.csv"

st.set_page_config(page_title="Railway Tracking", layout="wide")
st.title("🚆 Railway Tracking")

if st.button("🔄 Refresh"):
    with st.spinner("Running main.py: fetching latest FOIS data..."):
        try:
            ensure_data_files()
            fnr = get_fnr()
            if not (fnr.isdigit() and len(fnr) == 11):
                st.error("Invalid FNR found in the Google Doc (need exactly 11 digits).")
            else:
                run_once(fnr)  # appends a new snapshot to the CSV
                st.success("Fetched the latest snapshot.")
        except Exception as e:
            st.error(f"Refresh failed: {e}")

if not OUTPUT_FILE.exists():
    st.warning(f"No tracking data found yet at {OUTPUT_FILE}. Run main.py first.")
    st.stop()

df = pd.read_csv(OUTPUT_FILE, dtype={"fnr": str})

# Newest snapshot first
if "last_updated" in df.columns:
    df["_sort"] = pd.to_datetime(df["last_updated"], format="%d-%m-%Y %H:%M", errors="coerce")
    df = df.sort_values("_sort", ascending=False).drop(columns="_sort")

# Optional filter by FNR
fnrs = sorted(df["fnr"].dropna().unique())
selected = st.multiselect("Filter by FNR", fnrs)
if selected:
    df = df[df["fnr"].isin(selected)]

# Latest-snapshot metrics
if not df.empty:
    latest = df.iloc[-1]
    c1, c2, c3, c4, c5= st.columns(5)
    c1.metric("Station From", latest["station_from_code"])
    c2.metric("Current station", latest["current_station"])
    c3.metric("Remaining (km)", latest["remaining_distance_km"])
    c4.metric("Expected arrival", latest["fois_expected_arrival"])
    c5.metric("Delay Status", latest["delay_status"])

st.subheader("Tracking history")
table = df[["fnr","station_from","station_to","last_status","remaining_distance_km","fois_expected_arrival","estimated_duration","last_updated"]].reset_index(drop=True)
try:
    st.dataframe(table, width="stretch", hide_index=True)  # newer Streamlit
except Exception:
    st.dataframe(table, use_container_width=True, hide_index=True)  # older Streamlit

st.download_button("⬇️ Download CSV", df.to_csv(index=False), "railway_tracking_history.csv", "text/csv")
