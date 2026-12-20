import pandas as pd, geopandas as gpd, pathlib, os, numpy as np, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'tract_road_method_comparison.csv')
base='roads_unique_clipped_km'
for c in ['roads_midpoint_full_feature_km','roads_largest_overlap_full_feature_km','roads_full_length_per_intersected_tract_km','roads_raw_intersection_km']:
    delta=d[c]-d[base]
    pct=100*delta/d[base].replace(0,np.nan)
    print(c,'total',d[c].sum(),'net delta',delta.sum(),'tracts differ',int((abs(delta)>1e-5).sum()),'max abs km',float(abs(delta).max()),'max abs GEOID',d.loc[abs(delta).idxmax(),'GEOID'],'median abs km',float(abs(delta).median()),'pct range min/max',float(pct.min()),float(pct.max()),'median pct abs',float(abs(pct).median()))
print('raw duplicate totals',d.shared_boundary_duplicate_removed_km.sum(),'tracts affected',(d.shared_boundary_duplicate_removed_km>1e-6).sum(),'top',d.sort_values('shared_boundary_duplicate_removed_km',ascending=False)[['GEOID','shared_boundary_duplicate_removed_km']].head(8).to_dict('records'))
print('countywide duplicated intersects total increase',d.roads_full_length_per_intersected_tract_km.sum()/d[base].sum()-1)
print('output columns',d.columns.tolist())
# data schema and counts frequencies again
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']); r=r[r.county_geoid=='42027']
print('missing class',r.MTFCC.isna().sum(),'roads by mtfcc',r.MTFCC.value_counts().to_dict())
print('RTTYP',r.RTTYP.value_counts(dropna=False).to_dict())
print('length zero/nonfinite after projected', 'stored checks from prior')
