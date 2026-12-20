import pandas as pd, os
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv')
print(h.status.value_counts(dropna=False).to_dict())
print('states',h.state.value_counts(dropna=False).to_dict())
print('open missing coords',h[h.status.str.strip().str.upper().eq('OPEN')][['latitude','longitude']].isna().any(axis=1).sum())
print('dupe ids',h.hospital_id.duplicated().sum())
print('invalid coords',(~h.latitude.between(-90,90)|~h.longitude.between(-180,180)).sum())