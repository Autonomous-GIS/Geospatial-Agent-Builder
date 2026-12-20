import pandas as pd, os, json
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv')
print(h.state.value_counts().head(10)); tx=h[h.state.eq('TX')]; print('TX',tx.shape); print(tx[['hospital_id','name','county','county_fips','latitude','longitude','status']].head(20).to_string(index=False));
print('nulls',tx[['county','county_fips','latitude','longitude']].isna().sum().to_dict())
