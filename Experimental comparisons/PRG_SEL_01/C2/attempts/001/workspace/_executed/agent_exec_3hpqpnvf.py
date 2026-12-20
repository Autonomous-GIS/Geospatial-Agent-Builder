import pyogrio, os, pandas as pd, time, collections
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
info=pyogrio.read_info(p,layer='roads'); n=info['features']; cols=list(info['fields']);
null=collections.Counter(); blank=collections.Counter(); counties=collections.Counter(); states=collections.Counter();
for off in range(0,n,100000):
 d=pyogrio.read_dataframe(p,layer='roads',columns=cols,read_geometry=False,use_arrow=True,skip_features=off,max_features=min(100000,n-off))
 for c in cols:
  s=d[c].astype('string')
  null[c]+=int((s.isna() | (s.str.strip()=='')).sum())
 counties.update(d['county_geoid'].dropna().astype(str).value_counts().to_dict())
 states.update(d['state_code'].dropna().astype(str).value_counts().to_dict())
print('rows',n,'county keys',len(counties),'range',min(counties),max(counties),'state',states,'missing',dict(null),'duration')
print('keys sample',sorted(counties.items())[:4],sorted(counties.items())[-4:])
print('county unique codes len', sorted(set(map(len,counties))))