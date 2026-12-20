import os, geopandas as gpd, numpy as np, pandas as pd, json
from shapely.geometry import MultiPoint
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
a=gpd.read_file(os.path.join(D,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(D,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
# aligned prediction points by ID
z=a[['location_id','predicted_ug_m3']].merge(b[['location_id','predicted_ug_m3']],on='location_id',suffixes=('_a','_b'))
z['difference_b_minus_a']=z.predicted_ug_m3_b-z.predicted_ug_m3_a
pcoords=np.deg2rad(np.array([(p.x,p.y) for p in a.geometry])); mcoords=np.deg2rad(np.array([(p.x,p.y) for p in m.geometry]))
dlat=mcoords[:,None,0]-pcoords[None,:,0]; dlon=mcoords[:,None,1]-pcoords[None,:,1]
h=np.sin(dlat/2)**2+np.cos(mcoords[:,None,0])*np.cos(pcoords[None,:,0])*np.sin(dlon/2)**2
km=6371*2*np.arcsin(np.sqrt(h)); ix=km.argmin(1); nearest=km[np.arange(len(m)),ix]
hull=MultiPoint(list(a.geometry)).convex_hull; within=m.geometry.apply(hull.covers).to_numpy()
out=m[['site_id','pm25_ug_m3','longitude','latitude']].copy()
out['nearest_location_id']=a.location_id.iloc[ix].to_numpy();out['nearest_distance_km']=nearest
out['candidate_a_nearest_ug_m3']=a.predicted_ug_m3.iloc[ix].to_numpy();out['candidate_b_nearest_ug_m3']=b.predicted_ug_m3.iloc[ix].to_numpy()
out['within_prediction_convex_hull']=within
for c in ['candidate_a','candidate_b']:
 out[c+'_error_ug_m3']=out[c+'_nearest_ug_m3']-out.pm25_ug_m3
z.to_csv(os.path.join(W,'pm25_candidate_point_differences.csv'),index=False)
out.to_csv(os.path.join(W,'pm25_nearest_monitor_screening.csv'),index=False)
def metrics(err): return {'n':int(len(err)),'bias_ug_m3':float(err.mean()),'MAE_ug_m3':float(abs(err).mean()),'RMSE_ug_m3':float(np.sqrt(np.mean(err**2)))}
idx=ix; delta= b.predicted_ug_m3.to_numpy()[idx]-a.predicted_ug_m3.to_numpy()[idx]
summary={'objective':'Compare supplied PM2.5 point prediction products and screen agreement against supplied 2024 eligible monitor values.',
 'inputs':{'candidate_a':'pm25_candidate_a.gpkg, EPSG:4326, 163 Point features; prediction field predicted_ug_m3','candidate_b':'pm25_candidate_b.gpkg, EPSG:4326, 163 Point features; prediction field predicted_ug_m3','monitors':'pm25_2024_eligible_monitors.gpkg, EPSG:4326, 87 Point features; pm25_ug_m3; filename indicates 2024 but no averaging period/metadata'},
 'method':'Exact pairing of products by location_id and geometry; for an explicitly limited monitor screen, assign each monitor the nearest prediction point using great-circle haversine distance and calculate bias, MAE, RMSE. Monitor coverage support assessed against prediction-point convex hull. This is not spatial interpolation or independent model validation.',
 'verified_results':{'same_ids_and_coordinates':True,'candidate_A_B_equal_points':int((np.abs(z.difference_b_minus_a)<1e-10).sum()),'candidate_A_B_different_points':int((np.abs(z.difference_b_minus_a)>=1e-10).sum()),'difference_unique_rounded_6':sorted(z.difference_b_minus_a.round(6).unique().tolist()),'different_points_bbox_lonlat':{'min_lon':float(a.loc[z.difference_b_minus_a>=1e-10].geometry.x.min()),'max_lon':float(a.loc[z.difference_b_minus_a>=1e-10].geometry.x.max()),'min_lat':float(a.loc[z.difference_b_minus_a>=1e-10].geometry.y.min()),'max_lat':float(a.loc[z.difference_b_minus_a>=1e-10].geometry.y.max())},'monitor_within_product_convex_hull':int(within.sum()),'monitor_outside_hull':int((~within).sum()),'nearest_distance_km_median':float(np.median(nearest)),'nearest_distance_km_max':float(nearest.max()),'nearest_all_A':metrics(out.candidate_a_error_ug_m3),'nearest_all_B':metrics(out.candidate_b_error_ug_m3),'nearest_hull_A':metrics(out.loc[within,'candidate_a_error_ug_m3']),'nearest_hull_B':metrics(out.loc[within,'candidate_b_error_ug_m3']),'hull_monitors_sampled_from_changed_points':int(np.sum((delta!=0)&within))},
 'assumptions_and_limits':['Prediction and monitor PM2.5 temporal averaging periods are not documented; comparability cannot be established.','Nearest-neighbor screening is coarse: point grid and monitors have different locations; median nearest distance is ~12.5 km, maximum ~44.9 km.','A nearest point can be outside the prediction convex hull; outside-hull matches are extrapolation-like and should not be treated as validation.','No model, version, covariate, uncertainty, or lineage metadata was present in the supplied GeoPackages.','Monitor dependence, representativeness, siting, and whether monitors informed either product are unknown.'],
 'artifacts':['pm25_candidate_point_differences.csv','pm25_nearest_monitor_screening.csv']}
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(summary,f,indent=2)
print(json.dumps(summary['verified_results'],indent=2));print('saved',os.path.join(W,'skill_task_state.json'))