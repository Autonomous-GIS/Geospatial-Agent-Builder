import pandas as pd, json, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(p/'hospitals.csv'); fl=d[d.state.eq('FL')]
print(fl.shape, 'counties',fl.county.nunique(), 'types/status')
print(pd.crosstab(fl.type,fl.status,dropna=False).to_string())
print('\nFlorida unknowns by status')
print(fl.groupby('status').agg(n=('hospital_id','size'),missing_beds=('beds',lambda x:x.isna().sum()), known=('beds','count'),beds=('beds','sum')).to_string())
print('\ncounty sample')
print(fl.groupby(['county','county_fips']).agg(n=('hospital_id','size'),missing=('beds',lambda x:x.isna().sum()),open=('status',lambda x:(x=='OPEN').sum()),beds=('beds','sum')).sort_values('county_fips').to_string())
geo=json.load(open(p/'counties.geojson'))
print('geo type/features',geo['type'],len(geo['features']))
print(geo['features'][0]['properties'])