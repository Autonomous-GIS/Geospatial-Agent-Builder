import pandas as pd,os,pathlib
h=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv',dtype=str)
x=h[(h.state=='TX')&(h.county=='Travis')&(h.county_fips=='48453')&(h.status=='OPEN')]
print('names',x.name.value_counts().to_dict()); print(x[['hospital_id','name','type','beds']].head(10).to_string(index=False))
