import pandas as pd, os
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv');
print('types',h.type.value_counts(dropna=False).to_dict());print('status',h.status.value_counts(dropna=False).to_dict());print('null coords',h.latitude.isna().sum(),h.longitude.isna().sum(),'duplicate id',h.hospital_id.duplicated().sum());
print('Centre status/type',h[h.county_fips.astype(str).str.replace('.0','',regex=False).eq('42027')][['status','type']].value_counts(dropna=False).to_dict());
print('PA nearby actual acute',h[(h.state=='PA')&(h.type=='GENERAL ACUTE CARE')&(h.status=='OPEN')].shape)