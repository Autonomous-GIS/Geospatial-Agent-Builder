#!/usr/bin/env python3
"""Clip the supplied Pennsylvania land-cover raster to Centre County.

Uses county GEOID 42027 and source-grid-aligned pixels; all_touched=False means
pixel centers determine inclusion. Writes a masked crop and a metadata/QA CSV.
"""
from pathlib import Path
import os, csv
import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.features import geometry_mask

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parent.parent / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
RASTER = DATA / "landcover_pa.tif"
COUNTIES = DATA / "counties.geojson"
TIF = OUT / "county_landcover.tif"
CSV = OUT / "metadata.csv"
GEOID = "42027"
ALL_TOUCHED = False


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    counties = gpd.read_file(COUNTIES)
    matches = counties.loc[counties["GEOID"].astype(str) == GEOID]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one county GEOID {GEOID}; got {len(matches)}")
    county = matches.iloc[0]
    if county.geometry is None or county.geometry.is_empty or not county.geometry.is_valid:
        raise ValueError("Selected county geometry is missing, empty, or invalid")

    with rasterio.open(RASTER) as src:
        if src.crs is None or counties.crs is None:
            raise ValueError("Raster and county boundaries must both have a CRS")
        geom = gpd.GeoSeries([county.geometry], crs=counties.crs).to_crs(src.crs).iloc[0]
        # crop=True retains only the smallest source-grid window intersecting the county.
        arr, transform = mask(src, [geom.__geo_interface__], crop=True,
                              all_touched=ALL_TOUCHED, filled=True,
                              nodata=src.nodata)
        arr = arr[0]
        profile = src.profile.copy()
        profile.update(driver="GTiff", height=arr.shape[0], width=arr.shape[1],
                       transform=transform, count=1, nodata=src.nodata,
                       compress="deflate", predictor=2, tiled=True,
                       blockxsize=256, blockysize=256)
        with rasterio.open(TIF, "w", **profile) as dst:
            dst.write(arr, 1)
            dst.update_tags(AREA_OR_POINT="Area", clip="Centre County, Pennsylvania",
                            county_geoid=GEOID, inclusion="pixel center within county")
        source_crs = src.crs.to_string()
        source_transform = src.transform
        source_nodata = src.nodata
        source_dtype = src.dtypes[0]
        source_res = src.res
        source_tags = src.tags()
        source_bounds = src.bounds

    # Reopen output and verify the data exactly match the source-grid clip.
    with rasterio.open(RASTER) as src:
        expected, expected_transform = mask(src, [geom.__geo_interface__], crop=True,
                                           all_touched=ALL_TOUCHED, filled=True,
                                           nodata=src.nodata)
    with rasterio.open(TIF) as out:
        out_arr = out.read(1)
        center_inside = geometry_mask([geom.__geo_interface__], out.shape,
                                      out.transform, invert=True,
                                      all_touched=ALL_TOUCHED)
        valid = (out_arr != out.nodata) if out.nodata is not None else np.ones(out_arr.shape, bool)
        checks = {
            "output_crs_matches_source": out.crs.to_string() == source_crs,
            "pixels_and_transform_match_source_clip": (out.transform == expected_transform and np.array_equal(out_arr, expected[0])),
            "output_dtype_matches_source": out.dtypes[0] == source_dtype,
            "source_pixel_size_preserved": tuple(out.res) == tuple(source_res),
            "all_valid_pixels_inside_county": bool(np.all(~valid | center_inside)),
            "all_outside_county_pixels_nodata": bool(np.all(center_inside | ~valid)),
            "output_has_data": int(valid.sum()) > 0,
            "output_is_smaller_than_source": out.width < 20480 and out.height < 14336,
            "output_bounds_within_source": (out.bounds.left >= source_bounds.left and
                out.bounds.right <= source_bounds.right and out.bounds.bottom >= source_bounds.bottom and
                out.bounds.top <= source_bounds.top),
        }
        if not all(checks.values()):
            raise RuntimeError("QA failed: " + repr({k:v for k,v in checks.items() if not v}))
        rows = [
            ("metadata", "product", TIF.name),
            ("metadata", "county", "Centre County, Pennsylvania"),
            ("metadata", "county_geoid", GEOID),
            ("metadata", "county_boundary_source", COUNTIES.name),
            ("metadata", "raster_source", RASTER.name),
            ("metadata", "source_crs", source_crs),
            ("metadata", "output_crs", out.crs.to_string()),
            ("metadata", "pixel_size_map_units", f"{out.res[0]} x {out.res[1]} metres"),
            ("metadata", "data_type", out.dtypes[0]),
            ("metadata", "nodata", str(out.nodata)),
            ("metadata", "dimensions_pixels", f"{out.width} x {out.height}"),
            ("metadata", "bounds", ",".join(f"{x:.3f}" for x in (out.bounds.left,out.bounds.bottom,out.bounds.right,out.bounds.top))),
            ("metadata", "clip_rule", "crop to county; pixel-center inclusion (all_touched=False)"),
            ("metadata", "source_grid", "preserved; no reprojection or resampling"),
            ("metadata", "source_area_or_point", source_tags.get("AREA_OR_POINT", "not specified")),
            ("metadata", "valid_pixel_count", str(int(valid.sum()))),
            ("metadata", "valid_pixel_area_m2", str(int(valid.sum()) * abs(out.res[0]*out.res[1]))),
        ]
        rows += [("validation", k, "PASS" if v else "FAIL") for k,v in checks.items()]
        values, counts = np.unique(out_arr[valid], return_counts=True)
        for value, count in zip(values, counts):
            rows.append(("class_count", str(int(value)), str(int(count))))
            rows.append(("class_area_m2", str(int(value)), str(int(count)*abs(out.res[0]*out.res[1]))))
    with CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["record_type", "name", "value"])
        w.writerows(rows)
    print(f"Wrote {TIF} ({out.width}x{out.height}); {int(valid.sum())} data pixels; {TIF.stat().st_size} bytes")
    print("QA:", ", ".join(k for k,v in checks.items() if v))

if __name__ == "__main__":
    main()
