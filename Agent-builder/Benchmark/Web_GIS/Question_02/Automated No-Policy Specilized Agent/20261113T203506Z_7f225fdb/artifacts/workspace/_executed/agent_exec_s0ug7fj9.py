import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f)
 g=gpd.read_file(p)
 print('\n',f,'rows',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict(),'bounds',g.total_bounds.tolist())
 print(g.dtypes.astype(str).to_dict())
 print(g.head(2).to_string(index=False)[:1800])