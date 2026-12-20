import geopandas as gpd, os
from shapely.ops import unary_union
r=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(r,'counties.geojson'));t=gpd.read_file(os.path.join(r,'tracts_fl.gpkg'));cp=c[c.GEOID=='12086'].to_crs(5070).geometry.iloc[0];t=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].to_crs(5070)
for label,sel in [('all',t.GEOID.str.startswith('12086')),('nonwatercodes',~t.GEOID.str[5:9].isin(['9800','9900'])),('non9900',~t.GEOID.str.endswith('990000'))]:
 s=t[sel]; u=unary_union(s.geometry); print(label,len(s),u.area/1e6,u.intersection(cp).area/1e6,u.difference(cp).area/1e6,cp.difference(u).area/1e6)
