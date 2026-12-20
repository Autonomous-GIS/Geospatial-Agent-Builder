import geopandas as gpd, pathlib, os
tr=gpd.read_file(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'").to_crs(26912)
j=gpd.sjoin(tr[['GEOID','geometry']],tr[['GEOID','geometry']],how='inner',predicate='intersects',lsuffix='a',rsuffix='b')
print(j.columns,j.head())