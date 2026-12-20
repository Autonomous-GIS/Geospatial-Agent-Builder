import os,geopandas as gpd,pandas as pd
from shapely.geometry import Point
root=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(root+'/counties.geojson'); c=c[c.GEOID=='42027'].to_crs(26918).geometry.iloc[0]
h=pd.read_csv(root+'/hospitals.csv'); h=h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')]
for _,x in h.iterrows():
 p= gpd.GeoSeries([Point(x.longitude,x.latitude)],crs=4326).to_crs(26918).iloc[0]
 print(x.hospital_id, 'within', c.covers(p), 'buffer outside at 1km',p.buffer(1000).difference(c).area)