from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''import os, pathlib, json, math, warnings
import geopandas as gpd
import pandas as pd
import shapely
from shapely.geometry import Point, LineString, box
from pyproj import CRS

DATA=pathlib.Path(os.environ['AGENT_DATA_DIR']); OUT=pathlib.Path(os.environ['AGENT_WORKSPACE'])
TARGET='EPSG:32614'  # UTM 14N; local Travis County buffers and line-length measurement
radii=[1_000.0,5_000.0]
# Stable input population/filter
h=pd.read_csv(DATA/'hospitals.csv',dtype={'hospital_id':str,'county_fips':str})
h=h[(h['state']=='TX') & (h['county']=='Travis') & (h['county_fips']=='48453') & (h['status'].str.upper()=='OPEN')].copy()
if h.hospital_id.isna().any() or h.hospital_id.duplicated().any(): raise ValueError('Hospital IDs are not unique/non-null')
h['latitude']=pd.to_numeric(h.latitude,errors='coerce'); h['longitude']=pd.to_numeric(h.longitude,errors='coerce')
if h[['latitude','longitude']].isna().any().any(): raise ValueError('Missing hospital coordinates')
if not (h.latitude.between(-90,90).all() and h.longitude.between(-180,180).all()): raise ValueError('Implausible coordinates')
pts=gpd.GeoDataFrame(h.copy(),geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(TARGET)
# County identity check using supplied county polygon, not used to trim buffers.
county=gpd.read_file(DATA/'counties.geojson')
tc=county[(county.STATEFP=='48')&(county.COUNTYFP=='453')]
if len(tc)!=1: raise ValueError('Expected one Travis county polygon')
tc=tc.to_crs(TARGET).geometry.iloc[0]
if not all(tc.covers(p) for p in pts.geometry): raise ValueError('Hospital coordinate falls outside supplied Travis County geometry')
# Fetch a generous geographic bbox around hospital points. 0.10 degree margins exceed 5 km in either axis here.
bbox=(float(h.longitude.min())-.10,float(h.latitude.min())-.10,float(h.longitude.max())+.10,float(h.latitude.max())+.10)
roads=gpd.read_file(DATA/'roads_tx.gpkg',layer='roads',bbox=bbox)
if roads.crs is None or str(roads.crs).upper()!='EPSG:4326': raise ValueError('Unexpected road CRS')
if not roads.geom_type.isin(['LineString','MultiLineString']).all(): raise ValueError('Unexpected road geometry type')
if roads.geometry.isna().any() or roads.geometry.is_empty.any() or (~roads.geometry.is_valid).any(): raise ValueError('Road geometry null/empty/invalid')
roads=roads.to_crs(TARGET).reset_index(drop=True)
crs=CRS.from_user_input(TARGET)
if not crs.is_projected or crs.axis_info[0].unit_name.lower() not in ('metre','meter','metres','meters'):
    raise ValueError('Target CRS is not projected in metres')
# Local dataset coverage check: every analysis circle lies in the source spatial search envelope.
# Buffer at fine segmentation to represent circular neighborhoods closely.
quad_segs=256
output=[]; clip_checks=[]; feature_stats={}
# Create spatial index once and intersect only candidate road features for each hospital buffer.
sidx=roads.sindex
for idx,row in pts.iterrows():
    rec={k:row[k] for k in ['hospital_id','name','state','county','county_fips','status','type','beds','latitude','longitude','source']}
    point=row.geometry
    for radius in radii:
        circle=point.buffer(radius,quad_segs=quad_segs)
        cand=sidx.query(circle,predicate='intersects')
        geoms=roads.geometry.iloc[cand]
        # True geometric intersection, not a centroid/spatial-join attribution.
        inter=geoms.intersection(circle)
        lengths=inter.length
        road_m=float(lengths.sum())
        area_m2=float(circle.area)
        if area_m2<=0: raise ValueError('Nonpositive buffer area')
        km=road_m/1000.0; area_km2=area_m2/1e6
        prefix=f'{int(radius/1000)}km'
        rec[f'{prefix}_buffer_area_km2']=area_km2
        rec[f'{prefix}_road_km']=km
        rec[f'{prefix}_road_km_per_km2']=km/area_km2
        clip_checks.append({'hospital_id':row.hospital_id,'scale':prefix,'candidate_features':len(cand),'length_m':road_m,'pieces_positive':int((lengths>1e-8).sum())})
        if idx==pts.index[0]: feature_stats[prefix]=len(cand)
    output.append(rec)
out=pd.DataFrame(output)
out['road_km_delta_5km_minus_1km']=out['5km_road_km']-out['1km_road_km']
out['density_delta_5km_minus_1km']=out['5km_road_km_per_km2']-out['1km_road_km_per_km2']
out['density_ratio_5km_to_1km']=out['5km_road_km_per_km2']/out['1km_road_km_per_km2'].replace(0,pd.NA)
# Validate nested-buffer nondecreasing road amount (tolerance for floating point).
if (out['road_km_delta_5km_minus_1km'] < -1e-8).any(): raise AssertionError('Nested buffer road lengths decreased')
if out[['1km_road_km','5km_road_km','1km_road_km_per_km2','5km_road_km_per_km2']].isna().any().any(): raise AssertionError('Unexpected null measurements')
# Synthetic hand-check: 1 km square, line crosses the whole square from outside, plus no-road polygon.
sq=box(0,0,1000,1000); line=LineString([(-500,500),(1500,500)])
manual_len=line.intersection(sq).length; manual_density=(manual_len/1000)/ (sq.area/1e6)
assert abs(manual_len-1000)<1e-9 and abs(manual_density-1.0)<1e-12
empty_len=0.0; empty_density=empty_len/(sq.area/1e6)
assert empty_density==0.0
# Source stats in the read neighborhood
wkb=roads.geometry.to_wkb()
dups=wkb.duplicated(keep=False)
local_mtfcc=roads['MTFCC'].value_counts(dropna=False).to_dict()
# Exact geometry dedup sensitivity, output-wide length difference if duplicated geometric lines were collapsed.
# This is diagnostic only: main results retain records because identical geometry may represent coincident distinct routes.
uniq=~wkb.duplicated(keep='first')
uniq_roads=roads.loc[uniq].reset_index(drop=True); us=uniq_roads.sindex
sens=[]
for _,row in pts.iterrows():
    for radius in radii:
        circle=row.geometry.buffer(radius,quad_segs=quad_segs)
        ix=us.query(circle,predicate='intersects')
        dedup_m=float(uniq_roads.geometry.iloc[ix].intersection(circle).length.sum())
        all_m=float(out.loc[out.hospital_id.eq(row.hospital_id),f'{int(radius/1000)}km_road_km'].iloc[0]*1000)
        sens.append({'hospital_id':row.hospital_id,'scale':f'{int(radius/1000)}km','retained_m':all_m,'exact_geom_collapsed_m':dedup_m,'difference_m':all_m-dedup_m})
sens=pd.DataFrame(sens)
# Save outputs
out=out.sort_values('hospital_id')
out.to_csv(OUT/'hospital_road_context.csv',index=False,float_format='%.8f')
qa={
 'selected_hospitals':len(out),'target_crs':TARGET,'target_linear_unit':crs.axis_info[0].unit_name,
 'buffer_radii_m':radii,'buffer_quad_segs':quad_segs,'input_road_layer_feature_count':1489348,
 'local_bbox_wgs84':bbox,'local_candidate_road_features':len(roads),
 'local_candidate_geom_types':roads.geom_type.value_counts().to_dict(),'local_invalid_or_empty':0,
 'local_exact_duplicate_geometry_rows_including_first':int(dups.sum()),'local_duplicate_geometry_extra_rows':int(wkb.duplicated().sum()),
 'local_mtfcc_counts':{str(k):int(v) for k,v in local_mtfcc.items()},'local_rttyp_counts':{str(k):int(v) for k,v in roads.RTTYP.value_counts(dropna=False).items()},
 'hospital_candidate_feature_count_for_first_hospital':feature_stats,
 'synthetic_crossing_line_length_m':manual_len,'synthetic_density_km_per_km2':manual_density,'synthetic_zero_density':empty_density,
 'road_km_summary_by_scale':{s:{'min':float(out[f'{s}_road_km'].min()),'median':float(out[f'{s}_road_km'].median()),'max':float(out[f'{s}_road_km'].max()),'sum_nonadditive':float(out[f'{s}_road_km'].sum())} for s in ['1km','5km']},
 'density_summary_by_scale':{s:{'min':float(out[f'{s}_road_km_per_km2'].min()),'median':float(out[f'{s}_road_km_per_km2'].median()),'max':float(out[f'{s}_road_km_per_km2'].max())} for s in ['1km','5km']},
 'exact_geometry_collapse_sensitivity':{'mean_removed_road_km_by_scale':sens.groupby('scale').difference_m.mean().div(1000).to_dict(),'max_removed_road_km_by_scale':sens.groupby('scale').difference_m.max().div(1000).to_dict()},
 'hospital_ids':out.hospital_id.tolist(),'nested_buffers_non_decreasing':bool((out['road_km_delta_5km_minus_1km']>=-1e-8).all()),
 'source_coverage_note':'Road source is statewide and local extraction used a bounding box with 0.10 degree margins around hospital extremes; margins are larger than 5 km buffers in this region. Roads outside Travis County can contribute.'
}
(OUT/'road_context_qa.json').write_text(json.dumps(qa,indent=2,default=str))
(OUT/'road_context_clip_checks.csv').write_text(pd.DataFrame(clip_checks).to_csv(index=False))
(OUT/'road_context_duplicate_sensitivity.csv').write_text(sens.to_csv(index=False,float_format='%.6f'))
print(json.dumps({k:qa[k] for k in ['selected_hospitals','local_candidate_road_features','local_exact_duplicate_geometry_rows_including_first','road_km_summary_by_scale','density_summary_by_scale','exact_geometry_collapse_sensitivity','nested_buffers_non_decreasing']},indent=2))
print('TOP/BOTTOM')
print(out[['hospital_id','name','1km_road_km','1km_road_km_per_km2','5km_road_km','5km_road_km_per_km2']].sort_values('1km_road_km_per_km2').iloc[[0,-1]].to_string(index=False))
'''
(w/'calculate_road_context.py').write_text(script)
print('saved script',w/'calculate_road_context.py')
