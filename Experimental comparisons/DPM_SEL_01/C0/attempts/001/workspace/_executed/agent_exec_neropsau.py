import os,json,pandas as pd,collections
p=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(p+'/hospitals.csv'); g=json.load(open(p+'/counties.geojson'))
print('statevals',df.state.value_counts(dropna=False).to_dict());print('status',df.status.value_counts(dropna=False).to_dict());print('unique county',df.county.nunique(),sorted(df.county.unique()));print('fips range',df.county_fips.min(),df.county_fips.max(),'unique',df.county_fips.nunique()); print('dupids',df.hospital_id.duplicated().sum(),'duprows',df.duplicated().sum())
print('latlong ranges',df.latitude.min(),df.latitude.max(),df.longitude.min(),df.longitude.max())
print('feature states',collections.Counter(x['properties']['STATEFP'] for x in g['features']).most_common(10)); print('AZ matches',[(x['properties']['GEOID'],x['properties']['NAME']) for x in g['features'] if x['properties']['STATEFP']=='04'][:5])
print('AZ count',sum(x['properties']['STATEFP']=='04' for x in g['features']))
print('type',df.type.value_counts().to_dict());print('beds negatives',((df.beds<0).sum()),'fractional',((df.beds%1!=0)&df.beds.notna()).sum());print('coord invalid',((df.latitude<-90)|(df.latitude>90)|(df.longitude<-180)|(df.longitude>180)).sum())
print('fips discrepancy samples')
print(df.assign(fipsstr=df.county_fips.astype(str).str.zfill(5)).groupby(['county','fipsstr']).size().sort_values(ascending=False).head(25).to_string())
