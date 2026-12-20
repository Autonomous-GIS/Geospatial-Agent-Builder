import os,pandas as pd, geopandas as gpd
from shapely.geometry import Point
r=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(r+'/tracts_pa.gpkg'); t['GEOID']=t.GEOID.astype(str); c=t[t.COUNTYFP=='027'].to_crs(32618); union=c.geometry.union_all()
h=pd.read_csv(r+'/hospitals.csv'); hp=h[(h.state=='PA')&(h.status=='OPEN')].dropna(subset=['latitude','longitude']).copy(); g=gpd.GeoDataFrame(hp,geometry=gpd.points_from_xy(hp.longitude,hp.latitude),crs=4326).to_crs(32618)
g['distance_m']=g.geometry.distance(union); rel=g[g.distance_m<=5000].copy()
print('open valid',len(g),'relevant',len(rel)); print(rel[['hospital_id','name','county','distance_m','latitude','longitude','type']].sort_values('distance_m').to_string(index=False))
print('extent',union.bounds)
