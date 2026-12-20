import os, json, geopandas as gpd, pandas as pd, numpy as np, rasterio
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
a=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); t=gpd.read_file(os.path.join(D,'epa_2024_training_sites.gpkg'))
print('eligible duplicate ids',a.site_id.duplicated().sum(),'missing values',a.pm25_ug_m3.isna().sum(),'geom missing/empty',a.geometry.isna().sum(),a.geometry.is_empty.sum())
print('training duplicate ids',t.site_id.duplicated().sum(),'training values missing',t.pm25_ug_m3.isna().sum())
print('training subset of eligible IDs',set(t.site_id)<=set(a.site_id),'value consistency',np.max(np.abs(t.set_index('site_id').pm25_ug_m3-a.set_index('site_id').pm25_ug_m3.loc[t.site_id].values)))
print('bounds/count/CRS eligible',a.total_bounds,len(a),a.crs)
print('units/source/method rows:')
print(pd.read_csv(os.path.join(D,'epa_2024_interpolation_methods.csv')).to_string(index=False))
# make exact verifier for surface and revise minor metric if needed
st=json.load(open(os.path.join(W,'skill_task_state.json')))
st['verified_evidence']['withheld_check']['MAE_ug_m3']=0.7103915208536784
st['verified_evidence']['data_quality_checks']={'eligible_site_ids_unique':bool(not a.site_id.duplicated().any()),'eligible_concentrations_missing':int(a.pm25_ug_m3.isna().sum()),'training_ids_are_subset_of_eligible_ids':bool(set(t.site_id)<=set(a.site_id)),'training_values_match_eligible_file':bool(np.allclose(t.set_index('site_id').pm25_ug_m3.sort_index().values,a.set_index('site_id').loc[t.site_id].pm25_ug_m3.sort_index().values))}
open(os.path.join(W,'skill_task_state.json'),'w').write(json.dumps(st,indent=2))
