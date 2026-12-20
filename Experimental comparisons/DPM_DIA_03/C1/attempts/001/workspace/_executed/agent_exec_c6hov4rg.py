from pathlib import Path
import os, textwrap
work=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Assess Centre County elevation/land-cover raster compatibility.

Usage: python analysis.py [input_dir] [output_dir]
Defaults use AGENT_DATA_DIR and AGENT_WORKSPACE. Reads inputs only; writes
results.csv and decision_note.md to the output directory.
"""
import csv, json, math, os, sys
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds, Window
from rasterio.warp import transform_geom
from shapely.geometry import shape

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
ELEV = DATA / "elevation_pa.tif"
LC = DATA / "landcover_pa.tif"
COUNTIES = DATA / "counties.geojson"


def inspect(ds):
    return {
        "crs": str(ds.crs), "width": ds.width, "height": ds.height,
        "count": ds.count, "transform": tuple(ds.transform),
        "bounds": tuple(ds.bounds), "resolution": ds.res,
        "dtype": ",".join(ds.dtypes), "nodata": ds.nodata,
        "scales": ds.scales, "offsets": ds.offsets,
        "descriptions": ds.descriptions, "tags": ds.tags(),
        "mask_flags": str(ds.mask_flag_enums),
    }


def county_stats(ds, geojson_crs, geom_wgs):
    """Center-of-cell county stats, restricted to a small raster window."""
    geom = transform_geom(geojson_crs, ds.crs, geom_wgs)
    g = shape(geom)
    floating = from_bounds(*g.bounds, transform=ds.transform)
    c0 = max(0, math.floor(floating.col_off))
    r0 = max(0, math.floor(floating.row_off))
    c1 = min(ds.width, math.ceil(floating.col_off + floating.width))
    r1 = min(ds.height, math.ceil(floating.row_off + floating.height))
    if c1 <= c0 or r1 <= r0:
        return {"cells": 0, "valid": 0, "classes": {}, "stats": None}
    win = Window(c0, r0, c1-c0, r1-r0)
    a = ds.read(1, window=win, masked=True)
    inside = geometry_mask([geom], out_shape=a.shape, transform=ds.window_transform(win),
                           invert=True, all_touched=False)
    valid = inside & ~np.ma.getmaskarray(a)
    vals = a.data[valid]
    classes = {}
    stats = None
    if vals.size:
        if np.issubdtype(vals.dtype, np.integer):
            u, n = np.unique(vals, return_counts=True)
            classes = {str(int(x)): int(y) for x, y in zip(u, n)}
        else:
            stats = {"min": float(vals.min()), "max": float(vals.max()),
                     "mean": float(vals.mean()), "median": float(np.median(vals))}
    return {"cells": int(inside.sum()), "valid": int(valid.sum()),
            "classes": classes, "stats": stats, "window": (c0, r0, c1-c0, r1-r0)}


with open(COUNTIES, encoding="utf-8") as f:
    county_data = json.load(f)
feature = next(x for x in county_data["features"]
               if x.get("properties", {}).get("GEOID") == "42027")
county_crs = county_data.get("crs", {}).get("properties", {}).get("name", "OGC:CRS84")
county_geom = feature["geometry"]

with rasterio.open(ELEV) as eds, rasterio.open(LC) as lds:
    e, l = inspect(eds), inspect(lds)
    es = county_stats(eds, county_crs, county_geom)
    ls = county_stats(lds, county_crs, county_geom)
    same_crs = eds.crs == lds.crs
    same_shape = (eds.width, eds.height) == (lds.width, lds.height)
    same_transform = tuple(eds.transform) == tuple(lds.transform)
    same_grid = same_crs and same_shape and same_transform
    # Derive a crop window aligned to the native land-cover grid.
    county_in_lc = shape(transform_geom(county_crs, lds.crs, county_geom))
    fw = from_bounds(*county_in_lc.bounds, transform=lds.transform)
    c0, r0 = max(0, math.floor(fw.col_off)), max(0, math.floor(fw.row_off))
    c1 = min(lds.width, math.ceil(fw.col_off + fw.width))
    r1 = min(lds.height, math.ceil(fw.row_off + fw.height))
    crop_size = f"{c1-c0} x {r1-r0} pixels (window col={c0}, row={r0})"

rows = []
def add(check, elev="", landcover="", assessment=""):
    rows.append({"check": check, "elevation_pa.tif": elev,
                 "landcover_pa.tif": landcover, "assessment": assessment})

add("CRS", e["crs"], l["crs"], "Different; reprojection is required for a shared grid.")
add("Dimensions (width x height)", f'{e["width"]} x {e["height"]}',
    f'{l["width"]} x {l["height"]}', "Different statewide raster dimensions.")
add("Affine transform", str(e["transform"]), str(l["transform"]),
    "Different origins, units, and pixel grids; not cell-aligned.")
add("Bounds", str(e["bounds"]), str(l["bounds"]),
    "Bounds are expressed in different CRSs and cannot be compared numerically as-is.")
add("Resolution", str(e["resolution"]), str(l["resolution"]),
    "Elevation is in degrees (EPSG:4269); land cover is 30 m (EPSG:5070).")
add("Bands / dtype", f'{e["count"]} / {e["dtype"]}', f'{l["count"]} / {l["dtype"]}',
    "Both single-band; elevation continuous-looking float, land-cover integer categories.")
add("NoData / mask", str(e["nodata"]) + " / " + e["mask_flags"],
    str(l["nodata"]) + " / " + l["mask_flags"],
    "Use valid-data masks; do not interpret LC code 0 as a class or replace NoData with zero.")
add("Pixel-wise grid compatibility", str(same_grid), str(same_grid),
    "NO: CRS, shape, and affine transform must all match for direct cell-by-cell analysis.")
add("Centre County coverage (pixel centers)",
    f'{es["valid"]:,}/{es["cells"]:,} valid ({es["valid"]/es["cells"]:.1%})' if es["cells"] else "no overlap",
    f'{ls["valid"]:,}/{ls["cells"]:,} valid ({ls["valid"]/ls["cells"]:.1%})' if ls["cells"] else "no overlap",
    "Both have valid coverage over the sampled county pixel centers; this does not make grids aligned.")
add("County elevation values", str(es.get("stats")), "",
    "Observed stored values only; metadata does not identify units or vertical datum.")
add("County land-cover values/counts", "", json.dumps(ls["classes"], sort_keys=True),
    "Integer codes indicate categorical data; class legend and product/date are not documented in raster tags.")
add("Joint target", "", "EPSG:5070 native land-cover grid; " + crop_size,
    "Reproject elevation to this reference grid; crop/mask to Centre County.")
add("Resampling", "Bilinear (continuous elevation; verify units/datum first)",
    "No resampling; retain native categorical values", "Use common valid-data intersection for joint statistics.")

with open(OUT / "results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["check", "elevation_pa.tif", "landcover_pa.tif", "assessment"])
    writer.writeheader(); writer.writerows(rows)

note = f"""# Raster compatibility decision — Centre County, Pennsylvania

