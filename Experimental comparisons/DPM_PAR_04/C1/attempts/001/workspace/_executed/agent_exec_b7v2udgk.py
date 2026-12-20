import os, textwrap, pathlib, subprocess, sys
work=pathlib.Path(os.environ['AGENT_WORKSPACE']); work.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Build a 2024 Travis County PM2.5 site inventory and identity comparison.

Inputs are read-only files in AGENT_DATA_DIR (pm25_daily.csv, counties.geojson).
Outputs are written to AGENT_WORKSPACE. Site identity comparison is descriptive:
source identifier = state_fips/county_fips/site_num (POC excluded); coordinate
key = latitude/longitude rounded to four decimal places.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import pandas as pd
from shapely.geometry import Point, shape

YEAR = 2024
COUNTY_GEOID = "48453"
DATA_DIR = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT_DIR = Path(os.environ.get("AGENT_WORKSPACE", "."))
CSV_PATH = DATA_DIR / "pm25_daily.csv"
GEO_PATH = DATA_DIR / "counties.geojson"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Load IDs as strings to retain source representation (including leading zeroes).
df = pd.read_csv(CSV_PATH, dtype={
    "state_fips": "string", "county_fips": "string", "site_num": "string", "poc": "string"
}, parse_dates=["date_local"])
required = {"state_fips", "county_fips", "site_num", "poc", "latitude", "longitude", "date_local"}
missing = required.difference(df.columns)
if missing:
    raise ValueError(f"Input missing required columns: {sorted(missing)}")

with GEO_PATH.open(encoding="utf-8") as f:
    geo = json.load(f)
features = [ft for ft in geo["features"] if str(ft.get("properties", {}).get("GEOID")) == COUNTY_GEOID]
if len(features) != 1:
    raise ValueError(f"Expected exactly one county GEOID {COUNTY_GEOID}, found {len(features)}")
# GeoJSON coordinates are longitude/latitude (WGS84 per RFC 7946).
county_geom = shape(features[0]["geometry"])

annual = df.loc[df["date_local"].dt.year.eq(YEAR)].copy()
annual = annual.dropna(subset=["latitude", "longitude", "state_fips", "county_fips", "site_num"])
# Select records by point-in-county, not by ID alone. covers includes boundary points.
in_county = annual.apply(lambda r: county_geom.covers(Point(float(r.longitude), float(r.latitude))), axis=1)
county = annual.loc[in_county].copy()
if county.empty:
    raise ValueError("No 2024 PM2.5 records fall within the county polygon")

# Normalize FIPS solely for a consistency check; retain source ID strings below.
def pad_fips(value: str, width: int) -> str:
    return str(value).strip().zfill(width)
county["state_fips_norm"] = county["state_fips"].map(lambda x: pad_fips(x, 2))
county["county_fips_norm"] = county["county_fips"].map(lambda x: pad_fips(x, 3))
county["site_num_norm"] = county["site_num"].astype(str).str.strip()
county["site_id"] = (county["state_fips_norm"] + "-" + county["county_fips_norm"] + "-" + county["site_num_norm"])
county["latitude_4"] = county["latitude"].round(4)
county["longitude_4"] = county["longitude"].round(4)
county["coord_key"] = list(zip(county["latitude_4"], county["longitude_4"]))

# Mapping counts detect both forms of identity disagreement.
id_to_coords = county.groupby("site_id")["coord_key"].nunique().to_dict()
coord_to_ids = county.groupby("coord_key")["site_id"].nunique().to_dict()
coord_members = county.groupby("coord_key")["site_id"].agg(lambda s: sorted(set(s))).to_dict()

