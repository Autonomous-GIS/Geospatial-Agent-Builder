import geopandas as gpd, os, json
base=os.environ['AGENT_DATA_DIR']
for fn in ['nta_population_brooklyn.gpkg','nta_population_queens.gpkg']:
 p=os.path.join(base,fn)
 print('\n',fn)
 print(open(p+'.metadata.json').read()[:4000])
 import fiona
 print(fiona.listlayers(p))
 g=gpd.read_file(p)
 print(g.shape, g.crs, g.dtypes.to_dict())
 print(g.head(3).to_string(index=False))