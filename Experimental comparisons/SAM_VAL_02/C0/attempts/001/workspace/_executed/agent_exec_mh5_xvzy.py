import geopandas as gpd, pandas as pd, os
base=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(os.path.join(base,'tracts_az.gpkg')); t=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='013')].copy().to_crs('EPSG:26912'); cent=t.geometry.centroid
idx=[i for i,x in enumerate(cent) if not t.geometry.iloc[i].covers(x)]
print([(t.GEOID.iloc[i],t.NAMELSAD.iloc[i]) for i in idx])
d=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'tract_distance_sensitivity.csv'))
print('over 50', (d[['centroid_distance_km','point_on_surface_distance_km','census_internal_point_distance_km']].max(axis=1)>50).sum())
print('mean distance differences signed', (d.point_on_surface_distance_km-d.centroid_distance_km).mean(),(d.census_internal_point_distance_km-d.centroid_distance_km).mean())
print('distinct ids any methods',pd.unique(d[['centroid_hospital_id','point_on_surface_hospital_id','census_internal_point_hospital_id']].values.ravel()).size)
print('outputs?',os.listdir(os.environ['AGENT_WORKSPACE'])[:10])