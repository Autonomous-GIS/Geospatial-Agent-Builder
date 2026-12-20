import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(exist_ok=True)
state={"objective":"Compare land-cover class histograms for Centre County, Pennsylvania using direct-county and smaller-window calculations.","definitions":{"population":"Raster pixel centers inside Centre County polygon; masked/nodata pixels excluded.","grid":"One-band categorical GeoTIFF; class codes reported as stored; no class legend supplied.","area":"Each 30 m pixel represents 900 m²; reported area is pixel-count area, not boundary-clipped area."},"selected_method":"Direct rasterio.mask crop histogram versus block-window reads, each using all_touched=False center-based geometry masking and raster validity masks.","required_inputs":[{"path":"landcover_pa.tif","provenance":"AGENT_DATA_DIR","observed":"EPSG:5070; 30 m; uint8; one band; nodata 0"},{"path":"counties.geojson","provenance":"AGENT_DATA_DIR","observed":"Centre county GEOID 42027; declared CRS84"}],"verified_evidence":[],"completed_operations":[],"unresolved_assumptions":["Raster vintage, class definitions, and intended thematic accuracy are not provided.","Pixel-area totals count full 30 m cells selected by center rule; not exact vector-intersection area."],"validation_gates":{"file_readability":"pending","grid_and_georeferencing":"pending","mask_and_values":"pending","histogram_equivalence":"pending","independent_accuracy":"not assessed"},"next_action":"Implement both methods; compare all per-class counts and validate output."}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
script=r'''#!/usr/bin/env python3
"""Compare two pixel-center land-cover histograms for Centre County, PA.

Requires rasterio, numpy, and shapely (transformation is via rasterio/GDAL).
Inputs default to AGENT_DATA_DIR; output defaults to AGENT_WORKSPACE.
"""
from __future__ import annotations
import csv, json, os
from collections import Counter
from pathlib import Path
import numpy as np
import rasterio
from rasterio.mask import mask as rio_mask
from rasterio.features import geometry_mask
from rasterio.windows import intersects
from rasterio.warp import transform_geom


def load_county(path, geoid="42027"):
    with open(path, encoding="utf-8") as f:
        fc = json.load(f)
    feat = next((x for x in fc["features"] if x.get("properties", {}).get("GEOID") == geoid), None)
    if feat is None:
        raise ValueError(f"County GEOID {geoid} not found")
    # GeoJSON's RFC 7946 default is CRS84; this supplied file also declares CRS84.
    crs = fc.get("crs", {}).get("properties", {}).get("name", "OGC:CRS84")
    return feat["geometry"], crs


def hist(values):
    vals, counts = np.unique(values, return_counts=True)
    return Counter({int(k): int(v) for k, v in zip(vals, counts)})


def direct_hist(ds, geom):
    """Read county crop in one operation; count center-in-polygon valid cells."""
    a, _ = rio_mask(ds, [geom], crop=True, all_touched=False, filled=False, indexes=1)
    # rio_mask combines outside-polygon cells and the dataset's nodata mask.
    valid = ~np.ma.getmaskarray(a)
    return hist(np.asarray(a.data)[valid]), int(valid.size - valid.sum()), int(valid.sum())


def window_hist(ds, geom):
    """Accumulate from clipped native blocks; no county-sized array is held."""
    from rasterio.features import geometry_window
    bound = geometry_window(ds, [geom])
    counts = Counter()
    selected = invalid = 0
    for _, block in ds.block_windows(1):
        if not intersects(block, bound):
            continue
        win = block.intersection(bound)
        a = ds.read(1, window=win, masked=True)
        inside = geometry_mask([geom], out_shape=(int(win.height), int(win.width)),
                               transform=ds.window_transform(win), invert=True,
                               all_touched=False)
        in_count = int(inside.sum())
        ok = inside & ~np.ma.getmaskarray(a)
        selected += in_count
        invalid += in_count - int(ok.sum())
        counts.update(hist(np.asarray(a.data)[ok]))
    return counts, invalid, selected


def run(raster_path, counties_path, output_path):
    source_geom, source_crs = load_county(counties_path)
    with rasterio.open(raster_path) as ds:
        if ds.count != 1:
            raise ValueError(f"Expected one band, found {ds.count}")
        geom = transform_geom(source_crs, ds.crs, source_geom)
        direct, direct_invalid, direct_selected = direct_hist(ds, geom)
        windowed, window_invalid, window_selected = window_hist(ds, geom)
        meta = {"driver": ds.driver, "crs": str(ds.crs), "width": ds.width,
                "height": ds.height, "transform": tuple(ds.transform),
                "bounds": tuple(ds.bounds), "dtype": ds.dtypes[0],
                "nodata": ds.nodatavals[0], "block_shape": ds.block_shapes[0],
                "pixel_area_m2": abs(ds.transform.a * ds.transform.e - ds.transform.b * ds.transform.d)}
    classes = sorted(set(direct) | set(windowed))
    mismatch = {c: (direct.get(c, 0), windowed.get(c, 0)) for c in classes
                if direct.get(c, 0) != windowed.get(c, 0)}
    if mismatch or direct_invalid != window_invalid or direct_selected != window_selected:
        raise AssertionError(f"Implementations differ: classes={mismatch}, invalid={direct_invalid}/{window_invalid}, selected={direct_selected}/{window_selected}")
    total = sum(direct.values())
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["class_code", "direct_pixel_count", "window_pixel_count", "count_difference", "area_km2", "percent_of_valid_pixels"])
        writer.writeheader()
        for c in classes:
            n = direct[c]
            writer.writerow({"class_code": c, "direct_pixel_count": n,
                             "window_pixel_count": windowed[c], "count_difference": windowed[c]-n,
                             "area_km2": f"{n * meta['pixel_area_m2'] / 1_000_000:.6f}",
                             "percent_of_valid_pixels": f"{100*n/total:.8f}" if total else "0"})
    diagnostics = {"raster": meta, "selected_polygon_pixels": direct_selected,
                   "nodata_or_masked_inside_polygon": direct_invalid,
                   "valid_pixels": total, "class_count": len(classes),
                   "implementation_counts_equal": True, "methods": {
                       "direct": "one masked county crop", "windowed": "native block windows intersecting county bounds"}}
    return diagnostics

if __name__ == "__main__":
    data = Path(os.environ["AGENT_DATA_DIR"])
    work = Path(os.environ["AGENT_WORKSPACE"])
    diag = run(data / "landcover_pa.tif", data / "counties.geojson", work / "results.csv")
    print(json.dumps(diag, indent=2))
'''
(w/'analysis.py').write_text(script)
print(w/'analysis.py')