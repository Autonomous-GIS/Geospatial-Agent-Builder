import geopandas as gpd, pathlib, os, pandas as pd
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'")
print('tracts',tr.shape,tr.GEOID.nunique(),tr.crs, tr.total_bounds)
r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'")
print('roads',r.shape, r.crs, r.total_bounds)
print(r[['RTTYP','MTFCC','state_code','county_geoid']].value_counts(dropna=False).head(25).to_string())
print('nulls',r.isna().sum().to_dict(),'invalid/empty',(~r.geometry.is_valid).sum(),r.geometry.is_empty.sum())
print(tr[['GEOID','NAME','ALAND','AWATER']].head().to_string(index=False))