import os,pandas as pd
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); a=h[(h.state=='AZ')&(h.status=='OPEN')]
print('noninteger',a[a.beds.notna() & (a.beds%1!=0)][['county','beds']].head(20).to_string(index=False), 'count', (a.beds.dropna()%1!=0).sum())
print('open beds count total',a.beds.sum())
print('missing by county',a.groupby('county_fips').beds.agg(['size','count','sum']).to_string())