import os,pyogrio
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg'); info=pyogrio.read_info(p)
s=set()
for off in range(0,info['features'],100000):
 g=pyogrio.read_dataframe(p,layer='roads',columns=['county_geoid'],skip_features=off,max_features=min(100000,info['features']-off),use_arrow=True)
 s.update(g.county_geoid.dropna().astype(str))
print(len(s)); print(','.join(sorted(s)))