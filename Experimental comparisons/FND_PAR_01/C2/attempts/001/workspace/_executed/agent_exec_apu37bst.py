import pandas as pd,os,pathlib
h=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv',dtype=str)
for col in ['state','county','county_fips','status']:
 print(col,h[col].value_counts(dropna=False).head(12).to_dict())
print(h[(h.county_fips=='48453')][['state','county','status']].value_counts().to_dict())
