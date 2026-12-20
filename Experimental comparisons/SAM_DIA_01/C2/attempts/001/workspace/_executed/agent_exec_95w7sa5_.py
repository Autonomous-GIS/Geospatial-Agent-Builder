import geopandas as gpd, pathlib, os, pandas as pd, pyogrio
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
# attrs via pyogrio where maybe
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
print('roads shape',r.shape, r.crs)
print('county codes',r.county_geoid.value_counts(dropna=False).head(15).to_dict())
print('state',r.state_code.value_counts(dropna=False).to_dict())
t=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts')
print('tracts',t.shape,t.crs)
print(t[t.COUNTYFP=='027'][['GEOID','NAMELSAD','ALAND','AWATER']].to_string(index=False))
