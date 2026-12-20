import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str});g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
print(a.shape,a.GEOID.dtype,a.GEOID.head().tolist());print('Allegheny records',a[a.county.astype(str).str.zfill(3)=='003'].shape, a[a.county.astype(str).str.zfill(3)=='003'].total_population_est.sum())
print(g.dtypes[['GEOID','STATEFP','COUNTYFP']]);print(g[g.COUNTYFP=='003'].shape,g[g.COUNTYFP=='003'].GEOID.head().tolist())
