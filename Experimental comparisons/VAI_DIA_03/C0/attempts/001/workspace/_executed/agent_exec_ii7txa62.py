import geopandas as gpd, os
from shapely.ops import unary_union
from shapely.validation import explain_validity
root=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(root,'counties.geojson')); t=gpd.read_file(os.path.join(root,'tracts_fl.gpkg')); c=c[c.GEOID=='12086'].copy(); t=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].copy()
print('n',len(t),'county validity',c.geometry.is_valid.tolist(),'tract valid',t.geometry.is_valid.sum(),'invalid',len(t)-t.geometry.is_valid.sum())
print('tract geoms',t.geom_type.value_counts().to_dict(),'county',c.geom_type.tolist())
cp=c.to_crs(5070).geometry.iloc[0]; tp=t.to_crs(5070)
union=unary_union(list(tp.geometry)); print('union type',union.geom_type,'valid',union.is_valid)
inter=cp.intersection(union); diff=cp.symmetric_difference(union); inside=cp.difference(union); outside=union.difference(cp)
for name,g in [('county',cp),('tractunion',union),('inter',inter),('county_only',inside),('tract_only',outside),('symdiff',diff)]: print(name, g.area/1e6, 'km2', 'parts',len(g.geoms) if hasattr(g,'geoms') else 1)
print('county covered',inter.area/cp.area*100,'tract in county',inter.area/union.area*100,'sym/county',diff.area/cp.area*100)
print('areas raw sum vs union',tp.geometry.area.sum()/1e6,union.area/1e6)
