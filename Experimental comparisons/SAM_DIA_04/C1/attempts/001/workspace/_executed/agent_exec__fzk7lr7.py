import os
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare tract and direct-footprint developed-land percentages.

Inputs are the Arizona tract GeoPackage and land-cover raster. Tracts are
selected by Census STATEFP=04, COUNTYFP=005. Raster pixels are interpreted
using the conventional NLCD class codes: developed = 21, 22, 23, 24;
0/nodata is excluded. Tract summaries use pixel-center inclusion. The direct
county footprint uses exact polygon/pixel intersection areas for boundary
pixels (EPSG:5070 is an equal-area CRS), and full pixel areas for interior
pixels. Processing is tiled to limit memory use.
"""
import argparse
import csv
import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds
import shapely

DEVELOPED = {21, 22, 23, 24}
NODATA_FALLBACK = 0
TILE = 512


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--tracts', default=os.path.join(os.environ['AGENT_DATA_DIR'], 'tracts_az.gpkg'))
    parser.add_argument('--raster', default=os.path.join(os.environ['AGENT_DATA_DIR'], 'landcover_az.tif'))
    parser.add_argument('--out', default=os.path.join(os.environ['AGENT_WORKSPACE'], 'results.csv'))
    args = parser.parse_args()

    tracts = gpd.read_file(args.tracts)
    tracts = tracts[(tracts['STATEFP'] == '04') & (tracts['COUNTYFP'] == '005')].copy()
    if tracts.empty:
        raise ValueError('No Coconino County tracts found (STATEFP=04, COUNTYFP=005).')
    if tracts.geometry.is_empty.any() or not tracts.geometry.is_valid.all():
        raise ValueError('Input tract geometries must be nonempty and valid.')

    with rasterio.open(args.raster) as src:
        if src.count != 1:
            raise ValueError('Expected a single-band land-cover raster.')
        if src.crs is None:
            raise ValueError('Raster CRS is missing.')
        tracts = tracts.to_crs(src.crs)
        footprint = shapely.union_all(tracts.geometry.array)
        boundary = footprint.boundary
        pix_area = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d)
        if not np.isclose(src.transform.b, 0) or not np.isclose(src.transform.d, 0):
            raise ValueError('This implementation expects a north-up raster grid.')

        # Crop iteration to the county footprint bounds and keep windows on the source grid.
        win = from_bounds(*footprint.bounds, transform=src.transform).round_offsets().round_lengths()
        win = win.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
        row0, col0 = int(win.row_off), int(win.col_off)
        row1, col1 = row0 + int(win.height), col0 + int(win.width)
        if row1 <= row0 or col1 <= col0:
            raise ValueError('County footprint does not overlap raster.')

        ntract = len(tracts)
        cell_valid = np.zeros(ntract, dtype=np.int64)
        cell_dev = np.zeros(ntract, dtype=np.int64)
        direct_valid_area = 0.0
        direct_dev_area = 0.0
        geoms = list(tracts.geometry.array)
        tract_bounds = [g.bounds for g in geoms]

        for r0 in range(row0, row1, TILE):
            h = min(TILE, row1-r0)
            for c0 in range(col0, col1, TILE):
                w = min(TILE, col1-c0)
                window = rasterio.windows.Window(c0, r0, w, h)
                transform = src.window_transform(window)
                vals = src.read(1, window=window, masked=True)
                data = np.asarray(vals.data)
                valid = ~np.ma.getmaskarray(vals) & np.isfinite(data)
                if src.nodata is None:
                    valid &= data != NODATA_FALLBACK
                developed = valid & np.isin(data, list(DEVELOPED))

                left, bottom, right, top = rasterio.windows.bounds(window, src.transform)
                shapes = [(geoms[i], i+1) for i, b in enumerate(tract_bounds)
                          if b[0] < right and b[2] > left and b[1] < top and b[3] > bottom]
                if shapes:
                    labels = rasterize(shapes, out_shape=(h, w), transform=transform,
                                       fill=0, dtype='uint16', all_touched=False)
                    use = valid & (labels > 0)
                    cell_valid += np.bincount(labels[use], minlength=ntract+1)[1:]
                    use_dev = developed & (labels > 0)
                    cell_dev += np.bincount(labels[use_dev], minlength=ntract+1)[1:]

                inside = rasterize([(footprint, 1)], out_shape=(h, w), transform=transform,
                                   fill=0, dtype='uint8', all_touched=False).astype(bool)
                edge = rasterize([(boundary, 1)], out_shape=(h, w), transform=transform,
                                 fill=0, dtype='uint8', all_touched=True).astype(bool)
                interior = inside & ~edge & valid
                direct_valid_area += int(interior.sum()) * pix_area
                direct_dev_area += int((interior & developed).sum()) * pix_area

                # Replace center-based boundary treatment with exact polygon/cell overlap.
                rr, cc = np.nonzero(edge & valid)
                if len(rr):
                    x0 = transform.c + cc * transform.a
                    x1 = x0 + transform.a
                    y0 = transform.f + rr * transform.e
                    y1 = y0 + transform.e
                    cells = shapely.box(np.minimum(x0,x1), np.minimum(y0,y1),
                                        np.maximum(x0,x1), np.maximum(y0,y1))
                    areas = shapely.area(shapely.intersection(footprint, cells))
                    direct_valid_area += float(areas.sum())
                    direct_dev_area += float(areas[developed[rr,cc]].sum())

    usable = cell_valid > 0
    if not usable.any():
        raise ValueError('No valid raster cells found in Coconino tracts.')
    tract_pct = 100.0 * cell_dev[usable] / cell_valid[usable]
    unweighted = float(tract_pct.mean())
    weighted = 100.0 * float(cell_dev.sum()) / float(cell_valid.sum())
    direct = 100.0 * direct_dev_area / direct_valid_area

    rows = [
        {'metric':'unweighted_tract_average', 'percentage':unweighted,
         'numerator':unweighted, 'denominator':int(usable.sum()),
         'denominator_unit':'tracts',
         'method':'Mean of per-tract developed percentages; each tract weighted equally; pixel-center tract inclusion.'},
        {'metric':'valid_cell_weighted_tract_average', 'percentage':weighted,
         'numerator':int(cell_dev.sum()), 'denominator':int(cell_valid.sum()),
         'denominator_unit':'valid raster cells',
         'method':'Sum developed center-included cells across tracts divided by all valid center-included cells.'},
        {'metric':'direct_footprint_percentage', 'percentage':direct,
         'numerator':direct_dev_area, 'denominator':direct_valid_area,
         'denominator_unit':'m2 of valid raster-cell area',
         'method':'Developed valid-cell area intersecting union of tracts / all valid-cell area intersecting footprint; exact fractional boundary-cell overlaps.'},
    ]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f'Wrote {out}')
    print(f'tracts={ntract}; valid_tracts={int(usable.sum())}; valid_cells={int(cell_valid.sum())}; '
          f'developed_cells={int(cell_dev.sum())}; direct_valid_area_m2={direct_valid_area:.3f}; '
          f'direct_developed_area_m2={direct_dev_area:.3f}')
    for row in rows:
        print(row['metric'], f"{row['percentage']:.8f}%")

if __name__ == '__main__':
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('script created',len(script))