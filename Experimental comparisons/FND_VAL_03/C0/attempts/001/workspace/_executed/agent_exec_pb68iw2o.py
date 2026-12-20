import pandas as pd,os
p=os.environ['AGENT_WORKSPACE'];r=pd.read_csv(p+'/statewide_reconciliation.csv');print(r.to_string(index=False));print('\nselected county changes')
c=pd.read_csv(p+'/county_service_accounts.csv');
for _,x in c.iterrows(): print(x.county_name, int(x.open_facilities_10km),int(x.open_facilities_20km),int(x.known_beds_10km),int(x.known_beds_20km),round(x.known_beds_per_1000_10km,3),round(x.known_beds_per_1000_20km,3))
print('files',[(f,os.path.getsize(p+'/'+f)) for f in os.listdir(p) if f.endswith(('.csv','.md'))])