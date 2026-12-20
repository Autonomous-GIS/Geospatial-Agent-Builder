import pandas as pd,os
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
t=h[h.state=='TX']; print(t.source.value_counts().to_dict()); print(t[['latitude','longitude']].describe().to_string()); print(t.status.isna().sum()); print(t.county_fips.min(),t.county_fips.max())