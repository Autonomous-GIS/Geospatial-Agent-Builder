import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
code=r'''#!/usr/bin/env python3
"""Create comparable county indicators from supplied Arizona input files."""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
COUNTIES = {"04013": "Maricopa", "04021": "Pinal", "04019": "Pima"}
AREA_CRS = "EPSG:26912"  # UTM zone 12N; suitable for these counties

# Population denominators
pop = pd.read_csv(DATA / "county_population.csv", dtype={"GEOID": str})
pop["GEOID"] = pop["GEOID"].str.zfill(5)
pop = pop[pop.GEOID.isin(COUNTIES)].set_index("GEOID")

# County polygons define the common county boundary and area denominator.
counties = gpd.read_file(DATA / "counties.geojson")
counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
counties = counties[counties.GEOID.isin(COUNTIES)].to_crs(AREA_CRS).set_index("GEOID")

# Count source records by reported county/status. The hospital file has unique
# hospital_id values for these counties; beds are summed only when reported.
hosp = pd.read_csv(DATA / "hospitals.csv")
hosp = hosp[(hosp.state == "AZ") & hosp.county_fips.astype(str).str.zfill(5).isin(COUNTIES)].copy()
hosp["county_geoid"] = hosp.county_fips.astype(str).str.zfill(5)
hosp["status"] = hosp.status.astype(str).str.strip().str.upper()
hosp["type"] = hosp.type.astype(str).str.strip().str.upper()
hosp_open = hosp[hosp.status == "OPEN"]

# Only roads assigned to these county GEOIDs are read. Clip to the county
# polygons so boundary-crossing line portions are not attributed outside.
roads = gpd.read_file(DATA / "roads_az.gpkg", where="county_geoid IN ('04013','04021','04019')").to_crs(AREA_CRS)
road_data = {}
for geoid, county in COUNTIES.items():
    geom = counties.loc[geoid].geometry
    subset = roads[roads.county_geoid == geoid]
    clipped = subset.geometry.intersection(geom)
    road_data[geoid] = {
        "mapped_road_feature_count": int(len(subset)),
        "mapped_road_length_km": float(clipped.length.sum() / 1000),
    }

rows = []
for geoid, county in COUNTIES.items():
    popn = int(pop.loc[geoid, "population_2024"])
    area_km2 = float(counties.loc[geoid].geometry.area / 1e6)
    hh = hosp_open[hosp_open.county_geoid == geoid]
    beds = pd.to_numeric(hh.beds, errors="coerce")
    n_open = int(len(hh))
    acute = int((hh.type == "GENERAL ACUTE CARE").sum())
    rlen = road_data[geoid]["mapped_road_length_km"]
    n_bed = int(beds.notna().sum())
    rows.append({
        "county": county,
        "county_geoid": geoid,
        "population_2024": popn,
        "county_area_km2": area_km2,
        "open_hospital_records": n_open,
        "open_hospitals_per_100k": n_open / popn * 100000,
        "open_general_acute_records": acute,
        "open_general_acute_per_100k": acute / popn * 100000,
        "open_beds_reported": float(beds.sum()),
        "open_hospital_records_with_beds": n_bed,
        "open_bed_reporting_share": n_bed / n_open if n_open else 0,
        "reported_open_beds_per_100k": float(beds.sum()) / popn * 100000,
        "mapped_road_feature_count": road_data[geoid]["mapped_road_feature_count"],
        "mapped_road_length_km": rlen,
        "road_km_per_km2": rlen / area_km2,
        "road_km_per_1000_residents": rlen / popn * 1000,
    })

result = pd.DataFrame(rows)
result.to_csv(OUT / "results.csv", index=False, float_format="%.4f")

# Decision note is generated with the same definitions/values as the table.
def row(name):
    return result.set_index("county").loc[name]
m, n, p = row("Maricopa"), row("Pinal"), row("Pima")
note = f"""# Decision note: Maricopa, Pinal, and Pima counties

## Comparable indicators
Population denominators are 2024 values in the supplied county table. OPEN hospital figures count Arizona hospital-file records with status `OPEN`; general acute is the subset labeled `GENERAL ACUTE CARE`. Rates are records per 100,000 residents, not measures of capacity or access. Reported beds sum non-missing bed values only (reporting coverage is shown). Road length is the sum of supplied road-line geometries after clipping to each county polygon, measured in UTM zone 12N; density divides by polygon area and the per-capita measure by population.

| County | OPEN records (rate/100k) | General acute (rate/100k) | Mapped roads (km) | km/km² | km/1,000 residents |
|---|---:|---:|---:|---:|---:|
| Maricopa | {int(m.open_hospital_records)} ({m.open_hospitals_per_100k:.2f}) | {int(m.open_general_acute_records)} ({m.open_general_acute_per_100k:.2f}) | {m.mapped_road_length_km:,.0f} | {m.road_km_per_km2:.2f} | {m.road_km_per_1000_residents:.2f} |
| Pinal | {int(n.open_hospital_records)} ({n.open_hospitals_per_100k:.2f}) | {int(n.open_general_acute_records)} ({n.open_general_acute_per_100k:.2f}) | {n.mapped_road_length_km:,.0f} | {n.road_km_per_km2:.2f} | {n.road_km_per_1000_residents:.2f} |
| Pima | {int(p.open_hospital_records)} ({p.open_hospitals_per_100k:.2f}) | {int(p.open_general_acute_records)} ({p.open_general_acute_per_100k:.2f}) | {p.mapped_road_length_km:,.0f} | {p.road_km_per_km2:.2f} | {p.road_km_per_1000_residents:.2f} |

## What differs, and what follows
Pinal is the clearest divergence: it has the fewest OPEN records and a lower all-record rate than Pima, yet the most mapped road length per resident (despite the lowest road length per land area). Pima has more OPEN records per resident than Pinal, but fewer general-acute records per resident (Pinal's records are more heavily acute-care in mix). Maricopa has by far the largest totals and the densest road network by area; its per-resident road length is lowest, and its general-acute record rate is not highest. Thus totals, land-area density, and population-normalized indicators tell distinct stories. These data support describing recorded facility counts and mapped network extent only—not travel-time access, service quality, usable road condition, capacity, demand, or adequacy. Bed totals are incomplete: non-missing bed values cover {int(m.open_hospital_records_with_beds)}/{int(m.open_hospital_records)} Maricopa, {int(n.open_hospital_records_with_beds)}/{int(n.open_hospital_records)} Pinal, and {int(p.open_hospital_records_with_beds)}/{int(p.open_hospital_records)} Pima OPEN records, so they should not be treated as complete county capacity.

## Scope
Inputs: `hospitals.csv`, `county_population.csv`, `counties.geojson`, and `roads_az.gpkg`. Counts represent source records; mapped road length reflects the supplied line dataset and its coverage/classification, not a verified inventory of passable public roads.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(result.to_string(index=False))
print("Note words:", len(note.split()))
'''
open(p,'w').write(code)
print('wrote',p)
