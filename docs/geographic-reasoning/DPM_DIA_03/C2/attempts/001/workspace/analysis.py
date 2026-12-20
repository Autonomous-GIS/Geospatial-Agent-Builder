#!/usr/bin/env python3
"""Metadata and Centre County joint-grid assessment for the supplied rasters.
Reads only AGENT_DATA_DIR inputs; writes results.csv in AGENT_WORKSPACE.
Uses a county-center inclusion rule and a cropped window of the native land-cover grid.
"""
import csv, json, math, os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds, Window
from rasterio.warp import reproject, Resampling
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as geom_transform

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
ELEV = DATA / 'elevation_pa.tif'
LC = DATA / 'landcover_pa.tif'
COUNTIES = DATA / 'counties.geojson'
rows=[]
def add(check, result, evidence, implication=''):
    rows.append({'check':check,'result':result,'evidence':evidence,'implication':implication})
def affine_text(t):
    return ','.join(f'{v:.12g}' for v in (t.a,t.b,t.c,t.d,t.e,t.f))
def bounded_window(ds, bounds):
    w=from_bounds(*bounds, transform=ds.transform)
    c0=math.floor(w.col_off); r0=math.floor(w.row_off)
    c1=math.ceil(w.col_off+w.width); r1=math.ceil(w.row_off+w.height)
    c0=max(0,c0); r0=max(0,r0); c1=min(ds.width,c1); r1=min(ds.height,r1)
    return Window(c0,r0,max(0,c1-c0),max(0,r1-r0))

def read_info(name, path):
    with rasterio.open(path) as ds:
        info={'crs':ds.crs,'width':ds.width,'height':ds.height,'transform':ds.transform,
              'bounds':ds.bounds,'count':ds.count,'dtypes':ds.dtypes,'nodata':ds.nodatavals,
              'scales':ds.scales,'offsets':ds.offsets,'units':ds.units,
              'descriptions':ds.descriptions,'mask_flags':ds.mask_flag_enums,
              'tags':ds.tags(),'colorinterp':ds.colorinterp,'gcp_count':len(ds.gcps[0]),'rpcs_present':ds.rpcs is not None}
        add(name+'_metadata','OBSERVED',
            f"CRS={info['crs']}; size={info['width']}x{info['height']}; bands={info['count']}; "
            f"dtype={info['dtypes']}; transform(a,b,c,d,e,f)={affine_text(info['transform'])}; "
            f"bounds={tuple(round(x,6) for x in info['bounds'])}; nodata={info['nodata']}; "
            f"scales={info['scales']}; offsets={info['offsets']}; units={info['units']}; "
            f"descriptions={info['descriptions']}; mask_flags={info['mask_flags']}; colorinterp={info['colorinterp']}; "
            f"GCP_count={info['gcp_count']}; RPC_present={info['rpcs_present']}; tags={info['tags']}")
        return info

e=read_info('elevation',ELEV); l=read_info('landcover',LC)
add('direct_pixelwise_grid','FAIL',
    f"CRS equal={e['crs']==l['crs']}; dimensions equal={(e['width'],e['height'])==(l['width'],l['height'])}; "
    f"affine equal={tuple(e['transform'])==tuple(l['transform'])}",
    'Do not combine by array index; CRS, dimensions and full affine grids must agree for direct pixelwise operations.')
add('semantics_units_provenance','UNRESOLVED',
    f"Elevation band description/units={e['descriptions']}/{e['units']}; land-cover description/units={l['descriptions']}/{l['units']}; "
    'No source/date/class legend/calibration/vertical reference supplied in raster tags.',
    'Confirm source, acquisition/reference date, elevation units and land-cover class legend before interpreting results.')
# Examine Centre County, source GeoJSON explicitly declares CRS84.
fc=json.loads(COUNTIES.read_text())
feature=next(f for f in fc['features'] if f.get('properties',{}).get('GEOID')=='42027')
county=shape(feature['geometry'])
if fc.get('crs',{}).get('properties',{}).get('name') not in ('urn:ogc:def:crs:OGC:1.3:CRS84','OGC:CRS84'):
    raise ValueError('County GeoJSON CRS is not the expected declared CRS84')
