import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); g=gpd.read_file(p)
r=g[g.NAME.str.lower()=='travis']
print(r[['GEOID','NAME','CENSUSAREA']].to_string(index=False)); print(r.geometry.iloc[0].bounds if len(r) else 'none')
for f in ['elevation_tx.tif','landcover_tx.tif']:
 import rasterio
 with rasterio.open(os.path.join(os.environ['AGENT_DATA_DIR'],f)) as d: print(f,'shape',d.shape,'res',d.res,'profile compress',d.compression)