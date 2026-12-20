import fiona, os, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']+'/roads_pa.gpkg'
print(fiona.listlayers(p))
with fiona.open(p) as s:
 print(len(s), s.schema, s.crs)
 print(next(iter(s))['properties'])
c=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson',where="GEOID='42027'")
print(c[['GEOID','NAME']].to_string(), c.crs, c.geometry.iloc[0].geom_type)