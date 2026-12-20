import os,pandas as pd
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print(h['state'].value_counts(dropna=False).to_dict())
print('open coord null',h.query("status == 'OPEN'")[['latitude','longitude']].isna().any(axis=1).sum())
print('open IDs duplicates',h.query("status == 'OPEN'").hospital_id.duplicated().sum())
print('Pinal rows',h[h.county.str.upper().eq('PINAL')].groupby('status').size().to_dict())
print('Pinal open',h[(h.county.str.upper()=='PINAL')&(h.status=='OPEN')][['hospital_id','name','type','latitude','longitude']].to_string(index=False))