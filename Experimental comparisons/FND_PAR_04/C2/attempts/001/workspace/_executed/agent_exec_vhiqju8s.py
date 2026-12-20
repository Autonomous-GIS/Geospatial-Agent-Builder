import geopandas as gpd, pathlib, os, fiona
b=pathlib.Path(os.environ['AGENT_DATA_DIR'])
c=gpd.read_file(b/'counties.geojson')
print(c.loc[c.GEOID.isin(['04013','04005']),['GEOID','NAME','geometry']].to_string(index=False))
for code in ['04013','04005']:
 with fiona.open(b/'roads_az.gpkg',layer='roads',where=f"county_geoid = '{code}'") as s:
  print(code,len(s))