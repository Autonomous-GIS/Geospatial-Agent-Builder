import pandas as pd,os,json
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv');
print(h[(h.state=='PA') & ((h.county_fips==42027)|(h.county=='Centre'))][['hospital_id','name','county','county_fips','beds','type','status','latitude','longitude','source']].to_dict('records'))
