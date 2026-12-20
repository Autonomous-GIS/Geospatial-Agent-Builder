import os, textwrap, pathlib
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Centre County developed-land zonal statistics and tract reconciliation.

Inputs (read-only): landcover_pa.tif, tracts_pa.gpkg, counties.geojson in
AGENT_DATA_DIR. Outputs tract_reconciliation.csv and decision_note.md in
AGENT_WORKSPACE. Uses pixel-center rasterization in EPSG:5070; NLCD codes
21-24 are treated as developed, and 0/nodata is excluded from denominators.
"""
import csv
import os
from pathlib import Path
import fiona
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds, Window
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as geom_transform

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
RASTER = DATA / "landcover_pa.tif"
TRACTS = DATA / "tracts_pa.gpkg"
COUNTIES = DATA / "counties.geojson"
COUNTY_GEOID = "42027"  # Centre County, PA
DEVELOPED = {21, 22, 23, 24}
PIXEL_AREA_M2 = None

# Transform vector inputs once into the raster CRS.
with rasterio.open(RASTER) as src:
    raster_crs = src.crs
    if not raster_crs or not raster_crs.is_projected:
        raise ValueError("Expected a projected raster CRS for area calculations")
    px_area = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d)
    if px_area <= 0:
        raise ValueError("Invalid raster pixel area")
    to_raster = Transformer.from_crs("EPSG:4326", raster_crs, always_xy=True).transform

    with fiona.open(COUNTIES) as counties:
        county_features = [f for f in counties if f["properties"].get("GEOID") == COUNTY_GEOID]
    if len(county_features) != 1:
        raise ValueError(f"Expected exactly one county feature for {COUNTY_GEOID}; found {len(county_features)}")
    county_props = dict(county_features[0]["properties"])
    county_geom = geom_transform(to_raster, shape(county_features[0]["geometry"]))

    with fiona.open(TRACTS, layer="tracts") as tracts:
        tract_features = [f for f in tracts if f["properties"].get("STATEFP") == "42"
                          and f["properties"].get("COUNTYFP") == "027"]
    if not tract_features:
        raise ValueError("No Centre County tracts found")
    tract_features.sort(key=lambda f: f["properties"]["GEOID"])
    tract_geoms = [(dict(f["properties"]), geom_transform(to_raster, shape(f["geometry"])))
                   for f in tract_features]

    # Crop to the county envelope, clamped to raster dimensions.
    raw = from_bounds(*county_geom.bounds, transform=src.transform)
    col0 = max(0, int(np.floor(raw.col_off)))
    row0 = max(0, int(np.floor(raw.row_off)))
    col1 = min(src.width, int(np.ceil(raw.col_off + raw.width)))
    row1 = min(src.height, int(np.ceil(raw.row_off + raw.height)))
    if col1 <= col0 or row1 <= row0:
        raise ValueError("County footprint does not intersect raster")
    window = Window(col0, row0, col1-col0, row1-row0)
    arr = src.read(1, window=window)
    local_transform = src.window_transform(window)
    nodata = src.nodata
    valid = np.ones(arr.shape, dtype=bool) if nodata is None else (arr != nodata)
    # Defensive handling when a nodata sentinel is absent but 0 denotes no data.
    if nodata is None:
        valid &= (arr != 0)
    developed = np.isin(arr, list(DEVELOPED)) & valid

    def stats(geom):
        mask = rasterize([(mapping(geom), 1)], out_shape=arr.shape,
                         transform=local_transform, fill=0, all_touched=False,
                         dtype="uint8").astype(bool)
        inside = int(mask.sum())
        valid_n = int(np.count_nonzero(mask & valid))
        dev_n = int(np.count_nonzero(mask & developed))
        return inside, valid_n, dev_n

    results = []
    for props, geom in tract_geoms:
        inside, valid_n, dev_n = stats(geom)
        results.append({"scope": "tract", "GEOID": props["GEOID"],
                        "name": props["NAMELSAD"], "raster_cells": inside,
                        "valid_cells": valid_n, "developed_cells": dev_n})
    county_inside, county_valid, county_dev = stats(county_geom)

# Aggregate the tract-level zonal counts; do not recompute from dissolved tracts.
tract_inside = sum(r["raster_cells"] for r in results)
tract_valid = sum(r["valid_cells"] for r in results)
tract_dev = sum(r["developed_cells"] for r in results)
# Pixel area is constant; expose areas and denominator explicitly.
for r in results:
    r.update(valid_area_km2=r["valid_cells"] * px_area / 1e6,
             developed_area_km2=r["developed_cells"] * px_area / 1e6,
             developed_area_acres=r["developed_cells"] * px_area / 4046.8564224,
             developed_pct_valid_area=(100*r["developed_cells"]/r["valid_cells"] if r["valid_cells"] else 0.0),
             diff_cells_vs_county="", diff_area_km2_vs_county="")

def county_row(scope, name, inside, valid_n, dev_n, diff=False):
    delta = dev_n - county_dev if diff else ""
    return {"scope": scope, "GEOID": COUNTY_GEOID, "name": name,
            "raster_cells": inside, "valid_cells": valid_n, "developed_cells": dev_n,
            "valid_area_km2": valid_n * px_area / 1e6,
            "developed_area_km2": dev_n * px_area / 1e6,
            "developed_area_acres": dev_n * px_area / 4046.8564224,
            "developed_pct_valid_area": 100*dev_n/valid_n if valid_n else 0.0,
            "diff_cells_vs_county": delta,
            "diff_area_km2_vs_county": (delta * px_area / 1e6 if diff else "")}

county_direct = county_row("county_direct", "Centre County (direct footprint)",
                           county_inside, county_valid, county_dev)
tract_total = county_row("tract_sum", "Sum of Centre County tracts",
                         tract_inside, tract_valid, tract_dev, diff=True)
fields = ["scope", "GEOID", "name", "raster_cells", "valid_cells", "developed_cells",
          "valid_area_km2", "developed_area_km2", "developed_area_acres",
          "developed_pct_valid_area", "diff_cells_vs_county", "diff_area_km2_vs_county"]
with (OUT / "tract_reconciliation.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    for r in results:
        writer.writerow(r)
    writer.writerow(county_direct)
    writer.writerow(tract_total)

# Coverage diagnostics: compare tract sum with direct footprint in raster cells.
cell_delta = tract_dev - county_dev
area_delta = cell_delta * px_area / 1e6
pct_delta = 100 * area_delta / (county_dev * px_area / 1e6) if county_dev else float("nan")
# Record inputs, method, and numerical finding in a concise decision note.
note = f'''# Centre County developed-land reconciliation

**Decision:** Treat the direct county-footprint statistic as the county estimate; retain tract results for tract-level reporting. The summed tract estimate differs from the county result by **{cell_delta:+,} developed raster cells** ({area_delta:+.4f} km²; {pct_delta:+.3f}% of the direct county estimate). This is the measured reconciliation residual, not an adjustment applied to tracts.

The direct county result is **{county_dev:,} developed cells = {county_dev * px_area / 1e6:.4f} km² ({county_dev * px_area / 4046.8564224:,.1f} acres)**. Developed percentage is {100*county_dev/county_valid:.2f}% of valid raster-cell area in the footprint. Tract-level rows and both county comparison rows are in `tract_reconciliation.csv`.

**Method and interpretation:** Centre County is selected by county GEOID 42027 and Pennsylvania tracts by state/county FIPS 42/027. Vector polygons are transformed from EPSG:4326 into the raster CRS ({raster_crs}); raster cell centers determine inclusion (`all_touched=False`). Each 30 m cell contributes its projected pixel area ({px_area:.0f} m²) once per polygon. NLCD-style classes 21–24 (developed open space through high intensity) are summed as developed; class 0/nodata is excluded from valid-area denominators. Percent is developed area / valid raster-cell area, not a census population or parcel metric.

Tract counts are independently zoned then summed, so edge-cell allocation and any slight boundary/topology mismatch can create a residual against the direct county mask. The raster is the authoritative common measurement surface; no residual has been distributed across tracts. `analysis.py` reproduces the calculations from the supplied read-only inputs.
'''
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"tracts={len(results)}; raster CRS={raster_crs}; pixel area={px_area:.1f} m2")
print(f"county direct inside/valid/developed={county_inside}/{county_valid}/{county_dev}")
print(f"tract sum inside/valid/developed={tract_inside}/{tract_valid}/{tract_dev}")
print(f"developed delta={cell_delta} cells, {area_delta:.6f} km2 ({pct_delta:.4f}%)")
'''
pathlib.Path(W,'analysis.py').write_text(script)
print('written',len(script))