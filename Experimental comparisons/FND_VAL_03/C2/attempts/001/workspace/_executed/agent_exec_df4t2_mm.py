import os,pandas as pd,json
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(b/'hospitals.csv'); pop=pd.read_csv(b/'county_population.csv')
print('state counts',h.state.value_counts().head(12).to_dict())
print('AZ states values',h[h.state=='AZ'].shape)
print('status',h.status.value_counts(dropna=False).to_dict())
print('types',h.type.value_counts(dropna=False).head(20).to_dict())
print('IDs dup rows',h.hospital_id.duplicated().sum(),'duplicate ids',h.loc[h.hospital_id.duplicated(False),'hospital_id'].nunique())
print('AZ county pops',pop[pop.state_name=='Arizona'][['GEOID','county_name','population_2024']].to_string(index=False))
print('AZ facilities count',len(h[h.state=='AZ']),'OPEN',len(h[(h.state=='AZ')&(h.status=='OPEN')]),'beds sum',h[(h.state=='AZ')&(h.status=='OPEN')].beds.sum(),'missing',h[(h.state=='AZ')&(h.status=='OPEN')].beds.isna().sum())
print('bed status',h.groupby('status').beds.agg(['count','sum','size']).to_dict('index'))
print('coords range',h.latitude.min(),h.latitude.max(),h.longitude.min(),h.longitude.max())
print('geo CRS',json.loads((b/'counties.geojson').read_text()).get('crs'))