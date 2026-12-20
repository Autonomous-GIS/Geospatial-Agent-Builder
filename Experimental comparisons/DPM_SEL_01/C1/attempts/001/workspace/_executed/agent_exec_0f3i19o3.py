import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'); d=pd.read_csv(p); d=d[d.state=='AZ']
print(d[d.hospital_id.isin([177585542,7885739])].to_string(index=False))
print(d.county.value_counts().sort_index().to_string())
print('AZ total',len(d),'closed',sum(d.status=='CLOSED'))
