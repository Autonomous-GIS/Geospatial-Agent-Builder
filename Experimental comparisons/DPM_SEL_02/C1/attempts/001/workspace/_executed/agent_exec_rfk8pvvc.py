import os, pandas as pd
import geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
shp=os.path.join(base,'tracts_wa.gpkg'); csv=os.path.join(base,'acs_wa.csv')
g=gpd.read_file(shp); d=pd.read_csv(csv,dtype=str, nrows=5)
print('geo',g.shape,g.crs, g.dtypes.astype(str).to_dict(), g.head(2).drop(columns='geometry').to_dict('records'))
print('csv columns',pd.read_csv(csv,nrows=0).columns.tolist())
print(d.to_string(index=False))
print('layers',gpd.list_layers(shp))