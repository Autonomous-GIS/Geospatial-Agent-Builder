import os,pyogrio,collections
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
info=pyogrio.read_info(p); fields=list(info['fields']); cnt=collections.Counter(); vals=collections.Counter(); bad=[]
o=0
while o<info['features']:
 g=pyogrio.read_dataframe(p,layer='roads',columns=fields,skip_features=o,max_features=100000,use_arrow=True)
 for f in fields:
  s=g[f].astype('string').str.strip()
  cnt[f]+=int((s.notna()&(s!='')).sum())
 vals.update(g.county_geoid.dropna().unique().tolist())
 o+=len(g)
print('records',o,'uniquecounties',len(vals),'minmax',min(vals),max(vals))
print('missing attr', {k:info['features']-v for k,v in cnt.items()})
print('state vals')
