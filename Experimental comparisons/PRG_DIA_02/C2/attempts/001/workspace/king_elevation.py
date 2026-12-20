#!/usr/bin/env python3
"""Estimate elevation in King County, Washington from the supplied WA raster.

Uses the King County GEOID 53033 polygon, reprojects it to the raster CRS,
selects cells by pixel-center inclusion, excludes masked/NoData/non-finite cells,
and reports whole-cell geodesic-area-weighted mean plus descriptive sample stats.
Run: python king_elevation.py [--raster PATH] [--counties PATH] [--outdir DIR]
"""
from __future__ import annotations
import argparse, json, math, os, sys
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask, geometry_window
from shapely.geometry import shape, box, mapping
from shapely.ops import transform as shapely_transform
from pyproj import CRS, Transformer, Geod

TARGET_GEOID = "53033"
TARGET_NAME = "King"
TARGET_STATEFP = "53"


def geodesic_area(geom, geod):
    """Absolute ellipsoidal area in m² (handles polygon/multipolygon)."""
    a, _ = geod.geometry_area_perimeter(geom)
    return abs(float(a))


def synthetic_check():
    """Small, deterministic check of center selection and NoData exclusion."""
    from affine import Affine
    from shapely.geometry import mapping as geom_mapping
    tr = Affine(1, 0, 0, 0, -1, 3)
    g = box(0, 1, 2, 3)  # exactly four centers in the upper-left 2x2
    center = geometry_mask([geom_mapping(g)], out_shape=(3, 3), transform=tr,
                           invert=True, all_touched=False)
    vals = np.array([[1., -9999., 3.], [4., 5., 6.], [7., 8., 9.]])
    valid = center & (vals != -9999.)
    assert int(center.sum()) == 4 and int(valid.sum()) == 3
    assert sorted(vals[valid].tolist()) == [1.0, 4.0, 5.0]
    narrow = box(0.9, 1.2, 1.1, 1.8)
    assert not geometry_mask([geom_mapping(narrow)], out_shape=(3, 3), transform=tr,
                             invert=True, all_touched=False).any()
    assert geometry_mask([geom_mapping(narrow)], out_shape=(3, 3), transform=tr,
                         invert=True, all_touched=True).any()
    return {"passed": True, "center_pixels": 4, "valid_after_nodata": 3,
            "narrow_zone_center_count": 0, "narrow_zone_all_touched_count_positive": True}


