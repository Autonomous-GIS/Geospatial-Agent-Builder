import pandas as pd, geopandas as gpd, os
root=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv','acs_tx.csv']:
 d=pd.read_csv(os.path.join(root,f)); print('\n',f,d.shape,d.columns.tolist()); print(d.head(3).to_string(index=False))
print('\nGPKG layers')
import fiona
p=os.path.join(root,'tracts_tx.gpkg'); print(fiona.listlayers(p))
for layer in fiona.listlayers(p):
 g=gpd.read_file(p,layer=layer,rows=3); print(layer,g.shape,g.crs,g.columns.tolist()); print(g.drop(columns='geometry').head().to_string(index=False))
