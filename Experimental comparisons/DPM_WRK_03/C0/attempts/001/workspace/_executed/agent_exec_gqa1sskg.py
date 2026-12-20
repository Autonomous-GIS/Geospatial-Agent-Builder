import pandas as pd,os
D=os.environ['AGENT_DATA_DIR'];d=pd.read_csv(os.path.join(D,'hospitals.csv'),dtype=str,keep_default_na=False)
s=d[(d.state=='FL')&(d.county_fips=='12011')&(d.status=='OPEN')]
print(s.name.tolist()); print('all digit',sum(x.isdigit() for x in s.name), 'total',len(s));print(s.type.value_counts().to_dict())
print('all status/fips combos',len(d[(d.state=='FL')&(d.county_fips=='12011')]),'nonopen',d[(d.state=='FL')&(d.county_fips=='12011')&(d.status!='OPEN')].status.tolist())