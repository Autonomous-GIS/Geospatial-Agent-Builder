from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Prepare Broward County recorded-OPEN hospital records from supplied inputs.

Reads hospitals.csv and counties.geojson from AGENT_DATA_DIR (read-only), writes
facilities.gpkg and audit.csv to AGENT_WORKSPACE. No geocoding or deduplication
is performed. Inputs are retained unchanged.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
HOSPITALS = DATA / "hospitals.csv"
COUNTIES = DATA / "counties.geojson"

raw = pd.read_csv(HOSPITALS)
required = {"hospital_id", "name", "state", "county", "county_fips", "latitude", "longitude", "beds", "type", "status", "source"}
missing = required - set(raw.columns)
if missing:
    raise ValueError(f"Missing required hospital columns: {sorted(missing)}")

# County selection uses source attributes; the boundary is independently used
# to check locations. Keep all source rows for the target county in the audit.
state = raw["state"].astype("string").str.strip().str.upper()
county = raw["county"].astype("string").str.strip().str.casefold()
broward = raw.loc[state.eq("FL") & county.eq("broward")].copy()
if broward.empty:
    raise ValueError("No FL / Broward records found")

counties = gpd.read_file(COUNTIES)
if counties.crs is None:
    raise ValueError("County boundary CRS is missing")
if "GEOID" not in counties or not counties["GEOID"].astype(str).eq("12011").any():
    raise ValueError("Could not identify Broward County (GEOID 12011) in boundary file")
boundary = counties.loc[counties["GEOID"].astype(str).eq("12011")].to_crs("EPSG:4326").geometry.unary_union

# Parse location/capacity explicitly. Do not impute missing values.
broward["latitude"] = pd.to_numeric(broward["latitude"], errors="coerce")
broward["longitude"] = pd.to_numeric(broward["longitude"], errors="coerce")
broward["beds"] = pd.to_numeric(broward["beds"], errors="coerce")
broward["status_norm"] = broward["status"].astype("string").str.strip().str.upper()
coords_valid = (broward["latitude"].between(-90, 90) & broward["longitude"].between(-180, 180)
                & broward["latitude"].notna() & broward["longitude"].notna())
inside = []
for lat, lon, valid in zip(broward.latitude, broward.longitude, coords_valid):
    inside.append(bool(valid and boundary.covers(gpd.points_from_xy([lon], [lat])[0])))
broward["location_in_broward"] = inside
broward["included"] = (broward["status_norm"].eq("OPEN") & coords_valid & broward["location_in_broward"])

# Record explicit data-quality observations, not inferred fixes.
def flags_for(row):
    flags = []
    if pd.isna(row.get("beds")): flags.append("missing_beds")
    elif row["beds"] < 0: flags.append("negative_beds")
    elif float(row["beds"]).is_integer() is False: flags.append("fractional_beds")
    if not coords_valid.loc[row.name]: flags.append("invalid_or_missing_coordinates")
    elif not row["location_in_broward"]: flags.append("point_outside_broward_boundary")
    if pd.isna(row.get("staff")): flags.append("missing_staff")
    if pd.isna(row.get("trauma")): flags.append("missing_trauma")
    if str(row.get("name", "")).strip().casefold() in {"florida", "unknown", ""}:
        flags.append("generic_or_uninformative_name")
    if str(row.get("state", "")).strip().upper() != "FL" or str(row.get("county", "")).strip().casefold() != "broward":
        flags.append("county_attribute_mismatch")
    return ";".join(flags) if flags else "none_observed"

broward["quality_flags"] = broward.apply(flags_for, axis=1)
broward["decision"] = broward["included"].map({True: "included_open_valid_location", False: "excluded"})
closed_or_other = ~broward["status_norm"].eq("OPEN")
broward.loc[closed_or_other, "decision"] = "excluded_status_not_open"
broward.loc[broward["status_norm"].eq("OPEN") & ~coords_valid, "decision"] = "excluded_invalid_location"
broward.loc[broward["status_norm"].eq("OPEN") & coords_valid & ~broward["location_in_broward"], "decision"] = "excluded_outside_broward_boundary"

# One audit row per Broward source row, including excluded rows.
audit_cols = ["hospital_id", "name", "state", "county", "county_fips", "status", "type", "beds", "latitude", "longitude", "source", "included", "decision", "location_in_broward", "quality_flags"]
broward[audit_cols].to_csv(OUT / "audit.csv", index=False)

selected = broward.loc[broward["included"]].copy()
# Keep raw source fields and add an explicit, consistently named capacity field.
selected["source_id"] = selected["hospital_id"].astype("string")
selected["facility_name"] = selected["name"].astype("string")
selected["facility_type"] = selected["type"].astype("string")
selected["status_recorded"] = selected["status"].astype("string")
selected["bed_capacity"] = selected["beds"]
selected["location_method"] = "source_coordinates"
selected["location_quality"] = "coordinate_in_broward_boundary; not independently verified"
selected["source_name"] = selected["source"].astype("string")
selected["source_date"] = pd.NA  # not supplied in input
selected["review_status"] = "not_independently_reviewed"
points = gpd.GeoDataFrame(
    selected[["source_id", "hospital_id", "facility_name", "name", "facility_type", "status_recorded", "beds", "bed_capacity", "state", "county", "county_fips", "latitude", "longitude", "staff", "trauma", "helipad", "source_name", "source_date", "location_method", "location_quality", "review_status"]].copy(),
    geometry=gpd.points_from_xy(selected["longitude"], selected["latitude"]), crs="EPSG:4326")
points.to_file(OUT / "facilities.gpkg", layer="facilities", driver="GPKG", index=False)

# Small deterministic run summary for reproducibility and to catch empty/invalid output.
check = gpd.read_file(OUT / "facilities.gpkg", layer="facilities")
if len(check) != int(broward["included"].sum()) or check.crs is None or not check.geometry.geom_type.eq("Point").all():
    raise RuntimeError("GeoPackage validation failed")
if check["hospital_id"].duplicated().any() or check.geometry.is_empty.any():
    raise RuntimeError("Duplicate identifier or empty geometry in output")
print(f"Broward input rows: {len(broward)}; included: {len(check)}; excluded: {len(broward)-len(check)}")
print(f"Wrote {OUT / 'facilities.gpkg'} and {OUT / 'audit.csv'}; CRS={check.crs}")
'''
(ws/'analysis.py').write_text(script)
