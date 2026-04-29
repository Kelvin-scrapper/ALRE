"""
ALRE scraper — ApartmentList Rent Index
Source: https://www.apartmentlist.com/research/category/data-rent-estimates
File:   Historic Rent Estimates CSV (wide format, one row per location+bed_size)

Usage:
  from scraper import fetch_data
  path = fetch_data("downloads")
"""

import os


PAGE_URL = "https://www.apartmentlist.com/research/category/data-rent-estimates"


def fetch_data(downloads_dir: str = "downloads") -> str:
    """
    Download the Historic Rent Estimates CSV via Playwright.
    Returns the local file path.
    """
    from playwright.sync_api import sync_playwright

    os.makedirs(downloads_dir, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.goto(PAGE_URL, timeout=60000)
        page.wait_for_load_state("domcontentloaded", timeout=30000)

        # Dismiss residency gate if present
        try:
            page.locator("button").filter(has_text="Yes, I'm a US Resident").click(timeout=6000)
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass

        # Select "Historic Rent Estimates" from the report dropdown
        page.get_by_role("combobox").click(timeout=10000)
        page.get_by_role("option", name="Historic Rent Estimates").click()

        # Click Download and capture the file
        with page.expect_download() as dl_info:
            page.get_by_role("button", name="Download").click()
        download = dl_info.value

        dest = os.path.join(downloads_dir, download.suggested_filename or "historic_rent.csv")
        download.save_as(dest)
        browser.close()

    print(f"[scraper] Saved {dest} ({os.path.getsize(dest):,} bytes)")
    return dest
