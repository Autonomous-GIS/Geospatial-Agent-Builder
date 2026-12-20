import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(w/'results.csv',dtype={'nearest_hospital_county_fips':str})
print(r.nearest_hospital_county_fips.dtype, r.nearest_hospital_county_fips.head().tolist(),int((r.nearest_hospital_county_fips!='48453').sum()),r.nearest_hospital_county_fips.value_counts().head().to_dict())
