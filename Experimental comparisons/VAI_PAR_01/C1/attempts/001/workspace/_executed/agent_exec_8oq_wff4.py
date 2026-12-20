import pandas as pd, geopandas as gpd, os
acs=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv'),dtype={'GEOID':str})
g=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_pa.gpkg'),dtype={'GEOID':str})
print(acs['GEOID'].str.len().value_counts().to_dict(), g.GEOID.str.len().value_counts().to_dict())
print(g.loc[(g.STATEFP=='42')&(g.COUNTYFP=='027'),['GEOID','NAME','NAMELSAD']].to_string(index=False))
print(acs.loc[acs.GEOID.str.startswith('42027'),['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))