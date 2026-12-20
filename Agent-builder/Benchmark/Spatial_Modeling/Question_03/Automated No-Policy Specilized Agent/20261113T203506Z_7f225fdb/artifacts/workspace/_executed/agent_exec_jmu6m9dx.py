import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f); g=gpd.read_file(p)
 print('\n',f,'shape',g.shape,'crs',g.crs,'geom',g.geom_type.value_counts().to_dict())
 print(g.dtypes.to_dict())
 print(g.head(4).to_string())