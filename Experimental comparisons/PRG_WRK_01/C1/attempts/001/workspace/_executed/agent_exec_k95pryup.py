import pandas as pd, geopandas as gpd, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(p/'acs_fl.csv',dtype=str)
d['below_poverty_est']=pd.to_numeric(d.below_poverty_est); d['poverty_universe_est']=pd.to_numeric(d.poverty_universe_est)
print('below>universe', (d.below_poverty_est>d.poverty_universe_est).sum(), 'zero universe', (d.poverty_universe_est==0).sum())
print('group counts',d.groupby(d.GEOID.str[:5]).size().shape)
g=gpd.read_file(p/'counties.geojson'); f=g[g.STATEFP=='12']; ids=set(f.GEOID); tract=set(d.GEOID.str[:5]); print(len(ids),len(tract), 'missing boundary', sorted(tract-ids), 'no tract', sorted(ids-tract)[:20],len(ids-tract))