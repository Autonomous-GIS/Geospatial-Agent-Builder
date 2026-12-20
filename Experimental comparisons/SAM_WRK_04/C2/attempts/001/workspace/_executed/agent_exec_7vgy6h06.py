import os, textwrap, json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Descriptive developed-land prevalence by Euclidean proximity to major roads.
Inputs are read-only in AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from rasterio.features import rasterize
from shapely.ops import unary_union

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_GEOID = "42027"  # Centre County, PA
ROAD_CODES = ("S1100", "S1200")
BUFFER_M = 1000.0
DEVELOPED_CODES = (21, 22, 23, 24)  # standard NLCD developed classes; source legend not supplied

county_all = gpd.read_file(DATA / "counties.geojson")
if county_all.crs is None or "GEOID" not in county_all:
    raise ValueError("County layer must have CRS and GEOID")
county = county_all[county_all.GEOID.astype(str) == COUNTY_GEOID]
if len(county) != 1:
    raise ValueError(f"Expected one Centre County polygon; found {len(county)}")

with rasterio.open(DATA / "landcover_pa.tif") as src:
    if src.crs is None or src.count != 1 or src.nodata is None:
        raise ValueError("Land-cover raster needs a CRS, one band, and explicit NoData")
    target_crs = src.crs
    county_proj = county.to_crs(target_crs)
    # Cell-center rule: pixels whose centers lie in county are included.
    arr, transform = mask(src, [county_proj.geometry.iloc[0]], crop=True,
                          all_touched=False, filled=False)
    if src.res[0] <= 0 or src.res[1] <= 0:
        raise ValueError("Unexpected raster resolution")
    cell_area_m2 = abs(src.res[0] * src.res[1])
    if not (np.isclose(src.res[0], 30) and np.isclose(src.res[1], 30)):
        raise ValueError(f"Expected 30m cells; got {src.res}")

roads_all = gpd.read_file(DATA / "roads_pa.gpkg",
                          where="MTFCC IN ('S1100','S1200')")
if roads_all.crs is None or not {"MTFCC", "LINEARID"}.issubset(roads_all.columns):
    raise ValueError("Road layer missing CRS or expected identifiers")
roads = roads_all.to_crs(target_crs)
county_geom = county_proj.geometry.iloc[0]
# Include cross-county roads whose 1-km buffers may reach the county.
roads = roads[roads.geometry.notna() & ~roads.geometry.is_empty &
              roads.geometry.intersects(county_geom.buffer(BUFFER_M))].copy()
if roads.empty:
    raise ValueError("No eligible major-road features near Centre County")
if not set(roads.MTFCC.unique()).issubset(ROAD_CODES):
    raise ValueError("Unexpected MTFCC in filtered roads")
road_buffers = [geom.buffer(BUFFER_M) for geom in roads.geometry]
road_union = unary_union(road_buffers)
near = rasterize([(road_union, 1)], out_shape=arr.shape[1:], transform=transform,
                 fill=0, dtype="uint8", all_touched=False).astype(bool)

raw = np.asarray(arr[0].filled(0))
valid = ~np.ma.getmaskarray(arr[0])
known_codes = set(np.unique(raw[valid]).tolist())
if not known_codes or 0 in known_codes:
    raise ValueError("Unexpected 0 among valid land-cover cells")
# Treat only the four standard developed classes as developed, rather than averaging codes.
developed = np.isin(raw, DEVELOPED_CODES) & valid
if not np.any(developed):
    raise ValueError("No developed-class cells found; verify raster legend")

records = []
summary = {}
for label, selected in (("within_1km_major_road", near & valid),
                        ("elsewhere", ~near & valid)):
    n_cells = int(selected.sum())
    dev_cells = int((developed & selected).sum())
    if n_cells == 0:
        raise ValueError(f"No valid land-cover cells in {label}")
    summary[label] = (n_cells, dev_cells, dev_cells / n_cells)

near_n, near_dev_n, near_share = summary["within_1km_major_road"]
far_n, far_dev_n, far_share = summary["elsewhere"]
diff_pp = (near_share - far_share) * 100.0
ratio = near_share / far_share if far_share else np.nan
for label, (n_cells, dev_cells, share) in summary.items():
    records.append({
        "county": "Centre County, Pennsylvania",
        "county_geoid": COUNTY_GEOID,
        "group": label,
        "road_mtfcc": "S1100;S1200",
        "road_buffer_euclidean_m": int(BUFFER_M),
        "landcover_developed_codes": ";".join(map(str, DEVELOPED_CODES)),
        "raster_crs": str(target_crs),
        "pixel_size_m": 30,
        "cell_count": n_cells,
        "developed_cell_count": dev_cells,
        "represented_area_km2": n_cells * cell_area_m2 / 1e6,
        "developed_area_km2": dev_cells * cell_area_m2 / 1e6,
        "developed_share": share,
        "developed_share_pct": share * 100,
        "near_minus_elsewhere_percentage_points": diff_pp,
        "near_to_elsewhere_share_ratio": ratio,
        "nearby_road_feature_count": len(roads),
        "valid_county_cell_count": int(valid.sum()),
        "cell_rule": "pixel center in county; pixel center in unioned 1-km buffer",
    })

out_path = OUT / "results.csv"
pd.DataFrame(records).to_csv(out_path, index=False, float_format="%.8f")
# Lightweight invariants and independent arithmetic checks.
assert near_n + far_n == int(valid.sum())
assert near_dev_n + far_dev_n == int(developed.sum())
assert np.isclose(near_share, near_dev_n / near_n)
assert 0 <= near_share <= 1 and 0 <= far_share <= 1
# A 1-pixel hand check: share of a group is precisely developed centers / valid centers.
assert int((developed & (near & valid)).sum()) == near_dev_n
print(f"Wrote {out_path}; valid cells={valid.sum():,}; roads={len(roads)}")
print(f"Near: {near_dev_n:,}/{near_n:,} = {near_share:.6%}; "
      f"elsewhere: {far_dev_n:,}/{far_n:,} = {far_share:.6%}")
print(f"Difference={diff_pp:.4f} percentage points; ratio={ratio:.4f}")
'''
(W/'analysis.py').write_text(script)
