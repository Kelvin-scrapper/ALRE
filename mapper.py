"""
ALRE mapper — ApartmentList Rent Index

Raw file: CSV, wide format
  Columns: location_name, location_type, location_fips_code, population,
           state, county, metro, bed_size, 2017_01, 2017_02, ... YYYY_MM
  Filter:  location_type == 'National'  AND  bed_size == 'overall'
  Result:  1 row; each YYYY_MM column holds the national median rent estimate.

Output: one data row per month — period (YYYY-MM) | rent value
"""

import re
import pandas as pd

COLUMN_HEADERS = {
    "codes":        [None, "US.ALRE.MEDIANRENTFORLEASE.M"],
    "descriptions": [None, "United States, Estimates of the median rent paid for the lease"],
}


def map_to_output(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Filter to National/overall, melt month columns into rows,
    return AfricaAI 2-header-row DataFrame.
    """
    df = raw_df[
        (raw_df["location_type"] == "National") &
        (raw_df["bed_size"] == "overall")
    ].copy()

    if df.empty:
        raise ValueError("No National/overall row found in source data.")

    # Identify month columns: YYYY_MM pattern
    month_cols = [c for c in df.columns if re.match(r"^\d{4}_\d{2}$", str(c))]

    row = df.iloc[0]
    data_rows = []
    for col in month_cols:
        val = row[col]
        if pd.isna(val):
            continue
        period = col.replace("_", "-")   # 2017_01 → 2017-01
        data_rows.append([period, float(val)])

    data_rows.sort(key=lambda r: r[0])

    header0 = [COLUMN_HEADERS["codes"]]
    header1 = [COLUMN_HEADERS["descriptions"]]
    df_out = pd.DataFrame(header0 + header1 + data_rows, columns=range(2))
    return df_out


def build_metadata_rows() -> list:
    codes = COLUMN_HEADERS["codes"]
    descs = COLUMN_HEADERS["descriptions"]
    rows = []
    for code, desc in zip(codes[1:], descs[1:]):
        rows.append(
            {
                "CODE": code,
                "DESCRIPTION": desc,
                "DATASET": "ALRE",
                "SOURCE": "ApartmentList",
                "FREQUENCY": "Monthly",
                "UNIT": "USD",
                "NEXT_RELEASE_DATE": "",
            }
        )
    return rows
