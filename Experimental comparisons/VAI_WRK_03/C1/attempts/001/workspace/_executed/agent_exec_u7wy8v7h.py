import pandas as pd, os
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print('Centre fips all',h[h.county_fips==42027][['hospital_id','name','state','county','county_fips','latitude','longitude','beds','type','status']].to_string(index=False))
print('open bed missing PA',h[(h.state=='PA')&(h.status=='OPEN')&h.beds.isna()].shape)
print(h[(h.state=='PA')&(h.status=='OPEN')&h.beds.isna()][['hospital_id','name','county','county_fips','latitude','longitude','type','source']].to_string(index=False))
print('Centre pop',pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'county_population.csv')).query("GEOID==42027").to_dict('records'))
print('ID duplicates',h.hospital_id.duplicated().sum())
