import os,pathlib,pandas as pd, geopandas as gpd, json, collections
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(r/'acs_az.csv',dtype='string')
g=gpd.read_file(r/'tracts_az.gpkg')
print('ACS dtypes',a.dtypes.to_dict())
print('ACS nulls',a.isna().sum().to_dict())
print('ACS distinct',a.nunique(dropna=True).to_dict())
print('ACS duplicate GEOID rows',a[a.GEOID.duplicated(keep=False)].sort_values('GEOID').to_string(index=False)[:5000])
print('ACS county/state combos',a.groupby(['state','county'],dropna=False).size().to_dict())
print('geo county counts',g.groupby(['STATEFP','COUNTYFP']).size().to_dict())
print('ACS Pinal by any refs')
sel=a[(a.county=='021') | a.NAME.str.contains('Pinal County',case=False,na=False) | a.GEOID.str.startswith('04021',na=False)]
print(sel.to_string(index=False))
print('geometry Pinal',g[g.COUNTYFP=='021'][['STATEFP','COUNTYFP','TRACTCE','GEOID','NAME','NAMELSAD']].to_string(index=False))