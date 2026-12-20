import geopandas as gpd,pandas as pd,os,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
counties=gpd.read_file(D/'counties.geojson')
print(counties[(counties['GEOID']=='48201') | (counties['NAME'].str.contains('Harris',case=False,na=False))].drop(columns='geometry').to_string(index=False))
tract=gpd.read_file(D/'tracts_tx.gpkg',layer='tracts')
print('tract records total',len(tract),'dups geo',tract.GEOID.duplicated().sum(),'county Harris',sum((tract.STATEFP=='48')&(tract.COUNTYFP=='201')))
a=pd.read_csv(D/'acs_tx.csv',dtype=str)
h=a[(a.state=='48')&(a.county=='201')]
print('Harris ACS',len(h),'dups',h.GEOID.duplicated().sum())
print(h.head(8).to_string(index=False))
print('null counts',h.isna().sum().to_dict())
