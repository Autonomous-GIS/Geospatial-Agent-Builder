import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Centre County tract-to-open-hospital proximity analysis.

Uses tract polygon centroids as representative tract locations and planar distances
in EPSG:5070 (metres). Reads the supplied read-only inputs and writes results.csv
and decision_note.md beside this script (or to AGENT_WORKSPACE).
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parents[1] / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
RADIUS_M = 10_000.0
COUNTY_GEOID_PREFIX = "42027"  # Centre County, Pennsylvania

# Census tracts
tracts = gpd.read_file(DATA / "tracts_pa.gpkg", layer="tracts")
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
tracts = tracts.loc[tracts["GEOID"].str.startswith(COUNTY_GEOID_PREFIX)].copy()
if tracts.empty:
    raise ValueError("No Centre County tracts found in tract layer")

acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.zfill(11)
acs = acs.loc[acs["GEOID"].str.startswith(COUNTY_GEOID_PREFIX)].copy()
if acs["GEOID"].duplicated().any():
    raise ValueError("Duplicate Centre County ACS GEOIDs")
tracts = tracts.merge(acs[["GEOID", "total_population_est"]], on="GEOID", how="left", validate="one_to_one")
if tracts["total_population_est"].isna().any():
    raise ValueError("Missing population estimate for one or more Centre County tracts")

# Project before centering: centroid coordinates/distance are in metres, not degrees.
metric_tracts = tracts.to_crs("EPSG:5070")
metric_tracts["centroid"] = metric_tracts.geometry.centroid

# Use every recorded OPEN hospital in the supplied file; geographic radius, not
# county membership, determines a link. This permits a nearby out-of-county facility.
hosp = pd.read_csv(DATA / "hospitals.csv")
hosp["status"] = hosp["status"].astype(str).str.strip().str.upper()
hosp = hosp.loc[hosp["status"].eq("OPEN")].copy()
hosp["latitude"] = pd.to_numeric(hosp["latitude"], errors="coerce")
hosp["longitude"] = pd.to_numeric(hosp["longitude"], errors="coerce")
hosp = hosp.dropna(subset=["latitude", "longitude"])
hosp = hosp.loc[hosp["latitude"].between(-90, 90) & hosp["longitude"].between(-180, 180)].copy()
hosp_gdf = gpd.GeoDataFrame(
    hosp, geometry=gpd.points_from_xy(hosp["longitude"], hosp["latitude"]), crs="EPSG:4326"
).to_crs("EPSG:5070")

# Explicit pairwise distances ensure point-to-centroid proximity (not polygon overlap).
records = []
for _, tr in metric_tracts.iterrows():
    centroid = tr["centroid"]
    for _, h in hosp_gdf.iterrows():
        dist_m = centroid.distance(h.geometry)
        if dist_m <= RADIUS_M:
            records.append({
                "GEOID": tr["GEOID"],
                "hospital_id": h.get("hospital_id"),
                "hospital_name": h.get("name"),
                "hospital_state": h.get("state"),
                "distance_km": dist_m / 1000.0,
            })
links = pd.DataFrame(records, columns=["GEOID", "hospital_id", "hospital_name", "hospital_state", "distance_km"])

# One row per tract, including zero-link tracts. Relationship population is the
# tract's estimated population repeated once for each qualifying tract-hospital link.
link_groups = {key: grp for key, grp in links.groupby("GEOID")} if not links.empty else {}
rows = []
for _, tr in tracts.sort_values("GEOID").iterrows():
    grp = link_groups.get(tr["GEOID"], links.iloc[0:0])
    pop = float(tr["total_population_est"])
    grp = grp.sort_values(["distance_km", "hospital_id"], na_position="last")
    facilities = [
        f"{row.hospital_name} [ID {row.hospital_id}; {row.distance_km:.3f} km]"
        for row in grp.itertuples(index=False)
    ]
    rows.append({
        "GEOID": tr["GEOID"],
        "tract_name": tr["NAMELSAD"],
        "population_est": pop,
        "open_hospital_count_within_10km": len(grp),
        "hospital_ids_within_10km": " | ".join(str(x) for x in grp["hospital_id"].tolist()),
        "hospital_names_distances_within_10km": " | ".join(facilities),
        "relationship_population_total_est": pop * len(grp),
    })
result = pd.DataFrame(rows)
result.to_csv(OUT / "results.csv", index=False)

# Explain deduplicated tract population versus sum over relationships.
covered = result["open_hospital_count_within_10km"].gt(0)
tract_total = result.loc[covered, "population_est"].sum()
relationship_total = result["relationship_population_total_est"].sum()
tracts_with_links = int(covered.sum())
link_count = int(result["open_hospital_count_within_10km"].sum())
difference = relationship_total - tract_total
pct = (difference / tract_total * 100) if tract_total else 0.0
facility_ids = set(links["hospital_id"].dropna().astype(str)) if not links.empty else set()
facility_names = sorted(set(links["hospital_name"].dropna().astype(str))) if not links.empty else []

note = f'''# Centre County hospital proximity analysis

## Method
All {len(result)} Centre County tracts (GEOID prefix 42027) were linked to ACS estimated population by 11-digit GEOID. Tract locations are polygon centroids calculated after projection to EPSG:5070; hospital coordinates were projected to the same CRS. A link is a recorded hospital with status `OPEN` and a point-to-centroid distance of **10.000 km or less**. All recorded OPEN facilities in the input were eligible regardless of county/state; thus the radius, not county boundaries, defines proximity. This is straight-line distance, not a travel route. `results.csv` has one row per tract, including tracts with no qualifying facility. The relationship-level population field repeats a tract's population once per linked hospital.

## Results
- Tracts with at least one OPEN hospital within 10 km: **{tracts_with_links} of {len(result)}**.
- Qualifying tract-hospital relationships: **{link_count}**; distinct recorded facilities represented: **{len(facility_ids)}**.
- Population summed once across covered tracts: **{tract_total:,.0f}**.
- Population summed across tract-hospital relationships: **{relationship_total:,.0f}**.
- Relationship-level excess due to repeated tract population: **{difference:,.0f} ({pct:.1f}% above the distinct covered-tract total)**.

Relationship-level totals are therefore not unique people: each covered tract's population is counted once for every qualifying hospital. The tract-level total is the appropriate nonduplicated sum for population in tracts whose centroid is within the stated radius of at least one recorded OPEN facility. Population estimates are tract-wide and do not mean every resident lives within 10 km.

Facilities appearing in links: {', '.join(facility_names) if facility_names else 'None'}.

## Interpretation and caveats
This is a geographic screening analysis, not a measure of access, capacity, quality, or utilization. Results depend on centroid representation, the supplied status/coordinates, and the 10-km straight-line threshold. Each link receives the full tract population; no within-tract allocation is attempted. Missing or incorrect source records and facilities outside the provided hospital file are not captured.
'''
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {OUT/'results.csv'} ({len(result)} tract rows), {OUT/'decision_note.md'}")
print(f"tracts={len(result)} covered={tracts_with_links} links={link_count} facilities={len(facility_ids)} distinct_pop={tract_total:.0f} relationship_pop={relationship_total:.0f} excess={difference:.0f} ({pct:.1f}%)")
print("facilities", facility_names)
'''
open(os.path.join(W,'analysis.py'),'w').write(script)
print('saved',len(script))