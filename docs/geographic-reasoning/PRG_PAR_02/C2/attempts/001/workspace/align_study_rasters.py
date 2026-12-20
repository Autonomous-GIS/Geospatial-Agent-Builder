#!/usr/bin/env python3
"""Prepare Centre County elevation and categorical land cover on one grid.

The land-cover raster is the grid reference (EPSG:5070, 30 m). Land-cover
classes are copied without interpolation; elevation is bilinearly reprojected.
Only pixels whose centers fall inside the county polygon are retained.
"""
from __future__ import annotations
import argparse, json, math, os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.transform import Affine
from rasterio.warp import reproject, transform_geom
from shapely.geometry import shape, mapping


def metadata(ds):
    return {
        "path": str(ds.name), "crs": ds.crs.to_string() if ds.crs else None,
        "transform": list(ds.transform)[:6], "width": ds.width, "height": ds.height,
        "bounds": [ds.bounds.left, ds.bounds.bottom, ds.bounds.right, ds.bounds.top],
        "count": ds.count, "dtypes": list(ds.dtypes), "nodata": list(ds.nodatavals),
        "units": list(ds.units), "descriptions": list(ds.descriptions),
        "mask_flags": [[str(flag) for flag in flags] for flags in ds.mask_flag_enums],
        "scales": list(ds.scales), "offsets": list(ds.offsets),
    }


def aligned_window(geom, transform, width, height):
    """Pixel-aligned envelope window, clamped to a north-up reference raster."""
    if transform.b >= 1e-12 or transform.d >= 1e-12 or transform.a <= 0 or transform.e >= 0:
        raise ValueError("Reference grid must be north-up with positive x and negative y pixel size")
    minx, miny, maxx, maxy = geom.bounds
    c0 = math.floor((minx - transform.c) / transform.a)
    c1 = math.ceil((maxx - transform.c) / transform.a)
    r0 = math.floor((transform.f - maxy) / -transform.e)
    r1 = math.ceil((transform.f - miny) / -transform.e)
    # Require full county bounds to be represented by the reference coverage.
    if c0 < 0 or r0 < 0 or c1 > width or r1 > height:
        raise ValueError("County extent is not fully covered by land-cover reference grid")
    return r0, r1, c0, c1


