import geopandas as gpd, pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(p,'counties.geojson'))
pop=pd.read_csv(os.path.join(p,'county_population.csv'),dtype={'GEOID':str,'state_fips':str,'county_fips':str})
print(g.crs,g.columns.tolist(),g[['GEOID','NAME','STATEFP']].head())
print('state counts',g.STATEFP.value_counts().head())
print('PA count',sum(g.STATEFP=='42'))
print('pop count pa',len(pop[pop.state_fips=='42']))
print(pop[pop.state_fips=='42'].head())
print('geom valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum())