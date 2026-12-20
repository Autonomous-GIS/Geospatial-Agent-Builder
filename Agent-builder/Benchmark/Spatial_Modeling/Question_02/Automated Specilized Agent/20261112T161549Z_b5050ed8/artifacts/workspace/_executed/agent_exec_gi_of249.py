import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['pm25_2024_eligible_monitors.gpkg','pm25_screen_grid.gpkg']:
 p=os.path.join(D,f)
 print('\nFILE',f)
 import fiona
 print(fiona.listlayers(p))
 for l in fiona.listlayers(p):
  x=gpd.read_file(p,layer=l)
  print(l, len(x), x.crs, list(x.columns))
  print(x.drop(columns='geometry').head(4).to_string(index=False))