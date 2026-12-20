import geopandas as gpd, pathlib, os, pandas as pd
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
c=gpd.read_file(D/'counties.geojson')
print(len(c), c.crs, c.columns)
print(c[['GEOID','STATEFP','NAME','CENSUSAREA']].head(15).to_string(index=False))
print('states',c.STATEFP.value_counts().to_dict())
r=gpd.read_file(D/'roads_az.gpkg', rows=5)
print('gpkg layers',gpd.list_layers(D/'roads_az.gpkg'))
