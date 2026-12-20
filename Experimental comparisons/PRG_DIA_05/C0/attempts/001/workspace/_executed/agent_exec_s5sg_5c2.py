import os,pandas as pd
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv')
print(h.state.value_counts().head(15).to_dict()); print('AZ subset',h[h.state.eq('AZ')].shape)
print(h[h.state.ne('AZ')][['hospital_id','name','state','county','latitude','longitude','status']].head().to_string(index=False))
print('AZ bounds',h[h.state.eq('AZ')][['latitude','longitude']].agg(['min','max']).to_dict())
print(h[(h.state.eq('AZ'))&((h.latitude<31)|(h.latitude>37.5)|(h.longitude< -115)|(h.longitude> -109))][['hospital_id','county','latitude','longitude','status']].to_string(index=False))