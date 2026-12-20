#!/usr/bin/env python3
"""Rebuild Centre County recorded-OPEN-bed account from supplied local inputs."""
from pathlib import Path
import os, json
import pandas as pd
from shapely.geometry import shape, Point

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
TARGET = "42027"  # Centre County, PA
STATE = "42"

hospitals = pd.read_csv(DATA / "hospitals.csv")
pop = pd.read_csv(DATA / "county_population.csv", dtype={"GEOID": str})
with open(DATA / "counties.geojson", encoding="utf-8") as f:
    geo = json.load(f)

# Use county polygons only for point-in-polygon assignment within Pennsylvania.
polys = {}
for feature in geo["features"]:
    props = feature["properties"]
    geoid = str(props.get("GEOID", "")).zfill(5)
    if geoid.startswith(STATE):
        polys[geoid] = shape(feature["geometry"])

def norm_fips(value):
    if pd.isna(value):
        return ""
    return str(int(float(value))).zfill(5)

def spatial_fips(row):
    if row["state"] != "PA" or pd.isna(row["latitude"]) or pd.isna(row["longitude"]):
        return ""
    point = Point(float(row["longitude"]), float(row["latitude"]))
    # covers includes points exactly on polygon boundaries.
    found = [code for code, polygon in polys.items() if polygon.covers(point)]
    return found[0] if found else ""

hospitals["reported_fips"] = hospitals["county_fips"].map(norm_fips)
hospitals["spatial_fips"] = hospitals.apply(spatial_fips, axis=1)
hospitals["assignment_match"] = hospitals.apply(
    lambda r: bool(r["reported_fips"] and r["spatial_fips"] and r["reported_fips"] == r["spatial_fips"]), axis=1)

# Include any record either reported in Centre or whose mapped point falls in Centre,
# so that a county-code/location conflict cannot silently omit a facility.
scoped = hospitals[(hospitals.reported_fips == TARGET) | (hospitals.spatial_fips == TARGET)].copy()
scoped["scope_basis"] = scoped.apply(
    lambda r: "reported and spatial Centre" if r.reported_fips == TARGET and r.spatial_fips == TARGET
    else ("reported county Centre; point elsewhere/unassigned" if r.reported_fips == TARGET
          else "point in Centre; reported county elsewhere/unassigned"), axis=1)
scoped["beds_missing"] = scoped["beds"].isna()
scoped["included_in_open_bed_total"] = scoped["status"].astype(str).str.upper().eq("OPEN") & scoped["beds"].notna()
scoped["included_beds"] = scoped["beds"].where(scoped["included_in_open_bed_total"], 0)
# Preserve a blank for OPEN rows with unknown capacity; do not imply zero beds.
unknown_open = scoped["status"].astype(str).str.upper().eq("OPEN") & scoped["beds"].isna()
scoped.loc[unknown_open, "included_beds"] = float("nan")
scoped["capacity_disposition"] = scoped.apply(
    lambda r: "OPEN; recorded beds included" if r.included_in_open_bed_total
    else ("OPEN; beds missing, contribution unknown (not treated as zero)" if str(r.status).upper() == "OPEN" and r.beds_missing
          else "not OPEN; excluded from OPEN-bed numerator"), axis=1)

columns = ["hospital_id", "name", "state", "county", "county_fips", "reported_fips",
           "spatial_fips", "assignment_match", "scope_basis", "latitude", "longitude",
           "status", "type", "beds", "beds_missing", "staff", "included_in_open_bed_total",
           "included_beds", "capacity_disposition", "source"]
scoped[columns].sort_values("hospital_id").to_csv(OUT / "capacity_account.csv", index=False)

p = pop[(pop["GEOID"].astype(str).str.zfill(5) == TARGET) & (pop["state_fips"] == 42)]
if len(p) != 1:
    raise ValueError(f"Expected one population row for {TARGET}, found {len(p)}")
population = int(p.iloc[0]["population_2024"])
open_rows = scoped[scoped["status"].astype(str).str.upper() == "OPEN"]
known_open_beds = int(open_rows["beds"].sum(min_count=1) or 0)
missing_open_capacity = int(open_rows["beds"].isna().sum())
rate = known_open_beds / population * 1000
acute_beds = int(open_rows.loc[open_rows["type"].eq("GENERAL ACUTE CARE"), "beds"].sum())
pa = hospitals[hospitals["state"] == "PA"]
pa_mismatch = int((pa["reported_fips"].ne("") & pa["spatial_fips"].ne("") & ~pa["assignment_match"]).sum())
centre_mismatch = int((scoped["reported_fips"].ne("") & scoped["spatial_fips"].ne("") & ~scoped["assignment_match"]).sum())

note = f"""# Centre County, Pennsylvania — recorded OPEN-bed estimate

**Estimate: {known_open_beds:,} recorded beds / {population:,} residents × 1,000 = {rate:.3f} beds per 1,000 residents** (about {rate:.2f}). This is a data-record estimate, not a measure of beds currently staffed, vacant, or available.

## Accounting choices and audit
- Source files: `hospitals.csv`, `county_population.csv`, and `counties.geojson` supplied with this task. Population is the provided 2024 value. The reproducible calculation and point-in-polygon test are in `analysis.py`; row-level dispositions are in `capacity_account.csv`.
- Scope includes records either coded to Centre (FIPS {TARGET}) **or** whose longitude/latitude falls in the Centre polygon. Of {len(scoped)} in-scope records, {len(open_rows)} are marked OPEN. Their recorded bed counts sum to {known_open_beds:,}; missing OPEN-bed values: {missing_open_capacity}. All {len(open_rows)} OPEN records have a bed value, but the `staff` field is blank for {int(open_rows['staff'].isna().sum())}. The dataset's facility-name field is recorded as “Pennsylvania” for these rows, so row IDs—not names—identify the records.
- Includes all OPEN facility types (general acute care, rehabilitation, and psychiatric): {known_open_beds - acute_beds:,} non-general-acute beds plus {acute_beds:,} general-acute beds. Restricting to general acute care only would give {acute_beds / population * 1000:.3f} per 1,000; it is not the headline scope.
- Comparing PA county codes with point-in-polygon assignments finds {pa_mismatch} mismatched PA records overall, but {centre_mismatch} in this Centre scope. No apparent Centre assignment conflict changes the numerator. The account still records both assignment fields for review.

## Interpretation
“OPEN” is facility status, and `beds` is the supplied capacity field; neither establishes that a bed is staffed or open for immediate admission. No unknown bed count was imputed. The estimate does not capture facilities omitted from the source extract or beds missing outside the scoped records. Treat it as recorded capacity per resident, not actual surge or accessible capacity.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {OUT/'capacity_account.csv'} ({len(scoped)} rows), {OUT/'decision_note.md'}")
print(f"OPEN beds={known_open_beds}; population={population}; rate={rate:.6f}; PA assignment mismatches={pa_mismatch}; Centre mismatches={centre_mismatch}")
