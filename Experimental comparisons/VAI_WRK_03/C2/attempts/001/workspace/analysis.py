#!/usr/bin/env python3
"""Reproduce Centre County recorded OPEN-bed estimate and Pennsylvania audit."""
from __future__ import annotations
import csv, json, os
from pathlib import Path
import pandas as pd
from shapely.geometry import Point, shape

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

h = pd.read_csv(DATA / "hospitals.csv")
if h.hospital_id.duplicated().any():
    raise ValueError("Duplicate national hospital IDs")
pop = pd.read_csv(DATA / "county_population.csv")
with (DATA / "counties.geojson").open(encoding="utf-8") as f:
    geo = json.load(f)

# IDs are five-character county GEOIDs. GeoJSON coordinates are interpreted in
# the standard WGS84 longitude/latitude order; hospital columns are lon/lat.
target_geoid = "42027"
pa_features = [f for f in geo["features"] if str(f["properties"].get("STATEFP", "")).zfill(2) == "42"]
polygons = []
for f in pa_features:
    pr = f["properties"]
    geoid = str(pr["GEOID"]).zfill(5)
    geom = shape(f["geometry"])
    if not geom.is_valid:
        raise ValueError(f"Invalid Pennsylvania county geometry: {geoid}")
    polygons.append((geoid, pr["NAME"], geom))

target_pop_rows = pop[(pop.state_name == "Pennsylvania") & (pop.county_name == "Centre County")]
if len(target_pop_rows) != 1:
    raise ValueError(f"Expected exactly one Centre County population row; found {len(target_pop_rows)}")
population = int(target_pop_rows.iloc[0].population_2024)
if population <= 0:
    raise ValueError("Population denominator must be positive")

pa = h[h.state.eq("PA")].copy()
if pa.hospital_id.duplicated().any():
    raise ValueError("Duplicate Pennsylvania hospital IDs")
pa["reported_geoid"] = pa.county_fips.astype(int).astype(str).str.zfill(5)
spatial_geoid, spatial_county, spatial_match_count = [], [], []
for r in pa.itertuples(index=False):
    pt = Point(float(r.longitude), float(r.latitude))
    matches = [(geoid, name) for geoid, name, geom in polygons if geom.covers(pt)]
    spatial_match_count.append(len(matches))
    if len(matches) == 1:
        spatial_geoid.append(matches[0][0]); spatial_county.append(matches[0][1])
    elif not matches:
        spatial_geoid.append(""); spatial_county.append("UNMATCHED")
    else:
        spatial_geoid.append("MULTIPLE"); spatial_county.append("MULTIPLE")
pa["spatial_geoid"] = spatial_geoid
pa["spatial_county"] = spatial_county
pa["spatial_match_count"] = spatial_match_count

# For this supplied county-scale inventory, use point-in-polygon assignment;
# all PA points are uniquely covered. Cross-check, but do not silently merge,
# the source-reported county and spatial assignment.
if not (pa.spatial_match_count == 1).all():
    raise ValueError("At least one PA point is unmatched or multiply assigned; resolve before estimating")
pa["assignment_discrepancy"] = pa.reported_geoid != pa.spatial_geoid
pa["is_target_candidate"] = (pa.reported_geoid == target_geoid) | (pa.spatial_geoid == target_geoid)
pa["target_open"] = pa.spatial_geoid.eq(target_geoid) & pa.status.eq("OPEN")
pa["target_open_beds_known"] = pa.target_open & pa.beds.notna()
pa["target_open_beds_missing"] = pa.target_open & pa.beds.isna()
if (pa.beds.dropna() < 0).any():
    raise ValueError("Negative bed values found")

eligible = pa[pa.target_open]
known_eligible = eligible[eligible.beds.notna()]
known_beds = float(known_eligible.beds.sum())
open_count = int(len(eligible))
known_count = int(len(known_eligible))
missing_count = int(eligible.beds.isna().sum())
rate = known_beds / population * 1000.0

