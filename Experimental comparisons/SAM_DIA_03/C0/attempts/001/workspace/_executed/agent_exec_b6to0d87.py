import pandas as pd,os
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); pa=h[(h.state=='PA')&(h.status=='OPEN')]
print(pa.name.value_counts().head(10).to_string())
print(pa[pa.county_fips.isin([42027,42035,42013])][['hospital_id','name','county','county_fips','latitude','longitude','type','beds']].to_string(index=False))