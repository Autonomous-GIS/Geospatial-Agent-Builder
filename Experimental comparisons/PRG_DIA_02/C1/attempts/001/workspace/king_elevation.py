#!/usr/bin/env python3
"""Reliable cell-based elevation summary for King County, Washington."""
from __future__ import annotations
import argparse, json, math, os
from pathlib import Path
import numpy as np
import shapely
import rasterio
from rasterio.errors import WindowError
from rasterio.features import geometry_mask, geometry_window
from pyproj import CRS, Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as transform_geometry

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-dir',default=os.environ.get('AGENT_DATA_DIR','input'))
    ap.add_argument('--out-dir',default=os.environ.get('AGENT_WORKSPACE','.'))
    ap.add_argument('--band',type=int,default=1)
    a=ap.parse_args(); data=Path(a.data_dir); out=Path(a.out_dir); out.mkdir(parents=True,exist_ok=True)
    cp=data/'counties.geojson'; rp=data/'elevation_wa.tif'
    if not cp.is_file() or not rp.is_file(): raise FileNotFoundError(f'Expected {cp} and {rp}')
    fc=json.loads(cp.read_text(encoding='utf-8'))
    matches=[f for f in fc.get('features',[]) if str(f.get('properties',{}).get('GEOID'))=='53033' and str(f.get('properties',{}).get('STATEFP'))=='53' and f.get('properties',{}).get('NAME')=='King']
    if len(matches)!=1: raise ValueError(f'Expected one King County WA (GEOID 53033); found {len(matches)}')
    f=matches[0]; props=f['properties']; geom_src=shape(f['geometry'])
    if geom_src.is_empty or not geom_src.is_valid: raise ValueError('County geometry empty or invalid; no silent repair')
    crsobj=fc.get('crs')
    src_crs=CRS.from_user_input(crsobj['properties']['name']) if crsobj and crsobj.get('properties',{}).get('name') else CRS.from_epsg(4326)
    with rasterio.open(rp) as src:
        if src.crs is None: raise ValueError('Raster has no CRS')
        if not 1<=a.band<=src.count: raise ValueError(f'Band must be 1..{src.count}')
        tx=Transformer.from_crs(src_crs,src.crs,always_xy=True)
        geom=transform_geometry(tx.transform,geom_src)
        if geom.is_empty or not geom.is_valid: raise ValueError('Transformed geometry invalid or empty')
        try: win=geometry_window(src,[mapping(geom)])
        except WindowError as e: raise ValueError('County does not overlap raster') from e
        arr=src.read(a.band,window=win,masked=True)
        inside=geometry_mask([mapping(geom)],out_shape=arr.shape,transform=src.window_transform(win),all_touched=False,invert=True)
        raw=np.asarray(arr.data,dtype=np.float64)
        valid=inside & ~np.ma.getmaskarray(arr) & np.isfinite(raw)
        vals=raw[valid]*src.scales[a.band-1]+src.offsets[a.band-1]
        vals=vals[np.isfinite(vals)]
        if not vals.size: raise ValueError('No valid pixel centers in county')
        n=int(vals.size)
        st={'valid_cell_count':n,'minimum':float(vals.min()),'maximum':float(vals.max()),'mean':float(vals.mean()),'median':float(np.median(vals)),'sum':float(vals.sum(dtype=np.float64)),'population_standard_deviation':float(vals.std(ddof=0))}
        meta={'file':rp.name,'band':a.band,'crs':src.crs.to_string(),'width_pixels':src.width,'height_pixels':src.height,'pixel_resolution':list(map(float,src.res)),'nodata':None if src.nodata is None else float(src.nodata),'scale':float(src.scales[a.band-1]),'offset':float(src.offsets[a.band-1]),'units_metadata':src.units[a.band-1],'bounds':[float(src.bounds.left),float(src.bounds.bottom),float(src.bounds.right),float(src.bounds.top)]}
        # Geographic check independent of elevation values / zonal results.
        minx,miny,maxx,maxy=geom_src.bounds; point=geom_src.representative_point()
        envelope=bool(-123.2<minx<-121 and -123.2<maxx<-121 and 46.8<miny<47.9 and 46.8<maxy<47.9)
        point_ok=bool(-124.5<point.x<-120 and 45.5<point.y<49)
        audit={'selected_by_fips_and_name':True,'geoid':str(props['GEOID']),'state_fips':str(props['STATEFP']),'source_geometry_type':geom_src.geom_type,'source_geometry_valid':bool(geom_src.is_valid),'source_lon_lat_bounds':[float(minx),float(miny),float(maxx),float(maxy)],'source_interior_point_lon_lat':[float(point.x),float(point.y)],'in_broad_king_county_washington_envelope':envelope,'interior_point_in_broad_western_washington_envelope':point_ok,'county_overlaps_raster_after_crs_transform':True,'independent_geographic_check_passed':bool(envelope and point_ok and props['GEOID']=='53033' and props['STATEFP']=='53')}
        summary={'place':'King County, Washington','county_geoid':'53033','estimate':st,'method':{'statistic_interpretation':'Descriptive statistics of selected raster cell elevations.','pixel_inclusion':'Pixel center inside polygon (all_touched=False).','weighting':'Equal weight per selected cell; no fractional coverage or ground-area weighting.','nodata_policy':'Exclude raster mask/NoData and non-finite values; valid zero is retained.','scale_offset_applied':True,'standard_deviation':'Population (ddof=0).','geometry_policy':'Unmodified input geometry; fail on invalid/empty geometry.','coordinate_handling':f'Vector transformed from {src_crs.to_string()} to raster CRS; raster not resampled.'},'inputs':{'county_file':cp.name,'county_feature_name':props['NAME'],'raster':meta},'software_versions':{'python':__import__('platform').python_version(),'numpy':np.__version__,'rasterio':rasterio.__version__,'shapely':shapely.__version__},'geographic_validity_audit':audit,'limitations':['Vertical units are not declared in raster metadata; report raster units without inferring feet or metres.','Raster uses a geographic grid, so equal cell weighting is not ground-area weighting.','Geographic audit uses local IDs and broad coordinate plausibility, not an external authoritative boundary or elevation benchmark.']}
    if not(st['minimum']<=st['mean']<=st['maximum'] and st['population_standard_deviation']>=0): raise AssertionError('Statistic invariant failed')
    if not math.isclose(st['sum'],st['mean']*n,rel_tol=1e-12,abs_tol=1e-8): raise AssertionError('Sum/mean/count consistency failed')
    (out/'king_elevation_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    audit_md=f"""# Elevation estimate and geographic validity audit

## Result

For **King County, Washington (GEOID 53033)**, the mean elevation of valid raster cells selected by cell-center inclusion is **{st['mean']:.3f} raster units**. Median: {st['median']:.3f}; range: {st['minimum']:.3f}–{st['maximum']:.3f}. Valid selected cells: {n:,}. The raster metadata does not identify vertical units, so feet/metres are not inferred.

## Method

`king_elevation.py` selects the feature using `GEOID=53033`, `STATEFP=53`, and `NAME=King`, avoiding the same-named Texas county. It transforms the vector to the raster CRS, then calculates band {a.band} statistics for pixel centers within the geometry. The raster is not resampled. Masked/NoData and non-finite values are excluded, valid zeroes retained, and scale/offset applied. Standard deviation is population SD (`ddof=0`). Each selected cell has equal weight; this is not fractional-coverage or area-weighted extraction. No geometry repair is performed.

Raster `{rp.name}`: {meta['crs']}, {meta['width_pixels']} × {meta['height_pixels']}, pixel resolution {meta['pixel_resolution']}, NoData {meta['nodata']}, scale {meta['scale']}, offset {meta['offset']}; units metadata `{meta['units_metadata']!r}`.

## Independent geographic validity

Independently of the elevation values, the input feature's FIPS identity and source longitude/latitude geometry were checked. The selected geometry is a valid {geom_src.geom_type}; bounds are `{[round(minx,6),round(miny,6),round(maxx,6),round(maxy,6)]}` and an interior point is `{[round(point.x,6),round(point.y,6)]}`. These fall within broad King County / western Washington plausibility envelopes, have Washington state FIPS 53, and the geometry overlaps the raster after CRS transformation. **Geographic plausibility check: {'PASS' if audit['independent_geographic_check_passed'] else 'FAIL'}.** This supports correct geographic placement relative to supplied data, but is not a comparison to an external authoritative boundary or surveyed elevation benchmark, neither of which was supplied.

## Limitations

The geographic grid's ground-cell area varies by latitude, so the ordinary cell mean is not precisely an area-weighted county mean. Center inclusion may omit boundary cells whose centers lie outside the county. Vertical units/datum are unspecified in the supplied metadata. The JSON file records machine-readable results, provenance, and checks.
"""
    (out/'elevation_audit.md').write_text(audit_md,encoding='utf-8')
if __name__=='__main__': main()