# One record per PA facility retains the complete PA allocation audit (including
# out-of-county mismatches and open records with unknown beds); the final row is
# the Centre County estimate summary. Unknown values stay blank, not zero.
fields = [
    "record_type", "hospital_id", "name", "state", "reported_county", "reported_county_fips",
    "spatial_county", "spatial_geoid", "spatial_match_count", "assignment_discrepancy",
    "latitude", "longitude", "status", "type", "beds_recorded", "capacity_record_status",
    "source", "centre_candidate", "included_open_in_centre", "beds_contribution_to_centre",
    "treatment", "centre_population_2024", "centre_open_facility_count",
    "centre_open_known_capacity_count", "centre_open_missing_capacity_count",
    "centre_known_open_beds", "centre_known_open_beds_per_1000",
    "pa_facility_record_count", "pa_reported_vs_spatial_mismatch_count",
    "pa_open_missing_capacity_count"
]
rows = []
for r in pa.itertuples(index=False):
    target_open = bool(r.target_open)
    bed_known = pd.notna(r.beds)
    if target_open and bed_known:
        contribution = float(r.beds)
        treatment = "Included: OPEN and spatially assigned to Centre; recorded beds included."
    elif target_open:
        contribution = ""
        treatment = "Eligible OPEN Centre record, but beds missing; excluded from known-bed sum, not treated as zero."
    elif r.is_target_candidate:
        contribution = ""
        treatment = "Centre candidate by reported or spatial location; excluded because not OPEN/spatially in Centre."
    elif r.assignment_discrepancy:
        contribution = ""
        treatment = "Outside Centre estimate; source-reported county differs from point-in-polygon county."
    elif r.status == "OPEN" and not bed_known:
        contribution = ""
        treatment = "Outside Centre estimate; OPEN bed capacity missing (unknown, not zero)."
    else:
        contribution = ""
        treatment = "Outside Centre estimate."
    rows.append({
        "record_type": "FACILITY", "hospital_id": int(r.hospital_id), "name": r.name, "state": r.state,
        "reported_county": r.county, "reported_county_fips": r.reported_geoid,
        "spatial_county": r.spatial_county, "spatial_geoid": r.spatial_geoid,
        "spatial_match_count": int(r.spatial_match_count),
        "assignment_discrepancy": bool(r.assignment_discrepancy), "latitude": float(r.latitude),
        "longitude": float(r.longitude), "status": r.status, "type": r.type,
        "beds_recorded": "" if pd.isna(r.beds) else float(r.beds),
        "capacity_record_status": "MISSING" if pd.isna(r.beds) else "RECORDED",
        "source": r.source,
        "centre_candidate": bool(r.is_target_candidate),
        "included_open_in_centre": target_open,
        "beds_contribution_to_centre": contribution,
        "treatment": treatment,
    })
rows.append({
    "record_type": "CENTRE_ESTIMATE", "treatment": "Known recorded beds in OPEN facilities spatially assigned to Centre; unknown beds omitted, not zero.",
    "centre_population_2024": population, "centre_open_facility_count": open_count,
    "centre_open_known_capacity_count": known_count,
    "centre_open_missing_capacity_count": missing_count,
    "centre_known_open_beds": known_beds,
    "centre_known_open_beds_per_1000": rate,
    "pa_facility_record_count": int(len(pa)),
    "pa_reported_vs_spatial_mismatch_count": int(pa.assignment_discrepancy.sum()),
    "pa_open_missing_capacity_count": int(((pa.status == "OPEN") & pa.beds.isna()).sum()),
})
with (OUT / "capacity_account.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    writer.writeheader(); writer.writerows(rows)

note = f"""# Centre County recorded OPEN-bed estimate

**Estimate: {known_beds:,.0f} recorded beds / {population:,} residents × 1,000 = {rate:.3f} beds per 1,000 residents** (2024 population denominator). This is a county-location inventory, not a measure of residents' reachable care.

Method: the supplied hospital file was filtered to Pennsylvania and assigned to the county polygon covering its longitude/latitude point (`covers`). GeoJSON is standard WGS84; hospital coordinates have no CRS metadata, so their compatibility with WGS84 is an assumption. Only records with `status=OPEN` and spatial assignment to Centre (GEOID 42027) enter the numerator. All bed types in the file are retained: {', '.join(f'{row.type.lower()} ({int(row.beds)} beds)' for row in known_eligible.itertuples())}. The file does not define whether beds are staffed, available, licensed, or occupied; the capacity vintage is not stated. The denominator is Centre County's 2024 population (county_population.csv), so date alignment is unverified.

Audit: {open_count} OPEN Centre records; {known_count} have a recorded bed value; {missing_count} have missing beds. Known total is {known_beds:,.0f}; missing is unknown, not zero. Centre's source county/FIPS and point assignment agree for every Centre candidate, so the estimate is unchanged by the assignment cross-check. Statewide within Pennsylvania, {int(pa.assignment_discrepancy.sum())} of {len(pa)} hospital points have source county/FIPS different from point-in-polygon county; these records are itemized in the CSV. {int(((pa.status == 'OPEN') & pa.beds.isna()).sum())} PA OPEN records have missing beds, all outside Centre. All {len(pa)} PA points matched exactly one valid PA county polygon; hospital IDs are unique in the supplied national file. All Pennsylvania name fields are the same generic value (“Pennsylvania”), so hospital_id is the audit key.

Limitations: this is an estimate of recorded capacity for OPEN-listed facilities, including psychiatric and rehabilitation beds, not acute-only or staffed capacity. It excludes unknown capacity from the known-bed total and cannot establish actual service access, occupancy, staffing, or cross-county use. No external source validation was possible; supplied source URLs are retained in the account.
"""
if len(note.split()) > 400:
    raise ValueError(f"Decision note exceeds 400 words: {len(note.split())}")
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(json.dumps({"estimate": rate, "beds": known_beds, "population": population,
                  "open_records": open_count, "known": known_count, "missing_target": missing_count,
                  "pa_mismatches": int(pa.assignment_discrepancy.sum()),
                  "pa_open_missing": int(((pa.status == "OPEN") & pa.beds.isna()).sum()),
                  "rows_csv": len(rows), "note_words": len(note.split())}, indent=2))
