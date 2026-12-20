import geopandas as gpd, pathlib, json, os
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for p in D.glob('*.gpkg'):
 print('\n',p.name)
 import fiona
 print(fiona.listlayers(p))
 for layer in fiona.listlayers(p):
  g=gpd.read_file(p,layer=layer)
  print('layer',layer,'n',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict(),'bounds',g.total_bounds.tolist())
  print('fields',[(c,str(g[c].dtype),int(g[c].isna().sum())) for c in g.columns if c!='geometry'])
  print(g.head(2).to_string(index=False))
