from pathlib import Path
import requests
import re
import time
import pandas as pd
from fois_scraper import scrape_fois
from data_processor import process_record
from station_database import ensure_data_files

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "output" / "railway_tracking_history.csv"


def run_once(fnr: str):
    raw = scrape_fois(fnr)
    if not raw:
        print("No FOIS record extracted. Nothing saved.")
        return

    record = process_record(raw)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame([record])
    write_header = not OUTPUT_FILE.exists()
    df.to_csv(OUTPUT_FILE, mode="a", header=write_header, index=False)
    print(f"\nSaved tracking snapshot: {OUTPUT_FILE}")
    print("\nCalculated tracking summary:")
    for key in [
        "station_from", "station_to", "current_station",
        "distance_travelled_km", "remaining_distance_km",
        "fois_expected_arrival", "estimated_duration",
        "delay_status", "last_updated"
    ]:
        print(f"{key}: {record.get(key)}")


def get_fnr() -> str:
    doc_id = "1avrqDYq5aq37VBtpOx1ul1_HPiKR5jd_9cSTdkUpp9U"  # Found in the URL between /d/ and /edit
    url = f"https://docs.google.com/document/d/{doc_id}/export?format=txt"
    response = requests.get(url, timeout=30)
    match = re.search(r"\d{11}", response.text)
    return match.group() if match else ""


def main():
    ensure_data_files()
    fnr = get_fnr()

    if not (fnr.isdigit() and len(fnr) == 11):
        print("Invalid FNR. Please enter exactly 11 digits.")
        return

    print("\n1. Run once")
    print("2. Repeat every 60 minutes")
    choice = input("Choose (1/2): ").strip()

    if choice == "1":
        run_once(fnr)
    elif choice == "2":
        print("Starting 60-minute polling. Press Ctrl+C to stop.")
        try:
            while True:
                run_once(fnr)
                print("\nWaiting 60 minutes...")
                time.sleep(60 * 60)
        except KeyboardInterrupt:
            print("\nStopped by user.")
    else:
        print("Invalid choice.")


if __name__ == "__main__":
    main()
