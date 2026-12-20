import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Developed-land share by census tract from categorical raster data.

Default developed class codes are 21-24 (NLCD-style developed classes); this is
an explicit caller-supplied classification assumption, not inferred metadata.
Raster value 0 is treated as NoData when the input declares it as such.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds, Window
from shapely.geometry import mapping


def inclusion_masks(geometry, out_shape, transform):
    """Return center and all-touched masks for the same geometry/grid."""
    shapes = [(mapping(geometry), 1)]
    center = rasterize(shapes, out_shape=out_shape, transform=transform,
                       fill=0, all_touched=False, dtype='uint8').astype(bool)
    touched = rasterize(shapes, out_shape=out_shape, transform=transform,
                        fill=0, all_touched=True, dtype='uint8').astype(bool)
    return center, touched


def _window_for_geom(src, geom):
    """Clipped integer window covering geometry bounds, or None if disjoint."""
    try:
        win = from_bounds(*geom.bounds, transform=src.transform)
    except Exception:
        return None
    c0=max(0,int(np.floor(win.col_off))); r0=max(0,int(np.floor(win.row_off)))
    c1=min(src.width,int(np.ceil(win.col_off+win.width)))
    r1=min(src.height,int(np.ceil(win.row_off+win.height)))
    if c1<=c0 or r1<=r0: return None
    return Window(c0,r0,c1-c0,r1-r0)


def estimate_array(values, valid, developed_codes, center_mask, touched_mask):
    """Counts/shares for both inclusion rules plus paired common-support audit.

    `valid` is the single shared data-validity mask. Each conventional share uses
    its own included-valid-cell denominator. The extra common-support shares use
    the union of both geometric masks as a fixed denominator for a paired
    numerator-sensitivity diagnostic; they are not the conventional zonal shares.
    """
    valid=np.asarray(valid,dtype=bool)
    dev=np.isin(values, list(developed_codes))
    cm=center_mask & valid; tm=touched_mask & valid
    union=cm|tm
    dcm=int((cm&dev).sum()); dtm=int((tm&dev).sum())
    ncm=int(cm.sum()); ntm=int(tm.sum()); ncommon=int(union.sum())
    return {
      'center_valid_cells':ncm, 'center_developed_cells':dcm,
      'center_developed_share_pct':100*dcm/ncm if ncm else np.nan,
      'all_touched_valid_cells':ntm, 'all_touched_developed_cells':dtm,
      'all_touched_developed_share_pct':100*dtm/ntm if ntm else np.nan,
      'share_difference_pp':(100*dtm/ntm-100*dcm/ncm) if ncm and ntm else np.nan,
      'common_support_valid_cells':ncommon,
      'center_developed_pct_common_denominator':100*dcm/ncommon if ncommon else np.nan,
      'all_touched_developed_pct_common_denominator':100*dtm/ncommon if ncommon else np.nan,
    }


def run_estimator(raster_path, tracts_path, output_csv, *, county_fips='033',
                  state_fips='53', developed_codes=(21,22,23,24)):
    """Compute tract estimates. Inputs are never modified; returns result frame."""
    tracts=gpd.read_file(tracts_path)
    for col in ('STATEFP','COUNTYFP','GEOID'):
        if col not in tracts: raise ValueError(f'Missing tract field {col}')
    zones=tracts[(tracts.STATEFP.astype(str)==str(state_fips).zfill(2)) &
                 (tracts.COUNTYFP.astype(str)==str(county_fips).zfill(3))].copy()
    if zones.empty: raise ValueError('No selected census tracts')
    records=[]
    with rasterio.open(raster_path) as src:
        if src.count != 1: raise ValueError('Expected a single-band categorical raster')
        if src.crs is None or zones.crs is None: raise ValueError('Both sources need a CRS')
        zones=zones.to_crs(src.crs)
        nd=src.nodata
        for _, row in zones.iterrows():
            geom=row.geometry
            rec={'GEOID':str(row.GEOID),'tract_name':str(row.get('NAMELSAD',row.get('NAME',''))),
                 'ALAND_m2':int(row['ALAND']) if 'ALAND' in row and pd.notna(row['ALAND']) else np.nan}
            win=_window_for_geom(src,geom)
            if win is None:
                vals=np.empty((0,0),dtype=src.dtypes[0]); valid=np.zeros((0,0),bool)
                cm=np.zeros((0,0),bool); tm=cm.copy()
            else:
                vals=src.read(1,window=win)
                valid=np.ones(vals.shape,dtype=bool) if nd is None else vals!=nd
                tr=src.window_transform(win)
                cm,tm=inclusion_masks(geom, vals.shape, tr)
            rec.update(estimate_array(vals,valid,developed_codes,cm,tm))
            rec['raster_cell_area_m2']=abs(src.transform.a*src.transform.e-src.transform.b*src.transform.d)
            records.append(rec)
    out=pd.DataFrame(records)
    out.to_csv(output_csv,index=False)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raster',required=True); p.add_argument('--tracts',required=True)
    p.add_argument('--output',required=True); p.add_argument('--county-fips',default='033')
    p.add_argument('--state-fips',default='53'); p.add_argument('--developed-codes',default='21,22,23,24')
    a=p.parse_args()
    codes=tuple(int(x) for x in a.developed_codes.split(',') if x.strip())
    df=run_estimator(a.raster,a.tracts,a.output,county_fips=a.county_fips,
                     state_fips=a.state_fips,developed_codes=codes)
    print(f'Wrote {len(df)} tracts to {a.output}')
    print('Center/all-touched valid-cell totals:',int(df.center_valid_cells.sum()),int(df.all_touched_valid_cells.sum()))

if __name__=='__main__': main()
'''
(w/'analysis.py').write_text(script)
print(w/'analysis.py')