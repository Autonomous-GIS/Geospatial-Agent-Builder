import os, runpy, pandas as pd, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
df=pd.read_csv(p+'/hospitals.csv'); geo=gpd.read_file(p+'/counties.geojson'); names=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']; c=geo[(geo.STATEFP.astype(str)=='48')&geo.NAME.isin(names)]
tx=gpd.GeoDataFrame(df[df.state.eq('TX')].copy(),geometry=gpd.points_from_xy(df[df.state.eq('TX')].longitude,df[df.state.eq('TX')].latitude),crs=4326)
x=gpd.sjoin(tx,c[['NAME','GEOID','geometry']],predicate='within')
print(x[x.county!=x.NAME][['hospital_id','county','county_fips','NAME','GEOID','latitude','longitude','status']].to_string(index=False))
print('sources',x.source.value_counts().to_dict()); print('dupcoords',x.geometry.duplicated().sum()); print('out of range',x[~x.latitude.between(-90,90)|~x.longitude.between(-180,180)].shape[0])
for f in ['dfw_hospitals_map.png','map_comparison.png']:
 from PIL import Image
 im=Image.open(os.path.join(w,f)); print(f,im.size,im.mode)