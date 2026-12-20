import importlib.util, os, json, pathlib, pandas as pd, geopandas as gpd, numpy as np
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(root/'acs_pa.csv'); g=gpd.read_file(root/'tracts_pa.gpkg')
print('libpysal',importlib.util.find_spec('libpysal'),'shapely',__import__('shapely').__version__)
print('Centre rows csv',df[(df.state==42)&(df.county==27)].shape)
print(df[(df.state==42)&(df.county==27)][['NAME','GEOID','total_population_est','poverty_universe_est','below_poverty_est']].head(8).to_string(index=False))
print('Centre geom rows',g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].shape)
print('csv geo dup',df.GEOID.duplicated().sum(),'geometry GEOID dup',g.GEOID.duplicated().sum())
print('geo invalid',(~g.geometry.is_valid).sum(),'empty',g.geometry.is_empty.sum(),'null',g.geometry.isna().sum())
print('joining match',len(set(map(str,df.GEOID)) & set(g.GEOID)))