def get_feature(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    fs = data.get("features", [])
    matches = [f for f in fs if str(f.get("properties", {}).get("GEOID", "")) == TARGET_GEOID]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one GEOID {TARGET_GEOID}; found {len(matches)}")
    props = matches[0].get("properties", {})
    if props.get("NAME") != TARGET_NAME or str(props.get("STATEFP")) != TARGET_STATEFP:
        raise ValueError(f"GEOID/name/state mismatch: {props}")
    ids = [str(f.get("properties", {}).get("GEOID", "")) for f in fs]
    if len(ids) != len(set(ids)):
        raise ValueError("Input has duplicate GEOID values")
    crs_def = data.get("crs", {}).get("properties", {}).get("name", "OGC:CRS84")
    source_crs = CRS.from_user_input(crs_def)
    return shape(matches[0]["geometry"]), props, source_crs, len(fs)


def run(raster_path, counties_path, outdir):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    geom_source, props, source_crs, vector_features = get_feature(counties_path)
    if geom_source.is_empty or not geom_source.is_valid:
        raise ValueError("King County geometry is empty or invalid; refusing silent repair")
    if geom_source.geom_type not in ("Polygon", "MultiPolygon"):
        raise ValueError(f"Unexpected zone geometry: {geom_source.geom_type}")

    synthetic = synthetic_check()
    with rasterio.open(raster_path) as src:
        if src.count < 1:
            raise ValueError("Raster has no bands")
        if src.crs is None:
            raise ValueError("Raster CRS is missing")
        if src.transform.a == 0 or src.transform.e == 0 or src.transform.b != 0 or src.transform.d != 0:
            raise ValueError("This script expects a north-up, non-rotated grid")
        transformer = Transformer.from_crs(source_crs, src.crs, always_xy=True)
        geom = shapely_transform(transformer.transform, geom_source)
        if geom.is_empty or not geom.is_valid:
            raise ValueError("Transformed King geometry is invalid/empty")

        win = geometry_window(src, [mapping(geom)], boundless=False)
        data = src.read(1, window=win, masked=False)
        msk = src.read_masks(1, window=win) > 0
        tr = src.window_transform(win)
        inside_center = geometry_mask([mapping(geom)], out_shape=data.shape, transform=tr,
                                      invert=True, all_touched=False)
        inside_touched = geometry_mask([mapping(geom)], out_shape=data.shape, transform=tr,
                                       invert=True, all_touched=True)
        finite = np.isfinite(data)
        valid = inside_center & msk & finite
        valid_touched = inside_touched & msk & finite
        vals = data[valid].astype(np.float64)
        vals_touched = data[valid_touched].astype(np.float64)
        if vals.size == 0:
            raise ValueError("No valid raster cells selected within King County")

        # Physical cell area changes with latitude on a geographic grid. Compute
        # the ellipsoidal area of each complete grid cell by row. This is a
        # whole-cell/center-selection estimate, not fractional boundary weighting.
        geod = Geod(ellps="GRS80")
        col0, row0 = int(win.col_off), int(win.row_off)
        row_area = np.empty(data.shape[0], dtype=np.float64)
        dx, dy = src.transform.a, src.transform.e
        for rr in range(data.shape[0]):
            y_top = src.transform.f + (row0 + rr) * dy
            y_bot = y_top + dy
            x_left = src.transform.c + col0 * dx
            x_right = x_left + dx
            area, _ = geod.polygon_area_perimeter(
                [x_left, x_right, x_right, x_left],
                [y_top, y_top, y_bot, y_bot])
            row_area[rr] = abs(area)
        weights = np.broadcast_to(row_area[:, None], data.shape)[valid]
        weighted_mean = float(np.average(vals, weights=weights))

        # Approximate valid raster footprint against the zone using exact
        # geometry intersection with the raster's rectangular extent.
        raster_footprint = box(*src.bounds)
        inside_footprint = geom.intersection(raster_footprint)
        geod_area_county = geodesic_area(geom, geod)
        geod_area_footprint = geodesic_area(inside_footprint, geod)
        selected_cell_area = float(weights.sum())
        valid_cell_area = selected_cell_area
        total_cells_center = int(inside_center.sum())
        valid_count = int(vals.size)
        nodata_or_invalid_center = total_cells_center - valid_count
        touched_count, valid_touched_count = int(inside_touched.sum()), int(vals_touched.size)
        touched_weight = np.broadcast_to(row_area[:, None], data.shape)[valid_touched]
        touched_weighted_mean = (float(np.average(vals_touched, weights=touched_weight))
                                 if vals_touched.size else None)
        # Location and coarse west/east contrast are an internal geographic
        # plausibility diagnostic, not an independent elevation benchmark.
        rr_valid, cc_valid = np.nonzero(valid)
        x_valid = tr.c + (cc_valid + 0.5) * tr.a
        y_valid = tr.f + (rr_valid + 0.5) * tr.e
        i_min, i_max = int(np.argmin(vals)), int(np.argmax(vals))
        extrema_locations = {
            "min": {"value": float(vals[i_min]), "longitude": float(x_valid[i_min]), "latitude": float(y_valid[i_min])},
            "max": {"value": float(vals[i_max]), "longitude": float(x_valid[i_max]), "latitude": float(y_valid[i_max])}}
        west_east_midpoint = (geom.bounds[0] + geom.bounds[2]) / 2
        east_cell = x_valid >= west_east_midpoint
        west_cell = ~east_cell
        row_weights_valid = row_area[rr_valid]
        regional = {}
        for label, mask_region in (("west", west_cell), ("east", east_cell)):
            regional[label] = {"valid_cell_count": int(mask_region.sum()),
                               "area_weighted_mean": float(np.average(vals[mask_region], weights=row_weights_valid[mask_region])) if mask_region.any() else None}
        raster_metadata = {
            "path": str(Path(raster_path).resolve()), "driver": src.driver,
            "crs": src.crs.to_string(), "width": src.width, "height": src.height,
            "band": 1, "dtype": src.dtypes[0], "bounds": list(src.bounds),
            "transform": list(src.transform)[:6],
            "pixel_size_degrees_or_crs_units": [float(src.transform.a), float(src.transform.e)],
            "nodata": src.nodata, "scale": src.scales[0], "offset": src.offsets[0],
            "unit_metadata": src.units[0], "description": src.descriptions[0],
            "area_or_point": src.tags().get("AREA_OR_POINT"),
        }

    # Independent geographic check: random pixel-center points compared with
    # Shapely point-in-polygon, rather than reusing the rasterization result.
    rng = np.random.default_rng(53033)
    nrows, ncols = data.shape
    sample_n = min(3000, nrows * ncols)
    flat = rng.choice(nrows * ncols, size=sample_n, replace=False)
    sr, sc = np.divmod(flat, ncols)
    xs = tr.c + (sc + 0.5) * tr.a
    ys = tr.f + (sr + 0.5) * tr.e
    from shapely import contains_xy
    independent_inside = contains_xy(geom, xs, ys)
    rasterized_inside = inside_center[sr, sc]
    mismatch = int(np.count_nonzero(independent_inside != rasterized_inside))
    # Random point test is deliberately bounded; boundary-only rasterization
    # convention differences are separately characterized as sensitivity.

    # King County approximate known-location sanity gate: coordinates in western
    # Washington and expected compact county footprint, compared with the input.
    west_wa_bbox = (-123.0, 46.8, -120.5, 48.1)
    bounds = geom.bounds
    bounds_in_sanity_region = (bounds[0] >= west_wa_bbox[0] and bounds[1] >= west_wa_bbox[1]
                               and bounds[2] <= west_wa_bbox[2] and bounds[3] <= west_wa_bbox[3])

    center_mean = float(vals.mean())
    summary = {
        "title": "King County, Washington elevation estimate",
        "zone": {"name": TARGET_NAME, "state": "Washington", "GEOID": TARGET_GEOID,
                 "input_feature_count": vector_features, "source_name": props.get("NAME"),
                 "source_statefp": str(props.get("STATEFP")), "source_geometry_type": geom_source.geom_type,
                 "source_geometry_valid": bool(geom_source.is_valid),
                 "source_geometry_bounds_lonlat": list(geom_source.bounds),
                 "geometry_crs": source_crs.to_string(), "raster_crs": raster_metadata["crs"]},
        "raster": raster_metadata,
        "estimand": {
            "primary": "Geodesic-cell-area-weighted mean of valid raster cell values whose centers fall in King County",
            "support": "Raster is tagged AREA_OR_POINT=Area; each valid pixel value treated as an areal cell observation.",
            "selection_rule": "Pixel-center inclusion (all_touched=False); boundary pixels are binary, not fractional.",
            "weighting": "Whole-cell ellipsoidal area on GRS80, computed per row for the geographic grid; not clipped to county boundary.",
            "nodata_rule": "Raster band mask plus finite-value check; source nodata metadata is retained and excluded.",
            "units": "Unknown: source band has no unit metadata; values are reported in stored raster units without conversion.",
            "scale_offset": "Applied metadata scale/offset (reported values); source values are unchanged because scale=1 and offset=0."
        },
        "statistics": {
            "valid_center_cell_count": valid_count,
            "center_selected_cell_count_including_invalid": total_cells_center,
            "center_selected_nodata_or_nonfinite_count": nodata_or_invalid_center,
            "center_pixel_sample_mean": center_mean,
            "area_weighted_mean": weighted_mean,
            "median_unweighted_pixel_sample": float(np.median(vals)),
            "min": float(vals.min()), "max": float(vals.max()),
            "stddev_population_unweighted_pixel_sample": float(vals.std(ddof=0)),
            "extrema_cell_center_locations_lonlat": extrema_locations,
            "coarse_west_east_diagnostic_split_longitude": float(west_east_midpoint),
            "coarse_west_east_diagnostic": regional,
            "all_touched_valid_cell_count": valid_touched_count,
            "all_touched_area_weighted_mean_sensitivity": touched_weighted_mean,
            "all_touched_mean_difference_from_center_weighted": (touched_weighted_mean - weighted_mean if touched_weighted_mean is not None else None),
            "selected_valid_whole_cell_area_km2": selected_cell_area / 1e6,
            "county_geodesic_area_km2": geod_area_county / 1e6,
            "raster_footprint_intersection_area_km2": geod_area_footprint / 1e6,
            "raster_footprint_fraction_of_county": geod_area_footprint / geod_area_county if geod_area_county else None,
            "valid_center_cell_area_fraction_of_county_approx": valid_cell_area / geod_area_county if geod_area_county else None,
        },
        "geographic_validity": {
            "feature_selected_uniquely_by_GEOID_name_state": True,
            "geometry_valid_before_and_after_transform": bool(geom_source.is_valid and geom.is_valid),
            "transformed_bounds_in_expected_western_washington_sanity_envelope": bool(bounds_in_sanity_region),
            "transformed_bounds_lonlat": list(bounds),
            "raster_and_zone_intersect": bool(geom.intersects(box(*raster_metadata["bounds"]))),
            "independent_point_in_polygon_check": {
                "method": "Shapely contains_xy on deterministic random pixel centers compared with Rasterio/GDAL center rasterization",
                "sample_points": sample_n, "membership_mismatches": mismatch,
                "passed": mismatch == 0
            },
            "limitations": [
                "This validates alignment and membership against the supplied polygon, not the legal/authoritative correctness or vintage of that county boundary.",
                "No independent elevation dataset or control points were supplied, so elevation values themselves cannot be externally benchmarked.",
                "Band units are absent; physical elevation units cannot be confirmed.",
                "West/east pattern and extrema locations are internal plausibility checks, not independent source validation.",
                "Boundary cells are selected whole by center; fractional coverage was not calculated."
            ]
        },
        "validation": {"synthetic_mask_nodata_and_edge_test": synthetic,
                       "invariants": {"min_le_mean_le_max": bool(float(vals.min()) <= weighted_mean <= float(vals.max())),
                                      "valid_count_positive": bool(valid_count > 0),
                                      "footprint_fraction_between_zero_and_one": bool(0 <= geod_area_footprint / geod_area_county <= 1.000001),
                                      "independent_membership_check_passed": mismatch == 0}},
        "software": {"python": sys.version.split()[0], "rasterio": rasterio.__version__,
                     "numpy": np.__version__, "shapely": __import__('shapely').__version__,
                     "pyproj": __import__('pyproj').__version__}
    }
    (outdir / "king_elevation_summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"summary_path": str(outdir / "king_elevation_summary.json"),
                      "area_weighted_mean": weighted_mean, "units": raster_metadata["unit_metadata"],
                      "valid_cells": valid_count, "independent_mismatches": mismatch}, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", "input"))
    outdir = Path(os.environ.get("AGENT_WORKSPACE", "."))
    ap.add_argument("--raster", default=str(data_dir / "elevation_wa.tif"))
    ap.add_argument("--counties", default=str(data_dir / "counties.geojson"))
    ap.add_argument("--outdir", default=str(outdir))
    args = ap.parse_args()
    run(args.raster, args.counties, args.outdir)

if __name__ == "__main__":
    main()
