import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); print(g[g.COUNTYFP=='027'][['GEOID','NAME']].shape); print(g[g.COUNTYFP=='027'][['NAME']].head().to_string(index=False))
h=pd.read_csv(os.path.join(D,'hospitals.csv'),dtype={'county_fips':str})
print(h.state.value_counts().head()); print(h.status.value_counts(dropna=False)); print(h[h.state=='PA'].shape);print(h[h.state=='PA'].county.value_counts().head(20).to_string())