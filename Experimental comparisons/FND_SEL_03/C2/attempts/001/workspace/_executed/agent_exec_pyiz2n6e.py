import os, pathlib, geopandas as gpd
from shapely.ops import unary_union
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(b/'tracts_pa.gpkg'); co=gpd.read_file(b/'counties.geojson')
co['GEOID']=co.GEOID.astype(str).str.zfill(5); c=co[co.GEOID=='42027'].to_crs('EPSG:32618').geometry.iloc[0]
ct=tr[tr.GEOID.astype(str).str.startswith('42027')].to_crs('EPSG:32618'); tu=unary_union(list(ct.geometry))
print('county area km2',c.area/1e6,'tract union',tu.area/1e6,'ct counts',len(ct),'invalid',(~ct.geometry.is_valid).sum())
print('county to tracts',c.difference(tu).area/1e6,'tracts outside county',tu.difference(c).area/1e6)
# Details per tract outside and county outside nearest geography
outside=ct.geometry.apply(lambda g:g.difference(c).area/1e6)
print(outside.sort_values(ascending=False).head(10).to_string())
print('bounds', c.bounds, tu.bounds)
