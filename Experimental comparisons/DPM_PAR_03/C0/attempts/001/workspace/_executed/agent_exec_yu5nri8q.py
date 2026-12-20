import os,pandas as pd,geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(D/'acs_az.csv',dtype=str)
g=gpd.read_file(D/'tracts_az.gpkg')
print(a.dtypes.to_string()); print(a.isna().sum().to_string())
print('ACS dupe GEOID',a.GEOID.duplicated(keep=False).sum(),'unique',a.GEOID.nunique())
print('geo duplicates',g.GEOID.duplicated(keep=False).sum(),len(g))
print('ACS county combos',a.groupby(['state','county']).size().to_string())
print('geo counties',g.groupby(['STATEFP','COUNTYFP']).size().to_string())
print('Pinal ACS',a[a.county=='021'].head(20).to_string(index=False))
print('Pinal geo',g[g.COUNTYFP=='021'][['STATEFP','COUNTYFP','TRACTCE','GEOID','NAME']].head(20).to_string(index=False))