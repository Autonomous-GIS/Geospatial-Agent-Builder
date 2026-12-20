import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Estimate county elevation from a gridded elevation raster.

Requires rasterio, numpy, shapely, and pyproj. Geometry is rasterized by pixel
center (all_touched=False); raster units/datum are inherited from the input.
"""
from __future__ import annotations
import argparse, json, math, os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.warp import transform_bounds
from shapely.geometry import shape, box, mapping
from shapely.ops import transform as geom_transform
from pyproj import CRS, Geod, Transformer

DEFAULT_DATA = Path(os.environ.get("AGENT_DATA_DIR", "input"))
DEFAULT_OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
SQM_PER_SQMI = 2_589_988.110336

def analyze(counties_path: Path, raster_path: Path) -> dict:
    with counties_path.open(encoding="utf-8") as f:
        fc = json.load(f)
    features = [x for x in fc.get("features", [])
                if str(x.get("properties", {}).get("GEOID", "")) == "53033"
                and str(x.get("properties", {}).get("STATEFP", "")) == "53"
                and x.get("properties", {}).get("NAME") == "King"]
    if len(features) != 1:
        raise ValueError(f"Expected exactly one King County, WA (GEOID 53033); got {len(features)}")
    feature = features[0]
    geom = shape(feature["geometry"])
    if geom.is_empty:
        raise ValueError("King County geometry is empty")
    if not geom.is_valid:
        # Do not silently repair material boundary defects.
        raise ValueError("King County geometry is invalid")
    props = feature["properties"]
    # GeoJSON's declared CRS is CRS84 here; RFC 7946 without a CRS also means WGS84.
    boundary_crs = CRS.from_user_input(
        fc.get("crs", {}).get("properties", {}).get("name", "OGC:CRS84")
    )
    geod = Geod(ellps="GRS80")
    geodesic_sqmi = abs(geod.geometry_area_perimeter(geom)[0]) / SQM_PER_SQMI
    minx, miny, maxx, maxy = geom.bounds
    centroid = geom.centroid
    # Broad independent geographic plausibility envelope for King County; not a
    # substitute for a second authoritative boundary dataset.
    geo_checks = {
        "identity_is_King_Washington_GEOID_53033": props.get("GEOID") == "53033" and props.get("STATEFP") == "53" and props.get("NAME") == "King",
        "valid_nonempty_polygon": geom.is_valid and not geom.is_empty and geom.geom_type in ("Polygon", "MultiPolygon"),
        "within_broad_King_County_region": (-123.2 < minx < -121.0 and -123.2 < maxx < -121.0 and 46.7 < miny < 48.1 and 46.7 < maxy < 48.1),
        "centroid_near_Seattle_eastside_region": (-122.5 < centroid.x < -121.0 and 47.1 < centroid.y < 47.9),
    }
    with rasterio.open(raster_path) as src:
        if src.count < 1:
            raise ValueError("Raster has no bands")
        raster_crs = src.crs
        geom_src = geom
        if boundary_crs != raster_crs:
            transformer = Transformer.from_crs(boundary_crs, raster_crs, always_xy=True)
            geom_src = geom_transform(transformer.transform, geom)
        overlap = geom_src.intersection(box(*src.bounds))
        overlap_fraction = overlap.area / geom_src.area if geom_src.area else 0.0
        if overlap.is_empty:
            raise ValueError("County geometry does not overlap elevation raster")
        arr, out_transform = mask(src, [mapping(geom_src)], crop=True, all_touched=False, filled=False, indexes=1)
        # Masked cells are outside the county, nodata, or invalid. Also remove non-finite values.
        vals = np.asarray(arr.compressed(), dtype=np.float64)
        vals = vals[np.isfinite(vals)]
        if vals.size == 0:
            raise ValueError("No valid in-county elevation cells")
        # For a regular geographic grid, cell area is proportional to cos(latitude).
        # This mild correction avoids treating high-latitude pixel rows as equal-area.
        rows = np.arange(arr.shape[0])
        lat = out_transform.f + (rows + 0.5) * out_transform.e
        all_vals = np.asarray(arr.data, dtype=np.float64)
        valid = ~np.ma.getmaskarray(arr) & np.isfinite(all_vals)
        weights_2d = np.broadcast_to(np.cos(np.deg2rad(lat))[:, None], arr.shape)
        weights = weights_2d[valid]
        valid_values = all_vals[valid]
        weighted_mean = float(np.average(valid_values, weights=weights))
        total_in_mask = int(np.ma.getmaskarray(arr).size - np.count_nonzero(np.ma.getmaskarray(arr)))
        # Since mask combines outside geometry and nodata, estimate valid share among pixels
        # whose centers fall within geometry by rasterizing geometry separately.
        from rasterio.features import geometry_mask
        inside = geometry_mask([mapping(geom_src)], out_shape=arr.shape, transform=out_transform, invert=True, all_touched=False)
        in_count = int(inside.sum())
        valid_count = int(valid.sum())
        nodata_count = int(in_count - valid_count)
        pixel_area_deg2 = abs(out_transform.a * out_transform.e)
        resolution_m = None
        if raster_crs.is_geographic:
            resolution_m = {
                "approx_lon_m_at_centroid": abs(out_transform.a) * 111320 * math.cos(math.radians(centroid.y)),
                "approx_lat_m": abs(out_transform.e) * 111320,
            }
        elif raster_crs.is_projected:
            resolution_m = {"x_m": abs(out_transform.a) * raster_crs.axis_info[0].unit_conversion_factor,
                            "y_m": abs(out_transform.e) * raster_crs.axis_info[1].unit_conversion_factor}
        raster_info = {
            "crs": raster_crs.to_string(), "bounds": [float(x) for x in src.bounds],
            "width": src.width, "height": src.height, "band": 1,
            "dtype": src.dtypes[0], "nodata": src.nodata,
            "pixel_size_native_units": [float(src.transform.a), float(src.transform.e)],
            "approx_pixel_size_m": resolution_m,
            "valid_geometry_overlap_fraction": float(overlap_fraction),
        }
    pct = np.percentile(vals, [0, 1, 5, 25, 50, 75, 95, 99, 100])
    area_ratio = geodesic_sqmi / float(props["CENSUSAREA"]) if props.get("CENSUSAREA") else None
    geo_checks["raster_covers_county_geometry"] = overlap_fraction >= 0.999
    geo_checks["county_area_comparable_to_census_land_area"] = area_ratio is not None and 0.8 <= area_ratio <= 1.3
    geo_checks["elevation_range_plausible_for_Western_Washington_m"] = float(vals.min()) > -100 and float(vals.max()) < 5000
    passed = all(geo_checks.values())
    return {
        "title": "King County, Washington elevation estimate",
        "estimate": {
            "primary_statistic": "cos(latitude)-weighted mean of valid in-county raster cell-center elevations",
            "mean": weighted_mean, "median": float(np.median(vals)),
            "minimum": float(pct[0]), "maximum": float(pct[8]),
            "percentiles": {str(k): float(v) for k, v in zip([1,5,25,50,75,95,99], pct[1:8])},
            "raster_value_units": "not declared in input metadata; values are consistent with metres, which is an assumption",
            "approx_mean_feet_if_values_are_metres": weighted_mean * 3.280839895,
            "valid_cell_count": valid_count, "county_center_cells": in_count,
            "nodata_or_nonfinite_in_county_cells": nodata_count,
            "valid_fraction_of_county_center_cells": valid_count / in_count if in_count else None,
            "method": "Raster cells whose centers lie inside county polygon; cosine-latitude weights for mean. Statistics describe valid raster cell centers, not a hypsometric area integral."
        },
        "geography": {
            "boundary_feature": {k: props.get(k) for k in ("GEOID", "STATEFP", "COUNTYFP", "NAME", "CENSUSAREA")},
            "boundary_crs": boundary_crs.to_string(), "geometry_type": geom.geom_type,
            "geometry_valid": bool(geom.is_valid), "bounds_lon_lat": [float(minx), float(miny), float(maxx), float(maxy)],
            "centroid_lon_lat": [float(centroid.x), float(centroid.y)],
            "geodesic_polygon_area_sqmi": float(geodesic_sqmi),
            "census_land_area_sqmi": float(props["CENSUSAREA"]),
            "polygon_to_census_land_area_ratio": float(area_ratio),
            "checks": geo_checks, "all_checks_pass": passed,
            "assessment_scope": "Independent spatial plausibility/coverage checks against geographic expectations and raster footprint; no second county-boundary source was provided."
        },
        "raster": raster_info,
        "caveats": [
            "No vertical-unit or vertical-datum metadata were present in the GeoTIFF; interpreting values as metres is not verified.",
            "Source boundary Census area is a land-area measure while the geodesic polygon may include water; their difference is not a boundary error by itself.",
            "This is a raster-derived county summary, not an elevation at every address or a surveyed ground elevation."
        ]
    }

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    ap.add_argument("--counties", type=Path)
    ap.add_argument("--raster", type=Path)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    county = args.counties or args.data_dir / "counties.geojson"
    raster = args.raster or args.data_dir / "elevation_wa.tif"
    args.out_dir.mkdir(parents=True, exist_ok=True)
    result = analyze(county, raster)
    js = args.out_dir / "king_elevation_summary.json"
    audit = args.out_dir / "elevation_audit.md"
    js.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    e, g, r = result["estimate"], result["geography"], result["raster"]
    lines = [
        "# King County elevation estimate — geographic audit", "",
        "## Result", "",
        f"Estimated county-wide mean elevation: **{e['mean']:.1f} raster units** (approximately **{e['approx_mean_feet_if_values_are_metres']:.0f} ft** if units are metres).",
        f"Median: {e['median']:.1f}; valid-cell range: {e['minimum']:.1f}–{e['maximum']:.1f}.",
        f"Valid in-county pixel centers: {e['valid_cell_count']:,} of {e['county_center_cells']:,} ({e['valid_fraction_of_county_center_cells']:.4%}); weighted mean uses cosine latitude weighting.", "",
        "## Geographic validity assessment", "",
        f"**Overall checks: {'PASS' if g['all_checks_pass'] else 'FAIL'}** (all listed conditions must pass).",
        f"Selected feature: {g['boundary_feature']['NAME']} County, state FIPS {g['boundary_feature']['STATEFP']}, GEOID {g['boundary_feature']['GEOID']}; CRS {g['boundary_crs']}; valid {g['geometry_valid']} {g['geometry_type']}.",
        f"Bounds (lon/lat): {', '.join(f'{x:.6f}' for x in g['bounds_lon_lat'])}; centroid: {g['centroid_lon_lat'][0]:.6f}, {g['centroid_lon_lat'][1]:.6f}.",
        f"County polygon intersects raster over {r['valid_geometry_overlap_fraction']:.6%} of its area. Raster CRS: {r['crs']}; native pixel size: {r['pixel_size_native_units']}.",
        f"Geodesic polygon area: {g['geodesic_polygon_area_sqmi']:.1f} sq mi versus source Census land area {g['census_land_area_sqmi']:.1f} sq mi (ratio {g['polygon_to_census_land_area_ratio']:.3f}); polygon area can exceed land area because it may include water.", "",
        "### Tests", ""
    ]
    for name, ok in g["checks"].items(): lines.append(f"- {'PASS' if ok else 'FAIL'} — {name.replace('_', ' ')}")
    lines += ["", "These tests independently check identity attributes, polygon validity and broad location, area plausibility, raster overlap, and plausible elevation range. They are not a boundary-to-boundary comparison: only one county boundary file was supplied, so this does **not** independently certify the legal boundary. The geo-envelope and elevation-range tests are deliberately broad sanity checks.", "", "## Limitations", "", "The raster has no declared vertical units or vertical datum in its metadata. The metre interpretation (and feet conversion) is an explicit, unverified assumption. The estimate is raster-cell based and reflects resolution, nodata handling, and the supplied polygon; it is not a geodetic or surveyed result. Census area is land area and should not be expected to equal total polygon area.", "", "Reproduce with `python king_elevation.py` (or pass `--data-dir`, `--counties`, `--raster`, and `--out-dir`). Summary data are in `king_elevation_summary.json`. "]
    audit.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"summary": str(js), "audit": str(audit), "mean": e["mean"], "checks_pass": g["all_checks_pass"]}, indent=2))
if __name__ == "__main__": main()
'''
open(w+'/king_elevation.py','w').write(script)
print('written',len(script))