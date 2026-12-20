import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Create and validate a Centre County land-cover GeoTIFF extract.

Inputs are read-only files in AGENT_DATA_DIR; deliverables are written to
AGENT_WORKSPACE. Requires rasterio, geopandas, numpy.
"""
import csv
import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.transform import array_bounds

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
RASTER = DATA / "landcover_pa.tif"
COUNTIES = DATA / "counties.geojson"
TIF = OUT / "county_landcover.tif"
META = OUT / "metadata.csv"
NOTE = OUT / "decision_note.md"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    counties = gpd.read_file(COUNTIES)
    if counties.crs is None:
        raise ValueError("County boundary CRS is undefined.")
    if "GEOID" not in counties:
        raise ValueError("Expected GEOID field in county boundary file.")
    county = counties[counties["GEOID"].astype(str).str.zfill(5) == "42027"].copy()
    if len(county) != 1:
        raise ValueError(f"Expected one Centre County (GEOID 42027), found {len(county)}.")
    if county.geometry.isna().any() or county.geometry.is_empty.any() or not county.geometry.is_valid.all():
        raise ValueError("Selected county has null, empty, or invalid geometry; no repair was assumed.")

    with rasterio.open(RASTER) as src:
        if src.crs is None:
            raise ValueError("Raster CRS is undefined.")
        if src.count < 1:
            raise ValueError("Raster contains no bands.")
        source_crs = src.crs
        county = county.to_crs(source_crs)
        if not county.geometry.total_bounds[0] < src.bounds.right or not county.geometry.total_bounds[2] > src.bounds.left or not county.geometry.total_bounds[1] < src.bounds.top or not county.geometry.total_bounds[3] > src.bounds.bottom:
            raise ValueError("Centre County does not overlap the raster after reprojection.")

        # Keep band 1's stored class codes. Crop to county bounds and mask using
        # Rasterio's center-based rule (all_touched=False); preserve source NoData.
        clipped, transform = mask(src, [g.__geo_interface__ for g in county.geometry],
                                  indexes=1, crop=True, all_touched=False, filled=False)
        nodata = src.nodata
        if nodata is None:
            raise ValueError("Source has no NoData value; refusing to invent one for the output.")
        dtype = np.dtype(src.dtypes[0])
        if not np.can_cast(np.asarray(nodata).astype(dtype), dtype, casting="safe"):
            raise ValueError("Source NoData is not safely representable in its data type.")
        arr = clipped.filled(nodata).astype(dtype, copy=False)
        profile = src.profile.copy()
        profile.update(driver="GTiff", count=1, height=arr.shape[0], width=arr.shape[1],
                       transform=transform, nodata=nodata, compress="deflate",
                       predictor=2, zlevel=6, tiled=True, blockxsize=256, blockysize=256)
        # Remove source creation options that may conflict with the output layout.
        profile.pop("photometric", None)
        with rasterio.open(TIF, "w", **profile) as dst:
            dst.write(arr, 1)
            dst.set_band_description(1, src.descriptions[0] or "Land-cover class (source codes)")
            dst.update_tags(AREA_OR_POINT="Area", SOURCE=RASTER.name,
                            COUNTY="Centre County, Pennsylvania", GEOID="42027",
                            PIXEL_SELECTION="pixel center within county (all_touched=False)")
        src_desc = src.descriptions[0] or ""
        src_band_tags = src.tags(1)
        src_tags = src.tags()
        src_bounds = tuple(src.bounds)
        source_nodata = src.nodata
        source_dtype = src.dtypes[0]
        source_res = src.res
        source_count = src.count

    # Independent output re-open checks: grid metadata, extent, NoData mask and
    # exact equality to the expected cropped/masked source cells.
    with rasterio.open(RASTER) as src:
        expected, expected_transform = mask(src, [county.geometry.iloc[0].__geo_interface__],
                                            indexes=1, crop=True, all_touched=False, filled=False)
    with rasterio.open(TIF) as out:
        got = out.read(1, masked=True)
        assert out.crs == source_crs
        assert out.transform == expected_transform == transform
        assert out.width == expected.shape[1] and out.height == expected.shape[0]
        assert out.count == 1 and out.dtypes[0] == source_dtype and out.nodata == source_nodata
        assert np.array_equal(np.ma.getmaskarray(got), np.ma.getmaskarray(expected))
        assert np.array_equal(got.compressed(), expected.compressed())
        valid = int(got.count())
        masked_count = int(got.size - valid)
        assert valid > 0
        bounds = tuple(out.bounds)
        output_bytes = TIF.stat().st_size
        out_crs = out.crs.to_string()
        out_transform = out.transform
        width, height = out.width, out.height
        band_desc = out.descriptions[0]
        compression = out.compression.value if out.compression else "none"
        values, counts = np.unique(got.compressed(), return_counts=True)
        class_hist = "; ".join(f"{int(v)}:{int(c)}" for v, c in zip(values, counts))

    # Grid crop bounds are pixel-aligned; report both projected grid and source feature bounds.
    feature_bounds = tuple(county.total_bounds)
    valid_km2 = valid * abs(source_res[0] * source_res[1]) / 1_000_000
    rows = [
        ("product", TIF.name),
        ("county", "Centre County, Pennsylvania"),
        ("county_geoid", "42027"),
        ("source_raster", RASTER.name),
        ("source_vector", COUNTIES.name),
        ("source_raster_crs", source_crs.to_string()),
        ("source_vector_crs", counties.crs.to_string()),
        ("output_crs", out_crs),
        ("band", "1 (stored source values; no scale/offset applied)"),
        ("band_description", band_desc),
        ("source_band_description", src_desc or "not provided"),
        ("source_raster_bands", str(source_count)),
        ("data_type", source_dtype),
        ("nodata", str(source_nodata)),
        ("source_resolution_map_units", f"{source_res[0]} x {source_res[1]}"),
        ("output_dimensions_pixels", f"{width} x {height}"),
        ("output_transform", str(out_transform)),
        ("output_bounds_projected", ", ".join(f"{x:.3f}" for x in bounds)),
        ("county_bounds_in_raster_crs", ", ".join(f"{x:.3f}" for x in feature_bounds)),
        ("selection_rule", "pixel center within county; all_touched=False"),
        ("crop", "True; crop to county bounding rectangle on source grid"),
        ("valid_pixels", str(valid)),
        ("masked_or_nodata_pixels", str(masked_count)),
        ("valid_pixel_area_km2_approx", f"{valid_km2:.4f}"),
        ("class_codes_counts", class_hist),
        ("class_legend", "Not present in supplied raster metadata; values retained as source codes"),
        ("compression", compression),
        ("output_size_bytes", str(output_bytes)),
        ("validation", "PASS: output CRS/grid/shape/NoData and every valid pixel match independently recomputed masked source clip"),
        ("source_dataset_tags", repr(src_tags)),
        ("source_band_tags", repr(src_band_tags)),
    ]
    with META.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["field", "value"])
        writer.writerows(rows)

    note = """# Centre County land-cover extract — decision note

