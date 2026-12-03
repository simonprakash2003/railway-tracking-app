from datetime import datetime
from urllib.parse import urlencode, urljoin

import requests
from bs4 import BeautifulSoup

FOIS_URL = "https://fois.indianrail.gov.in/FOISWebPortal/FWP_CnmtInit"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-IN,en;q=0.9",
}


def _parse_table(html: str) -> dict:
    """Extract key/value rows from the FOIS result table."""
    soup = BeautifulSoup(html, "html.parser")
    table = soup.select_one("table.table-striped1")
    if table is None:
        return {}

    data = {}
    for row in table.select("tbody tr") or table.select("tr"):
        cells = row.find_all("td")
        if len(cells) >= 2:
            key = cells[0].get_text(strip=True).rstrip(":")
            value = cells[1].get_text(" ", strip=True)
            if key:
                data[key] = value
    return data


def scrape_fois(fnr: str) -> dict | None:
    if not (fnr.isdigit() and len(fnr) == 11):
        raise ValueError("FNR must contain exactly 11 digits.")

    session = requests.Session()
    session.headers.update(HEADERS)

    try:
        # 1) Load the page, same as opening it in the browser.
        page = session.get(FOIS_URL + "?" + urlencode({"txtFNR": fnr}), timeout=30)
        page.raise_for_status()

        data = _parse_table(page.text)

        # 2) If the table isn't there yet, submit the form (the "Fetch" button).
        if not data:
            soup = BeautifulSoup(page.text, "html.parser")
            form = soup.select_one("form#frmInpt")
            if form is None:
                print("FOIS form (#frmInpt) not found. The page may be blocking this request or requires a CAPTCHA.")
                return None

            payload = {
                inp.get("name"): inp.get("value", "")
                for inp in form.find_all("input")
                if inp.get("name")
            }
            payload["txtFNR"] = fnr

            action = urljoin(page.url, form.get("action") or page.url)
            method = (form.get("method") or "post").lower()
            if method == "get":
                resp = session.get(action, params=payload, timeout=30)
            else:
                resp = session.post(action, data=payload, timeout=30)
            resp.raise_for_status()
            data = _parse_table(resp.text)

        if not data:
            print("No result table found in FOIS response (CAPTCHA, block, or the data loads via a separate AJAX call).")
            return None

        data["FNR"] = fnr
        data["SCRAPED_AT"] = datetime.now().astimezone().isoformat(timespec="seconds")
        return data

    except requests.RequestException as e:
        print(f"FOIS request failed: {e}")
        return None
