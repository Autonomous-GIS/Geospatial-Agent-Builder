from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
code=r'''#!/usr/bin/env python3
"""Compare terrain slope in developed and other land-cover in a county.

Inputs: a DEM, categorical land-cover raster, and county GeoJSON. The land-cover
raster defines the analysis grid; DEM elevations are bilinearly warped onto it.
Slope is computed in degrees using centered differences on the projected grid.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import Resampling, reproject, transform_geom
from rasterio.windows import from_bounds, Window

# NLCD class labels. Unlisted raster values remain identifiable in the output.
LANDCOVER_NAMES = {
    11: "Open water", 12: "Perennial ice/snow", 21: "Developed, open space",
    22: "Developed, low intensity", 23: "Developed, medium intensity",
    24: "Developed, high intensity", 31: "Barren land", 41: "Deciduous forest",
    42: "Evergreen forest", 43: "Mixed forest", 52: "Shrub/scrub",
    71: "Grassland/herbaceous", 81: "Pasture/hay", 82: "Cultivated crops",
    90: "Woody wetlands", 95: "Emergent herbaceous wetlands",
}
DEVELOPED_CODES = frozenset((21, 22, 23, 24))


def calculate_slope(elevation: np.ndarray, dx: float, dy: float,
                    valid: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Return slope degrees and valid mask, using centered finite differences.

    dx and dy are positive horizontal distances in metres. A pixel is retained
    only if its center and its four orthogonal neighbors have valid elevations.
    """
    z = np.asarray(elevation, dtype=np.float64)
    if z.ndim != 2 or dx <= 0 or dy <= 0:
        raise ValueError("elevation must be 2-D and dx/dy must be positive")
    ok = np.isfinite(z) if valid is None else (np.asarray(valid, dtype=bool) & np.isfinite(z))
    if ok.shape != z.shape:
        raise ValueError("valid mask shape must match elevation")
    slopes = np.full(z.shape, np.nan, dtype=np.float32)
    usable = np.zeros(z.shape, dtype=bool)
    if z.shape[0] < 3 or z.shape[1] < 3:
        return slopes, usable
    core = ok[1:-1, 1:-1] & ok[1:-1, :-2] & ok[1:-1, 2:] & ok[:-2, 1:-1] & ok[2:, 1:-1]
    dzdx = (z[1:-1, 2:] - z[1:-1, :-2]) / (2.0 * dx)
    dzdy = (z[2:, 1:-1] - z[:-2, 1:-1]) / (2.0 * dy)
    degrees = np.degrees(np.arctan(np.hypot(dzdx, dzdy)))
    core_slope = slopes[1:-1, 1:-1]
    core_slope[core] = degrees[core].astype(np.float32)
    usable[1:-1, 1:-1] = core
    return slopes, usable


def find_county(geojson_path: str | Path, county: str = "Travis", state_fips: str = "48") -> tuple[dict, str]:
    """Find county feature, returning its geometry and source CRS."""
    with open(geojson_path, encoding="utf-8") as f:
        data = json.load(f)
    for feature in data.get("features", []):
        p = feature.get("properties", {})
        if str(p.get("NAME", "")).casefold() == county.casefold() and str(p.get("STATEFP", "")) == state_fips:
            crs_obj = data.get("crs")
            crs = "EPSG:4326"
            if crs_obj and crs_obj.get("properties", {}).get("name"):
                crs = crs_obj["properties"]["name"]
            return feature["geometry"], crs
    raise ValueError(f"County {county!r}, STATEFP={state_fips!r} was not found")


def _window_for_geometry(ds: rasterio.io.DatasetReader, geometry: dict) -> Window:
    """Get a clamped raster window covering a geometry."""
    from rasterio.features import bounds as geom_bounds
    win = from_bounds(*geom_bounds(geometry), transform=ds.transform)
    win = win.round_offsets().round_lengths()
    col0, row0 = max(0, int(win.col_off)), max(0, int(win.row_off))
    col1 = min(ds.width, int(win.col_off + win.width))
    row1 = min(ds.height, int(win.row_off + win.height))
    if col1 <= col0 or row1 <= row0:
        raise ValueError("County geometry does not overlap land-cover raster")
    return Window(col0, row0, col1-col0, row1-row0)


def _summaries(codes: np.ndarray, slope: np.ndarray, valid: np.ndarray,
               pixel_area_m2: float) -> list[dict[str, Any]]:
    """Build developed/other totals and per-class rows over shared valid cells."""
    use = valid & np.isfinite(slope) & (codes != 0)
    output: list[dict[str, Any]] = []
    for group in ("developed", "other"):
        group_mask = np.isin(codes, list(DEVELOPED_CODES)) if group == "developed" else ~np.isin(codes, list(DEVELOPED_CODES))
        values = slope[use & group_mask]
        output.append(_summary_row(group, "all", "All developed classes" if group == "developed" else "All other valid classes", values, pixel_area_m2))
    for code in sorted(int(v) for v in np.unique(codes[use])):
        values = slope[use & (codes == code)]
        group = "developed" if code in DEVELOPED_CODES else "other"
        output.append(_summary_row(group, code, LANDCOVER_NAMES.get(code, "Unknown class"), values, pixel_area_m2))
    return output


def _summary_row(group: str, code: int | str, name: str, values: np.ndarray, area: float) -> dict[str, Any]:
    n = int(values.size)
    return {"cover_group": group, "landcover_code": code, "landcover_name": name,
            "pixel_count": n, "area_km2": round(n * area / 1_000_000, 6),
            "mean_slope_deg": round(float(np.mean(values)), 6) if n else "",
            "median_slope_deg": round(float(np.median(values)), 6) if n else "",
            "std_slope_deg": round(float(np.std(values)), 6) if n else "",
            "p90_slope_deg": round(float(np.percentile(values, 90)), 6) if n else ""}


def run_pipeline(elevation_path: str | Path, landcover_path: str | Path,
                 counties_path: str | Path, csv_path: str | Path,
                 metadata_path: str | Path, county: str = "Travis",
                 state_fips: str = "48") -> dict:
    """Run analysis and write summary CSV plus reproducibility metadata."""
    county_geom, county_crs = find_county(counties_path, county, state_fips)
    csv_path, metadata_path = Path(csv_path), Path(metadata_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(landcover_path) as lc, rasterio.open(elevation_path) as dem:
        if lc.count < 1 or dem.count < 1:
            raise ValueError("Input rasters must have at least one band")
        geom = transform_geom(county_crs, lc.crs, county_geom)
        window = _window_for_geometry(lc, geom)
        transform = lc.window_transform(window)
        height, width = int(window.height), int(window.width)
        cover = lc.read(1, window=window)
        inside = geometry_mask([geom], out_shape=(height, width), transform=transform,
                               invert=True, all_touched=False)
        lc_valid = inside & (cover != lc.nodata if lc.nodata is not None else np.ones(cover.shape, bool))
        # Rasterio's destination nodata must be a numeric value; mask it separately.
        dem_dst = np.full((height, width), np.nan, dtype=np.float32)
        reproject(source=rasterio.band(dem, 1), destination=dem_dst,
                  src_transform=dem.transform, src_crs=dem.crs, src_nodata=dem.nodata,
                  dst_transform=transform, dst_crs=lc.crs, dst_nodata=np.nan,
                  resampling=Resampling.bilinear, init_dest_nodata=True)
        dem_valid = np.isfinite(dem_dst)
        dx = abs(transform.a)
        dy = abs(transform.e)
        slope, slope_valid = calculate_slope(dem_dst, dx, dy, dem_valid)
        valid = lc_valid & slope_valid
        # Exclude raster nodata and uncovered class zero. Most categorical products
        # use zero as background/nodata even when no nodata tag is provided.
        valid &= (cover != 0)
        rows = _summaries(cover, slope, valid, dx * dy)
        fieldnames = ["cover_group", "landcover_code", "landcover_name", "pixel_count", "area_km2",
                      "mean_slope_deg", "median_slope_deg", "std_slope_deg", "p90_slope_deg"]
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader(); writer.writerows(rows)
        meta = {
            "county": county, "state_fips": state_fips,
            "county_geoid": f"{state_fips}{next((str(p.get('COUNTYFP')) for ft in json.load(open(counties_path, encoding='utf-8')).get('features', []) if ft.get('properties', {}).get('NAME','').casefold()==county.casefold() and str(ft.get('properties',{}).get('STATEFP',''))==state_fips), '')}",
            "grid_crs": lc.crs.to_string(), "grid_transform": list(transform)[:6],
            "grid_width": width, "grid_height": height,
            "resolution_x_m": dx, "resolution_y_m": dy,
            "pixel_area_m2": dx * dy, "pixel_selection": "pixel center within county; zero land-cover and nodata excluded",
            "valid_analysis_pixels": int(valid.sum()), "county_pixels_in_window": int(inside.sum()),
            "valid_dem_pixels_before_slope_edge_filter": int((dem_valid & inside).sum()),
            "slope_method": "bilinear DEM warp to land-cover grid; centered 3x3 orthogonal finite differences; atan(sqrt(dzdx^2+dzdy^2)) in degrees",
            "dem_resampling": "bilinear", "slope_units": "degrees",
            "developed_classes": sorted(DEVELOPED_CODES), "developed_definition": "NLCD codes 21-24; other is every other nonzero class",
            "inputs": {"elevation": str(Path(elevation_path).name), "landcover": str(Path(landcover_path).name), "counties": str(Path(counties_path).name)},
            "summary_csv": csv_path.name,
        }
        with metadata_path.open("w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2); f.write("\n")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--elevation", required=True, help="Input elevation GeoTIFF")
    parser.add_argument("--landcover", required=True, help="Input categorical land-cover GeoTIFF")
    parser.add_argument("--counties", required=True, help="County boundary GeoJSON")
    parser.add_argument("--csv", default="travis_terrain_cover.csv", help="Output summary CSV")
    parser.add_argument("--metadata", default="grid_metadata.json", help="Output grid metadata JSON")
    parser.add_argument("--county", default="Travis")
    parser.add_argument("--state-fips", default="48")
    args = parser.parse_args()
    metadata = run_pipeline(args.elevation, args.landcover, args.counties, args.csv,
                            args.metadata, args.county, args.state_fips)
    print(f"Wrote {args.csv} and {args.metadata}; {metadata['valid_analysis_pixels']:,} valid cells")

if __name__ == "__main__":
    main()
'''
(ws/'terrain_cover_pipeline.py').write_text(code)
print(len(code))