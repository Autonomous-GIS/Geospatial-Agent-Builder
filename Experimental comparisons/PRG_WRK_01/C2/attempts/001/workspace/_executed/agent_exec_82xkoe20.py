import pandas as pd, geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'acs_fl.csv',dtype='string')
g=gpd.read_file(r/'counties.geojson')
print('states',d.state.value_counts(dropna=False).to_dict(),'county count unique',d[['state','county']].drop_duplicates().shape[0])
print('county geometry states',g.STATEFP.value_counts().to_dict())
print('csv nulls',d.isna().sum().to_dict())
for col in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 x=pd.to_numeric(d[col],errors='coerce')
 print(col,'invalid numeric',int(x.isna().sum()),'range',x.min(),x.max())
print('duplicates GEOID',d.GEOID.duplicated().sum(),'geo null',d.GEOID.isna().sum(),'GEOID len',d.GEOID.str.len().value_counts().to_dict())
print('county identifiers',d[d.state.eq('12')].county.nunique(), 'county stats rows',d[d.state.eq('12')].groupby('county').size().describe().to_dict())
print('geo florida',g[g.STATEFP=='12'].shape, 'unique counties',g[g.STATEFP=='12'].GEOID.nunique())
print('CSV samples tail',d.tail(3).to_string(index=False))
print('counties foreign names',g[g.STATEFP!='12'][['STATEFP','COUNTYFP','NAME']].head(4).to_string(index=False))