with rasterio.open(LC) as lc, rasterio.open(ELEV) as dem:
    county_lc=geom_transform(Transformer.from_crs('OGC:CRS84',lc.crs,always_xy=True).transform,county)
    county_dem=geom_transform(Transformer.from_crs('OGC:CRS84',dem.crs,always_xy=True).transform,county)
    lw=bounded_window(lc,county_lc.bounds)
    if lw.width==0 or lw.height==0: raise RuntimeError('Centre County does not intersect land-cover raster')
    lct=lc.window_transform(lw)
    lcarr=lc.read(1,window=lw)
    lcmask=lc.read_masks(1,window=lw)>0
    in_county=geometry_mask([mapping(county_lc)],out_shape=lcarr.shape,transform=lct,invert=True,all_touched=False)
    county_n=int(in_county.sum()); lc_valid=in_county & lcmask
    lc_valid_n=int(lc_valid.sum())
    cats,counts=np.unique(lcarr[lc_valid],return_counts=True)
    add('centre_county_landcover_coverage','PASS' if lc_valid_n==county_n else 'PARTIAL',
        f'Centre County center-included cells={county_n}; valid land-cover cells={lc_valid_n}; '
        f'valid fraction={lc_valid_n/county_n:.8f}; valid codes/counts={dict(zip(cats.astype(int).tolist(),counts.astype(int).tolist()))}')
    # Warp elevation into a cropped window of the native land-cover grid.
    dwin=bounded_window(dem,county_dem.bounds)
    demin=dem.read(1,window=dwin)
    dest=np.full((int(lw.height),int(lw.width)),np.nan,dtype=np.float32)
    reproject(source=demin,destination=dest,src_transform=dem.window_transform(dwin),src_crs=dem.crs,
              src_nodata=dem.nodata,dst_transform=lct,dst_crs=lc.crs,dst_nodata=np.nan,
              resampling=Resampling.bilinear,init_dest_nodata=True)
    elev_valid=np.isfinite(dest)&in_county
    joint=lc_valid&elev_valid
    jn=int(joint.sum())
    add('elevation_warp_coverage_in_county','PASS' if int(elev_valid.sum())==county_n else 'PARTIAL',
        f'Bilinear-warped elevation finite county cells={int(elev_valid.sum())}/{county_n}; '
        f'common valid land-cover/elevation cells={jn}/{county_n} ({jn/county_n:.8f})',
        'Coverage is tested on the target grid after warp; not evidence of measurement comparability.')
    if jn:
        vv=dest[joint]
        q=np.percentile(vv,[0,1,50,99,100])
        add('warped_elevation_value_screen','OBSERVED',
            'Joint-valid warped elevation min,p01,median,p99,max='+','.join(f'{x:.3f}' for x in q),
            'Units are undocumented; range alone cannot prove units, datum or physical meaning.')
    # Facts supporting a target-grid recommendation.
    add('recommended_target_grid','RECOMMENDATION',
        f"Use land-cover native grid: {lc.crs}, {lc.res[0]} x {abs(lc.res[1])} map units, "
        f"affine={affine_text(lc.transform)}; crop by Centre County geometry in CRS84 transformed to target CRS. "
        'Keep land-cover values categorical; warp elevation with bilinear interpolation and explicit nodata.',
        'Suitable for class-by-elevation summaries after source meaning/date/units and class legend are verified; nearest neighbor is an alternative if preserving exact source elevation samples is preferred.')
    add('resampling_choice','CONDITIONAL',
        'Land cover: no resampling (already on target grid); elevation: bilinear for continuous elevation onto 30 m target grid; nodata=-9999 source and NaN destination.',
        'Do not bilinearly resample categorical classes. If treating elevation cells as samples where label preservation is more important than interpolation, choose nearest and document it.')

with (OUT/'results.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=['check','result','evidence','implication'])
    writer.writeheader(); writer.writerows(rows)
print(f'Wrote {OUT / "results.csv"}; {len(rows)} checks')