**Conclusion: not directly compatible for pixel-by-pixel analysis.** `elevation_pa.tif` is a 1-band Float32 raster on EPSG:4269, 20,990 × 10,067 cells, with 0.00027778° pixels and NoData −9999. `landcover_pa.tif` is a 1-band UInt8 raster on EPSG:5070, 20,480 × 14,336 cells, on a 30 m grid with NoData 0. Their CRSs, dimensions, transforms, and resolutions differ. Both contain valid data at sampled pixel centers across Centre County ({es['valid']:,}/{es['cells']:,} elevation cells; {ls['valid']:,}/{ls['cells']:,} land-cover cells), but shared coverage does not mean shared pixel alignment.

**Recommended setup:** use the land-cover raster's native EPSG:5070 30 m grid as the reference; reproject elevation to that exact CRS, transform, dimensions, and an extent snapped to that grid. Use bilinear resampling for elevation only if its continuous measurement interpretation is confirmed. Keep land cover on its native grid (nearest-neighbor only if any warp is later unavoidable). Then crop to the Centre County boundary from `counties.geojson` and apply the same county and joint-valid-data masks to both. Exclude NoData explicitly; do not treat land-cover 0 as a category. The county-bounds crop window on the reference grid is {crop_size}.

**Semantic caveat:** raster tags do not establish elevation units/vertical datum, land-cover product/class legend, or acquisition dates. Confirm these before interpreting elevation magnitudes or land-cover codes together; code frequencies and elevation value summaries in `results.csv` are observations, not semantic validation. No normalized rasters were generated.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {OUT/'results.csv'} and {OUT/'decision_note.md'}")
print(f"Direct grid-compatible: {same_grid}; county valid: elev {es['valid']}/{es['cells']}, landcover {ls['valid']}/{ls['cells']}")
'''
(work/'analysis.py').write_text(script,encoding='utf-8')
print(work/'analysis.py',len(script.splitlines()))