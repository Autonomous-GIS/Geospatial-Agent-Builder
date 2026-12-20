import os, textwrap, pathlib
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare developed land cover within 1 km of Census MTFCC S1100/S1200 roads
with the remainder of Centre County, Pennsylvania.

Inputs are read-only and obtained from AGENT_DATA_DIR; outputs are written to
AGENT_WORKSPACE. Distances are Euclidean in the land-cover raster's EPSG:5070.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from rasterio.features import geometry_mask
from shapely.geometry import mapping
from shapely.ops import unary_union

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_GEOID = "42027"  # Centre County, Pennsylvania
ROAD_CODES = {"S1100", "S1200"}
DEVELOPED_CODES = {21, 22, 23, 24}  # standard NLCD developed intensity classes
BUFFER_M = 1000


def main():
    county_file = DATA / "counties.geojson"
    roads_file = DATA / "roads_pa.gpkg"
    raster_file = DATA / "landcover_pa.tif"

    counties = gpd.read_file(county_file)
    county_rows = counties.loc[counties["GEOID"].astype(str) == COUNTY_GEOID]
    if len(county_rows) != 1:
        raise ValueError(f"Expected one county {COUNTY_GEOID}; found {len(county_rows)}")
    if counties.crs is None:
        raise ValueError("County boundary CRS is missing")

    with rasterio.open(raster_file) as src:
        if src.crs is None:
            raise ValueError("Land-cover raster CRS is missing")
        if src.count != 1:
            raise ValueError("Expected single-band land-cover raster")
        if not src.crs.is_projected:
            raise ValueError("Raster CRS must be projected for the 1-km buffer")
        # The supplied raster uses EPSG:5070, whose coordinate units are metres.
        if src.crs.linear_units != "metre":
            raise ValueError(f"Expected metre raster units, got {src.crs.linear_units}")
        county = county_rows.to_crs(src.crs).geometry.iloc[0]
        if county.is_empty or not county.is_valid:
            raise ValueError("County geometry is empty or invalid; repair explicitly before use")
        band, transform = mask(src, [mapping(county)], crop=True,
                               all_touched=False, filled=True)
        land = band[0]
        nodata = src.nodata
        valid = np.isfinite(land)
        if nodata is not None:
            valid &= land != nodata
        pixel_area_m2 = abs(transform.a * transform.e - transform.b * transform.d)
        raster_crs = src.crs.to_string()
        pixel_size = (abs(transform.a), abs(transform.e))

    # GeoPackage attributes identify the county; retain only the target county's
    # major-road centerlines and reproject before buffering.
    roads = gpd.read_file(roads_file, where=f"county_geoid='{COUNTY_GEOID}'")
    if roads.crs is None:
        raise ValueError("Road CRS is missing")
    if not {"MTFCC", "county_geoid"}.issubset(roads.columns):
        raise ValueError("Road layer lacks MTFCC/county_geoid fields")
    major = roads.loc[roads["MTFCC"].isin(ROAD_CODES)].to_crs(raster_crs)
    if major.empty:
        raise ValueError("No S1100/S1200 road segments found for Centre County")
    major = major.loc[major.geometry.notna() & ~major.geometry.is_empty]
    if major.empty:
        raise ValueError("Selected major roads have no usable geometries")
    # Dissolved buffers measure distance to any selected road (union, no double count).
    near_geom = unary_union(major.geometry.buffer(BUFFER_M))
    near = geometry_mask([mapping(near_geom)], out_shape=land.shape,
                         transform=transform, invert=True, all_touched=False)
    near &= valid
    elsewhere = valid & ~near

    developed = np.isin(land, list(DEVELOPED_CODES)) & valid
    groups = [("within_1km", near), ("elsewhere", elsewhere)]
    stats = {}
    for name, m in groups:
        n = int(m.sum())
        d = int((developed & m).sum())
        if n == 0:
            raise ValueError(f"No valid raster cells in comparison group {name}")
        stats[name] = {
            "pixel_count": n,
            "developed_pixel_count": d,
            "land_area_ha": n * pixel_area_m2 / 10000,
            "developed_area_ha": d * pixel_area_m2 / 10000,
            "developed_share": d / n,
        }

    near_share = stats["within_1km"]["developed_share"]
    far_share = stats["elsewhere"]["developed_share"]
    difference_pp = (near_share - far_share) * 100
    ratio = near_share / far_share if far_share else np.nan
    records = []
    for name, _ in groups:
        row = {"group": name, **stats[name]}
        row["developed_share_percent"] = stats[name]["developed_share"] * 100
        row["difference_vs_elsewhere_percentage_points"] = (
            difference_pp if name == "within_1km" else 0.0)
        row["prevalence_ratio_vs_elsewhere"] = ratio if name == "within_1km" else 1.0
        records.append(row)
    result = pd.DataFrame(records).drop(columns="developed_share")
    OUT.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

    note = f"""# Developed land near major roads: Centre County, Pennsylvania

**Finding:** Yes, developed land cover is more prevalent within 1 km of MTFCC S1100/S1200 roads in this descriptive comparison. The developed share is {near_share:.2%} within the buffer and {far_share:.2%} elsewhere: a difference of {difference_pp:.2f} percentage points and a prevalence ratio of {ratio:.2f}.

**Method:** The analysis counts valid 30 m raster cells within Centre County (GEOID {COUNTY_GEOID}); classes 21–24 are treated as developed land (standard NLCD developed classes). All valid cell centers are assigned once to either the union of 1,000 m Euclidean buffers around selected road centerlines or the remainder of the county. Shares are developed cells divided by all valid cells in each group. The raster grid CRS is {raster_crs} ({pixel_size[0]:g} m cells); road geometries were reprojected to that CRS before buffering. Areas in `results.csv` are pixel-count area estimates.

**Caveats:** This is an area-level descriptive association, not evidence roads caused development. The buffer is straight-line proximity, not network distance. Input metadata do not establish the land-cover or road reference year, so temporal alignment cannot be confirmed. Raster class interpretation assumes the standard NLCD codes; confirm the raster legend/source if that classification is not intended. Cell-center raster inclusion and the chosen county/road boundaries affect estimates. No significance test is reported because neighboring raster cells are spatially dependent.
"""
    (OUT / "decision_note.md").write_text(note, encoding="utf-8")
    print(f"Wrote {OUT / 'results.csv'} and {OUT / 'decision_note.md'}")
    print(f"Within 1 km: {near_share:.4%}; elsewhere: {far_share:.4%}; "
          f"difference {difference_pp:.3f} pp; ratio {ratio:.3f}")
    print(f"Pixels: county {int(valid.sum())}, near {stats['within_1km']['pixel_count']}, "
          f"elsewhere {stats['elsewhere']['pixel_count']}; road segments {len(major)}")

if __name__ == "__main__":
    main()
'''
path=pathlib.Path(W)/'analysis.py';path.write_text(script)
print(path)