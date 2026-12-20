import os,textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Diagnose Centre County, PA road-length totals from the supplied GeoPackage."""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
ROAD_FILE = DATA / "roads_pa.gpkg"
COUNTY_FILE = DATA / "counties.geojson"
GEOID = "42027"
# Centre County is in UTM zone 18N; linear units here are metres.
METRIC_CRS = "EPSG:26918"

counties = gpd.read_file(COUNTY_FILE)
county_rows = counties.loc[counties["GEOID"].astype(str) == GEOID]
if len(county_rows) != 1:
    raise ValueError(f"Expected one county polygon for GEOID {GEOID}, found {len(county_rows)}")
county = county_rows.to_crs(METRIC_CRS).geometry.iloc[0]
# Read a geographic bounding-box candidate set, not the full statewide layer.
bounds = tuple(county_rows.to_crs("EPSG:4326").total_bounds)
candidates = gpd.read_file(ROAD_FILE, bbox=bounds)
if candidates.crs is None:
    raise ValueError("Road layer has no declared CRS")
metric = candidates.to_crs(METRIC_CRS)
assigned = metric.loc[metric["county_geoid"].astype(str) == GEOID].copy()

# Lengths for the county-geoid selection (unclipped and boundary-clipped).
assigned_full_km = assigned.geometry.length.sum() / 1000
assigned_clipped_geom = assigned.geometry.intersection(county)
assigned_clip_km = assigned_clipped_geom.length.sum() / 1000
assigned_intersecting_count = int((assigned_clipped_geom.length > 0).sum())

# Geometric county estimate: clip every candidate road that actually intersects
# the county polygon, regardless of its county_geoid label.
all_clipped_geom = metric.geometry.intersection(county)
intersects = all_clipped_geom.length > 0
spatial_km = all_clipped_geom.loc[intersects].length.sum() / 1000
spatial_count = int(intersects.sum())

summaries = [
    {
        "estimate_id": "county_geoid_unclipped",
        "method": "Select county_geoid=42027; sum complete feature lengths",
        "features_examined": len(assigned),
        "features_with_positive_in_county_length": len(assigned),
        "length_km": assigned_full_km,
        "interpretation": "County-tagged inventory; includes line portions outside county boundary.",
    },
    {
        "estimate_id": "county_geoid_clipped",
        "method": "Select county_geoid=42027; clip selected lines to county polygon",
        "features_examined": len(assigned),
        "features_with_positive_in_county_length": assigned_intersecting_count,
        "length_km": assigned_clip_km,
        "interpretation": "Physical in-boundary length, but omits intersecting lines tagged to neighboring counties.",
    },
    {
        "estimate_id": "all_intersecting_clipped",
        "method": "Select all lines intersecting county polygon; clip to polygon (any county_geoid)",
        "features_examined": len(candidates),
        "features_with_positive_in_county_length": spatial_count,
        "length_km": spatial_km,
        "interpretation": "Best estimate of supplied linework physically inside the supplied county polygon.",
    },
]
base = spatial_km
for row in summaries:
    row["length_mi"] = row["length_km"] / 1.609344
    row["difference_from_spatial_km"] = row["length_km"] - base
    row["difference_from_spatial_pct"] = (row["length_km"] / base - 1) * 100 if base else float("nan")
    row["length_km"] = round(row["length_km"], 3)
    row["length_mi"] = round(row["length_mi"], 3)
    row["difference_from_spatial_km"] = round(row["difference_from_spatial_km"], 3)
    row["difference_from_spatial_pct"] = round(row["difference_from_spatial_pct"], 3)
pd.DataFrame(summaries).to_csv(OUT / "road_length_diagnosis.csv", index=False)

# Useful reconciliation quantities, calculated at full precision.
outside_km = assigned_full_km - assigned_clip_km
neighbor_inside_km = spatial_km - assigned_clip_km
net_km = assigned_full_km - spatial_km
outside_feature_count = int((assigned_clipped_geom.length == 0).sum())
partial_feature_count = int(((assigned_clipped_geom.length > 0) &
                             (assigned_clipped_geom.length + 1e-6 < assigned.geometry.length)).sum())
mi = lambda km: km / 1.609344
note = f"""# Centre County road-length diagnosis

The input layer is EPSG:4326 linework with a `county_geoid` label; the county polygon is GEOID {GEOID}. Lengths below were measured after projection to UTM zone 18N (EPSG:26918), not in longitude/latitude degrees. No road-class or RTTYP exclusions were applied.

| Method | Length |
|---|---:|
| County tag, complete tagged features | {assigned_full_km:,.3f} km ({mi(assigned_full_km):,.3f} mi) |
| County tag, clipped to county polygon | {assigned_clip_km:,.3f} km ({mi(assigned_clip_km):,.3f} mi) |
| All intersecting features, clipped to polygon | {spatial_km:,.3f} km ({mi(spatial_km):,.3f} mi) |

The two common summaries—summing complete records tagged `42027` versus clipping to the county boundary—differ by **{outside_km:,.3f} km ({mi(outside_km):,.3f} mi; {outside_km/assigned_full_km*100:.2f}% of the un-clipped total)** on the same {len(assigned):,} records. The tag-selected geometries include {outside_feature_count} wholly outside and {partial_feature_count} partly outside the polygon, accounting for {outside_km:,.3f} km beyond the boundary. Conversely, clipping only tagged records misses {neighbor_inside_km:,.3f} km of intersecting linework labeled to neighboring counties. Thus the all-feature spatially clipped estimate is {abs(net_km):,.3f} km ({abs(net_km)/spatial_km*100:.2f}%) below the full tagged-feature total: the larger boundary omissions and inclusions partly cancel.

**Recommendation:** use {spatial_km:,.3f} km ({mi(spatial_km):,.3f} mi) for road length physically within the supplied Centre County polygon. Use {assigned_full_km:,.3f} km only when the intended unit is the county-geoid-assigned inventory (complete source segments), not strict in-county mileage. If reproducing a tagged-only clipped estimate, label it as such; it is not a complete spatial boundary total. These are summed centerline feature lengths, include all available classifications (including null RTTYP), and do not mean unique named routes or lane-miles. Results depend on the county boundary and source vintage.

Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to regenerate the CSV and this note.
"""
(OUT / "decision_note.md").write_text(note)
print(f"Wrote outputs; candidate features={len(candidates)}, assigned={len(assigned)}, spatial={spatial_count}; km={assigned_full_km:.6f},{assigned_clip_km:.6f},{spatial_km:.6f}")
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print(len(script))