Selected Centre County by Census GEOID **42027** from the supplied county GeoJSON. Reprojected its valid EPSG:4326 geometry to the raster CRS (EPSG:5070); the county overlaps the source raster. Extracted band 1 from `landcover_pa.tif` without resampling or changing stored class values. The output is cropped to the county bounding rectangle on the original 30 m grid, with pixels retained only when their centers fall within the county (`all_touched=False`). Source NoData (0) is retained for cells outside the polygon and for source NoData; the county boundary is therefore represented at raster resolution, not as a vector-perfect edge.

The deliverable is a single-band, tiled, DEFLATE-compressed GeoTIFF, preserving the source CRS, data type, resolution, and NoData. Class codes are not relabeled because no class legend was supplied. `metadata.csv` records provenance, grid and extraction choices, counts, and validation details.

Validation reopened the output and confirmed its CRS, transform, dimensions, band count, data type, and NoData; its masked-cell pattern and all valid values exactly match an independently recomputed Rasterio mask of the source. This validates the extraction against the supplied inputs, not the thematic accuracy or currency of the land-cover source.
"""
    assert len(note.split()) <= 400
    NOTE.write_text(note, encoding="utf-8")
    print(f"Created {TIF.name}, {META.name}, {NOTE.name}; {width}x{height}, {valid:,} valid pixels, {output_bytes:,} bytes; validation PASS")

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print(os.path.join(w,'analysis.py'))