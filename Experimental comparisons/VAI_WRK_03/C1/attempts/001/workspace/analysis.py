#!/usr/bin/env python3
"""Rebuild the Centre County hospital-bed account from the supplied local files."""
import os, json
from pathlib import Path
import pandas as pd
from shapely.geometry import shape, Point

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
HOSPITALS = pd.read_csv(DATA / "hospitals.csv")
POP = pd.read_csv(DATA / "county_population.csv")
GEO = json.loads((DATA / "counties.geojson").read_text())
TARGET = "42027"  # Centre County, Pennsylvania

feature = next(f for f in GEO["features"] if f["properties"]["GEOID"] == TARGET)
centre = shape(feature["geometry"])
pop_row = POP[(POP.state_fips == 42) & (POP.county_fips == 27)]
if len(pop_row) != 1:
    raise ValueError("Expected exactly one Centre County population row")
population = int(pop_row.iloc[0].population_2024)
pa_polys = {f["properties"]["GEOID"]: shape(f["geometry"])
            for f in GEO["features"] if f["properties"]["STATEFP"] == "42"}
pa = HOSPITALS[HOSPITALS.state.eq("PA")].copy()
all_matches = []
for row in pa.itertuples():
    point = Point(float(row.longitude), float(row.latitude))
    all_matches.append([fips for fips, polygon in pa_polys.items() if polygon.covers(point)])
pa["spatial_matches"] = all_matches
pa["spatial_fips"] = [x[0] if len(x) == 1 else "" for x in all_matches]
pa["reported_fips"] = pa.county_fips.astype(int).astype(str).str.zfill(5)
pa["geographic_discrepancy"] = [len(m) != 1 or (len(m) == 1 and m[0] != f)
                                  for m, f in zip(all_matches, pa.reported_fips)]
pa["is_centre_candidate"] = (pa.reported_fips == TARGET) | pa.spatial_fips.eq(TARGET)
pa["open_missing_beds"] = pa.status.eq("OPEN") & pa.beds.isna()
# Include targets, PA OPEN rows with unknown bed counts, and all PA county assignment anomalies.
ledger = pa[pa.is_centre_candidate | pa.open_missing_beds | pa.geographic_discrepancy].drop_duplicates("hospital_id")
candidates = pa[pa.is_centre_candidate]
if candidates.empty:
    raise ValueError("No Centre County facility candidates found")
eligible = candidates[candidates.status.eq("OPEN") & candidates.beds.notna()]
beds_total = float(eligible.beds.sum())
rate = beds_total / population * 1000

rows = []
for row in ledger.itertuples():
    target = bool(row.is_centre_candidate)
    include = target and row.status == "OPEN" and pd.notna(row.beds)
    flags = []
    if target: flags.append("reported or point-in-polygon Centre candidate")
    if row.open_missing_beds: flags.append("OPEN Pennsylvania record; beds missing (not imputed)")
    if row.geographic_discrepancy: flags.append("reported county FIPS differs from point-in-polygon county")
    if target and pd.isna(row.beds): flags.append("Centre candidate; missing beds")
    if target and pd.isna(row.staff): flags.append("staffed-bed field missing")
    if target and not include: flags.append("excluded from Centre numerator")
    if not target: flags.append("diagnostic only; outside Centre estimate")
    rows.append({
        "row_kind":"FACILITY", "hospital_id":row.hospital_id, "name":row.name, "state":row.state,
        "reported_county":row.county, "reported_county_fips":row.reported_fips,
        "point_in_polygon_county_fips":row.spatial_fips,
        "point_county_match_count":len(row.spatial_matches),
        "geographic_discrepancy":bool(row.geographic_discrepancy), "status":row.status,
        "facility_type":row.type, "recorded_beds":row.beds, "staffed_beds_field":row.staff,
        "source_url":row.source, "audit_flags":" | ".join(flags),
        "centre_candidate":target, "included_in_centre_estimate":include,
        "beds_contribution":float(row.beds) if include else 0,
        "population_2024":population,
        "rate_contribution_per_1000":float(row.beds)/population*1000 if include else 0.0,
        "estimate_beds_total":"", "estimate_per_1000":""})

rows.append({
    "row_kind":"SUMMARY", "hospital_id":"",
    "name":"Centre County, Pennsylvania — recorded OPEN beds, all listed facility types",
    "state":"PA", "reported_county":"Centre", "reported_county_fips":TARGET,
    "point_in_polygon_county_fips":TARGET, "point_county_match_count":"",
    "geographic_discrepancy":False, "status":"OPEN", "facility_type":"All types",
    "recorded_beds":"", "staffed_beds_field":"",
    "source_url":"hospitals.csv; counties.geojson; county_population.csv",
    "audit_flags":f"{len(candidates)} Centre candidates; {int(candidates.beds.isna().sum())} missing beds; "
                  f"{int(candidates.geographic_discrepancy.sum())} Centre assignment discrepancies; "
                  f"{int(pa.geographic_discrepancy.sum())} PA discrepancies statewide",
    "centre_candidate":True, "included_in_centre_estimate":True,
    "beds_contribution":beds_total, "population_2024":population,
    "rate_contribution_per_1000":rate, "estimate_beds_total":beds_total,
    "estimate_per_1000":rate})
columns=["row_kind","hospital_id","name","state","reported_county","reported_county_fips",
"point_in_polygon_county_fips","point_county_match_count","geographic_discrepancy","status",
"facility_type","recorded_beds","staffed_beds_field","source_url","audit_flags",
"centre_candidate","included_in_centre_estimate","beds_contribution","population_2024",
"rate_contribution_per_1000","estimate_beds_total","estimate_per_1000"]
account = pd.DataFrame(rows, columns=columns)
account.to_csv(OUT / "capacity_account.csv", index=False)
# Independent identities catch accidental row loss or double counting.
assert int(eligible.beds.sum()) == beds_total
assert abs(account.loc[account.row_kind.eq("FACILITY"), "beds_contribution"].sum() - beds_total) < 1e-9
assert abs(rate - beds_total / population * 1000) < 1e-12
print(f"Centre OPEN recorded beds={beds_total:g}; population={population}; rate={rate:.6f}/1,000")
print(f"Centre candidate rows={len(candidates)}; Centre geographic mismatches="
      f"{int(candidates.geographic_discrepancy.sum())}; Pennsylvania mismatches="
      f"{int(pa.geographic_discrepancy.sum())}; PA OPEN unknown beds="
      f"{int(pa.open_missing_beds.sum())}")
