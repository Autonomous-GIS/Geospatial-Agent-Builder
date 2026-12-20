import geopandas as gpd, pyogrio, json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
print('versions',gpd.__version__,pyogrio.__version__)
print(pyogrio.list_layers(p))
for l in pyogrio.list_layers(p)[:,0]:
 print(l, pyogrio.read_info(p,layer=l))