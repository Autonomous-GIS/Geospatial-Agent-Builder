import os,json,pandas as pd
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print(j['features'][0].keys()); print(j['features'][0]['properties'])
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
# chunk target county PA Allegheny 42,003
parts=[]
for c in pd.read_csv(p,chunksize=500000):
    z=c[(c.state_fips==42)&(c.county_fips==3)]
    if len(z):parts.append(z)
df=pd.concat(parts,ignore_index=True)
print('target rows',len(df),'sites',df.site_num.nunique(),'pocs',df[['site_num','poc']].drop_duplicates().shape[0])
print(df.groupby('date_local').size().describe())
print(df.groupby(['site_num','poc']).agg(n=('date_local','size'),first=('date_local','min'),last=('date_local','max'),lat=('latitude','first'),lon=('longitude','first'),units=('units','nunique'),duration=('sample_duration','unique')).to_string())
print('dates years',pd.to_datetime(df.date_local).dt.year.value_counts().sort_index().tail())
print('county feature')
for f in j['features']:
    pr=f['properties']
    if any('Allegheny' in str(v) for v in pr.values()): print(pr)
