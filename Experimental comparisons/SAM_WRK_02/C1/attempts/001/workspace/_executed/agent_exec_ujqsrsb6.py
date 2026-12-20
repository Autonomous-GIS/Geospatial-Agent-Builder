import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); g=gpd.read_file(p)
x=g[(g.NAME=='King') & (g.STATEFP=='53')]
print(len(x),x[['NAME','STATEFP','GEOID']].to_dict('records'),x.crs,x.geometry.iloc[0].is_valid,x.geometry.iloc[0].area)
import rasterio
for f in ['elevation_wa.tif','landcover_wa.tif']:
 with rasterio.open(os.path.join(os.environ['AGENT_DATA_DIR'],f)) as s:
  print(f,s.profile)
