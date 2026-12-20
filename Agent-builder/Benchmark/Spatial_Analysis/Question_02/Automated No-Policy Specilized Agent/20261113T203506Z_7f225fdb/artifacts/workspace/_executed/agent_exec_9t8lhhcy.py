import os, json, pandas as pd, geopandas as gpd, numpy as np
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
state=json.load(open(os.path.join(W,'skill_task_state.json')))
f=os.path.join(W,'brooklyn_residential_nta_park_proximity.csv')
r=pd.read_csv(f)
nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
parks=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
print('artifact',os.path.getsize(f),'rows',len(r),'unique nta',r.nta2020.nunique(),'only type0',set(r.ntatype.astype(str)))
print('missing distances',r.filter(regex='^d_').isna().sum().to_dict())
print('source versions',nta.updated_at.min(),nta.updated_at.max(),parks.updated_at.min(),parks.updated_at.max())
print('park semantics',parks.park_data_semantics.unique().tolist())
print('state stats',state['verified_evidence']['residential_comparison_stats'])
# rank validation within residential 53, no diff against saved ranks
for c in ['d_centroid_all_city_m','d_inside_point_all_city_m']:
 r[c]=pd.to_numeric(r[c])
for method,dist in [('centroid','d_centroid_all_city_m'),('inside_point','d_inside_point_all_city_m')]:
 rc=r[dist].rank(method='average',ascending=True)
 sc=r[f'rank_{method}_all_city_residential53']
 print(method,'rank columns match',np.allclose(rc,sc),'minmax distance',r[dist].min(),r[dist].max())
print('nta type counts',nta.ntatype.value_counts().to_dict(),'num codes',nta.nta2020.nunique(),'invalid',int((~nta.is_valid).sum()))
print('park B records',int((parks.borough=='B').sum()),'all',len(parks),'invalid',int((~parks.is_valid).sum()))
