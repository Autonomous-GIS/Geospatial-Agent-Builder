import os,pandas as pd,json,pathlib,collections
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(base/'hospitals.csv')
print('statuses',d.status.value_counts(dropna=False).to_dict()); print('counties matching Pima',d[(d.county=='Pima')].groupby(['state','county_fips','status'],dropna=False).size().to_dict())
sub=d[(d.state=='AZ')&(d.county=='Pima')&(d.status=='OPEN')]
print('Open records',len(sub),'id unique',sub.hospital_id.nunique(),'beds counts',sub.beds.isna().sum(),(sub.beds==0).sum(), 'neg',(sub.beds<0).sum(), 'range',sub.beds.min(),sub.beds.max())
print(sub[['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status','source']].to_string(index=False))
geo=json.load(open(base/'counties.geojson')); print(type(geo), geo.keys()); print('features',len(geo.get('features',[]))); print(geo['features'][0].keys()); print(geo['features'][0]['properties'])
