from pathlib import Path
import os, json
ws=Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Clip the supplied categorical land-cover raster to Centre County, PA.

Uses the source grid and CRS; county cells are selected by pixel-center inclusion.
Inputs are read-only. Outputs are written beside this script (AGENT_WORKSPACE).
"""
from pathlib import Path
import csv, hashlib, os
import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parent.parent / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
RASTER_IN = DATA / "landcover_pa.tif"
COUNTIES_IN = DATA / "counties.geojson"
RASTER_OUT = OUT / "county_landcover.tif"
CSV_OUT = OUT / "metadata.csv"
COUNTY_GEOID = "42027"  # Centre County, Pennsylvania (state 42, county 027)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    counties = gpd.read_file(COUNTIES_IN)
    if counties.crs is None:
        raise ValueError("County boundary has unknown CRS")
    selected = counties[counties["GEOID"].astype(str) == COUNTY_GEOID]
    if len(selected) != 1:
        raise ValueError(f"Expected one GEOID {COUNTY_GEOID}, found {len(selected)}")
    if selected.geometry.is_empty.any() or not selected.geometry.is_valid.all():
        raise ValueError("Target county geometry is empty or invalid")

    with rasterio.open(RASTER_IN) as src:
        if src.count != 1:
            raise ValueError(f"Expected one land-cover band, got {src.count}")
        if src.crs is None:
            raise ValueError("Raster CRS is unknown")
        if src.nodata is None:
            raise ValueError("Source nodata is unspecified; refusing to invent a fill value")
        # Transform coordinates (not merely CRS metadata) and retain source grid.
        county = selected.to_crs(src.crs)
        geom = county.geometry.iloc[0]
        rb = src.bounds
        cb = geom.bounds
        if not (cb[0] < rb.right and cb[2] > rb.left and cb[1] < rb.top and cb[3] > rb.bottom):
            raise ValueError("Centre County does not overlap raster extent")

        # center-based inclusion; filled=False preserves geometry/source invalidity
        # in the masked array. Crop transform is essential for correct geolocation.
        clipped, out_transform = mask(src, [geom.__geo_interface__], crop=True,
                                      all_touched=False, filled=False)
        valid = ~np.ma.getmaskarray(clipped[0])
        values = np.asarray(clipped[0].data)
        h, w = values.shape
        inside = geometry_mask([geom.__geo_interface__], out_shape=(h, w),
                               transform=out_transform, invert=True, all_touched=False)
        if not np.array_equal(valid, inside & (values != src.nodata)):
            raise AssertionError("Mask does not equal center-selected county cells excluding source nodata")
        out_values = np.where(valid, values, src.nodata).astype(src.dtypes[0], copy=False)
        profile = src.profile.copy()
        profile.update(height=h, width=w, transform=out_transform,
                       compress="deflate", predictor=1, tiled=True,
                       blockxsize=256, blockysize=256, nodata=src.nodata)
        with rasterio.open(RASTER_OUT, "w", **profile) as dst:
            dst.write(out_values, 1)
            dst.set_band_description(1, src.descriptions[0] or "land-cover class")
            dst.update_tags(AREA_OR_POINT=src.tags().get("AREA_OR_POINT", "Area"),
                            AOI_NAME="Centre County, Pennsylvania", AOI_GEOID=COUNTY_GEOID,
                            PIXEL_INCLUSION="pixel center within county polygon",
                            SOURCE_RASTER=RASTER_IN.name)

        # Independent grid-aligned verification against the source raster window.
        with rasterio.open(RASTER_OUT) as dst:
            if (dst.crs != src.crs or dst.width != w or dst.height != h or
                dst.transform != out_transform or dst.count != 1 or dst.dtypes[0] != src.dtypes[0] or
                dst.nodata != src.nodata):
                raise AssertionError("Output metadata round-trip failed")
            # Crop bounds align to source pixel edges. Verify exact values and mask.
            win = from_bounds(*dst.bounds, transform=src.transform)
            win = win.round_offsets().round_lengths()
            source_window = src.read(1, window=win)
            if source_window.shape != (h, w):
                raise AssertionError("Output crop is not an integer-aligned source-grid window")
            expected_inside = geometry_mask([geom.__geo_interface__], (h, w),
                                            transform=dst.transform, invert=True,
                                            all_touched=False)
            expected_valid = expected_inside & (source_window != src.nodata)
            actual = dst.read(1)
            if not np.array_equal(actual[expected_valid], source_window[expected_valid]):
                raise AssertionError("Retained pixel values differ from source")
            if not np.array_equal(actual == src.nodata, ~expected_valid):
                raise AssertionError("Output nodata mask differs from expected geometry/source mask")
            valid_count = int(expected_valid.sum())
            county_cells = int(expected_inside.sum())
            nodata_inside = int((expected_inside & (source_window == src.nodata)).sum())
            classes, counts = np.unique(actual[expected_valid], return_counts=True)
            if valid_count == 0:
                raise AssertionError("County contains no valid raster pixels")
            out_bounds = dst.bounds
            out_size = Path(RASTER_OUT).stat().st_size

    metadata = [
        ("product", "Centre County land-cover raster extract"),
        ("county_name", "Centre County, Pennsylvania"),
        ("county_geoid", COUNTY_GEOID),
        ("county_boundary_source", COUNTIES_IN.name),
        ("county_boundary_crs", str(counties.crs)),
        ("county_boundary_valid", "true"),
        ("source_raster", RASTER_IN.name),
        ("source_sha256", sha256(RASTER_IN)),
        ("source_raster_crs", str(src.crs)),
        ("source_raster_dimensions", f"{src.width} x {src.height}"),
        ("source_pixel_size", f"{src.res[0]} x {abs(src.res[1])} map units"),
        ("source_band_count", str(src.count)),
        ("band_1_description", src.descriptions[0] or "not provided"),
        ("band_1_dtype", src.dtypes[0]),
        ("source_nodata", str(src.nodata)),
        ("source_date_or_product", "not provided in raster metadata"),
        ("output_file", RASTER_OUT.name),
        ("output_format", "GeoTIFF; DEFLATE compression; tiled 256 x 256"),
        ("output_crs", str(src.crs)),
        ("output_dimensions", f"{w} x {h}"),
        ("output_bounds", ", ".join(f"{v:.3f}" for v in out_bounds)),
        ("output_pixel_size", f"{src.res[0]} x {abs(src.res[1])} map units"),
        ("pixel_inclusion", "pixel center within county polygon (all_touched=False)"),
        ("grid_handling", "source grid preserved; vector reprojected to raster CRS; no resampling"),
        ("county_selected_cells", str(county_cells)),
        ("selected_source_nodata_cells", str(nodata_inside)),
        ("valid_county_cells", str(valid_count)),
        ("output_nodata_cells", str(h*w-valid_count)),
        ("output_size_bytes", str(out_size)),
        ("class_counts", "; ".join(f"{int(c)}:{int(n)}" for c,n in zip(classes,counts))),
        ("validation", "round-trip metadata, exact source values, expected geometry/nodata mask; passed"),
    ]
    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["key", "value"])
        writer.writerows(metadata)
    print(f"Created {RASTER_OUT.name}: {w}x{h}, {valid_count:,} valid county pixels, {out_size:,} bytes")
    print(f"Created {CSV_OUT.name}; validated metadata, source value equality, and mask")

if __name__ == "__main__":
    main()
'''
(ws/'analysis.py').write_text(script)
print('wrote',ws/'analysis.py')