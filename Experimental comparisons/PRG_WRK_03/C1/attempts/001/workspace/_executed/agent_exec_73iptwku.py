import pandas as pd,os
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); az=h[h.state.eq('AZ')];
print('types',az.type.value_counts(dropna=False).to_dict());print('status repr',[(repr(x),n) for x,n in az.status.value_counts(dropna=False).items()]);
print('open beds null', az[(az.status=='OPEN')].beds.isna().sum(), 'known sum',az[(az.status=='OPEN')].beds.sum(), 'count',sum(az.status=='OPEN'))
print(az[az.status=='OPEN'].groupby('county').agg(n=('hospital_id','size'),unknown=('beds',lambda x:x.isna().sum()),beds=('beds','sum')).to_string())