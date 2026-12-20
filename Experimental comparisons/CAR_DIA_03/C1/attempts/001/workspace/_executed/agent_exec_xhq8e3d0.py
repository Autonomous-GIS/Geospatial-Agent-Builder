import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'); d=pd.read_csv(p)
print(d.groupby(['state','county']).size().sort_values(ascending=False).head(20))
h=d[(d.state=='TX') & (d.county.str.upper()=='HARRIS')]
print('harris',h.shape, h.status.value_counts(dropna=False)); print(h[['hospital_id','name','latitude','longitude','status','beds','type']].to_string(index=False))
print('coords groups')
print(h.groupby(['latitude','longitude']).size().sort_values(ascending=False).head(15))
