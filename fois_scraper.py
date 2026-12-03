from datetime import datetime
import platform
import shutil
from urllib.parse import urlencode

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


FOIS_URL = "https://fois.indianrail.gov.in/FOISWebPortal/FWP_CnmtInit"


def _find_result_table(driver):
    """Find the FOIS result table in the main document or a first-level iframe."""
    driver.switch_to.default_content()

    tables = driver.find_elements(By.CSS_SELECTOR, "table.table-striped1")
    for table in tables:
        if table.is_displayed():
            return table

    frames = driver.find_elements(By.TAG_NAME, "iframe")
    for frame in frames:
        driver.switch_to.default_content()
        driver.switch_to.frame(frame)
        tables = driver.find_elements(By.CSS_SELECTOR, "table.table-striped1")
        for table in tables:
            if table.is_displayed():
                return table

    driver.switch_to.default_content()
    return None


def scrape_fois(fnr: str) -> dict | None:
    if not (fnr.isdigit() and len(fnr) == 11):
        raise ValueError("FNR must contain exactly 11 digits.")

    options = webdriver.ChromeOptions()
    service = None

    if platform.system() == "Linux":
        # Streamlit Cloud / Linux server: no display, so run headless and use
        # the system Chromium + chromedriver installed through packages.txt.
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        chromium = shutil.which("chromium") or shutil.which("chromium-browser")
        chromedriver = shutil.which("chromedriver")
        if chromium:
            options.binary_location = chromium
        if chromedriver:
            service = Service(chromedriver)
    # On your own PC (Windows/Mac) the browser stays visible so you can
    # complete any CAPTCHA manually.

    driver = webdriver.Chrome(service=service, options=options) if service else webdriver.Chrome(options=options)

    try:
        driver.get(FOIS_URL + "?" + urlencode({"txtFNR": fnr}))

        wait = WebDriverWait(driver, 45)
        fetch_button = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, '//*[@id="frmInpt"]/div[2]/button')
            )
        )
        fetch_button.click()

        # If CAPTCHA or another manual verification is presented, complete it
        # yourself in the visible Chrome window. This code does not bypass it.
        table = wait.until(lambda d: _find_result_table(d))

        data = {}
        rows = table.find_elements(By.CSS_SELECTOR, "tbody tr")
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 2:
                key = cells[0].text.strip().rstrip(":")
                value = cells[1].text.strip()
                if key:
                    data[key] = value

        if not data:
            print("FOIS table was found, but no key/value rows were extracted.")
            return None

        data["FNR"] = fnr
        data["SCRAPED_AT"] = datetime.now().astimezone().isoformat(timespec="seconds")
        return data

    except TimeoutException:
        print("Timed out waiting for the FOIS result table.")
        print("Check that the enquiry completed successfully and the result is visible.")
        return None
    finally:
        driver.quit()
