import pandas as pd, os
from pathlib import Path
x=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'); f=x[x.state=='FL']
print(f[f.status=='CLOSED'][['name','county','county_fips','beds','type']].to_string(index=False))
