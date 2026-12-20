import pandas as pd, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'; d=pd.read_csv(p); t=d[(d.state=='FL')&(d.county=='Broward')&(d.county_fips==12011)&(d.status=='OPEN')]
for c in ['staff','trauma','helipad','beds','type','name']:
 print(c, 'non-null',int(t[c].notna().sum()),'unique',t[c].dropna().astype(str).value_counts().to_dict())