def run(data_dir: Path, out_dir: Path, county_name="Centre"):
    elev_path = data_dir / "elevation_pa.tif"
    lc_path = data_dir / "landcover_pa.tif"
    county_path = data_dir / "counties.geojson"
    for path in (elev_path, lc_path, county_path):
        if not path.is_file():
            raise FileNotFoundError(path)
    out_dir.mkdir(parents=True, exist_ok=True)
    elev_out = out_dir / "centre_elevation_aligned.tif"
    lc_out = out_dir / "centre_landcover_aligned.tif"
    checks_out = out_dir / "grid_checks.json"

    with county_path.open() as f:
        counties = json.load(f)
    features = [feat for feat in counties.get("features", [])
                if str(feat.get("properties", {}).get("NAME", "")).casefold() == county_name.casefold()]
    if len(features) != 1:
        raise ValueError(f"Expected one {county_name} county feature, found {len(features)}")
    county = features[0]
    county_crs_spec = counties.get("crs", {}).get("properties", {}).get("name")
    if not county_crs_spec:
        raise ValueError("County GeoJSON has no declared CRS")
    # EPSG:5070 is deliberately inherited from the supplied land-cover reference.
    with rasterio.open(lc_path) as lc, rasterio.open(elev_path) as elev:
        if lc.crs is None or elev.crs is None:
            raise ValueError("Both rasters must declare CRS")
        if lc.count != 1 or elev.count != 1:
            raise ValueError("This utility expects single-band inputs")
        if lc.nodata is None:
            raise ValueError("Land-cover nodata is not declared; refusing to invent it")
        if elev.nodata is None:
            raise ValueError("Elevation nodata is not declared; refusing to invent it")
        if lc.crs != rasterio.crs.CRS.from_epsg(5070):
            raise ValueError("Supplied land-cover grid is not EPSG:5070; inspect and revise target choice")
        if not np.issubdtype(np.dtype(lc.dtypes[0]), np.integer):
            raise ValueError("Land-cover input must be integer-coded categorical data")
        if not np.issubdtype(np.dtype(elev.dtypes[0]), np.floating):
            raise ValueError("Elevation input must be floating-point continuous data")
        target_crs = lc.crs
        county_geom = transform_geom(county_crs_spec, target_crs, county["geometry"], precision=-1)
        county_shape = shape(county_geom)
        r0, r1, c0, c1 = aligned_window(county_shape, lc.transform, lc.width, lc.height)
        height, width = r1-r0, c1-c0
        target_transform = lc.transform * Affine.translation(c0, r0)
        inside = geometry_mask([mapping(county_shape)], out_shape=(height, width),
                               transform=target_transform, invert=True, all_touched=False)

        # Land cover is already on the chosen grid: crop and mask without resampling.
        lc_arr = lc.read(1, window=((r0, r1), (c0, c1)), masked=True)
        lc_valid_input = ~np.ma.getmaskarray(lc_arr)
        lc_valid = inside & lc_valid_input
        lc_nodata = int(lc.nodata)
        lc_dtype = np.dtype(lc.dtypes[0])
        lc_data = np.asarray(lc_arr.filled(lc_nodata), dtype=lc_dtype).copy()
        lc_data[~lc_valid] = lc_nodata
        lc_profile = {
            "driver": "GTiff", "height": height, "width": width, "count": 1,
            "dtype": lc.dtypes[0], "crs": target_crs, "transform": target_transform,
            "nodata": lc.nodata, "compress": "deflate", "predictor": 2,
            "tiled": True, "blockxsize": 256, "blockysize": 256,
        }
        with rasterio.open(lc_out, "w", **lc_profile) as dst:
            dst.write(lc_data, 1)
            dst.set_band_description(1, "Land-cover class code (source units/legend unspecified)")
            dst.update_tags(AREA_OR_POINT=lc.tags().get("AREA_OR_POINT", "Area"),
                            resampling="none; source grid crop", county=county_name)

        # Continuous elevation is warped to the exact cropped land-cover lattice.
        if elev.dtypes[0] != "float32":
            elev_dtype = "float32"
        else:
            elev_dtype = elev.dtypes[0]
        elev_nodata = float(elev.nodata)
        elev_arr = np.full((height, width), elev_nodata, dtype=elev_dtype)
        reproject(
            source=rasterio.band(elev, 1), destination=elev_arr,
            src_transform=elev.transform, src_crs=elev.crs, src_nodata=elev.nodata,
            dst_transform=target_transform, dst_crs=target_crs, dst_nodata=elev_nodata,
            resampling=Resampling.bilinear, init_dest_nodata=True,
        )
        elev_valid = inside & np.isfinite(elev_arr) & (elev_arr != elev_nodata)
        elev_arr[~elev_valid] = elev_nodata
        elev_profile = {
            "driver": "GTiff", "height": height, "width": width, "count": 1,
            "dtype": elev_dtype, "crs": target_crs, "transform": target_transform,
            "nodata": elev_nodata, "compress": "deflate", "predictor": 3,
            "tiled": True, "blockxsize": 256, "blockysize": 256,
        }
        with rasterio.open(elev_out, "w", **elev_profile) as dst:
            dst.write(elev_arr, 1)
            dst.set_band_description(1, "Elevation (source vertical units unspecified)")
            dst.update_tags(AREA_OR_POINT=elev.tags().get("AREA_OR_POINT", "Area"),
                            resampling="bilinear", county=county_name)

        input_meta = {"elevation": metadata(elev), "landcover": metadata(lc)}
        source_crs_county = county_crs_spec
        grid = {"crs": target_crs.to_string(), "transform": list(target_transform)[:6],
                "width": width, "height": height, "bounds": [
                    target_transform.c, target_transform.f + height*target_transform.e,
                    target_transform.c + width*target_transform.a, target_transform.f]}
        county_bounds = list(county_shape.bounds)
        # Source land-cover values in the window, for categorical domain validation.
        source_codes = sorted(int(x) for x in np.unique(lc_data[lc_valid]))

    # Reopen and independently verify the actual delivered products.
    with rasterio.open(elev_out) as eout, rasterio.open(lc_out) as lout:
        for ds in (eout, lout):
            assert ds.crs == target_crs
            assert ds.transform == target_transform
            assert (ds.width, ds.height) == (width, height)
            assert ds.count == 1
        le = lout.read(1, masked=True)
        ev = eout.read(1, masked=True)
        lc_values = sorted(int(x) for x in np.unique(le.compressed()))
        if not set(lc_values).issubset(set(source_codes)):
            raise AssertionError("Output land-cover contains values absent from source window")
        if int(np.ma.count(le)) != int(lc_valid.sum()):
            raise AssertionError("Land-cover output validity differs from expected county/source mask")
        if not np.array_equal(~np.ma.getmaskarray(le), lc_valid):
            raise AssertionError("Land-cover output mask differs from expected county/source mask")
        if not np.array_equal(le.data[lc_valid], lc_data[lc_valid]):
            raise AssertionError("Land-cover source values changed during direct crop")
        if not np.array_equal(~np.ma.getmaskarray(ev), elev_valid):
            raise AssertionError("Elevation output mask differs from expected warp/county mask")
        if np.any(~inside & ~np.ma.getmaskarray(le)) or np.any(~inside & ~np.ma.getmaskarray(ev)):
            raise AssertionError("Valid output pixel lies outside county center-in-polygon mask")
        if np.ma.count(ev) == 0 or np.ma.count(le) == 0:
            raise AssertionError("No valid output data")
        report = {
            "objective": "Prepare county-clipped elevation and land-cover on one common grid for joint analysis; grid alignment does not establish measurement comparability.",
            "study_area": {"county": county_name, "county_geoid": county.get("properties", {}).get("GEOID"),
                           "boundary_source": str(county_path), "boundary_crs": source_crs_county,
                           "projected_bounds_epsg5070": county_bounds,
                           "pixel_inclusion": "pixel center inside county polygon (all_touched=False)"},
            "inputs": input_meta,
            "target_grid": {**grid, "reference": str(lc_path), "reference_crs": target_crs.to_string(),
                             "reference_pixel_size": [lc.transform.a, lc.transform.e],
                             "extent_method": "county envelope snapped outward to reference pixel lattice; clipped only if within source coverage"},
            "processing": {"landcover": "direct crop; no resampling; source nodata retained (0)",
                           "elevation": "bilinear reprojection from source CRS to target grid; source/destination nodata -9999 retained",
                           "mask": "county center mask combined with source validity; no numeric zero treated as elevation nodata",
                           "landcover_legend": "not supplied; output codes are preserved as categorical codes, semantics not inferred",
                           "elevation_vertical_units": "not supplied; output values retain source numeric units without unit conversion"},
            "outputs": {"elevation": str(elev_out), "landcover": str(lc_out)},
            "validation": {"reopened_files": True, "both_crs_transform_dimensions_equal": True,
                           "landcover_source_pixel_values_exact": True,
                           "landcover_mask_matches_expected": True,
                           "elevation_mask_matches_expected_warp_and_county": True,
                           "valid_pixels_within_county": True,
                           "landcover_valid_pixels_expected": int(lc_valid.sum()),
                           "landcover_valid_pixels_output": int(np.ma.count(le)),
                           "elevation_valid_pixels": int(np.ma.count(ev)),
                           "landcover_classes_source_window": source_codes,
                           "landcover_classes_output": lc_values,
                           "elevation_output_min": float(ev.min()), "elevation_output_max": float(ev.max()),
                           "elevation_output_mean": float(ev.mean()),
                           "county_pixels_total": int(inside.sum()),
                           "valid_fraction_within_county": {"elevation": float(np.ma.count(ev)/inside.sum()),
                                                             "landcover": float(np.ma.count(le)/inside.sum())}},
            "limitations": ["Source descriptions, product dates, elevation vertical units/datum, land-cover legend and positional accuracy are not supplied/verified.",
                            "Resampling to 30 m does not add elevation detail; bilinear values are interpolated.",
                            "Grid alignment alone does not establish scientific equivalence of source measurements."],
            "software": {"rasterio": rasterio.__version__, "numpy": np.__version__},
        }
    checks_out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"outputs": [str(elev_out), str(lc_out), str(checks_out)],
                      "grid": grid, "valid_pixels": report["validation"]["valid_fraction_within_county"]}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--out-dir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    parser.add_argument("--county", default="Centre")
    args = parser.parse_args()
    run(args.data_dir, args.out_dir, args.county)

if __name__ == "__main__":
    main()
