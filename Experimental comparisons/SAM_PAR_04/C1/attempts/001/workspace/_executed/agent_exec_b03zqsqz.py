import os, geopandas as gpd,pandas as pd
from shapely.geometry import Point
root=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(root+'/roads_pa.gpkg',where="county_geoid = '42027'")
h=pd.read_csv(root+'/hospitals.csv'); h=h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')].copy()
crs='EPSG:26918'; roads=roads.to_crs(crs); h['geometry']=[Point(xy) for xy in zip(h.longitude,h.latitude)]; pts=gpd.GeoDataFrame(h,geometry='geometry',crs='EPSG:4326').to_crs(crs)
# exact geom dedup via normalize
from shapely import normalize
roads['key']=roads.geometry.map(lambda x: normalize(x).wkb)
print('dedup removed',roads.key.duplicated().sum())
roads=roads.loc[~roads.key.duplicated()].copy()
for _,x in pts.iterrows():
 for rad in [500,1000]:
  b=x.geometry.buffer(rad); hits=roads[roads.intersects(b)]; seg=hits.geometry.intersection(b); L=seg.length.sum(); area=b.area
  print(x['hospital_id'],x['type'],rad,'n',len(hits),'len_m',L,'density',L/1000/(area/1e6))