import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); p=pd.read_csv(D+'/county_population.csv')
print('states:',h.state.value_counts(dropna=False).to_dict()); print('AZ status',h[h.state=='AZ'].status.value_counts(dropna=False).to_dict()); print('AZ types',h[h.state=='AZ']['type'].value_counts(dropna=False).to_dict());
a=h[h.state=='AZ']
print('AZ shape',len(a),'beds null',a.beds.isna().sum(),'negative', (a.beds<0).sum(),'zero',(a.beds==0).sum(),'statuses and bed availability')
print(a.groupby('status').agg(rows=('hospital_id','size'),beds_nonnull=('beds','count'),total_beds=('beds','sum')).to_string())
print('county value distinctions')
print(a.groupby(['county','county_fips']).size().sort_values(ascending=False).to_string())
print('ids distinct',a.hospital_id.nunique())
print('pop AZ rows',p[p.state_name=='Arizona'].to_string(index=False))