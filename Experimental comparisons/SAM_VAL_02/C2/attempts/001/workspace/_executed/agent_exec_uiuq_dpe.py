import os,pathlib,pandas as pd,numpy as np,json,geopandas as gpd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); src=pathlib.Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(ws/'tract_distance_sensitivity.csv',dtype={'GEOID':str})
# Exact GEOID and geometry validation summary
tracts=gpd.read_file(src/'tracts_az.gpkg',layer='tracts')
t=tracts.loc[(tracts.STATEFP=='04')&(tracts.COUNTYFP=='013')].copy().reset_index(drop=True)
tp=t.to_crs('EPSG:26912')
cover={m:None for m in ['interior','census_internal','mic_pole']}
# Verify centroid outlier GEOID
cent=tp.geometry.centroid
bad_cent=[t.loc[i,'GEOID'] for i,(g,p) in enumerate(zip(tp.geometry,cent)) if not g.covers(p)]
print('centroid outside',bad_cent)
# Reload csv checks
assert len(r)==len(t)==1009 and r.GEOID.nunique()==1009
assert set(r.GEOID)==set(t.GEOID)
assert r.isna().sum().sum()==0
assert (r[[f'{m}_distance_km' for m in ['centroid','interior','census_internal','mic_pole']]]>=0).all().all()
# independent exact check for sample tracts and methods with direct projected geometry distances
fac=pd.read_csv(src/'hospitals.csv'); fac=fac[(fac.status=='OPEN')&fac.latitude.notna()&fac.longitude.notna()]
facg=gpd.GeoDataFrame(fac,geometry=gpd.points_from_xy(fac.longitude,fac.latitude),crs=4326).to_crs(26912)
for ix in [0,100,300,600,900,1008]:
 for m in ['centroid','interior','census_internal','mic_pole']:
  p=gpd.GeoSeries(gpd.points_from_xy([r.loc[ix,f'{m}_lon']],[r.loc[ix,f'{m}_lat']]),crs=4326).to_crs(26912).iloc[0]
  ds=np.asarray([p.distance(x) for x in facg.geometry])
  # roundtrip coordinates potentially causes sub-meter changes; allow 3m
  assert abs(ds.min()/1000-r.loc[ix,f'{m}_distance_km'])<.003
  assert str(fac.iloc[ds.argmin()].hospital_id)==str(r.loc[ix,f'{m}_hospital_id'])
print('reload/IDs/null/distance sample validation passed')
print('truncated stats',r[['centroid_distance_km','interior_distance_km','census_internal_distance_km','mic_pole_distance_km']].mean().to_dict())
