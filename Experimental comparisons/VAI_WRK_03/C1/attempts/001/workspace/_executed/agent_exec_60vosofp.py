import pandas as pd, os
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
pa=h[h.state=='PA']
print('PA open missing',len(pa[(pa.status=='OPEN')&pa.beds.isna()]),'PA missing all',len(pa[pa.beds.isna()]))
print('target typed',h[(h.state=='PA')&(h.county_fips==42027)].groupby('type').beds.sum().to_dict())
