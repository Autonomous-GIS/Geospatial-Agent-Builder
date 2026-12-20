import os,pandas as pd,json
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); pop=pd.read_csv(p+'/county_population.csv');
print('state',h.state.value_counts(dropna=False).to_dict());print('status',h.status.value_counts(dropna=False).to_dict());print('beds nonnegative? ',h.beds.describe().to_dict(), 'negative', (h.beds<0).sum(), 'fractional',((h.beds.dropna()%1)!=0).sum()); print('duplicates ids',h.hospital_id.duplicated().sum());
az=h[h.state.eq('AZ')];print('AZ rows',len(az),'status',az.status.value_counts().to_dict()); print('AZ county names',az.county.nunique(),sorted(az.county.unique()));print('AZ county fips',az.county_fips.nunique(),sorted(az.county_fips.unique()));
with open(p+'/counties.geojson') as f: gj=json.load(f)
print(gj.keys(),len(gj['features']),gj['features'][0]['properties'])
print(pop[pop.state_fips==4].to_string(index=False))