import os,pandas as pd
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
az=h[h.state.eq('AZ')].copy()
print(az.groupby(['county','county_fips','status']).agg(records=('hospital_id','size'),reported_bed_records=('beds','count'),beds=('beds','sum')).to_string())
print('\ncounty names/code combinations')
print(az.groupby(['county','county_fips']).size().to_string())