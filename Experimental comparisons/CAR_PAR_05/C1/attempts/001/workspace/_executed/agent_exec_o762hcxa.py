import pandas as pd, geopandas as gpd, pathlib, os, json, importlib.util
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); x=pd.read_csv(D/'acs_wa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('rows',len(x),'king rows',sum(x.county=='033'),'counties',x.county.value_counts().head().to_dict())
k=x[x.county=='033'].copy(); print(k.shape, k[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print('duplicate geoid',k.GEOID.duplicated().sum()); print('invalid numerator > denom',((k.below_poverty_est>k.poverty_universe_est)&k.poverty_universe_est.notna()).sum())
print('universe <=0',(k.poverty_universe_est<=0).sum()); print(k[['NAME','poverty_universe_est','below_poverty_est']].head(3).to_string(index=False)); print('mapclassify',importlib.util.find_spec('mapclassify'))
g=gpd.read_file(D/'tracts_wa.gpkg',where="COUNTYFP = '033'"); print('geom rows',len(g),g.GEOID.nunique(),g.crs); print(g.columns.tolist())