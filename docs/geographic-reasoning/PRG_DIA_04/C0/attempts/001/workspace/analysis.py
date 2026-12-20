#!/usr/bin/env python3
# Centre County tract-to-open-hospital proximity analysis.
# Tract centroids and planar distances use EPSG:5070 (metres).
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parents[1] / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
RADIUS_M = 10_000.0
COUNTY_GEOID_PREFIX = "42027"

tracts = gpd.read_file(DATA / "tracts_pa.gpkg", layer="tracts")
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
tracts = tracts.loc[tracts["GEOID"].str.startswith(COUNTY_GEOID_PREFIX)].copy()
if tracts.empty:
    raise ValueError("No Centre County tracts found")
acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.zfill(11)
acs = acs.loc[acs["GEOID"].str.startswith(COUNTY_GEOID_PREFIX)].copy()
if acs["GEOID"].duplicated().any():
    raise ValueError("Duplicate Centre County ACS GEOIDs")
tracts = tracts.merge(acs[["GEOID", "total_population_est"]], on="GEOID", how="left", validate="one_to_one")
if tracts["total_population_est"].isna().any():
    raise ValueError("Missing population estimate for one or more Centre County tracts")
metric_tracts = tracts.to_crs("EPSG:5070")
metric_tracts["centroid"] = metric_tracts.geometry.centroid

# Any OPEN hospital in the supplied file can qualify; the 10-km radius, not
# county membership, defines the relationship.
hosp = pd.read_csv(DATA / "hospitals.csv")
hosp["status"] = hosp["status"].astype(str).str.strip().str.upper()
hosp = hosp.loc[hosp["status"].eq("OPEN")].copy()
hosp["latitude"] = pd.to_numeric(hosp["latitude"], errors="coerce")
hosp["longitude"] = pd.to_numeric(hosp["longitude"], errors="coerce")
hosp = hosp.dropna(subset=["latitude", "longitude"])
hosp = hosp.loc[hosp["latitude"].between(-90, 90) & hosp["longitude"].between(-180, 180)].copy()
hosp_gdf = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs="EPSG:4326").to_crs("EPSG:5070")

records = []
for _, tr in metric_tracts.iterrows():
    centroid = tr["centroid"]
    for _, h in hosp_gdf.iterrows():
        dist_m = centroid.distance(h.geometry)
        if dist_m <= RADIUS_M:
            records.append({"GEOID": tr["GEOID"], "hospital_id": h.get("hospital_id"),
                            "hospital_name": h.get("name"), "distance_km": dist_m / 1000.0})
links = pd.DataFrame(records, columns=["GEOID", "hospital_id", "hospital_name", "distance_km"])
link_groups = {k: v for k, v in links.groupby("GEOID")} if not links.empty else {}
rows = []
for _, tr in tracts.sort_values("GEOID").iterrows():
    grp = link_groups.get(tr["GEOID"], links.iloc[0:0]).sort_values(["distance_km", "hospital_id"], na_position="last")
    pop = float(tr["total_population_est"])
    facilities = [f"{r.hospital_name} [ID {r.hospital_id}; {r.distance_km:.3f} km]" for r in grp.itertuples(index=False)]
    rows.append({"GEOID": tr["GEOID"], "tract_name": tr["NAMELSAD"], "population_est": pop,
        "open_hospital_count_within_10km": len(grp),
        "hospital_ids_within_10km": " | ".join(str(x) for x in grp["hospital_id"].tolist()),
        "hospital_names_distances_within_10km": " | ".join(facilities),
        "relationship_population_total_est": pop * len(grp)})
result = pd.DataFrame(rows)
result.to_csv(OUT / "results.csv", index=False)
covered = result["open_hospital_count_within_10km"].gt(0)
tract_total = result.loc[covered, "population_est"].sum()
relationship_total = result["relationship_population_total_est"].sum()
tracts_with_links = int(covered.sum())
link_count = int(result["open_hospital_count_within_10km"].sum())
difference = relationship_total - tract_total
pct = difference / tract_total * 100 if tract_total else 0.0
facility_ids = set(links["hospital_id"].dropna().astype(str)) if not links.empty else set()
facility_names = sorted(set(links["hospital_name"].dropna().astype(str))) if not links.empty else []
facility_records = links[["hospital_id", "hospital_name"]].drop_duplicates().sort_values("hospital_id") if not links.empty else pd.DataFrame(columns=["hospital_id", "hospital_name"])
facility_listing = "; ".join(f"ID {r.hospital_id} (source name: {r.hospital_name})" for r in facility_records.itertuples(index=False)) or "None"
note = f'''# Centre County hospital proximity analysis

## Method
All {len(result)} Centre County tracts (GEOID prefix 42027) were joined to ACS estimated population by 11-digit GEOID. Tract locations are polygon centroids calculated after projection to EPSG:5070; hospital points were projected to the same CRS. A link is a recorded hospital with status `OPEN` and a point-to-centroid distance of **10.000 km or less**. All recorded OPEN facilities in the input were eligible regardless of county/state; the radius, not county boundaries, defines proximity. This is straight-line distance, not a travel route. `results.csv` has one row per tract, including those with no qualifying facility. The relationship-level population field repeats a tract's population once per linked hospital.

## Results
- Tracts with at least one OPEN hospital within 10 km: **{tracts_with_links} of {len(result)}**.
- Qualifying tract-hospital relationships: **{link_count}**; distinct recorded facilities represented: **{len(facility_ids)}**.
- Population summed once across covered tracts: **{tract_total:,.0f}**.
- Population summed across tract-hospital relationships: **{relationship_total:,.0f}**.
- Relationship-level excess due to repeated tract population: **{difference:,.0f} ({pct:.1f}% above the distinct covered-tract total)**.

Relationship-level totals are not unique people: each covered tract's population is counted once per qualifying hospital. The tract-level total is the nonduplicated sum for tracts whose centroid is within 10 km of at least one recorded OPEN facility. Estimates are tract-wide and do not mean every resident lives within 10 km.

Qualifying facility records: {facility_listing}. The supplied name field is recorded as `Pennsylvania` for these facility IDs, so IDs are the unambiguous identifiers in the tract listing.

## Interpretation and caveats
This is a geographic screening analysis, not a measure of access, capacity, quality, or utilization. Results depend on centroid representation, supplied status/coordinates, and the 10-km straight-line threshold. Each link receives the full tract population; no within-tract allocation is attempted. Missing or incorrect source records and facilities outside the supplied hospital file are not captured.
'''
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"tracts={len(result)} covered={tracts_with_links} links={link_count} facilities={len(facility_ids)} distinct_pop={tract_total:.0f} relationship_pop={relationship_total:.0f} excess={difference:.0f} ({pct:.1f}%)")
print("facility names:", facility_names)
