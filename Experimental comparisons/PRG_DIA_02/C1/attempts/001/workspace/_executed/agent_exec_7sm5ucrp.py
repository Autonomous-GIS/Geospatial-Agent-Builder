import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Estimate elevation within King County, Washington, from a local raster.

Uses valid raster cells whose centers fall in the county polygon. NoData/masked
and non-finite cells are excluded; band scale/offset are applied. This is a
pixel-weighted descriptive summary, not a fractional-coverage or ground-area
weighted estimate.
"""
from __future__ import annotations
import argparse
import json
import math
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.errors import WindowError
from rasterio.features import geometry_mask, geometry_window
from pyproj import CRS, Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as transform_geometry


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-dir', default=os.environ.get('AGENT_DATA_DIR', 'input'))
    p.add_argument('--out-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    p.add_argument('--band', type=int, default=1)
    args = p.parse_args()
    data_dir, out_dir = Path(args.data_dir), Path(args.out_dir)
    counties_path = data_dir / 'counties.geojson'
    raster_path = data_dir / 'elevation_wa.tif'
    if not counties_path.is_file() or not raster_path.is_file():
        raise FileNotFoundError(f'Expected {counties_path} and {raster_path}')
    out_dir.mkdir(parents=True, exist_ok=True)

    fc = json.loads(counties_path.read_text(encoding='utf-8'))
    features = fc.get('features', [])
    # Match FIPS identifiers, not name alone (there is also a King County in TX).
    matches = [f for f in features if str(f.get('properties', {}).get('GEOID')) == '53033'
               and str(f.get('properties', {}).get('STATEFP')) == '53'
               and f.get('properties', {}).get('NAME') == 'King']
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one King County, WA (GEOID 53033), found {len(matches)}')
    feature = matches[0]
    props = feature['properties']
    geom_src = shape(feature['geometry'])
    if geom_src.is_empty or not geom_src.is_valid:
        raise ValueError('King County geometry is empty or invalid; refusing silent repair')
    # GeoJSON coordinates are longitude/latitude. Honor an explicit CRS when present.
    crs_obj = fc.get('crs')
    if crs_obj and crs_obj.get('properties', {}).get('name'):
        source_crs = CRS.from_user_input(crs_obj['properties']['name'])
    else:
        source_crs = CRS.from_epsg(4326)

    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError('Elevation raster has no CRS')
        if args.band < 1 or args.band > src.count:
            raise ValueError(f'Band {args.band} outside 1..{src.count}')
        transformer = Transformer.from_crs(source_crs, src.crs, always_xy=True)
        geom = transform_geometry(transformer.transform, geom_src)
        if not geom.is_valid or geom.is_empty:
            raise ValueError('Reprojected county geometry is invalid or empty')
        try:
            win = geometry_window(src, [mapping(geom)])
        except WindowError as exc:
            raise ValueError('King County does not overlap the elevation raster') from exc
        band = src.read(args.band, window=win, masked=True)
        inside = geometry_mask([mapping(geom)], out_shape=band.shape,
                               transform=src.window_transform(win),
                               all_touched=False, invert=True)
        raw = np.asarray(band.data, dtype=np.float64)
        valid = inside & ~np.ma.getmaskarray(band) & np.isfinite(raw)
        vals = raw[valid] * src.scales[args.band - 1] + src.offsets[args.band - 1]
        vals = vals[np.isfinite(vals)]
        if not vals.size:
            raise ValueError('No valid raster cell centers fall within King County')
        count = int(vals.size)
        stats = {
            'valid_cell_count': count,
            'minimum': float(np.min(vals)),
            'maximum': float(np.max(vals)),
            'mean': float(np.mean(vals)),
            'median': float(np.median(vals)),
            'sum': float(np.sum(vals, dtype=np.float64)),
            'population_standard_deviation': float(np.std(vals, ddof=0)),
        }
        raster_meta = {
            'file': raster_path.name,
            'band': args.band,
            'crs': src.crs.to_string(),
            'width_pixels': src.width,
            'height_pixels': src.height,
            'pixel_size_degrees_or_crs_units': [float(src.res[0]), float(src.res[1])],
            'nodata': None if src.nodata is None else float(src.nodata),
            'scale': float(src.scales[args.band - 1]),
            'offset': float(src.offsets[args.band - 1]),
            'units_metadata': src.units[args.band - 1],
            'raster_bounds': [float(src.bounds.left), float(src.bounds.bottom),
                              float(src.bounds.right), float(src.bounds.top)],
        }
        # Independent geographic plausibility check: inspect the source polygon's
        # lon/lat bounds and an interior point, without relying on raster values.
        minx, miny, maxx, maxy = geom_src.bounds
        rp = geom_src.representative_point()
        geo_checks = {
            'selected_by_fips_and_name': True,
            'geoid': str(props['GEOID']),
            'state_fips': str(props['STATEFP']),
            'source_geometry_type': geom_src.geom_type,
            'source_geometry_valid': bool(geom_src.is_valid),
            'source_lon_lat_bounds': [float(minx), float(miny), float(maxx), float(maxy)],
            'source_interior_point_lon_lat': [float(rp.x), float(rp.y)],
            'in_broad_king_county_washington_envelope': bool(-123.2 < minx < -121.0 and -123.2 < maxx < -121.0 and 46.8 < miny < 47.9 and 46.8 < maxy < 47.9),
            'interior_point_in_broad_western_washington_envelope': bool(-124.5 < rp.x < -120.0 and 45.5 < rp.y < 49.0),
            'county_overlaps_raster_after_crs_transform': True,
            'independent_geographic_check_passed': bool(str(props['GEOID']) == '53033' and str(props['STATEFP']) == '53' and -123.2 < minx < -121.0 and -123.2 < maxx < -121.0 and 46.8 < miny < 47.9 and 46.8 < maxy < 47.9 and -124.5 < rp.x < -120.0 and 45.5 < rp.y < 49.0),
        }
        summary = {
            'place': 'King County, Washington',
            'county_geoid': '53033',
            'estimate': stats,
            'method': {
                'statistic_interpretation': 'Descriptive statistics of raster cell elevations selected within the county.',
                'pixel_inclusion': 'Pixel center inside polygon (all_touched=False).',
                'weighting': 'Each selected raster cell has equal weight; no fractional coverage or ground-area weighting.',
                'nodata_policy': 'Exclude raster mask/NoData and non-finite values; zero is retained if valid.',
                'scale_offset_applied': True,
                'standard_deviation': 'Population (ddof=0).',
                'geometry_policy': 'Use input geometry unchanged; stop on invalid/empty geometry.',
                'coordinate_handling': f'County geometry transformed from {source_crs.to_string()} to raster CRS; raster was not resampled.',
            },
            'inputs': {'county_file': counties_path.name, 'county_feature_name': props['NAME'], 'raster': raster_meta},
            'geographic_validity_audit': geo_checks,
            'limitations': [
                'Elevation units are not declared in the raster metadata; values are reported in stored raster units after scale/offset.',
                'The raster is in geographic coordinates; cells do not have identical ground area. The mean is therefore not an area-weighted county-wide mean.',
                'The geographic audit checks local identifiers and geographic plausibility, not an external authoritative boundary or elevation benchmark.',
            ],
        }
    # Internal invariants catch accidental mask/statistic failures.
    if not (stats['minimum'] <= stats['mean'] <= stats['maximum'] and stats['population_standard_deviation'] >= 0):
        raise AssertionError('Statistic invariants failed')
    if not math.isclose(stats['sum'], stats['mean'] * count, rel_tol=1e-12, abs_tol=1e-8):
        raise AssertionError('Sum/mean/count consistency check failed')
    (out_dir / 'king_elevation_summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n', encoding='utf-8')

    audit = f'''# Elevation estimate and geographic validity audit

## Result

For **King County, Washington (FIPS/GEOID 53033)**, the mean of valid raster cell elevations selected by cell-center inclusion is **{stats['mean']:.3f} raster units**. The median is {stats['median']:.3f}; the observed range is {stats['minimum']:.3f} to {stats['maximum']:.3f}. There are {count:,} valid selected cells. Units are not specified by the raster metadata, so no feet/metres label is inferred.

## Method and reproducibility

`king_elevation.py` reads `counties.geojson` and `elevation_wa.tif`. It selects the feature by all of `GEOID=53033`, `STATEFP=53`, and `NAME=King` (avoiding the King County in Texas), transforms the vector geometry into the raster CRS, and calculates band {args.band} statistics for pixel centers inside the boundary. The raster is not resampled. Raster masks/NoData and non-finite values are excluded; zeros remain valid. Scale/offset are applied. Standard deviation is population SD (`ddof=0`). Every selected pixel receives equal weight; this is not a fractional-coverage or ground-area-weighted county mean. No geometry repair was performed.

Raster: `{raster_path.name}`, {raster_meta['crs']}, {raster_meta['width_pixels']} × {raster_meta['height_pixels']}, pixel resolution {raster_meta['pixel_size_degrees_or_crs_units']}, NoData {raster_meta['nodata']}, scale {raster_meta['scale']}, offset {raster_meta['offset']}. Units metadata: {raster_meta['units_metadata']!r}.

## Independent geographic validity assessment

The check was performed separately from the elevation values, using the selected vector's FIPS identity and its source longitude/latitude geometry. The feature is a valid {geom_src.geom_type}; its source bounds are `{[round(minx,6),round(miny,6),round(maxx,6),round(maxy,6)]}` and an interior point is `{[round(rp.x,6),round(rp.y,6)]}`. Those coordinates fall within a broad, pre-specified King County / western Washington plausibility envelope, are in Washington State (state FIPS 53), and the geometry overlaps the raster after CRS transformation. The local evidence therefore supports that the calculation is geographically located in King County, Washington, rather than the same-named Texas county. **Geographic plausibility check: {'PASS' if geo_checks['independent_geographic_check_passed'] else 'FAIL'}.**

This is an independent plausibility assessment, not a comparison to an external authoritative county boundary, geodetic benchmark, or surveyed elevation source (none is among the supplied inputs). It cannot establish source-dataset accuracy.

## Interpretation and caveats

The raster uses a geographic grid, whose ground cell area varies with latitude. Equal weighting of cells is a practical raster-cell summary but is not precisely the county's area-weighted mean elevation. Boundary cells are selected by center only, so thin boundary overlaps may be omitted. The summary reports values in raster units because its metadata does not identify a vertical unit or datum. See `king_elevation_summary.json` for machine-readable provenance and checks.
'''
    (out_dir / 'elevation_audit.md').write_text(audit, encoding='utf-8')

if __name__ == '__main__':
    main()
'''
open(os.path.join(w,'king_elevation.py'),'w').write(script)
print(os.path.join(w,'king_elevation.py'))