rows = []
for site_id, g in county.groupby("site_id", sort=True):
    # A site can have multiple POCs; POC is a monitor designation, not a physical-site key.
    coords = sorted(set(g["coord_key"]))
    unique_exact = sorted(set(zip(g["latitude"].astype(float), g["longitude"].astype(float))))
    rounded_count = len(coords)
    coord_ids = sorted(set(i for coord in coords for i in coord_members[coord]))
    issues = []
    if id_to_coords[site_id] > 1:
        issues.append("identifier_has_multiple_rounded_coordinates")
    if any(coord_to_ids[c] > 1 for c in coords):
        issues.append("rounded_coordinate_shared_by_multiple_identifiers")
    if issues:
        status = ";".join(issues)
    else:
        status = "one_to_one"
    one_coord = coords[0] if rounded_count == 1 else (None, None)
    rows.append({
        "site_id": site_id,
        "state_fips": g["state_fips_norm"].iloc[0],
        "county_fips": g["county_fips_norm"].iloc[0],
        "site_num": g["site_num_norm"].iloc[0],
        "poc_values": ";".join(sorted(set(g["poc"].dropna().astype(str)))),
        "poc_count": g["poc"].nunique(dropna=True),
        "daily_record_count": len(g),
        "distinct_observation_dates": g["date_local"].dt.date.nunique(),
        "first_observation_date": g["date_local"].min().date().isoformat(),
        "last_observation_date": g["date_local"].max().date().isoformat(),
        "exact_coordinate_count": len(unique_exact),
        "rounded_coordinates_per_identifier": id_to_coords[site_id],
        "latitude_rounded_4": one_coord[0],
        "longitude_rounded_4": one_coord[1],
        "rounded_coordinate_keys": ";".join(f"{lat:.4f},{lon:.4f}" for lat, lon in coords),
        "identifier_count_at_rounded_coordinate": max(coord_to_ids[c] for c in coords),
        "site_ids_at_rounded_coordinate": ";".join(coord_ids),
        "identity_comparison": status,
    })

result = pd.DataFrame(rows).sort_values("site_id")
result.to_csv(OUT_DIR / "results.csv", index=False, na_rep="")

# County assignment should agree with the recorded AQS-style FIPS for the selected data.
fips_consistent = bool(((county["state_fips_norm"] == "48") & (county["county_fips_norm"] == "453")).all())
id_count = county["site_id"].nunique()
coord_count = county["coord_key"].nunique()
id_splits = int((pd.Series(id_to_coords) > 1).sum())
coord_collisions = int((pd.Series(coord_to_ids) > 1).sum())
discrepant_sites = int((result["identity_comparison"] != "one_to_one").sum())
if not fips_consistent:
    fips_statement = "Some geometrically in-county records have source FIPS differing from 48/453; inspect the CSV/source records."
else:
    fips_statement = "All selected records' recorded FIPS agree with Travis County (48/453)."
if id_splits or coord_collisions:
    discrepancy_statement = (f"Discrepancies: {id_splits} source identifiers map to multiple rounded coordinate keys; "
                            f"{coord_collisions} rounded coordinate keys are shared by multiple source identifiers.")
else:
    discrepancy_statement = "No identifier/coordinate grouping discrepancies were found at four-decimal rounding."

note = f"""# 2024 Travis County physical PM2.5 monitoring-site inventory

## Scope and method

Source: `pm25_daily.csv` (daily PM2.5 records) and `counties.geojson` (Travis County, GEOID {COUNTY_GEOID}). Included records dated in calendar year {YEAR} whose longitude/latitude point is covered by the county polygon; boundary points are included. GeoJSON coordinates were treated as WGS84 longitude/latitude. {fips_statement}

Physical site identity was represented by the recorded state/county/site number (`state_fips-county_fips-site_num`); POC was treated as a monitor designation, not a separate physical site. Coordinate identity was tested independently by latitude/longitude rounded to four decimal places. The CSV contains one row per recorded site ID, its POC and observation summary, rounded coordinate key(s), the number of IDs sharing those keys, and discrepancy flags. Daily record counts are input rows, not necessarily unique samples.

## Findings

The inventory contains **{id_count} identifier-defined sites** in **{len(county)} daily records**, and **{coord_count} distinct four-decimal coordinate keys**. {discrepancy_statement} Therefore the two approaches yield {'the same number of groups' if id_count == coord_count else 'different numbers of groups'}; inspect row-level flags and key membership rather than treating rounded coordinates as authoritative identity. The inventory is limited to sites represented in this input during 2024; it is not evidence of all operating physical monitors or of continuity beyond the year.

## Identity caveat

A rounded-coordinate match is a comparison proxy, not proof that records are the same site: rounding can merge nearby facilities, and coordinate changes can reflect reporting precision or relocation. The available file has no site names, explicit crosswalk, accuracy metadata, or relocation history. Preserve source identifiers and review any flagged cases before merging.
"""
(OUT_DIR / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote results.csv ({len(result)} sites), decision_note.md; records={len(county)}, ids={id_count}, coordinate_keys={coord_count}, id_splits={id_splits}, coordinate_collisions={coord_collisions}, flagged_sites={discrepant_sites}")
'''
(work/'analysis.py').write_text(script,encoding='utf-8')
print('wrote',work/'analysis.py')