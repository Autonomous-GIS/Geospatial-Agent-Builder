import os, pandas as pd
p=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','counties.geojson']:
 print(f, os.path.getsize(os.path.join(p,f)))
print(pd.read_csv(os.path.join(p,'hospitals.csv'), nrows=5).to_string())
print(pd.read_csv(os.path.join(p,'hospitals.csv')).shape)
