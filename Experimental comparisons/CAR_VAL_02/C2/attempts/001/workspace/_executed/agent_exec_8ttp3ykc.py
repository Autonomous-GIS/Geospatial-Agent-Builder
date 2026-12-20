import os, geopandas as gpd, pandas as pd, importlib.util
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(r/'counties.geojson'); df=pd.read_csv(r/'county_population.csv',dtype={'GEOID':str})
print('mapclassify',importlib.util.find_spec('mapclassify'))
print('PA geo',g[g.STATEFP=='42'].shape, g[g.STATEFP=='42'][['GEOID','NAME','CENSUSAREA']].sort_values('NAME').head(10).to_string(index=False))
print('PA pop',df[df.state_fips==42].shape,df[df.state_fips==42].head().to_string(index=False))
print('unique geoid formats',g.GEOID.dtype,df.GEOID.str.len().value_counts().to_dict())
print(df[df.state_fips==42].population_2024.describe().to_string())