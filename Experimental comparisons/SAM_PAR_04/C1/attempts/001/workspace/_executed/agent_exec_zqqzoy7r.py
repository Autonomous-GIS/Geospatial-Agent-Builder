# quantify within-buffer duplicates length delta; also buffer county containment estimated via center county boundary
import os, geopandas as gpd,pandas as pd
from shapely.geometry import Point
from shapely import normalize
root=os.environ['AGENT_DATA_DIR']; rr=gpd.read_file(root+'/roads_pa.gpkg',where="county_geoid = '42027'").to_crs('EPSG:26918'); rr['dup']=rr.geometry.map(lambda x: normalize(x).wkb).duplicated(keep='first')
h=pd.read_csv(root+'/hospitals.csv'); h=h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')]; ps=gpd.GeoDataFrame(h,geometry=[Point(x,y) for x,y in zip(h.longitude,h.latitude)],crs=4326).to_crs(26918)
for _,x in ps.iterrows():
 for rad in (500,1000):
  b=x.geometry.buffer(rad); ins=rr.geometry.intersects(b); lens=rr.loc[ins].geometry.intersection(b).length; print(x.hospital_id,rad,'dupe line lengths',lens[rr.loc[ins,'dup']].sum(),'dup records',int(rr.loc[ins,'dup'].sum()),'all length',lens.sum())