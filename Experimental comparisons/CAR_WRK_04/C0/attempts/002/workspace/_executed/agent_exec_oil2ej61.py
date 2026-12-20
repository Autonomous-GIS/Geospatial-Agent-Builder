import os, geopandas as gpd,pandas as pd
from shapely.geometry import Point
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/tracts_pa.gpkg'); cg=g[g.COUNTYFP=='027'];
proj='EPSG:26918'; cp=cg.to_crs(proj).geometry.union_all(); print('county area',cp.area/1e6,'bounds',cp.bounds)
h=pd.read_csv(D+'/hospitals.csv'); hp=h[(h.state=='PA')&(h.status=='OPEN')].copy(); hp=hp.dropna(subset=['latitude','longitude']); hg=gpd.GeoDataFrame(hp,geometry=gpd.points_from_xy(hp.longitude,hp.latitude),crs=4326).to_crs(proj); hg['geometry']=hg.geometry.buffer(5000); hg=hg[hg.geometry.intersects(cp)]; print('hospital buffers intersect',len(hg));
for _,r in hg.iterrows():
 print(r['name'],r['county'],r.geometry.distance(cp)/1000, 'pointdist',gpd.GeoSeries([Point(r['longitude'],r['latitude'])],crs=4326).to_crs(proj).iloc[0].distance(cp)/1000)
print('PA open count',len(hp))