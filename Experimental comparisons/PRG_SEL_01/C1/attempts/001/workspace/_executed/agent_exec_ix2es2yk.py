import os,pyogrio
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
g=pyogrio.read_dataframe(p,layer='roads',max_features=10,use_arrow=True)
print(g.drop(columns='geometry').to_string(index=False)); print(g.geometry.length.to_list())