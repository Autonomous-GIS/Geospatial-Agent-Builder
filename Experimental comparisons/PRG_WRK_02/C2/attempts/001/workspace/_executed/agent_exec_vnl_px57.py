import os, pathlib, json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True,parents=True)
state={
 'objective':'Compare terrain steepness in developed versus other land-cover cells within Travis County, Texas; deliver reusable raster workflow, CSV summary, grid metadata, and lightweight tests.',
 'definitions':{'study_area':'County feature GEOID 48453 in counties.geojson','developed_codes':[21,22,23,24],'other':'all other valid land-cover classes','steepness':'Horn 3x3 slope in degrees from elevation warped to land-cover grid','cell_inclusion':'county center-inclusion (all_touched=False)','area':'cell count x 900 m2 on EPSG:5070 30 m grid'},
 'selected_method':'Use land-cover raster grid EPSG:5070 at 30 m as the target; crop to county with 1-cell halo, warp DEM bilinearly, calculate Horn slope requiring valid 3x3 neighborhoods, and summarize only in-county cells valid in both rasters.',
 'inputs':[{'path':'elevation_tx.tif','observation':'EPSG:4269, 1 arc-second, Float32, nodata -9999, elevation values have no declared units','provenance':'AGENT_DATA_DIR input; tags do not state units or source date'}, {'path':'landcover_tx.tif','observation':'EPSG:5070, 30 m, UInt8, nodata 0','provenance':'AGENT_DATA_DIR input; categories appear consistent with standard NLCD codes; date not specified'}, {'path':'counties.geojson','observation':'Travis County feature GEOID 48453 is present'}],
 'verified_evidence':['Travis County GEOID 48453 found; bounds in CRS84 approximately -98.173,-97.370,30.024,30.628','County-window land-cover observed codes are 11,21,22,23,24,31,41,42,43,52,71,81,82,90,95','County-window valid DEM values are approximately 110.2–432.6, consistent with meters but not proof of units'],
 'completed_operations':['Inspected raster dimensions, CRS, affine transform, nodata, dtype, tags and block layout','Created analysis design and will build outputs using explicit meter-elevation assumption'],
 'unresolved_assumptions':['Elevation units undocumented; output defaults to meters based on value plausibility, but slope values are conditional and can be rerun with --elevation-units ft if source documentation confirms feet','Land-cover coding interpreted as standard NLCD; product year and legend unverified','Terrain surface type and elevation acquisition date are unspecified'],
 'validation_gates':['Tests for planar slope, class grouping and masking/statistics','Output CSV and JSON reopen and include expected grid, valid counts, units/assumptions; output artifacts are reproducible from command'],
 'next_action':'Create and run the pipeline, tests, then independently inspect output values and metadata.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
script=r'''#!/usr/bin/env python3
"""Compare terrain slope in developed and other land-cover cells for a county.

Inputs are conventional one-band GeoTIFF rasters and a GeoJSON county boundary.
The land-cover raster defines the analysis grid; see --help and grid_metadata.json
for explicit assumptions. All processing is windowed to the requested county.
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
from rasterio.features import geometry_mask, geometry_window
from rasterio.warp import reproject, transform_geom
from rasterio.windows import Window

DEVELOPED_CODES = {21, 22, 23, 24}
CLASS_NAMES = {
    11: "Open water", 21: "Developed, open space", 22: "Developed, low intensity",
    23: "Developed, medium intensity", 24: "Developed, high intensity",
    31: "Barren land", 41: "Deciduous forest", 42: "Evergreen forest",
    43: "Mixed forest", 52: "Shrub/scrub", 71: "Grassland/herbaceous",
    81: "Pasture/hay", 82: "Cultivated crops", 90: "Woody wetlands",
    95: "Emergent herbaceous wetlands",
}
CSV_FIELDS = ["summary_type", "cover_group", "class_code", "class_name", "n_cells",
              "area_ha", "mean_slope_deg", "median_slope_deg", "p90_slope_deg", "max_slope_deg"]


def horn_slope_degrees(elevation: np.ndarray, valid: np.ndarray,
                       cell_size: float = 30.0, z_factor: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Horn 3x3 slope; valid output requires nine finite, valid elevations.

    cell_size is in horizontal CRS units and z_factor converts elevation units
    into those units (e.g. 0.3048 for feet on a metre grid).
    """
    z = np.asarray(elevation, dtype=np.float64) * float(z_factor)
    ok = np.asarray(valid, dtype=bool) & np.isfinite(z)
    if z.ndim != 2 or ok.shape != z.shape:
        raise ValueError("elevation and validity must be same-shape 2-D arrays")
    if cell_size <= 0:
        raise ValueError("cell_size must be positive")
    if z.shape[0] < 3 or z.shape[1] < 3:
        return np.full(z.shape, np.nan), np.zeros(z.shape, dtype=bool)
    neighbors = [ok[:-2,:-2], ok[:-2,1:-1], ok[:-2,2:], ok[1:-1,:-2],
                 ok[1:-1,1:-1], ok[1:-1,2:], ok[2:,:-2], ok[2:,1:-1], ok[2:,2:]]
    center_valid = np.logical_and.reduce(neighbors)
    a,b,c = z[:-2,:-2],z[:-2,1:-1],z[:-2,2:]
    d,_,f = z[1:-1,:-2],z[1:-1,1:-1],z[1:-1,2:]
    g,h,i = z[2:,:-2],z[2:,1:-1],z[2:,2:]
    dzdx = ((c + 2*f + i) - (a + 2*d + g)) / (8.0 * cell_size)
    dzdy = ((g + 2*h + i) - (a + 2*b + c)) / (8.0 * cell_size)
    slope = np.full(z.shape, np.nan, dtype=np.float64)
    slope[1:-1,1:-1] = np.degrees(np.arctan(np.hypot(dzdx, dzdy)))
    out_valid = np.zeros(z.shape, dtype=bool)
    out_valid[1:-1,1:-1] = center_valid
    slope[~out_valid] = np.nan
    return slope, out_valid


def _window_with_halo(ds: rasterio.io.DatasetReader, geom: dict[str, Any], halo: int) -> Window:
    w = geometry_window(ds, [geom])
    c0 = max(0, int(w.col_off) - halo); r0 = max(0, int(w.row_off) - halo)
    c1 = min(ds.width, int(w.col_off + w.width) + halo)
    r1 = min(ds.height, int(w.row_off + w.height) + halo)
    if c1 <= c0 or r1 <= r0:
        raise ValueError("County geometry does not overlap the land-cover grid")
    return Window(c0, r0, c1-c0, r1-r0)


def _row(summary_type: str, group: str, code: int | str, name: str,
         values: np.ndarray, cell_area_m2: float) -> dict[str, Any]:
    return {
        "summary_type": summary_type, "cover_group": group, "class_code": code,
        "class_name": name, "n_cells": int(values.size),
        "area_ha": round(values.size * cell_area_m2 / 10000.0, 4),
        "mean_slope_deg": round(float(np.mean(values)), 4) if values.size else "",
        "median_slope_deg": round(float(np.median(values)), 4) if values.size else "",
        "p90_slope_deg": round(float(np.percentile(values, 90)), 4) if values.size else "",
        "max_slope_deg": round(float(np.max(values)), 4) if values.size else "",
    }


def run_pipeline(elevation_path: str | Path, landcover_path: str | Path,
                 counties_path: str | Path, csv_path: str | Path,
                 metadata_path: str | Path, county_geoid: str = "48453",
                 elevation_units: str = "m") -> dict[str, Any]:
    """Run the county summary. elevation_units must be 'm' or 'ft'."""
    if elevation_units not in ("m", "ft"):
        raise ValueError("elevation_units must be 'm' or 'ft'")
    z_factor = 1.0 if elevation_units == "m" else 0.3048
    county_data = json.loads(Path(counties_path).read_text())
    feature = next((f for f in county_data.get("features", [])
                    if str(f.get("properties", {}).get("GEOID", "")) == str(county_geoid)), None)
    if feature is None:
        raise ValueError(f"County GEOID {county_geoid!r} was not found")
    props = feature.get("properties", {})

    with rasterio.open(landcover_path) as lc, rasterio.open(elevation_path) as dem:
        if lc.count < 1 or dem.count < 1:
            raise ValueError("Both inputs need at least one band")
        if lc.crs is None or dem.crs is None:
            raise ValueError("Both rasters must have a defined CRS")
        if lc.crs.is_geographic:
            raise ValueError("Land-cover target CRS must use linear units; area/slope expect metres")
        # Validate grid units assumption for the default known target lattice.
        xres, yres = lc.res
        if not (math.isclose(abs(xres), 30.0, abs_tol=1e-6) and math.isclose(abs(yres), 30.0, abs_tol=1e-6)):
            raise ValueError(f"Expected a 30 m land-cover grid, found resolution {lc.res}")
        geom = transform_geom(county_data.get("crs", {}).get("properties", {}).get("name", "OGC:CRS84"),
                              lc.crs, feature["geometry"])
        win = _window_with_halo(lc, geom, 1)
        trans = lc.window_transform(win)
        shape = (int(win.height), int(win.width))
        lc_ma = lc.read(1, window=win, masked=True)
        lc_values = np.asarray(lc_ma.data)
        lc_valid = ~np.ma.getmaskarray(lc_ma)
        inside = geometry_mask([geom], out_shape=shape, transform=trans,
                               invert=True, all_touched=False)
        # Bilinear interpolation is suitable for a continuous elevation surface.
        # Only the county-window plus a one-cell derivative halo is materialized.
        elevation = np.full(shape, np.nan, dtype=np.float32)
        reproject(source=rasterio.band(dem, 1), destination=elevation,
                  src_transform=dem.transform, src_crs=dem.crs, src_nodata=dem.nodata,
                  dst_transform=trans, dst_crs=lc.crs, dst_nodata=np.nan,
                  resampling=rasterio.enums.Resampling.bilinear,
                  init_dest_nodata=True)
        dem_valid = np.isfinite(elevation)
        slope, slope_valid = horn_slope_degrees(elevation, dem_valid,
                                                 cell_size=30.0, z_factor=z_factor)
        valid = inside & lc_valid & (lc_values != 0) & slope_valid & np.isfinite(slope)
        selected_codes = sorted(int(x) for x in np.unique(lc_values[valid]))
        slopes = slope[valid]
        codes = lc_values[valid].astype(np.int64)
        developed_mask = np.isin(codes, list(DEVELOPED_CODES))
        rows = [
            _row("aggregate", "developed", "", "Developed (classes 21–24)", slopes[developed_mask], 900.0),
            _row("aggregate", "other", "", "Other valid land cover", slopes[~developed_mask], 900.0),
        ]
        for code in selected_codes:
            is_dev = code in DEVELOPED_CODES
            rows.append(_row("class", "developed" if is_dev else "other", code,
                             CLASS_NAMES.get(code, f"Class {code}"), slopes[codes == code], 900.0))

        csv_path, metadata_path = Path(csv_path), Path(metadata_path)
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader(); writer.writerows(rows)
        metadata = {
            "analysis": "Travis County terrain steepness by land-cover group",
            "county": {"name": props.get("NAME", "Travis"), "geoid": str(county_geoid)},
            "inputs": {
                "elevation": {"path": str(Path(elevation_path).name), "crs": dem.crs.to_string(),
                    "shape": [dem.height, dem.width], "resolution": list(dem.res), "dtype": dem.dtypes[0],
                    "nodata": dem.nodata, "tags": dem.tags(), "units_declared": dem.units[0] if dem.units else None},
                "landcover": {"path": str(Path(landcover_path).name), "crs": lc.crs.to_string(),
                    "shape": [lc.height, lc.width], "resolution": list(lc.res), "dtype": lc.dtypes[0],
                    "nodata": lc.nodata, "tags": lc.tags()},
                "county_boundary": {"path": str(Path(counties_path).name), "feature_geoid": str(county_geoid)},
            },
            "target_grid": {"crs": lc.crs.to_string(), "crs_units_assumed": "metres",
                "resolution": list(lc.res), "transform": list(trans),
                "window_col_off": int(win.col_off), "window_row_off": int(win.row_off),
                "window_width": int(win.width), "window_height": int(win.height),
                "window_includes_halo_pixels": 1},
            "method": {"terrain_metric": "Horn 3x3 slope in degrees",
                "elevation_warp": "bilinear to land-cover grid; one-cell halo retained for slope derivative",
                "slope_formula": "atan(sqrt(dzdx^2+dzdy^2))", "horizontal_cell_size_m": 30,
                "elevation_units_used": elevation_units, "elevation_to_metre_factor": z_factor,
                "landcover_developed_codes": sorted(DEVELOPED_CODES),
                "landcover_code_legend": "Common NLCD class labels used for known codes; input product/year documentation was not supplied",
                "county_cell_rule": "pixel center inside county (all_touched=False)",
                "validity": "county cells require valid nonzero land-cover class and finite warped elevations in the full 3x3 slope neighborhood; missing values are excluded",
                "area": "count x 900 m2; assumes EPSG:5070 metres and constant 30 m square cells",
                "aggregation": "unweighted cell statistics; equal-area target grid", "resampling": "bilinear elevation"},
            "coverage": {"county_cells_in_window": int(np.count_nonzero(inside)),
                "valid_analysis_cells": int(slopes.size), "valid_developed_cells": int(np.count_nonzero(developed_mask)),
                "valid_other_cells": int(np.count_nonzero(~developed_mask)),
                "excluded_county_cells": int(np.count_nonzero(inside) - slopes.size),
                "class_codes_summarized": selected_codes},
            "limits": [
                "Elevation unit metadata is absent. Default is metres, selected because observed values (~110–433) are plausible for Texas elevations, not because the source unit was verified. Specify --elevation-units ft if authoritative source documentation confirms feet; slope results scale accordingly.",
                "Elevation surface type, acquisition date, vertical datum and product lineage are not supplied; terrain comparability and absolute slope accuracy are not independently established.",
                "Land-cover codes match the common NLCD legend, but raster product and year are unverified. Developed means codes 21–24; all remaining valid nonzero codes are grouped as other.",
                "County edge uses pixel-center inclusion; slope is excluded where any elevation in the 3x3 neighborhood is missing.",
                "Results compare cell summaries, not causal effects; terrain and development patterns may be spatially confounded."
            ],
            "outputs": {"csv": csv_path.name, "grid_metadata": metadata_path.name},
        }
        metadata_path.write_text(json.dumps(metadata, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return metadata


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--elevation", required=True, help="One-band elevation GeoTIFF")
    p.add_argument("--landcover", required=True, help="One-band 30 m land-cover GeoTIFF (target grid)")
    p.add_argument("--counties", required=True, help="County GeoJSON with GEOID field")
    p.add_argument("--csv", required=True, help="Output summary CSV")
    p.add_argument("--metadata", required=True, help="Output grid_metadata.json")
    p.add_argument("--county-geoid", default="48453", help="County GEOID (default: Travis County, 48453)")
    p.add_argument("--elevation-units", choices=["m", "ft"], default="m",
                   help="Elevation units (source metadata is absent; default m is an explicit assumption)")
    a = p.parse_args()
    result = run_pipeline(a.elevation, a.landcover, a.counties, a.csv, a.metadata,
                          a.county_geoid, a.elevation_units)
    print(json.dumps({"csv": str(a.csv), "metadata": str(a.metadata),
                      "coverage": result["coverage"]}, indent=2))

if __name__ == "__main__":
    main()
'''
(ws/'terrain_cover_pipeline.py').write_text(script)
(ws/'test_terrain_cover_pipeline.py').write_text(r'''import numpy as np
from terrain_cover_pipeline import DEVELOPED_CODES, horn_slope_degrees


def test_horn_slope_plane_and_validity():
    # z = 0.1*x + 0.2*y, with 30 m cell spacing: slope is atan(sqrt(.1^2+.2^2)).
    yy, xx = np.mgrid[0:5, 0:6]
    z = 30.0 * (0.1 * xx + 0.2 * yy)
    valid = np.ones(z.shape, dtype=bool)
    slope, ok = horn_slope_degrees(z, valid, cell_size=30.0)
    expected = np.degrees(np.arctan(np.hypot(0.1, 0.2)))
    assert np.all(ok[1:-1, 1:-1])
    assert np.allclose(slope[1:-1, 1:-1], expected)
    assert not ok[0].any() and not ok[-1].any()


def test_nodata_neighborhood_excluded_and_zero_slope():
    z = np.zeros((5, 5), dtype=float)
    valid = np.ones((5, 5), dtype=bool)
    valid[2, 2] = False
    slope, ok = horn_slope_degrees(z, valid)
    assert np.all(slope[1:4, 1:4][ok[1:4, 1:4]] == 0)
    assert not ok[2, 2]
    assert not ok[1:4, 1:4].any()


def test_developed_class_definition():
    assert DEVELOPED_CODES == {21, 22, 23, 24}
    assert 11 not in DEVELOPED_CODES and 82 not in DEVELOPED_CODES
''')
print('created',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.is_file()])