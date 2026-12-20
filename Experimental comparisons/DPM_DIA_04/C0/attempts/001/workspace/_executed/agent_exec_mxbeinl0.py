# Reconstruct local IDs and inspect duplicate membership globally via SQL
import geopandas as gpd,json,os,sqlite3,pandas as pd
from shapely.geometry import shape
D=os.environ['AGENT_DATA_DIR']; cn=shape(next(x for x in json.load(open(os.path.join(D,'counties.geojson')))['features'] if x['properties']['GEOID']=='42027')['geometry'])
r=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=cn.bounds); h=r[r.intersects(cn)]
con=sqlite3.connect(os.path.join(D,'roads_pa.gpkg'))
ids=list(h.LINEARID.unique()); dup_global=[]
for i in range(0,len(ids),500):
 part=ids[i:i+500]; q=','.join('?'*len(part))
 dup_global.extend(con.execute(f'SELECT LINEARID,COUNT(*) FROM roads WHERE LINEARID IN ({q}) GROUP BY LINEARID HAVING COUNT(*)>1',part).fetchall())
print('local IDs duplicated statewide:',len(dup_global),'records local',sum(1 for x in dup_global))
print(dup_global[:30])