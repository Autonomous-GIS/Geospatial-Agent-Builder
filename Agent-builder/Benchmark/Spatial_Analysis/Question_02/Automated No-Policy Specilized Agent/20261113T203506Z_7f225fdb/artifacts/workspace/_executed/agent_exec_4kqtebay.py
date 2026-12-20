import os,json,pandas as pd,geopandas as gpd,numpy as np
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR']; r=pd.read_csv(os.path.join(W,'brooklyn_residential_nta_park_proximity.csv')); n=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'));p=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
print('dates NTA',n[':updated_at'].min(),n[':updated_at'].max(),'parks',p[':updated_at'].min(),p[':updated_at'].max())
print('park semantics',p.park_data_semantics.unique().tolist())
for method,dist in [('centroid','d_centroid_all_city_m'),('inside_point','d_inside_point_all_city_m')]:
 r[dist]=pd.to_numeric(r[dist]); rc=r[dist].rank(method='average',ascending=True); sc=pd.to_numeric(r[f'rank_{method}_all_city_residential53']); print(method,'rank match',np.allclose(rc,sc),'minmax',r[dist].min(),r[dist].max())
print('nta types',n.ntatype.value_counts().to_dict(),'unique codes',n.nta2020.nunique(),'invalid',int((~n.is_valid).sum()),'empty',int(n.geometry.is_empty.sum()))
print('park B',int((p.borough=='B').sum()),'all',len(p),'invalid',int((~p.is_valid).sum()),'empty',int(p.geometry.is_empty.sum()))
print('first diff scope centroid',np.max(np.abs(pd.to_numeric(r.d_centroid_all_city_m)-pd.to_numeric(r.d_centroid_brooklyn_only_m))))
print('first diff scope interior',np.max(np.abs(pd.to_numeric(r.d_inside_point_all_city_m)-pd.to_numeric(r.d_inside_point_brooklyn_only_m))))
