import os,pandas as pd
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); pa=h[h.state.eq('PA')]
print('Centre records:')
print(pa[pa.county.eq('Centre')][['hospital_id','name','county','latitude','longitude','beds','type','status']].to_string(index=False))
print('nearby counties open gen acute around Centre bbox lat lon:')
print(pa[(pa.latitude.between(40.2,41.3))&(pa.longitude.between(-78.5,-76.5))][['hospital_id','name','county','latitude','longitude','type','status']].to_string(index=False))
print('types', pa.type.value_counts(dropna=False).to_dict(), 'status',pa.status.value_counts(dropna=False).to_dict())