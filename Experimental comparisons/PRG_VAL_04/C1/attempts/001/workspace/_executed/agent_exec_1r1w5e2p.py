import os,pandas as pd, geopandas as gpd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv'); d=pd.read_csv(p)
c=d[(d.state==42)&(d.county==27)]
print('rows county',len(c),'nulls',c[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print(c[['NAME','poverty_universe_est','below_poverty_est','GEOID']].to_string(index=False))
print('sum',c[['poverty_universe_est','below_poverty_est']].sum().to_dict())
print('negative?',(c[['poverty_universe_est','below_poverty_est']]<0).any().to_dict())
print('below > universe', (c.below_poverty_est>c.poverty_universe_est).sum())
g=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_pa.gpkg'), layer='tracts')
print(g.shape, g.columns.tolist(),g.crs)
print(g.dtypes.to_string()); print(g.head(2).drop(columns='geometry').to_string(index=False))
print('Centre geom', (g.GEOID.astype(str).str.zfill(11).str.startswith('42027')).sum())