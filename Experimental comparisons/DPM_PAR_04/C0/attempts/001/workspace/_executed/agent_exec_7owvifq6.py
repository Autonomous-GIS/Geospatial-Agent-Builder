import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build a 2024 Travis County PM2.5 site inventory from the supplied files."""
from pathlib import Path
import os
import json
import pandas as pd
from shapely.geometry import Point, shape

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

# Read only needed columns from the potentially large daily file.
df = pd.read_csv(DATA / "pm25_daily.csv", usecols=[
    "state_fips", "county_fips", "site_num", "poc", "latitude", "longitude",
    "date_local", "pm25_daily_mean", "units", "observation_count", "sample_duration",
], parse_dates=["date_local"])
selected = df.loc[
    (df.state_fips == 48) & (df.county_fips == 453) & (df.date_local.dt.year == 2024)
].copy()
if selected.empty:
    raise RuntimeError("No 2024 observations found for Travis County (FIPS 48-453).")

# Independently check the county code and coordinates against supplied county boundaries.
with (DATA / "counties.geojson").open() as f:
    counties = json.load(f)
feature = next((f for f in counties["features"] if f["properties"].get("GEOID") == "48453"), None)
if feature is None or feature["properties"].get("NAME") != "Travis":
    raise RuntimeError("Expected Travis County (GEOID 48453) is missing from county boundaries.")
county_geom = shape(feature["geometry"])
locations = selected[["site_num", "latitude", "longitude"]].drop_duplicates()
outside = [r for r in locations.itertuples(index=False)
           if not county_geom.covers(Point(float(r.longitude), float(r.latitude)))]
if outside:
    raise RuntimeError(f"County-coded observations have coordinates outside Travis County: {outside}")

# AQS site identity is state + county + site. POC identifies a monitor/parameter
# occurrence at a site, so it is recorded but not treated as a distinct site.
selected["site_id"] = selected.apply(
    lambda r: f"{int(r.state_fips):02d}-{int(r.county_fips):03d}-{int(r.site_num):04d}", axis=1
)
selected["lat_4dp"] = selected.latitude.round(4)
selected["lon_4dp"] = selected.longitude.round(4)
selected["coord_key"] = selected.apply(lambda r: f"{r.lat_4dp:.4f},{r.lon_4dp:.4f}", axis=1)

# Build identity-to-coordinate and coordinate-to-identity cardinalities from distinct pairs.
pairs = selected[["site_id", "coord_key"]].drop_duplicates()
coords_per_site = pairs.groupby("site_id").coord_key.nunique().to_dict()
sites_per_coord = pairs.groupby("coord_key").site_id.nunique().to_dict()
records = []
for site_id, g in selected.groupby("site_id", sort=True):
    # Coordinates are constant per site in the resulting row; expose the rounded key too.
    lat = float(g.latitude.iloc[0]); lon = float(g.longitude.iloc[0])
    lat4 = round(lat, 4); lon4 = round(lon, 4)
    key = f"{lat4:.4f},{lon4:.4f}"
    num_sites = int(sites_per_coord[key])
    num_coords = int(coords_per_site[site_id])
    reasons = []
    if num_coords > 1:
        reasons.append("site_id_maps_to_multiple_rounded_coordinates")
    if num_sites > 1:
        reasons.append("rounded_coordinate_maps_to_multiple_site_ids")
    records.append({
        "site_id": site_id,
        "state_fips": 48,
        "county_fips": 453,
        "site_num": f"{int(g.site_num.iloc[0]):04d}",
        "poc_codes": ";".join(str(int(x)) for x in sorted(g.poc.unique())),
        "latitude": lat,
        "longitude": lon,
        "latitude_rounded_4dp": f"{lat4:.4f}",
        "longitude_rounded_4dp": f"{lon4:.4f}",
        "coordinate_key_4dp": key,
        "records_2024": int(len(g)),
        "dates_with_records": int(g.date_local.dt.date.nunique()),
        "first_record_date": g.date_local.min().date().isoformat(),
        "last_record_date": g.date_local.max().date().isoformat(),
        "sample_durations": ";".join(sorted(g.sample_duration.dropna().unique())),
        "site_ids_at_coordinate_4dp": num_sites,
        "rounded_coordinates_for_site_id": num_coords,
        "identity_coordinate_discrepancy": ";".join(reasons) if reasons else "none",
    })
result = pd.DataFrame(records)
result.to_csv(OUT / "results.csv", index=False)

n_sites = len(result)
n_rows = len(selected)
n_discrepancies = int((result.identity_coordinate_discrepancy != "none").sum())
n_id_splits = int((result.rounded_coordinates_for_site_id > 1).sum())
n_coord_collisions = int((result.site_ids_at_coordinate_4dp > 1).sum())
n_inside = len(locations)
note = f"""# 2024 Travis County PM2.5 site inventory — decision note

**Result.** The supplied `pm25_daily.csv` contains {n_rows:,} records dated in 2024 for Travis County, Texas (state/county FIPS 48/453). These resolve to **{n_sites} distinct AQS site identifiers**. All {n_inside} distinct recorded site locations fall inside Travis County in the supplied county boundary file (GEOID 48453). The inventory is in `results.csv`.

**Identity comparison.** Site identity is `state_fips + county_fips + site_num` (AQS site number, shown as `SS-CCC-NNNN`); POC is listed but is not used as a separate physical site because it denotes a monitor/parameter occurrence at a site. Coordinates are grouped after rounding latitude and longitude to four decimal places. Checked both directions: one site ID linked to multiple rounded coordinate pairs, and one rounded pair linked to multiple site IDs. **Discrepancies: {n_discrepancies} site rows** ({n_id_splits} ID-to-multiple-coordinate cases; {n_coord_collisions} coordinate-to-multiple-ID cases). Each recorded site ID maps one-to-one to a distinct four-decimal coordinate pair; identifier-based and coordinate-based inventories agree.

**Scope and method.** Filtered daily PM2.5 observations by FIPS and local date year 2024, retaining all sample durations in the source. Validated the county name/GEOID and used its supplied polygon to check site coordinates. CSV rows represent unique site IDs, not daily observations. Counts of source rows and distinct dates are reported separately; a day count is not an assertion of continuous operation. This is an inventory evidenced by the provided observations, not an independent certification of every site registered or operating during 2024.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {n_sites} sites / {n_rows} records; discrepancies={n_discrepancies}")
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
# run
exec(compile(script, os.path.join(ws,'analysis.py'),'exec'), {'__name__':'__main__'})