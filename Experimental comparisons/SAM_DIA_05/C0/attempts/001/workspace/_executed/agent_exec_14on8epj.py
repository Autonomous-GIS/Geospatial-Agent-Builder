import geopandas as gpd, os, pandas as pd
p=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(p,'tracts_az.gpkg')); print(len(t),t.groupby(['STATEFP','COUNTYFP']).size().sort_values(ascending=False).head(12)); print(t[t.COUNTYFP=='013'].shape)
r=gpd.read_file(os.path.join(p,'roads_az.gpkg'));print(len(r));print(r.county_geoid.value_counts().head(10)); print(r.RTTYP.value_counts(dropna=False)); print(r.MTFCC.value_counts().head(20)); print(r.total_bounds)
