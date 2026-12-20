import os, json, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
# Read-back artifact and source files for reconciliation
f=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs('EPSG:26918')
t=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs('EPSG:26918')
s=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg')).to_crs('EPSG:26918')
r=pd.read_csv(os.path.join(W,'ida_lancaster_tract_overlap_estimates.csv'))
fp=f.geometry.union_all(); pop=pd.to_numeric(t.P1_001N,errors='coerce'); inter=t.geometry.intersection(fp).area; area=t.geometry.area
check={
 'all_population_values_numeric': bool(pop.notna().all()),
 'county_tract_population_total': int(pop.sum()),
 'tract_records_in_overlap_csv':len(r),
 'overlap_csv_population_estimate_recomputed':float((pop*inter/area).sum()),
 'overlap_csv_population_estimate_saved':float(r.estimate_geom.sum()),
 'school_records':len(s),
 'schools_intersecting_including_boundary':int(s.geometry.intersects(fp).sum()),
 'school_points_all_inside_lancaster_county':bool((s.CNTY=='42071').all()),
 'geometry_valid_source_counts':[int(f.geometry.is_valid.sum()),int(t.geometry.is_valid.sum()),int(s.geometry.is_valid.sum())],
 'source_crs':['EPSG:4326','EPSG:4269','EPSG:4269'],
 'area_method_sensitivity_estimates':[round(float((pop*inter/area).sum())),round(float((pop*inter/pd.to_numeric(t.ALAND)).sum()))]
}
assert check['all_population_values_numeric'] and check['tract_records_in_overlap_csv']==5
assert abs(check['overlap_csv_population_estimate_recomputed']-check['overlap_csv_population_estimate_saved'])<1e-6
assert check['schools_intersecting_including_boundary']==0
assert check['geometry_valid_source_counts']==[29,116,114]
print(json.dumps(check,indent=2))
path=os.path.join(W,'skill_task_state.json'); st=json.load(open(path))
st['validation_gates']=['Passed: all source features valid and non-empty; CRS inspected and metric analyses run in EPSG:26918.','Passed: footprint polygons dissolve to a valid 29-part union; source feature area sum reconciles to union within floating-point precision.','Passed: 5 tract intersections; population values numeric; area-weighted total recomputed from source and matches saved per-tract artifact; county tract population total 552,984.','Passed: all 114 school records are Lancaster County records; point intersects (including boundary) returns 0. Campus extents are unavailable, so only point-location count is established.','Passed as sensitivity check: population estimates differ by denominator choice (864 vs 913); this is method sensitivity and not an uncertainty interval.']
st['next_action']='Answer as a conditional screening estimate; identify supplied-layer dates, spatial rule and limitations.'
json.dump(st,open(path,'w'),indent=2)
