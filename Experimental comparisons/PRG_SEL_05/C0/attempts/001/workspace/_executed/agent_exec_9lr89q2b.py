import geopandas as gpd, os, pathlib, shapely, pandas as pd
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(r/'tracts_wa.gpkg', layer='tracts', where="COUNTYFP='033'")
roads=gpd.read_file(r/'roads_wa.gpkg',layer='roads', rows=5)
print('versions',gpd.__version__,shapely.__version__)
print('target',len(t),t[['GEOID','NAME','ALAND','AWATER','INTPTLAT','INTPTLON']].head().to_string(index=False))
print('roads preview', roads.to_string(index=False))
# county counts
allr=gpd.read_file(r/'roads_wa.gpkg',layer='roads',columns=['county_geoid','state_code'])
print(allr.county_geoid.value_counts().head(8), 'king', (allr.county_geoid=='53033').sum(), allr.state_code.value_counts().head())