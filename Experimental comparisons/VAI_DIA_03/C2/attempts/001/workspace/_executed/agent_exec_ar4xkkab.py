import geopandas as gpd,pathlib,os
from shapely.ops import unary_union
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(r/'counties.geojson'); t=gpd.read_file(r/'tracts_fl.gpkg'); co=c[c.GEOID=='12086'].to_crs(5070).geometry.iloc[0]
d=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].to_crs(5070);u=unary_union(list(d.geometry));u2=unary_union(list(d[d.TRACTCE!='990000'].geometry));
for x in [u,u2]:
 ix=x.intersection(co).area
 print(ix/(co.area+x.area-ix),ix/co.area*100,ix/x.area*100)
print('small gaps components',co.difference(u).geom_type, sorted([g.area/1e6 for g in co.difference(u).geoms],reverse=True)[:10])
print('nonwater outside components top',sorted([g.area/1e6 for g in u2.difference(co).geoms],reverse=True)[:12])
