import geopandas as gpd,pandas as pd,numpy as np,pathlib,os
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(D/'tracts_az.gpkg'); ac=pd.read_csv(D/'acs_az.csv'); h=pd.read_csv(D/'hospitals.csv')
print('tract count',len(tr),'tract counties',tr.groupby(['STATEFP','COUNTYFP']).size().sort_values(ascending=False).head(8).to_dict())
print('Pinal raw geography',len(tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='021')]))
print('ACS rows',len(ac),'county 21 rows',((ac.state==4)&(ac.county==21)).sum(),'duplicate GEOID',ac.GEOID.duplicated().sum())
print('ACS ranges',ac[['total_population_est','poverty_universe_est','below_poverty_est']].describe().to_string())
print('hospital statuses',h.status.value_counts(dropna=False).to_dict(),'AZ',h.state.value_counts().to_dict(),'AZ OPEN',((h.state=='AZ')&(h.status=='OPEN')).sum())
print('pinal records',h[h.county_fips==4021][['hospital_id','name','latitude','longitude','type','status']].to_string(index=False))
print('Pinal acs null', ac[(ac.state==4)&(ac.county==21)].isna().sum().to_dict())