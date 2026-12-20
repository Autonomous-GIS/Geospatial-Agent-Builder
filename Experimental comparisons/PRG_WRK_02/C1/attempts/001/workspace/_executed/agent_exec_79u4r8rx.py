from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
code=r'''#!/usr/bin/env python3
"""Compare Horn terrain slope in NLCD-developed versus other cover.

Inputs are not modified. Uses the land-cover raster's 30 m EPSG:5070 grid,
center-based county masking, bilinear DEM reprojection, and a 3x3 Horn slope.
"""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.mask import mask as raster_mask
from rasterio.transform import Affine
from rasterio.warp import reproject, Resampling, transform_geom

DEVELOPED_CLASSES = frozenset((21, 22, 23, 24))


def horn_slope_degrees(elevation: np.ndarray, valid: np.ndarray,
                       cell_x: float, cell_y: float) -> tuple[np.ndarray, np.ndarray]:
    """Horn 3x3 slope in degrees; output borders and invalid neighborhoods masked.

    cell_x/cell_y are positive horizontal cell dimensions in same units as z.
    The returned array is float32 with NaN where result_valid is false.
    """
    z = np.asarray(elevation, dtype=np.float32)
    valid = np.asarray(valid, dtype=bool) & np.isfinite(z)
    if z.ndim != 2 or valid.shape != z.shape:
        raise ValueError('elevation and valid must be equally shaped 2-D arrays')
    if cell_x <= 0 or cell_y <= 0:
        raise ValueError('cell dimensions must be positive')
    out = np.full(z.shape, np.nan, dtype=np.float32)
    ok = np.zeros(z.shape, dtype=bool)
    if min(z.shape) < 3:
        return out, ok
    # Horn derivatives; row index increases southward, but only magnitude matters.
    a,b,c = z[:-2,:-2], z[:-2,1:-1], z[:-2,2:]
    d,_,f = z[1:-1,:-2], z[1:-1,2:]
    g,h,i = z[2:,:-2], z[2:,1:-1], z[2:,2:]
    dx = ((c + 2*f + i) - (a + 2*d + g)) / (8.0 * cell_x)
    dy = ((g + 2*h + i) - (a + 2*b + c)) / (8.0 * cell_y)
    neighborhood = np.ones((z.shape[0]-2, z.shape[1]-2), dtype=bool)
    for sl in (valid[:-2,:-2], valid[:-2,1:-1], valid[:-2,2:],
               valid[1:-1,:-2], valid[1:-1,1:-1], valid[1:-1,2:],
               valid[2:,:-2], valid[2:,1:-1], valid[2:,2:]):
        neighborhood &= sl
    interior = np.degrees(np.arctan(np.hypot(dx, dy))).astype(np.float32)
    out[1:-1,1:-1] = np.where(neighborhood, interior, np.nan)
    ok[1:-1,1:-1] = neighborhood
    return out, ok


def summarize(slope: np.ndarray, landcover: np.ndarray, valid: np.ndarray) -> list[dict]:
    """Return two rows; other means every valid non-developed positive class."""
    base = valid & np.isfinite(slope) & (landcover > 0)
    dev = np.isin(landcover, tuple(DEVELOPED_CLASSES))
    rows=[]
    for label, selected in [('developed', dev), ('other_land_cover', ~dev)]:
        v = slope[base & selected].astype(np.float64)
        rows.append({
            'cover_group': label,
            'pixel_count': int(v.size),
            'area_ha': float(v.size * 900.0 / 10000.0),
            'mean_slope_deg': float(np.mean(v)) if v.size else None,
            'median_slope_deg': float(np.median(v)) if v.size else None,
            'std_slope_deg': float(np.std(v, ddof=0)) if v.size else None,
            'p90_slope_deg': float(np.percentile(v, 90)) if v.size else None,
        })
    return rows


def run_pipeline(elevation_path: Path, landcover_path: Path, counties_path: Path,
                 csv_path: Path, metadata_path: Path) -> list[dict]:
    with open(counties_path, encoding='utf-8') as f:
        county_doc = json.load(f)
    matches = [feat for feat in county_doc['features']
               if feat.get('properties', {}).get('GEOID') == '48453'
               or feat.get('properties', {}).get('NAME', '').casefold() == 'travis'
                  and feat.get('properties', {}).get('STATEFP') == '48']
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one Travis County, Texas feature; found {len(matches)}')
    feature = matches[0]
    county_crs = county_doc.get('crs', {}).get('properties', {}).get('name', 'EPSG:4326')

    # County is rasterized on land-cover grid using center-of-pixel inclusion.
    with rasterio.open(landcover_path) as lc:
        if lc.crs is None:
            raise ValueError('Land-cover raster has no CRS')
        geom_lc = transform_geom(county_crs, lc.crs, feature['geometry'], precision=8)
        lc_crop, crop_transform = raster_mask(
            lc, [geom_lc], crop=True, all_touched=False, filled=True,
            nodata=lc.nodata if lc.nodata is not None else 0, indexes=1)
        lc_crop = np.asarray(lc_crop)
        lc_valid = (lc_crop != (lc.nodata if lc.nodata is not None else 0))
        if lc.nodata is None:
            lc_valid = lc_crop != 0
        h, w = lc_crop.shape
        # Add a one-cell halo so slopes at county/crop edge can use neighboring DEM.
        dem_transform = crop_transform * Affine.translation(-1, -1)
        dem = np.full((h+2,w+2), np.nan, dtype=np.float32)
        with rasterio.open(elevation_path) as elev:
            if elev.crs is None:
                raise ValueError('Elevation raster has no CRS')
            reproject(
                source=rasterio.band(elev, 1), destination=dem,
                src_transform=elev.transform, src_crs=elev.crs,
                src_nodata=elev.nodata,
                dst_transform=dem_transform, dst_crs=lc.crs,
                dst_nodata=np.nan, resampling=Resampling.bilinear,
                init_dest_nodata=True, num_threads=2)
            # Physical-unit check is documented rather than guessed from absent tags.
            elev_nodata = elev.nodata
            elev_unit_tag = elev.tags(1).get('UNITTYPE') or elev.tags().get('UNITTYPE')
            elev_bounds = tuple(float(x) for x in elev.bounds)
            elev_crs = elev.crs.to_string()
            elev_dtype = elev.dtypes[0]
            elev_scale, elev_offset = float(elev.scales[0]), float(elev.offsets[0])
        # Crop away halo after estimating derivatives.
        dem_valid = np.isfinite(dem)
        slope_halo, slope_valid_halo = horn_slope_degrees(dem, dem_valid, 30.0, 30.0)
        slope = slope_halo[1:-1,1:-1]
        slope_valid = slope_valid_halo[1:-1,1:-1]
        joint = lc_valid & slope_valid
        rows = summarize(slope, lc_crop, joint)

        # Keep class counts and grid definition for reproducibility.
        vals, counts = np.unique(lc_crop[lc_valid], return_counts=True)
        class_counts = {str(int(k)): int(v) for k,v in zip(vals,counts)}
        transform = crop_transform
        grid = {
            'county': 'Travis County, Texas', 'county_geoid': '48453',
            'target_crs': lc.crs.to_string(), 'grid_source': 'land-cover raster',
            'pixel_interpretation': 'area cells; county inclusion by pixel center',
            'width': int(w), 'height': int(h),
            'transform': [float(transform.a), float(transform.b), float(transform.c),
                          float(transform.d), float(transform.e), float(transform.f)],
            'bounds': [float(transform.c), float(transform.f + h*transform.e),
                       float(transform.c + w*transform.a), float(transform.f)],
            'resolution_map_units': [float(lc.res[0]), float(abs(lc.res[1]))],
            'valid_landcover_pixels': int(lc_valid.sum()),
            'pixels_with_slope_and_cover': int(joint.sum()),
            'landcover_class_pixel_counts': class_counts,
            'developed_class_codes': sorted(DEVELOPED_CLASSES),
            'group_definition': 'developed = NLCD classes 21-24; other = all valid classes except 21-24',
            'slope_method': 'Horn 3x3, degrees, using 30 m horizontal spacing; full 3x3 elevation neighborhood required',
            'dem_resampling': 'bilinear to land-cover grid, with one-pixel halo',
            'elevation_source_crs': elev_crs,
            'elevation_source_bounds': elev_bounds,
            'elevation_nodata': elev_nodata,
            'elevation_dtype': elev_dtype,
            'elevation_scale_offset': [elev_scale, elev_offset],
            'elevation_unit_metadata': elev_unit_tag,
            'elevation_vertical_units_assumption': 'assumed metres; source has no explicit vertical-units metadata; confirm before interpreting absolute slope values',
            'landcover_source': str(landcover_path.name),
            'elevation_source': str(elevation_path.name),
            'county_source': str(counties_path.name),
            'nodata_handling': 'land-cover 0 treated as NoData; DEM NoData propagated; cells lacking a complete 3x3 DEM neighborhood excluded',
        }
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader(); writer.writerows(rows)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(grid, f, indent=2, allow_nan=False); f.write('\n')
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', type=Path, default=Path(os.environ.get('AGENT_DATA_DIR', 'Data')))
    parser.add_argument('--output-dir', type=Path, default=Path(os.environ.get('AGENT_WORKSPACE', '.')))
    parser.add_argument('--elevation', default='elevation_tx.tif')
    parser.add_argument('--landcover', default='landcover_tx.tif')
    parser.add_argument('--counties', default='counties.geojson')
    args=parser.parse_args()
    rows=run_pipeline(args.data_dir/args.elevation, args.data_dir/args.landcover,
                      args.data_dir/args.counties, args.output_dir/'travis_terrain_cover.csv',
                      args.output_dir/'grid_metadata.json')
    for row in rows: print(row)

if __name__ == '__main__':
    import os
    main()
'''
# os is referenced in defaults at module-level; ensure imported
code=code.replace('import argparse, csv, json\n','import argparse, csv, json, os\n')
(ws/'terrain_cover_pipeline.py').write_text(code)
tests=r'''"""Small deterministic tests for terrain_cover_pipeline."""
import unittest
import numpy as np
from terrain_cover_pipeline import horn_slope_degrees, summarize

class TerrainCoverTests(unittest.TestCase):
    def test_horn_plane_known_slope(self):
        # z rises 0.1 m per eastward metre and 0.2 per northward metre.
        rows, cols = np.mgrid[0:7, 0:8]
        z = 0.2 * (6 - rows) + 0.1 * cols
        slope, valid = horn_slope_degrees(z, np.ones(z.shape, bool), 1, 1)
        expected = np.degrees(np.arctan(np.hypot(0.1, 0.2)))
        self.assertTrue(valid[3, 3])
        self.assertAlmostEqual(float(slope[3, 3]), expected, places=5)
        self.assertFalse(valid[0, 0])

    def test_nodata_neighborhood_is_excluded(self):
        z = np.ones((5, 5), dtype=np.float32)
        valid = np.ones((5, 5), dtype=bool); valid[2, 2] = False
        _, slope_valid = horn_slope_degrees(z, valid, 30, 30)
        self.assertFalse(slope_valid[1:4, 1:4].all())
        self.assertTrue(slope_valid[1, 1] is np.False_ or not bool(slope_valid[1, 1]))
        self.assertTrue(slope_valid[0, 0] == False)

    def test_developed_and_other_class_groups(self):
        slope = np.array([[1., 2.], [3., 4.]])
        lc = np.array([[21, 41], [24, 0]])
        rows = summarize(slope, lc, np.ones((2,2), bool))
        self.assertEqual(rows[0]['pixel_count'], 2)
        self.assertEqual(rows[0]['mean_slope_deg'], 2.0)
        self.assertEqual(rows[1]['pixel_count'], 1)
        self.assertEqual(rows[1]['mean_slope_deg'], 2.0)

if __name__ == '__main__': unittest.main()
'''
(ws/'test_terrain_cover_pipeline.py').write_text(tests)
print('created',len(code),'bytes',len(tests))