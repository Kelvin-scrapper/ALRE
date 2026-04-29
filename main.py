"""
ALRE main — ApartmentList Rent Index pipeline

Output (relative to ALRE/):
  output/ALRE_DATA_YYYYMMDD.xlsx
  output/ALRE_META_YYYYMMDD.xlsx
  output/ALRE_YYYYMMDD.ZIP

Usage:
  cd ALRE
  python main.py
"""

import datetime
import os
import zipfile

import openpyxl
import pandas as pd

import mapper
import scraper

OUTPUT_DIR = "output"
DOWNLOADS_DIR = "downloads"
OUTPUT_PREFIX = "ALRE"


def _datestamp() -> str:
    return datetime.date.today().strftime("%Y%m%d")


def _apply_number_format(filepath: str) -> None:
    """Apply comma number format to all numeric data cells (rows 3+, col 2+)."""
    wb = openpyxl.load_workbook(filepath)
    ws = wb.active
    for row in ws.iter_rows(min_row=3, min_col=2):
        for cell in row:
            if isinstance(cell.value, (int, float)):
                cell.number_format = "#,##0.##"
    wb.save(filepath)


def _save_data(df: pd.DataFrame, datestamp: str) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{OUTPUT_PREFIX}_DATA_{datestamp}.xlsx")
    df.to_excel(path, index=False, header=False)
    _apply_number_format(path)
    print(f"[main] Saved {path}")
    return path


def _save_metadata(datestamp: str, next_release: str = "") -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{OUTPUT_PREFIX}_META_{datestamp}.xlsx")
    rows = mapper.build_metadata_rows()
    for row in rows:
        row["NEXT_RELEASE_DATE"] = next_release
    meta_df = pd.DataFrame(rows)
    meta_df.to_excel(path, index=False)
    print(f"[main] Saved {path}")
    return path


def _create_zip(data_path: str, meta_path: str, datestamp: str) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    zip_path = os.path.join(OUTPUT_DIR, f"{OUTPUT_PREFIX}_{datestamp}.ZIP")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(data_path, os.path.basename(data_path))
        zf.write(meta_path, os.path.basename(meta_path))
    print(f"[main] Saved {zip_path}")
    return zip_path


def run() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(DOWNLOADS_DIR, exist_ok=True)

    csv_path = scraper.fetch_data(DOWNLOADS_DIR)

    print(f"[main] Parsing {csv_path} ...")
    raw_df = pd.read_csv(csv_path)
    df = mapper.map_to_output(raw_df)

    data_rows = len(df) - 2
    latest_period = df.iloc[-1, 0]
    print(f"[main] Output: {data_rows} data rows, latest period: {latest_period}")

    # Next release: 15th of the following month
    parts = str(latest_period).split("-")
    yr, mo = int(parts[0]), int(parts[1])
    mo += 1
    if mo > 12:
        mo, yr = 1, yr + 1
    next_release = f"{yr}-{mo:02d}-15T00:00:00"

    datestamp = _datestamp()
    data_path = _save_data(df, datestamp)
    meta_path = _save_metadata(datestamp, next_release)
    _create_zip(data_path, meta_path, datestamp)


if __name__ == "__main__":
    run()
