import os, json, textwrap
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Build a 2024 Travis County PM2.5 site inventory and identity comparison.

Inputs: pm25_daily.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: results.csv and decision_note.md in AGENT_WORKSPACE.
The analysis is a source-record identity comparison, not independent validation
that each identifier denotes a continuously unchanged real-world location.
"""
from pathlib import Path
import os
import pandas as pd
import json
from shapely.geometry import shape, Point

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
YEAR = 2024
TARGET_GEOID = "48453"  # Texas (48), Travis County (453)

# Preserve identifier strings (including leading zeros); never use POC as site ID.
usecols = ["state_fips", "county_fips", "site_num", "poc", "latitude",
           "longitude", "date_local", "pm25_daily_mean", "units",
           "observation_count", "sample_duration"]
df = pd.read_csv(DATA / "pm25_daily.csv", usecols=usecols,
                 dtype={"state_fips":"string", "county_fips":"string",
                        "site_num":"string", "poc":"string"})
df["date_local"] = pd.to_datetime(df["date_local"], errors="coerce")

with open(DATA / "counties.geojson", encoding="utf-8") as f:
    counties = json.load(f)
county_feature = next((x for x in counties["features"]
                       if str(x["properties"].get("GEOID")) == TARGET_GEOID), None)
if county_feature is None:
    raise ValueError(f"County GEOID {TARGET_GEOID} not found")
county = shape(county_feature["geometry"])
# GeoJSON declares CRS84. The input CSV's latitude/longitude columns are treated
# as geographic degrees for this overlay; the CSV itself has no CRS metadata.

x = df.loc[df["date_local"].dt.year.eq(YEAR)].copy()
x["state_fips_norm"] = x["state_fips"].str.zfill(2)
x["county_fips_norm"] = x["county_fips"].str.zfill(3)
x["in_county_polygon"] = [
    bool(pd.notna(lon) and pd.notna(lat) and -180 <= lon <= 180 and -90 <= lat <= 90
         and county.covers(Point(float(lon), float(lat))))
    for lat, lon in zip(x["latitude"], x["longitude"])
]
# Retain only records whose assigned county and point location both identify
# Travis County. FIPS and polygon selection are checked against one another.
county_fips = x["state_fips_norm"].eq("48") & x["county_fips_norm"].eq("453")
y = x.loc[county_fips & x["in_county_polygon"]].copy()
if len(y) == 0:
    raise ValueError("No 2024 records satisfy both Travis FIPS and polygon tests")

# One physical-site proxy per recorded state/county/site number. POC is a
# monitor/sample-point qualifier and is reported, not counted as another site.
y["recorded_site_id"] = (y["state_fips_norm"] + "-" + y["county_fips_norm"] + "-" +
                          y["site_num"].str.zfill(4))
y["coordinate_key_4dp"] = [f"{lat:.4f},{lon:.4f}"
                            for lat, lon in zip(y["latitude"], y["longitude"])]

# Identity cross-comparison: number of rounded coordinate keys per recorded ID;
# and number of recorded IDs sharing each rounded key. Neither proves identity.
keys_per_id = y.groupby("recorded_site_id")["coordinate_key_4dp"].nunique()
ids_per_key = (y[["recorded_site_id", "coordinate_key_4dp"]].drop_duplicates()
               .groupby("coordinate_key_4dp")["recorded_site_id"].nunique())
rows = []
for site_id, g in y.groupby("recorded_site_id", sort=True):
    coords = g[["latitude", "longitude"]].drop_duplicates().sort_values(["latitude", "longitude"])
    keys = sorted(g["coordinate_key_4dp"].dropna().unique().tolist())
    # A site's single representative coordinate is blanked if source records
    # disagree; all unique coordinates remain visible in the list columns.
    lat = float(coords.iloc[0]["latitude"]) if len(coords) == 1 else pd.NA
    lon = float(coords.iloc[0]["longitude"]) if len(coords) == 1 else pd.NA
    primary_key = keys[0] if len(keys) == 1 else pd.NA
    same_key_ids = (int(ids_per_key[primary_key]) if pd.notna(primary_key) else pd.NA)
    split = int(keys_per_id[site_id]) > 1
    shared = pd.notna(same_key_ids) and int(same_key_ids) > 1
    if split and shared:
        status = "BOTH_ID_SPLIT_AND_COORDINATE_SHARED"
    elif split:
        status = "ID_HAS_MULTIPLE_ROUNDED_COORDINATES"
    elif shared:
        status = "ROUNDED_COORDINATE_SHARED_BY_MULTIPLE_IDS"
    else:
        status = "NO_DISCREPANCY"
    pocs = sorted(g["poc"].dropna().astype(str).unique().tolist())
    rows.append({
        "recorded_site_id": site_id,
        "state_fips": str(g["state_fips_norm"].iloc[0]),
        "county_fips": str(g["county_fips_norm"].iloc[0]),
        "site_num": str(g["site_num"].iloc[0]),
        "poc_ids": ";".join(pocs),
        "poc_count": len(pocs),
        "daily_records_2024": len(g),
        "first_observation_date": g["date_local"].min().date().isoformat(),
        "last_observation_date": g["date_local"].max().date().isoformat(),
        "latitude": lat,
        "longitude": lon,
        "unique_exact_coordinate_pairs": len(coords),
        "exact_coordinate_pairs": ";".join(f"{a:.6f},{b:.6f}" for a,b in
                                               coords.itertuples(index=False, name=None)),
        "rounded_coordinate_keys_4dp": ";".join(keys),
        "rounded_coordinate_key_count_for_id": int(keys_per_id[site_id]),
        "recorded_site_id_count_at_coordinate_key": same_key_ids,
        "identity_discrepancy": status,
        "units": ";".join(sorted(g["units"].dropna().astype(str).unique())),
        "sample_durations": ";".join(sorted(g["sample_duration"].dropna().astype(str).unique())),
    })
result = pd.DataFrame(rows).sort_values("recorded_site_id")
result.to_csv(OUT / "results.csv", index=False, na_rep="")

# Reconciliation assertions: every selected row appears exactly once in site totals.
assert result["daily_records_2024"].sum() == len(y)
assert result["recorded_site_id"].is_unique
assert set(result["identity_discrepancy"]) <= {
    "NO_DISCREPANCY", "ID_HAS_MULTIPLE_ROUNDED_COORDINATES",
    "ROUNDED_COORDINATE_SHARED_BY_MULTIPLE_IDS",
    "BOTH_ID_SPLIT_AND_COORDINATE_SHARED"}
print(json.dumps({
    "year": YEAR, "input_rows": len(df), "rows_2024": len(x),
    "county_fips_2024_rows": int(county_fips.sum()),
    "county_polygon_2024_rows": int(x["in_county_polygon"].sum()),
    "selected_rows_both_tests": len(y), "site_count": len(result),
    "rounded_coordinate_key_count": int(y["coordinate_key_4dp"].nunique()),
    "discrepancy_counts": result["identity_discrepancy"].value_counts().to_dict(),
    "output": str(OUT / "results.csv")}, indent=2))
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py')